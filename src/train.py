"""Full training pipeline. Run:  python -m src.train   (from the project root)

Produces:
  models/final_model.joblib            - honest pre-call model (no duration) + tuned threshold
  models/model_with_duration.joblib    - after-call benchmark (uses duration = leakage)
  models/metrics.json                  - every number shown in the deck and the website
  reports/figures/*.png                - all charts
"""
import json
import time
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import (GridSearchCV, StratifiedKFold, cross_val_predict,
                                     cross_val_score, cross_validate, train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from src import eda
from src.eda import AQUA, BLUE, GRID, MUTED, ORANGE, TEXT, VIOLET, _save
from src.features import BankFeatureEngineer, load_data, make_preprocessor

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "bank.csv"
MODELS = ROOT / "models"
FIGS = ROOT / "reports" / "figures"
SEED = 42
CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
SCENARIOS = {"with_duration": True, "without_duration": False}
MODEL_LABELS = {"logreg": "Logistic Regression", "tree": "Decision Tree",
                "forest": "Random Forest", "boosting": "Gradient Boosting"}


def make_pipeline(model, use_duration):
    return Pipeline([
        ("features", BankFeatureEngineer(use_duration=use_duration)),
        ("prep", make_preprocessor(use_duration)),
        ("model", model),
    ])


def model_grid():
    """Model + GridSearchCV parameter grid for each candidate."""
    return {
        "logreg": (LogisticRegression(max_iter=2000),
                   {"model__C": [0.01, 0.1, 1, 10]}),
        "tree": (DecisionTreeClassifier(random_state=SEED),
                 {"model__max_depth": [3, 5, 7, 9, 12, None],
                  "model__min_samples_leaf": [1, 10, 30]}),
        "forest": (RandomForestClassifier(n_estimators=300, random_state=SEED, n_jobs=-1),
                   {"model__max_depth": [None, 12, 20],
                    "model__min_samples_leaf": [1, 3, 5],
                    "model__max_features": ["sqrt", 0.3]}),
        "boosting": (HistGradientBoostingClassifier(random_state=SEED),
                     {"model__learning_rate": [0.05, 0.1],
                      "model__max_depth": [None, 4, 8],
                      "model__max_iter": [200, 400]}),
    }


def scores(y_true, proba, threshold=0.5):
    pred = (proba >= threshold).astype(int)
    return {"accuracy": accuracy_score(y_true, pred), "precision": precision_score(y_true, pred),
            "recall": recall_score(y_true, pred), "f1": f1_score(y_true, pred),
            "roc_auc": roc_auc_score(y_true, proba)}


def run_grid_searches(X_train, y_train, X_test, y_test, verbose=True):
    results, best = {}, {}
    for scen, use_dur in SCENARIOS.items():
        results[scen], best[scen] = {}, {}
        for name, (model, grid) in model_grid().items():
            t = time.time()
            gs = GridSearchCV(make_pipeline(model, use_dur), grid, cv=CV, n_jobs=-1,
                              scoring=["f1", "precision", "recall", "roc_auc"], refit="f1")
            gs.fit(X_train, y_train)
            i = gs.best_index_
            proba = gs.best_estimator_.predict_proba(X_test)[:, 1]
            results[scen][name] = {
                "best_params": {k.replace("model__", ""): v for k, v in gs.best_params_.items()},
                "cv": {m: float(gs.cv_results_[f"mean_test_{m}"][i]) for m in ["f1", "precision", "recall", "roc_auc"]},
                "test": {k: float(v) for k, v in scores(y_test, proba).items()},
                "fit_seconds": round(time.time() - t, 1),
            }
            best[scen][name] = gs.best_estimator_
            if verbose:
                r = results[scen][name]
                print(f"{scen:17s} {name:9s} CV-F1={r['cv']['f1']:.3f} test-F1={r['test']['f1']:.3f} "
                      f"AUC={r['test']['roc_auc']:.3f} {r['best_params']} ({r['fit_seconds']}s)")
    return results, best


def tree_depth_curve(X_train, y_train, use_duration=False):
    depths = list(range(1, 21))
    train_f1, val_f1 = [], []
    for d in depths:
        cv = cross_validate(make_pipeline(DecisionTreeClassifier(max_depth=d, random_state=SEED), use_duration),
                            X_train, y_train, cv=CV, scoring="f1", return_train_score=True, n_jobs=-1)
        train_f1.append(cv["train_score"].mean())
        val_f1.append(cv["test_score"].mean())
    return depths, train_f1, val_f1


def unknown_experiment(estimator, X_train, y_train):
    out = {}
    for strategy in ["keep", "impute"]:
        est = estimator.set_params(features__unknown_strategy=strategy)
        out[strategy] = float(cross_val_score(est, X_train, y_train, cv=CV, scoring="f1", n_jobs=-1).mean())
    estimator.set_params(features__unknown_strategy="keep")
    return out


def best_threshold(estimator, X_train, y_train):
    """Pick the threshold on out-of-fold predictions (never on the test set)."""
    oof = cross_val_predict(estimator, X_train, y_train, cv=CV, method="predict_proba", n_jobs=-1)[:, 1]
    grid = np.round(np.arange(0.20, 0.81, 0.01), 2)
    f1s = [f1_score(y_train, (oof >= t).astype(int)) for t in grid]
    return float(grid[int(np.argmax(f1s))]), oof


def gains(y_true, proba):
    order = np.argsort(-proba)
    captured = np.cumsum(np.asarray(y_true)[order]) / np.sum(y_true)
    share = np.arange(1, len(order) + 1) / len(order)
    return share, captured


# ----------------------------------------------------------------------------- figures
def fig_depth_curve(depths, train_f1, val_f1, best_depth):
    fig, ax = plt.subplots(figsize=(8.5, 4.3))
    ax.plot(depths, train_f1, color=MUTED, lw=2, ls="--", marker="o", ms=5)
    ax.plot(depths, val_f1, color=BLUE, lw=2, marker="o", ms=6)
    ax.text(depths[-1] + .3, train_f1[-1], "train", color=TEXT, va="center")
    ax.text(depths[-1] + .3, val_f1[-1], "validation (5-fold CV)", color=TEXT, va="center")
    i = depths.index(best_depth)
    ax.annotate(f"best max_depth = {best_depth}\nF1 = {val_f1[i]:.3f}", (best_depth, val_f1[i]),
                xytext=(best_depth + 2.5, val_f1[i] - .09), color=TEXT, fontsize=10,
                arrowprops=dict(arrowstyle="->", color=MUTED))
    ax.set_xlabel("max_depth")
    ax.set_ylabel("F1 score")
    ax.set_xticks(depths)
    ax.set_xlim(0.5, depths[-1] + 4.5)
    ax.set_title("Decision Tree: deeper trees overfit (pre-call features)")
    return _save(fig, FIGS, "11_tree_depth_curve")


def fig_model_comparison(results):
    names = list(MODEL_LABELS)
    x = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    for k, (scen, color, label) in enumerate([("with_duration", VIOLET, "with duration (after call)"),
                                              ("without_duration", AQUA, "without duration (before call)")]):
        vals = [results[scen][n]["test"]["f1"] for n in names]
        bars = ax.bar(x + (k - .5) * .38, vals, width=.36, color=color, label=label,
                      edgecolor="white", linewidth=2)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + .01, f"{v:.2f}", ha="center", fontsize=9.5, color=TEXT)
    ax.set_xticks(x, [MODEL_LABELS[n] for n in names])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("F1 on the test set")
    ax.set_title("Model comparison: the cost of removing the leaky 'duration'")
    ax.legend(loc="upper left", ncol=2)
    ax.grid(axis="x", visible=False)
    return _save(fig, FIGS, "12_model_comparison")


def fig_roc(curves):
    fig, ax = plt.subplots(figsize=(6.2, 5.4))
    for label, color, (fpr, tpr, auc) in curves:
        ax.plot(fpr, tpr, color=color, lw=2.2, label=f"{label}  AUC = {auc:.3f}")
    ax.plot([0, 1], [0, 1], color="#aaaaaa", ls="--", lw=1.2, label="random guess  AUC = 0.500")
    ax.set_xlabel("False positive rate")
    ax.set_ylabel("True positive rate (recall)")
    ax.set_title("ROC curves on the test set")
    ax.legend(loc="lower right", fontsize=9.5)
    return _save(fig, FIGS, "13_roc_curves")


def fig_confusion(cm, title, name):
    fig, ax = plt.subplots(figsize=(5.4, 4.6))
    ax.imshow(cm, cmap="Blues")
    labels = ["no", "yes"]
    total = cm.sum()
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]}\n{cm[i, j] / total:.1%}", ha="center", va="center", fontsize=14,
                    color="white" if cm[i, j] > cm.max() * .6 else TEXT, fontweight="bold")
    ax.set_xticks([0, 1], labels)
    ax.set_yticks([0, 1], labels)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.grid(False)
    ax.set_title(title, fontsize=12)
    return _save(fig, FIGS, name)


def fig_importance(imp):
    imp = imp.sort_values()
    fig, ax = plt.subplots(figsize=(8, 5.2))
    ax.barh(imp.index, imp.values, color=BLUE, height=.62, edgecolor="white", linewidth=2)
    for i, v in enumerate(imp.values):
        ax.text(v + .001, i, f"{v:.3f}", va="center", fontsize=9, color=TEXT)
    ax.set_xlabel("Drop in ROC AUC when the column is shuffled")
    ax.set_title("Which columns matter? (permutation importance)")
    ax.grid(axis="y", visible=False)
    return _save(fig, FIGS, "16_feature_importance")


def fig_threshold(y_train, oof, thr):
    grid = np.arange(0.05, 0.96, 0.01)
    p = [precision_score(y_train, (oof >= t).astype(int), zero_division=0) for t in grid]
    r = [recall_score(y_train, (oof >= t).astype(int)) for t in grid]
    f = [f1_score(y_train, (oof >= t).astype(int)) for t in grid]
    fig, ax = plt.subplots(figsize=(8.5, 4.3))
    ax.plot(grid, p, color=BLUE, lw=2)
    ax.plot(grid, r, color=ORANGE, lw=2)
    ax.plot(grid, f, color=TEXT, lw=2.4)
    ax.text(0.96, p[-1], "precision", color=TEXT, va="center")
    ax.text(0.96, r[-1], "recall", color=TEXT, va="center")
    ax.text(0.96, f[-1] + .04, "F1", color=TEXT, va="center", fontweight="bold")
    ax.axvline(thr, color=MUTED, ls="--")
    ax.axvline(0.5, color=GRID, ls=":")
    ax.text(thr - .01, 0.08, f"chosen threshold = {thr:.2f}", ha="right", color=TEXT)
    ax.set_xlim(0.05, 1.1)
    ax.set_xlabel("Decision threshold on predicted probability")
    ax.set_ylabel("Score (out-of-fold, train set)")
    ax.set_title("Precision / recall trade-off")
    return _save(fig, FIGS, "15_threshold")


def fig_gains(share, captured, marks):
    fig, ax = plt.subplots(figsize=(7.4, 5))
    ax.plot(share * 100, captured * 100, color=BLUE, lw=2.4)
    ax.plot([0, 100], [0, 100], color="#aaaaaa", ls="--", lw=1.2)
    ax.text(84, 70, "random calling", color=MUTED, rotation=33)
    ax.text(20, 80, "calling in model order", color=TEXT)
    for pct, cap in marks.items():
        ax.plot([pct], [cap * 100], "o", color=BLUE, ms=9, mec="white", mew=2)
        ax.annotate(f"call top {pct}% -> reach {cap:.0%}\nof all subscribers", (pct, cap * 100),
                    xytext=(pct + 8, cap * 100 - 22), fontsize=9.5, color=TEXT,
                    arrowprops=dict(arrowstyle="->", color=MUTED))
    ax.set_xlabel("% of customers called (highest score first)")
    ax.set_ylabel("% of all subscribers reached")
    ax.set_title("Cumulative gains: who to call first")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 102)
    return _save(fig, FIGS, "17_gains")


# ----------------------------------------------------------------------------- main
def main():
    MODELS.mkdir(exist_ok=True)
    FIGS.mkdir(parents=True, exist_ok=True)
    df, X, y = load_data(DATA)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
    print(f"train={len(X_train)} test={len(X_test)}")

    metrics = {"dataset": eda.summary(df), "split": {"train": len(X_train), "test": len(X_test),
                                                     "test_size": 0.2, "cv_folds": 5, "seed": SEED}}
    eda.make_figures(df, FIGS)

    results, best = run_grid_searches(X_train, y_train, X_test, y_test)
    metrics["models"] = results

    depths, tr, va = tree_depth_curve(X_train, y_train)
    best_depth = depths[int(np.argmax(va))]
    metrics["tree_depth_curve"] = {"depths": depths, "train_f1": tr, "val_f1": va, "best_depth": best_depth}
    fig_depth_curve(depths, tr, va, best_depth)
    fig_model_comparison(results)

    # choose final models by CV F1 (the test set is never used for choosing)
    pick = {s: max(results[s], key=lambda n: results[s][n]["cv"]["f1"]) for s in SCENARIOS}
    final_name, bench_name = pick["without_duration"], pick["with_duration"]
    final, bench = best["without_duration"][final_name], best["with_duration"][bench_name]
    print("final (no duration):", final_name, "| benchmark (with duration):", bench_name)

    metrics["unknown_experiment"] = unknown_experiment(final, X_train, y_train)
    print("unknown experiment:", metrics["unknown_experiment"])

    thr, oof = best_threshold(final, X_train, y_train)
    fig_threshold(y_train, oof, thr)
    proba = final.predict_proba(X_test)[:, 1]
    proba_b = bench.predict_proba(X_test)[:, 1]
    metrics["final"] = {
        "model": final_name, "label": MODEL_LABELS[final_name], "threshold": thr,
        "params": results["without_duration"][final_name]["best_params"],
        "test_default_threshold": {k: float(v) for k, v in scores(y_test, proba).items()},
        "test_tuned_threshold": {k: float(v) for k, v in scores(y_test, proba, thr).items()},
        "confusion_tuned": confusion_matrix(y_test, (proba >= thr).astype(int)).tolist(),
    }
    metrics["benchmark"] = {
        "model": bench_name, "label": MODEL_LABELS[bench_name],
        "test": {k: float(v) for k, v in scores(y_test, proba_b).items()},
        "confusion": confusion_matrix(y_test, (proba_b >= .5).astype(int)).tolist(),
    }
    fig_confusion(np.array(metrics["final"]["confusion_tuned"]),
                  f"Final model - before the call\n{MODEL_LABELS[final_name]}, threshold {thr:.2f}",
                  "14_confusion_final")
    fig_confusion(np.array(metrics["benchmark"]["confusion"]),
                  f"Benchmark - with duration (leakage)\n{MODEL_LABELS[bench_name]}, threshold 0.50",
                  "14b_confusion_with_duration")

    curves = []
    for label, color, p in [("with duration", VIOLET, proba_b), ("without duration", AQUA, proba)]:
        fpr, tpr, _ = roc_curve(y_test, p)
        curves.append((label, color, (fpr, tpr, roc_auc_score(y_test, p))))
    fig_roc(curves)

    share, captured = gains(y_test.values, proba)
    marks = {pct: float(captured[int(len(share) * pct / 100) - 1]) for pct in (30, 50)}
    metrics["gains"] = {"marks": marks,
                        "curve": [[float(s), float(c)] for s, c in zip(share[::20], captured[::20])]}
    fig_gains(share, captured, marks)

    pi = permutation_importance(final, X_test, y_test, scoring="roc_auc", n_repeats=8,
                                random_state=SEED, n_jobs=-1)
    imp = pd.Series(pi.importances_mean, index=X_test.columns).drop("duration")
    metrics["importance"] = {k: float(v) for k, v in imp.sort_values(ascending=False).items()}
    fig_importance(imp)

    # example customers for the website (real rows from the test set)
    ex = X_test.assign(_p=proba, _y=y_test.values)
    examples = {
        "likely_yes": ex[(ex._y == 1)].sort_values("_p").iloc[-5].drop(["_p", "_y"]).to_dict(),
        "likely_no": ex[(ex._y == 0)].sort_values("_p").iloc[5].drop(["_p", "_y"]).to_dict(),
        "borderline": ex.iloc[(ex._p - thr).abs().argsort().iloc[0]].drop(["_p", "_y"]).to_dict(),
    }
    metrics["examples"] = {k: {c: (v.item() if hasattr(v, "item") else v) for c, v in d.items()}
                           for k, d in examples.items()}
    X_test.assign(deposit=np.where(y_test == 1, "yes", "no")).head(200).to_csv(
        ROOT / "data" / "sample_customers.csv", index=False)

    joblib.dump({"pipeline": final, "threshold": thr, "label": MODEL_LABELS[final_name]},
                MODELS / "final_model.joblib", compress=3)
    joblib.dump({"pipeline": bench, "threshold": 0.5, "label": MODEL_LABELS[bench_name]},
                MODELS / "model_with_duration.joblib", compress=3)
    (MODELS / "metrics.json").write_text(json.dumps(metrics, indent=2, default=float))
    print(json.dumps({"final": metrics["final"], "benchmark": metrics["benchmark"]["test"],
                      "gains": marks}, indent=2))


if __name__ == "__main__":
    main()
