"""Baseline'y dla PolEmo 2.0 (wariant all_text) — Zadanie 2.

Uruchomienie (z dowolnego katalogu):
    .venv/bin/python src/baseline.py

Modele:
1. Trivial baseline: DummyClassifier(strategy="most_frequent").
2. Classical baseline (Poziom A): Pipeline(TfidfVectorizer + LogisticRegression).

TF-IDF jest uczony (fit) wyłącznie na zbiorze train — siedzi wewnątrz
Pipeline, więc predict na validation wywołuje tylko transform.
Ewaluacja wyłącznie na validation. Zbiór test nie jest tu wczytywany.
Metryki (JSON) i predykcje (CSV: id, true, pred) trafiają do results/validation/.
"""

import json
import platform
import time

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.pipeline import Pipeline

# Wspólne ładowanie danych (przypięta rewizja Parquet) i zamrożony podział z Zadania 1
from audit_and_split import REPO_ROOT, SEED, SPLIT_FILES, SPLITS_DIR, load_polemo

RANDOM_STATE = SEED  # 2026
CLASSES = ["zero", "minus", "plus", "amb"]
N_ERRORS = 4
N_BOOTSTRAP = 1000
RESULTS_DIR = REPO_ROOT / "results" / "validation"


def load_split(full_df: pd.DataFrame, split: str) -> pd.DataFrame:
    """Zwraca przykłady danego zbioru zgodnie z plikiem splits/<split>_ids.csv."""
    ids = pd.read_csv(SPLITS_DIR / SPLIT_FILES[split])["id"]
    part = full_df[full_df["split"] == split].set_index("id")
    return part.loc[ids].reset_index()


def macro_f1(y_true, y_pred) -> float:
    return f1_score(y_true, y_pred, average="macro", labels=CLASSES, zero_division=0)


def bootstrap_ci(y_true, y_pred, n: int = N_BOOTSTRAP, seed: int = RANDOM_STATE) -> tuple[float, float]:
    """95% przedział ufności Macro-F1 z bootstrapu po przykładach validation."""
    rng = np.random.default_rng(seed)
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    scores = []
    for _ in range(n):
        idx = rng.integers(0, len(y_true), len(y_true))
        scores.append(macro_f1(y_true[idx], y_pred[idx]))
    low, high = np.percentile(scores, [2.5, 97.5])
    return float(low), float(high)


def evaluate(name: str, slug: str, val: pd.DataFrame, y_pred, train_time: float, params: dict,
             extra: dict | None = None) -> None:
    """Wypisuje metryki i zapisuje je (JSON) oraz predykcje (CSV) w results/validation/."""
    y_true = val["label"].tolist()
    f1 = macro_f1(y_true, y_pred)
    acc = accuracy_score(y_true, y_pred)
    ci_low, ci_high = bootstrap_ci(y_true, y_pred)
    per_class = f1_score(y_true, y_pred, average=None, labels=CLASSES, zero_division=0)
    cm = confusion_matrix(y_true, y_pred, labels=CLASSES)

    print(f"{name} Validation Macro-F1: {f1:.4f} (95% CI bootstrap: {ci_low:.4f}-{ci_high:.4f})")
    print(f"{name} Validation Accuracy: {acc:.4f}")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    metrics = {
        "model": name,
        "split": "validation",
        "n_examples": len(y_true),
        "macro_f1": round(f1, 4),
        "macro_f1_ci95_bootstrap": [round(ci_low, 4), round(ci_high, 4)],
        "n_bootstrap": N_BOOTSTRAP,
        "accuracy": round(acc, 4),
        "f1_per_class": {c: round(float(v), 4) for c, v in zip(CLASSES, per_class)},
        "confusion_matrix": {"labels": CLASSES, "rows_true_cols_pred": cm.tolist()},
        "train_time_s": round(train_time, 4),
        "hardware": f"{platform.machine()} / {platform.system()} {platform.release()}",
        "seed": RANDOM_STATE,
        "params": params,
        **(extra or {}),
    }
    (RESULTS_DIR / f"{slug}_metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + "\n")
    pd.DataFrame({"id": val["id"], "true": y_true, "pred": y_pred}).to_csv(
        RESULTS_DIR / f"{slug}_predictions.csv", index=False
    )


def run_baseline() -> None:
    print("=== 1. Wczytywanie danych (PolEmo 2.0, all_text) ===")
    full_df = load_polemo()
    train = load_split(full_df, "train")
    val = load_split(full_df, "validation")

    train_texts, train_labels = train["text"].tolist(), train["label"].tolist()
    val_texts, val_labels = val["text"].tolist(), val["label"].tolist()

    print(f"Klasy: {CLASSES}")
    print(f"Liczba próbek - Train: {len(train_texts)}, Validation: {len(val_texts)}")

    # ----------------------------------------------------
    # Model 1: Trivial Baseline (DummyClassifier)
    # ----------------------------------------------------
    print("\n=== 2. Trivial Baseline (DummyClassifier - Most Frequent) ===")
    dummy = DummyClassifier(strategy="most_frequent")
    t0 = time.perf_counter()
    dummy.fit(train_texts, train_labels)
    dummy_train_time = time.perf_counter() - t0

    dummy_preds = dummy.predict(val_texts)
    print(f"Przewidywana (najczęstsza) klasa: {dummy_preds[0]}")
    evaluate("Dummy (most_frequent)", "dummy_most_frequent", val, dummy_preds, dummy_train_time,
             {"strategy": "most_frequent"})
    print(f"Czas trenowania Dummy: {dummy_train_time:.4f} s")

    # ----------------------------------------------------
    # Model 2: Classical ML Baseline (TF-IDF + Logistic Regression)
    # ----------------------------------------------------
    print("\n=== 3. Classical Baseline (TF-IDF + LogisticRegression) ===")
    # Spójne z parametrami z NB1
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=2,
            max_features=50000,
            sublinear_tf=True,
        )),
        ("clf", LogisticRegression(
            C=1.0,
            max_iter=1000,
            random_state=RANDOM_STATE,
            class_weight="balanced",
        )),
    ])

    t0 = time.perf_counter()
    pipeline.fit(train_texts, train_labels)  # TF-IDF fit tylko na train
    tfidf_train_time = time.perf_counter() - t0

    val_preds = pipeline.predict(val_texts)
    evaluate("TF-IDF + LogReg", "tfidf_logreg", val, val_preds, tfidf_train_time,
             {k: repr(v) for k, v in pipeline.get_params().items() if "__" in k})
    print(f"Czas trenowania: {tfidf_train_time:.2f} s")
    print(f"Słownik TF-IDF: {len(pipeline.named_steps['tfidf'].vocabulary_)} cech")
    print(f"Użyty procesor/system: {platform.processor()} ({platform.system()} {platform.release()})")

    print("\n--- Szczegółowy raport klasyfikacji ---")
    print(classification_report(val_labels, val_preds, labels=CLASSES, digits=4, zero_division=0))

    print("\n--- Macierz pomyłek (Confusion Matrix) ---")
    cm = confusion_matrix(val_labels, val_preds, labels=CLASSES)
    cm_df = pd.DataFrame(cm, index=[f"True_{c}" for c in CLASSES], columns=[f"Pred_{c}" for c in CLASSES])
    print(cm_df)

    # ----------------------------------------------------
    # 4. Przegląd przykładowych błędów (Error Analysis)
    # ----------------------------------------------------
    print("\n=== 4. Przykłady błędnych predykcji (Error Analysis) ===")
    val = val.assign(pred=val_preds)
    errors = val[val["label"] != val["pred"]]
    print(f"Liczba błędów: {len(errors)} / {len(val)}")

    # Najpierw błędy dotyczące klasy 'amb' (pytanie badawcze), potem pozostałe
    involves_amb = (errors["label"] == "amb") | (errors["pred"] == "amb")
    amb_errors = errors[involves_amb].head(N_ERRORS - 1)
    other_errors = errors[~involves_amb].head(N_ERRORS - len(amb_errors))
    shown = pd.concat([amb_errors, other_errors])

    for i, row in enumerate(shown.itertuples(), start=1):
        print(f"\n[Błąd #{i}] id (validation): {row.id}")
        print(f"Prawdziwa etykieta: {row.label} | Predykcja: {row.pred}")
        print(f"Fragment tekstu: {row.text[:250]}...")

    print(f"\nMetryki i predykcje zapisane w: {RESULTS_DIR.relative_to(REPO_ROOT)}/")


if __name__ == "__main__":
    run_baseline()
