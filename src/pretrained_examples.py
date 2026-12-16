"""Pogłębiona analiza przykładów, w których HerBERT pomaga albo szkodzi — Zadanie 3.

Uruchomienie (po src/baseline.py i src/pretrained.py):
    .venv/bin/python src/pretrained_examples.py

Dla przykładów z tabel w README (sekcja „Gdzie podejście pretrained pomaga, a gdzie nie”):
1. pewność obu modeli: prawdopodobieństwa klas z LogReg (TF-IDF i HerBERT mean);
2. pokrycie słownikiem TF-IDF: ile słów tekstu w ogóle trafia do cech TF-IDF;
3. wkład n-gramów w decyzję TF-IDF (waga regresji × wartość TF-IDF);
4. test usuwania zdań (occlusion) dla HerBERTa: usuwamy po jednym zdaniu, liczymy embedding
   od nowa i patrzymy, jak zmienia się prawdopodobieństwo przewidzianej klasy. Zdanie, którego
   usunięcie najbardziej obniża to prawdopodobieństwo, najmocniej „pcha” model do tej decyzji;
5. test wielkich liter (HerBERT jest cased, TF-IDF nie);
6. kontrole założeń z README: czy max_iter=1000 by wystarczyło, czas ekstrakcji na samym CPU,
   różnica embeddingów CPU vs MPS (wpływ urządzenia na wynik), wynik wg długości tekstu
   oraz nakładanie się moich recenzji z zadaniami PolEmo w benchmarku KLEJ.

Modele są uczone od nowa na train dokładnie tak jak w src/baseline.py i src/pretrained.py
(deterministycznie); skrypt sprawdza, że predykcje zgadzają się z plikami w results/validation/.
Wynik wypisywany jest tylko na ekran: zawiera fragmenty tekstów recenzji, więc nie jest zapisywany
w repozytorium (zasada prywatności z Zadania 1). Używa wyłącznie train i validation.
"""

import re
import time
import warnings

import numpy as np
import pandas as pd
import torch
from sklearn.exceptions import ConvergenceWarning
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from transformers import AutoModel, AutoTokenizer

from datasets import load_dataset

from audit_and_split import load_polemo
from baseline import RANDOM_STATE, RESULTS_DIR, load_split, macro_f1
from pretrained import (EMB_DIR, MODEL_NAME, MODEL_REVISION, embed, make_classifier,
                        paired_bootstrap_diff, pick_device)

HELPS = [92, 88, 28, 33, 157]
HURTS = [98, 5, 65, 23, 262]
OCCLUSION = [157, 98, 5, 262]  # przykłady, dla których sama lektura nie wystarcza do hipotezy
TFIDF_CONTRIB = [157, 98, 262]
CASE_TESTS = [(262, "NIE POLECAM", "nie polecam"), (157, "POLECAM", "polecam")]
KLEJ_DATASETS = ["allegro/klej-polemo2-in", "allegro/klej-polemo2-out"]  # wersje bieżące na Hugging Face


def split_sentences(text: str) -> list[str]:
    # Tekst PolEmo jest wstępnie stokenizowany („słowo .”), więc dzielimy po „ . ”, „ ! ”, „ ? ”
    parts = re.split(r"(?<=[.!?])\s+(?=\S)", text)
    return [p for p in parts if p.strip(" .!?")]


def fmt_proba(classes, proba) -> str:
    return ", ".join(f"{c} {p:.2f}" for c, p in sorted(zip(classes, proba), key=lambda x: -x[1]))


def run() -> None:
    torch.manual_seed(RANDOM_STATE)
    full_df = load_polemo()
    train, val = load_split(full_df, "train"), load_split(full_df, "validation")
    del full_df

    # --- TF-IDF dokładnie jak w baseline.py ---
    tfidf = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=50000, sublinear_tf=True)),
        ("clf", LogisticRegression(C=1.0, max_iter=1000, random_state=RANDOM_STATE, class_weight="balanced")),
    ]).fit(train["text"], train["label"])

    # --- HerBERT mean + LogReg jak w pretrained.py (embeddingi z cache) ---
    tr = np.load(EMB_DIR / "herbert_base_train.npz")["mean"]
    va = np.load(EMB_DIR / "herbert_base_validation.npz")["mean"]
    herb = make_classifier().fit(tr, train["label"])

    saved_b = pd.read_csv(RESULTS_DIR / "tfidf_logreg_predictions.csv")["pred"].to_numpy()
    saved_h = pd.read_csv(RESULTS_DIR / "herbert_mean_logreg_predictions.csv")["pred"].to_numpy()
    assert (tfidf.predict(val["text"]) == saved_b).all(), "TF-IDF: predykcje różnią się od zapisanych"
    assert (herb.predict(va) == saved_h).all(), "HerBERT: predykcje różnią się od zapisanych"
    print("Predykcje obu modeli zgodne z plikami w results/validation/.")

    p_b = tfidf.predict_proba(val["text"])
    p_h = herb.predict_proba(va)
    val = val.assign(tfidf=saved_b, herbert=saved_h,
                     pmax_b=p_b.max(1), pmax_h=p_h.max(1))
    vocab = tfidf.named_steps["tfidf"].vocabulary_
    analyzer = tfidf.named_steps["tfidf"].build_analyzer()

    print("\n=== Średnia pewność (max prawdopodobieństwo) w grupach ===")
    ok_b, ok_h = val["tfidf"] == val["label"], val["herbert"] == val["label"]
    groups = {"oba dobrze": ok_b & ok_h, "pomaga": ~ok_b & ok_h, "szkodzi": ok_b & ~ok_h, "oba źle": ~ok_b & ~ok_h}
    for name, m in groups.items():
        print(f"{name:11s} n={m.sum():3d}  TF-IDF {val.loc[m, 'pmax_b'].mean():.2f}  HerBERT {val.loc[m, 'pmax_h'].mean():.2f}")

    print("\n=== Przykłady: pewność i pokrycie słownikiem TF-IDF ===")
    vi = val.set_index("id")
    pos = {i: k for k, i in enumerate(val["id"])}
    for tag, ids in [("POMAGA", HELPS), ("SZKODZI", HURTS)]:
        for i in ids:
            r = vi.loc[i]
            unigrams = [t for t in analyzer(r.text) if " " not in t]
            known = sum(t in vocab for t in unigrams)
            print(f"[{tag}] id {i}: prawda={r.label}, TF-IDF={r.tfidf} ({fmt_proba(tfidf.classes_, p_b[pos[i]])}), "
                  f"HerBERT={r.herbert} ({fmt_proba(herb.classes_, p_h[pos[i]])}); "
                  f"słowa w słowniku TF-IDF: {known}/{len(unigrams)} ({100 * known / len(unigrams):.0f}%)")
    cov = [np.mean([t in vocab for t in analyzer(x) if " " not in t]) for x in val["text"]]
    print(f"Średnie pokrycie słownikiem TF-IDF w validation: {100 * np.mean(cov):.0f}%")

    print("\n=== TF-IDF: n-gramy o największym wkładzie (waga × wartość TF-IDF) ===")
    vec, clf_b = tfidf.named_steps["tfidf"], tfidf.named_steps["clf"]
    names = vec.get_feature_names_out()
    for i in TFIDF_CONTRIB:
        r = vi.loc[i]
        x = vec.transform([r.text]).tocoo()
        for cls in dict.fromkeys([r.tfidf, r.label]):
            w = clf_b.coef_[list(clf_b.classes_).index(cls)]
            contrib = sorted(((w[j] * v, names[j]) for j, v in zip(x.col, x.data)), reverse=True)
            print(f"id {i}, za klasą {cls}: " + ", ".join(f"'{n}' {c:+.2f}" for c, n in contrib[:6]))

    print("\n=== Test usuwania zdań (HerBERT) ===")
    device = pick_device()
    tok = AutoTokenizer.from_pretrained(MODEL_NAME, revision=MODEL_REVISION)
    model = AutoModel.from_pretrained(MODEL_NAME, revision=MODEL_REVISION).to(device).eval()
    classes = list(herb.classes_)
    for i in OCCLUSION:
        r = vi.loc[i]
        sents = split_sentences(r.text)
        variants = [r.text] + [" ".join(sents[:k] + sents[k + 1:]) for k in range(len(sents))]
        mean, _ = embed(model, tok, variants, device)
        proba = herb.predict_proba(mean)
        c_pred, c_true = classes.index(r.herbert), classes.index(r.label)
        print(f"\nid {i}: prawda={r.label}, HerBERT={r.herbert}; pełny tekst: "
              f"p({r.herbert})={proba[0, c_pred]:.2f}, p({r.label})={proba[0, c_true]:.2f}")
        rows = []
        for k, s in enumerate(sents):
            p = proba[k + 1]
            rows.append((proba[0, c_pred] - p[c_pred], k, s, classes[p.argmax()], p[c_true]))
        for d, k, s, new, pt in sorted(rows, reverse=True):
            print(f"  bez zdania {k + 1:2d}: Δp({r.herbert})={-d:+.2f} → p({r.label})={pt:.2f}, predykcja={new:5s} | {s[:110]}")

    print("\n=== Wielkie litery (HerBERT jest cased, TF-IDF zamienia na małe litery) ===")
    for phrase in ["NIE POLECAM", "nie polecam", "POLECAM", "polecam"]:
        print(f"tokeny '{phrase}': {tok.tokenize(phrase)}")
    for i, old, new in CASE_TESTS:
        r = vi.loc[i]
        mean, _ = embed(model, tok, [r.text, r.text.replace(old, new)], device)
        proba = herb.predict_proba(mean)
        print(f"id {i}: '{old}' → '{new}': {fmt_proba(classes, proba[0])}  →  {fmt_proba(classes, proba[1])}")

    print("\n=== Kontrole założeń z README ===")
    # 1. Czy max_iter=1000 (jak w baseline) wystarczyłoby dla cech HerBERTa?
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        clf_1000 = Pipeline([("scaler", StandardScaler()),
                             ("clf", LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced",
                                                        random_state=RANDOM_STATE))]).fit(tr, train["label"])
    n_iter = int(herb.named_steps["clf"].n_iter_[0])
    same = (clf_1000.predict(va) == saved_h).all()
    print(f"max_iter=5000: użyte iteracje {n_iter}; max_iter=1000: ostrzeżenie o zbieżności: "
          f"{any(issubclass(w.category, ConvergenceWarning) for w in caught)}, te same predykcje: {same}")

    # 2. Ekstrakcja na samym CPU (tylko validation) i różnica względem embeddingów z MPS
    cpu_model = AutoModel.from_pretrained(MODEL_NAME, revision=MODEL_REVISION).eval()
    t0 = time.perf_counter()
    va_cpu, _ = embed(cpu_model, tok, val["text"].tolist(), torch.device("cpu"))
    cpu_time = time.perf_counter() - t0
    pred_cpu = herb.predict(va_cpu)
    print(f"CPU ({torch.get_num_threads()} wątków): ekstrakcja validation {cpu_time:.1f} s; "
          f"max |CPU − {device}| w embeddingach: {np.abs(va_cpu - va).max():.2e}; "
          f"różne predykcje: {(pred_cpu != saved_h).sum()} / {len(val)}")

    # 3. Wynik w zależności od długości tekstu (źródła nie podają długości sekwencji w pretrainingu)
    print("\nMacro-F1 wg długości tekstu w tokenach HerBERT (CI różnicy: bootstrap sparowany):")
    n_tok = np.array([len(x) for x in tok(val["text"].tolist())["input_ids"]])
    y = val["label"].to_numpy()
    for name, m in [("<= 128", n_tok <= 128), ("129-256", (n_tok > 128) & (n_tok <= 256)), ("> 256", n_tok > 256)]:
        f_b, f_h = macro_f1(y[m], saved_b[m]), macro_f1(y[m], saved_h[m])
        lo, hi, _ = paired_bootstrap_diff(y[m], saved_h[m], saved_b[m])
        print(f"  {name:8s} n={m.sum():3d}: TF-IDF {f_b:.3f}, HerBERT {f_h:.3f}, różnica {f_h - f_b:+.3f} "
              f"(95% CI {lo:+.3f} .. {hi:+.3f})")

    # 4. Czy moje recenzje występują w benchmarku KLEJ (na którym autorzy HerBERTa robili ablacje)?
    print("\nNakładanie się z zadaniami PolEmo w benchmarku KLEJ (dokładne dopasowanie po normalizacji):")
    norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()  # noqa: E731
    mine = {"train": set(map(norm, train["text"])), "validation": set(map(norm, val["text"]))}
    for name in KLEJ_DATASETS:
        try:
            ds = load_dataset(name)
        except Exception as e:  # brak sieci albo zmiana na Hub: raportujemy zamiast przerywać
            print(f"  {name}: nie udało się pobrać ({type(e).__name__})")
            continue
        for split in ds:
            texts = set(map(norm, ds[split]["sentence"]))
            print(f"  {name} [{split}] n={len(texts)}: wspólne z moim train {len(texts & mine['train'])}, "
                  f"z moim validation {len(texts & mine['validation'])}")


if __name__ == "__main__":
    run()
