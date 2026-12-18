"""Why the threshold is 0.41 and not 0.50 or 0.60: compares several thresholds.

Writes models/threshold_table.json and reports/figures/18_threshold_choice.png.
Run from the project root:   .venv\\Scripts\\python.exe scripts\\threshold_table.py
Uses the same out-of-fold predictions as src/train.py (best_threshold), so the choice
is made on training data only; the test-set columns are shown for honesty, not for choosing.
"""
import json
import sys
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import cross_val_predict, train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eda import BLUE, MUTED, ORANGE, TEXT, _save  # noqa: E402
from src.features import load_data  # noqa: E402
from src.train import CV, FIGS, SEED  # noqa: E402

THRESHOLDS = [0.30, 0.35, 0.41, 0.45, 0.50, 0.55, 0.60, 0.70]


def row(y, proba, t):
    pred = (proba >= t).astype(int)
    n, called, hits = len(y), int(pred.sum()), int((pred & y).sum())
    return {"threshold": t, "precision": precision_score(y, pred, zero_division=0),
            "recall": recall_score(y, pred), "f1": f1_score(y, pred),
            "calls_per_1000": 1000 * called / n, "yes_per_1000": 1000 * hits / n,
            "missed_per_1000": 1000 * (int(y.sum()) - hits) / n}


def main():
    final = joblib.load(ROOT / "models" / "final_model.joblib")
    pipe, chosen = final["pipeline"], final["threshold"]
    _, X, y = load_data(ROOT / "data" / "bank.csv")
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
    y_tr, y_te = y_tr.to_numpy(), y_te.to_numpy()
    oof = cross_val_predict(pipe, X_tr, y_tr, cv=CV, method="predict_proba", n_jobs=-1)[:, 1]
    test = pipe.predict_proba(X_te)[:, 1]
    grid = np.round(np.arange(0.20, 0.81, 0.01), 2)
    best = float(grid[int(np.argmax([f1_score(y_tr, (oof >= t).astype(int)) for t in grid]))])
    out = {"chosen": chosen, "recomputed_best": best,
           "oof": [row(y_tr, oof, t) for t in THRESHOLDS],
           "test": [row(y_te, test, t) for t in THRESHOLDS]}
    (ROOT / "models" / "threshold_table.json").write_text(json.dumps(out, indent=1))

    # figure: per 1,000 test customers, how many calls and how many of them say yes
    rows = out["test"]
    xs = np.arange(len(rows))
    yes = [r["yes_per_1000"] for r in rows]
    no = [r["calls_per_1000"] - r["yes_per_1000"] for r in rows]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.bar(xs, yes, 0.62, color=BLUE, edgecolor="white", linewidth=2)
    ax.bar(xs, no, 0.62, bottom=yes, color=ORANGE, edgecolor="white", linewidth=2)
    for i, r in enumerate(rows):
        top = r["calls_per_1000"]
        ax.text(i, top + 12, f"F1 {r['f1']:.2f}", ha="center", color=TEXT,
                fontweight="bold" if abs(r["threshold"] - chosen) < 1e-9 else "normal")
        ax.text(i, yes[i] / 2, f"{yes[i]:.0f}", ha="center", va="center", color="white", fontsize=9)
    ax.set_xticks(xs, [("▶ " if abs(r["threshold"] - chosen) < 1e-9 else "") + f"{r['threshold']:.2f}" for r in rows])
    ax.set_xlabel("Decision threshold (call the customer if P(yes) ≥ threshold)")
    ax.set_ylabel("Per 1,000 customers")
    ax.set_ylim(0, max(r["calls_per_1000"] for r in rows) + 70)
    ax.set_title("Higher threshold = fewer calls, but more subscribers missed")
    ax.text(0.99, 0.97, "blue = calls that end in YES\norange = calls that end in NO", transform=ax.transAxes,
            ha="right", va="top", color=MUTED, fontsize=9)
    _save(fig, FIGS, "18_threshold_choice")
    print(json.dumps({"chosen": chosen, "recomputed_best": best}))
    for name in ("oof", "test"):
        print(name)
        for r in out[name]:
            print(f"  t={r['threshold']:.2f} P={r['precision']:.3f} R={r['recall']:.3f} F1={r['f1']:.3f} "
                  f"calls={r['calls_per_1000']:.0f} yes={r['yes_per_1000']:.0f} missed={r['missed_per_1000']:.0f}")


if __name__ == "__main__":
    main()
