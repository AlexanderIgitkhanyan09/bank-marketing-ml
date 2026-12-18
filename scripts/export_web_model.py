"""Exports the trained models so the website can run them in the browser (no Python server).

Writes site/model/meta.json, site/model/rf.bin and site/model/hgb.json.
Called by scripts/build_static_site.py; run from the project root.
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.features import CATEGORICAL  # noqa: E402

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]


def prep_spec(pipe):
    fe, ct = pipe.named_steps["features"], pipe.named_steps["prep"]
    assert fe.unknown_strategy == "keep"
    scaler, ohe = ct.named_transformers_["num"], ct.named_transformers_["cat"]
    num_cols, cat_cols = list(ct.transformers_[0][2]), list(ct.transformers_[1][2])
    assert len(ct.get_feature_names_out()) == len(num_cols) + sum(len(c) for c in ohe.categories_)
    return {"numeric": num_cols, "mean": scaler.mean_.tolist(), "scale": scaler.scale_.tolist(),
            "categorical": cat_cols, "categories": [c.tolist() for c in ohe.categories_]}


def export_forest(rf, path):
    """Packs all trees into three flat arrays. In sklearn trees the left child is always node+1,
    so only the right child is stored. Leaves have feature -1 and keep P(yes) in the threshold slot."""
    assert list(rf.classes_) == [0, 1]
    thr, right, feat, starts = [], [], [], [0]
    for est in rf.estimators_:
        t = est.tree_
        n = t.node_count
        assert n < 65536
        leaf = t.children_left == -1
        assert np.all(t.children_left[~leaf] == np.nonzero(~leaf)[0] + 1)
        val = t.value[:, 0, :]
        p_yes = val[:, 1] / val.sum(axis=1)
        thr.append(np.where(leaf, p_yes, t.threshold).astype("<f8"))
        right.append(np.where(leaf, 0, t.children_right).astype("<u2"))
        feat.append(np.where(leaf, -1, t.feature).astype("i1"))
        starts.append(starts[-1] + n)
    with open(path, "wb") as f:
        for arr in (thr, right, feat):
            f.write(np.concatenate(arr).tobytes())
    return {"n_trees": len(rf.estimators_), "n_nodes": starts[-1], "tree_starts": starts}


def export_hgb(hgb, path):
    trees = []
    for (pred,) in hgb._predictors:
        nd = pred.nodes
        assert not nd["is_categorical"].any()
        trees.append({"f": nd["feature_idx"].tolist(), "t": nd["num_threshold"].tolist(),
                      "l": nd["left"].tolist(), "r": nd["right"].tolist(),
                      "leaf": nd["is_leaf"].astype(int).tolist(), "v": nd["value"].tolist()})
    out = {"baseline": float(np.ravel(hgb._baseline_prediction)[0]), "trees": trees}
    Path(path).write_text(json.dumps(out, separators=(",", ":")))


def main(out_dir=ROOT / "site" / "model"):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = joblib.load(ROOT / "models" / "final_model.joblib")
    after = joblib.load(ROOT / "models" / "model_with_duration.joblib")
    metrics = json.loads((ROOT / "models" / "metrics.json").read_text())
    raw = pd.read_csv(ROOT / "data" / "bank.csv")
    choices = {c: sorted(raw[c].unique().tolist()) for c in CATEGORICAL}
    choices["month"] = MONTHS
    rf_info = export_forest(final["pipeline"].named_steps["model"], out_dir / "rf.bin")
    export_hgb(after["pipeline"].named_steps["model"], out_dir / "hgb.json")
    meta = {
        "threshold": final["threshold"], "label": final["label"], "after_label": after["label"],
        "rf": {**rf_info, "prep": prep_spec(final["pipeline"])},
        "hgb": {"prep": prep_spec(after["pipeline"])},
        "choices": choices, "examples": metrics["examples"],
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, separators=(",", ":")))
    sizes = {p.name: p.stat().st_size for p in out_dir.iterdir()}
    print("exported", sizes)


if __name__ == "__main__":
    main()
