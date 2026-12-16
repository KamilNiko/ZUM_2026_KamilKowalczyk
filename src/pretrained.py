"""Podejście pretrained dla PolEmo 2.0 (wariant all_text) — Zadanie 3.

Uruchomienie (z dowolnego katalogu):
    .venv/bin/python src/pretrained.py

Zamrożony enkoder HerBERT (allegro/herbert-base-cased, rewizja przypięta niżej)
+ StandardScaler + LogisticRegression.

* Enkoder jest w całości zamrożony: model.eval(), torch.no_grad(), brak optymalizatora.
  Uczone są wyłącznie statystyki StandardScaler i wagi regresji logistycznej (na train).
* Reprezentacja główna (ustalona przed uruchomieniem): mean pooling ostatniej warstwy
  po tokenach bez paddingu (z tokenami specjalnymi <s> i </s>).
  Reprezentacja dodatkowa (ablacja): wektor tokenu <s> (odpowiednik [CLS]) z ostatniej warstwy.
* Teksty dłuższe niż 512 tokenów są przycinane (truncation), udział przyciętych jest raportowany.
* Hiperparametry LogReg jak w baseline TF-IDF (C=1.0, class_weight="balanced"), bez strojenia.
* Ewaluacja wyłącznie na validation. Wiersze final test są odrzucane zaraz po wczytaniu
  pliku zbioru (load_split bierze tylko train i validation); żaden model ich nie widzi.

Embeddingi są zapisywane w data/embeddings/ (poza repozytorium, .gitignore), żeby kolejne
uruchomienia nie liczyły ich od nowa. Usuń ten katalog, żeby zmierzyć czas ekstrakcji ponownie.
"""

import json
import platform
import resource
import sys
import time

import numpy as np
import pandas as pd
import sklearn
import torch
import transformers
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from transformers import AutoModel, AutoTokenizer

from audit_and_split import REPO_ROOT, load_polemo
from baseline import CLASSES, N_BOOTSTRAP, RANDOM_STATE, RESULTS_DIR, evaluate, load_split, macro_f1

MODEL_NAME = "allegro/herbert-base-cased"
MODEL_REVISION = "50e33e0567be0c0b313832314c586e3df0dc2297"  # commit na Hugging Face (2022-06-09)
MAX_LENGTH = 512  # model_max_length z tokenizer_config.json
BATCH_SIZE = 16
EMB_DIR = REPO_ROOT / "data" / "embeddings"
BASELINE_SLUG = "tfidf_logreg"


def pick_device() -> torch.device:
    if torch.backends.mps.is_available():
        return torch.device("mps")
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


def token_lengths(tokenizer, texts: list[str]) -> np.ndarray:
    """Liczba tokenów każdego tekstu z tokenami specjalnymi, bez przycinania."""
    enc = tokenizer(texts, add_special_tokens=True, truncation=False)
    return np.array([len(ids) for ids in enc["input_ids"]])


@torch.no_grad()
def embed(model, tokenizer, texts: list[str], device: torch.device) -> tuple[np.ndarray, np.ndarray]:
    """Zwraca (mean pooling, wektor <s>) z ostatniej warstwy, w kolejności wejściowej."""
    order = np.argsort([len(t) for t in texts])  # podobne długości w batchu = mniej paddingu
    mean_out = np.zeros((len(texts), model.config.hidden_size), dtype=np.float32)
    cls_out = np.zeros_like(mean_out)
    for start in range(0, len(texts), BATCH_SIZE):
        idx = order[start:start + BATCH_SIZE]
        batch = tokenizer([texts[i] for i in idx], padding=True, truncation=True,
                          max_length=MAX_LENGTH, return_tensors="pt").to(device)
        hidden = model(**batch).last_hidden_state  # (batch, tokens, 768)
        mask = batch["attention_mask"].unsqueeze(-1).to(hidden.dtype)
        mean = (hidden * mask).sum(dim=1) / mask.sum(dim=1)
        mean_out[idx] = mean.float().cpu().numpy()
        cls_out[idx] = hidden[:, 0].float().cpu().numpy()
    return mean_out, cls_out


def get_embeddings(split: str, texts: list[str], model, tokenizer, device) -> tuple[np.ndarray, np.ndarray, float | None]:
    """Wczytuje embeddingi z cache albo liczy je i zapisuje. Zwraca też czas ekstrakcji (None = cache)."""
    path = EMB_DIR / f"herbert_base_{split}.npz"
    if path.exists():
        data = np.load(path)
        if data["mean"].shape[0] == len(texts):
            print(f"[{split}] embeddingi z cache: {path.relative_to(REPO_ROOT)}")
            return data["mean"], data["cls"], None
    t0 = time.perf_counter()
    mean, cls = embed(model, tokenizer, texts, device)
    if device.type == "mps":
        torch.mps.synchronize()
    elapsed = time.perf_counter() - t0
    EMB_DIR.mkdir(parents=True, exist_ok=True)
    np.savez(path, mean=mean, cls=cls)
    print(f"[{split}] ekstrakcja {len(texts)} tekstów: {elapsed:.1f} s")
    return mean, cls, elapsed


def make_classifier() -> Pipeline:
    # StandardScaler w Pipeline = średnie i odchylenia liczone tylko na train
    return Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(C=1.0, max_iter=5000, class_weight="balanced",
                                   random_state=RANDOM_STATE)),
    ])


def paired_bootstrap_diff(y_true, pred_a, pred_b, n: int = N_BOOTSTRAP, seed: int = RANDOM_STATE):
    """95% CI różnicy Macro-F1 (a - b) na tych samych próbach bootstrapowych."""
    rng = np.random.default_rng(seed)
    y_true, pred_a, pred_b = map(np.asarray, (y_true, pred_a, pred_b))
    diffs = []
    for _ in range(n):
        i = rng.integers(0, len(y_true), len(y_true))
        diffs.append(macro_f1(y_true[i], pred_a[i]) - macro_f1(y_true[i], pred_b[i]))
    diffs = np.array(diffs)
    return float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5)), float((diffs <= 0).mean())


def run() -> None:
    torch.manual_seed(RANDOM_STATE)
    np.random.seed(RANDOM_STATE)

    print("=== 1. Dane (używane tylko train + validation; final test odrzucony) ===")
    full_df = load_polemo()
    train = load_split(full_df, "train")
    val = load_split(full_df, "validation")
    del full_df
    print(f"Train: {len(train)}, Validation: {len(val)}")

    print(f"\n=== 2. Model {MODEL_NAME} @ {MODEL_REVISION[:7]} ===")
    device = pick_device()
    t0 = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, revision=MODEL_REVISION)
    model = AutoModel.from_pretrained(MODEL_NAME, revision=MODEL_REVISION).to(device).eval()
    for p in model.parameters():
        p.requires_grad_(False)
    load_time = time.perf_counter() - t0
    n_params = sum(p.numel() for p in model.parameters())
    n_trainable_enc = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"Urządzenie: {device}, tokenizer: {type(tokenizer).__name__}, model: {type(model).__name__}")
    print(f"Parametry enkodera: {n_params:,} (trenowane: {n_trainable_enc})")

    print("\n=== 3. Długość wejścia (limit 512 tokenów) ===")
    length_stats = {}
    for name, df in [("train", train), ("validation", val)]:
        lens = token_lengths(tokenizer, df["text"].tolist())
        df["n_tokens"] = lens
        length_stats[name] = {
            "median_tokens": int(np.median(lens)),
            "p95_tokens": int(np.percentile(lens, 95)),
            "max_tokens": int(lens.max()),
            "n_truncated": int((lens > MAX_LENGTH).sum()),
            "pct_truncated": round(100 * float((lens > MAX_LENGTH).mean()), 2),
        }
        print(f"{name}: {length_stats[name]}")

    print("\n=== 4. Ekstrakcja embeddingów (enkoder zamrożony) ===")
    tr_mean, tr_cls, tr_time = get_embeddings("train", train["text"].tolist(), model, tokenizer, device)
    va_mean, va_cls, va_time = get_embeddings("validation", val["text"].tolist(), model, tokenizer, device)
    mps_mem = torch.mps.driver_allocated_memory() / 2**20 if device.type == "mps" else None
    peak_rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (2**20 if sys.platform == "darwin" else 2**10)

    print("\n=== 5. Klasyfikatory na zamrożonych cechach ===")
    baseline = json.loads((RESULTS_DIR / f"{BASELINE_SLUG}_metrics.json").read_text())
    base_pred = pd.read_csv(RESULTS_DIR / f"{BASELINE_SLUG}_predictions.csv").set_index("id").loc[val["id"], "pred"]
    y_val = val["label"].to_numpy()

    preds = {}
    for slug, label, Xtr, Xva in [
        ("herbert_mean_logreg", "HerBERT-base (frozen, mean pooling) + LogReg", tr_mean, va_mean),
        ("herbert_cls_logreg", "HerBERT-base (frozen, <s>/CLS) + LogReg", tr_cls, va_cls),
    ]:
        clf = make_classifier()
        t0 = time.perf_counter()
        clf.fit(Xtr, train["label"])
        fit_time = time.perf_counter() - t0
        t0 = time.perf_counter()
        pred = clf.predict(Xva)
        pred_time = time.perf_counter() - t0
        preds[slug] = pred
        lo, hi, p_le0 = paired_bootstrap_diff(y_val, pred, base_pred.to_numpy())
        extra = {
            "pretrained_model": MODEL_NAME,
            "pretrained_revision": MODEL_REVISION,
            "pooling": "mean (last layer, attention mask)" if "mean" in slug else "<s> token (last layer)",
            "max_length": MAX_LENGTH,
            "truncation": length_stats,
            "frozen": {"encoder_params": n_params, "encoder_trainable_params": n_trainable_enc},
            "trained_params_logreg": int(clf.named_steps["clf"].coef_.size + clf.named_steps["clf"].intercept_.size),
            "cost": {
                "device_embedding": str(device),
                "model_load_s": round(load_time, 2),
                "embedding_train_s": None if tr_time is None else round(tr_time, 1),
                "embedding_validation_s": None if va_time is None else round(va_time, 1),
                "classifier_fit_s": round(fit_time, 2),
                "classifier_predict_validation_s": round(pred_time, 4),
                "peak_process_rss_mb": round(peak_rss_mb),
                "mps_driver_allocated_mb": None if mps_mem is None else round(mps_mem),
                "batch_size": BATCH_SIZE,
            },
            "vs_baseline": {
                "baseline": BASELINE_SLUG,
                "baseline_macro_f1": baseline["macro_f1"],
                "diff_macro_f1": round(macro_f1(y_val, pred) - baseline["macro_f1"], 4),
                "diff_ci95_paired_bootstrap": [round(lo, 4), round(hi, 4)],
                "share_bootstrap_diff_le_0": round(p_le0, 4),
            },
            "versions": {"python": platform.python_version(), "torch": torch.__version__,
                         "transformers": transformers.__version__, "scikit-learn": sklearn.__version__},
        }
        print(f"\n--- {label} ---")
        evaluate(label, slug, val, pred, fit_time, {"scaler": "StandardScaler()", "C": 1.0,
                 "class_weight": "balanced", "max_iter": 5000, "random_state": RANDOM_STATE}, extra)
        print(f"Różnica vs TF-IDF: {extra['vs_baseline']['diff_macro_f1']:+.4f} "
              f"(95% CI paired bootstrap: {lo:+.4f} .. {hi:+.4f})")
        print("Macierz pomyłek (wiersze prawda, kolumny predykcja):", CLASSES)
        print(confusion_matrix(y_val, pred, labels=CLASSES))

    print("\n=== 6. Gdzie HerBERT (mean) pomaga, a gdzie nie (vs TF-IDF) ===")
    cmp = val[["id", "label", "n_tokens", "text"]].copy()
    cmp["tfidf"] = base_pred.to_numpy()
    cmp["herbert"] = preds["herbert_mean_logreg"]
    ok_b, ok_h = cmp["tfidf"] == cmp["label"], cmp["herbert"] == cmp["label"]
    print(pd.crosstab(ok_b.rename("TF-IDF poprawnie"), ok_h.rename("HerBERT poprawnie")))
    print("\nPoprawne predykcje wg prawdziwej klasy:")
    print(pd.DataFrame({"tfidf": ok_b.groupby(cmp["label"]).sum(), "herbert": ok_h.groupby(cmp["label"]).sum(),
                        "n": cmp["label"].value_counts()}).loc[CLASSES])
    long_ = cmp["n_tokens"] > MAX_LENGTH
    print(f"\nTeksty przycięte w validation: {long_.sum()}; poprawne TF-IDF: {ok_b[long_].sum()}, "
          f"HerBERT: {ok_h[long_].sum()}")

    helps, hurts = cmp[~ok_b & ok_h], cmp[ok_b & ~ok_h]
    for title, part in [("HerBERT pomaga (TF-IDF źle, HerBERT dobrze)", helps),
                        ("HerBERT szkodzi (TF-IDF dobrze, HerBERT źle)", hurts)]:
        print(f"\n{title}: {len(part)}")
        print(part.groupby(["label", "tfidf", "herbert"]).size().rename("n").to_string())
        for row in part.head(4).itertuples():
            print(f"  id {row.id}: prawda={row.label}, tfidf={row.tfidf}, herbert={row.herbert}, "
                  f"tokeny={row.n_tokens} | {row.text[:200]}...")

    print("\nPrzykłady z analizy błędów Zadania 2 (id 3, 7, 9, 24):")
    print(cmp.set_index("id").loc[[3, 7, 9, 24], ["label", "tfidf", "herbert"]])


if __name__ == "__main__":
    run()
