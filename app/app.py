"""Bank Marketing - "Who to call" website.

Run from the project root:   .venv\\Scripts\\python.exe app\\app.py
Then open http://127.0.0.1:5000
"""
import io
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request, send_from_directory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # the saved pipelines import src.features
sys.path.insert(0, str(Path(__file__).resolve().parent))  # app/content.py

from src.features import CATEGORICAL  # noqa: E402
from content import page_content  # noqa: E402  (app/content.py: bilingual texts + code snippets)

FINAL = joblib.load(ROOT / "models" / "final_model.joblib")
AFTER_CALL = joblib.load(ROOT / "models" / "model_with_duration.joblib")
METRICS = json.loads((ROOT / "models" / "metrics.json").read_text())
RAW = pd.read_csv(ROOT / "data" / "bank.csv")
CONTENT = page_content()

CHOICES = {c: sorted(RAW[c].unique().tolist()) for c in CATEGORICAL}
MONTH_ORDER = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
CHOICES["month"] = MONTH_ORDER
NUMERIC_LIMITS = {"age": (18, 100), "balance": (-100000, 1000000), "day": (1, 31),
                  "campaign": (1, 100), "pdays": (-1, 1000), "previous": (0, 300),
                  "duration": (0, 10000)}
REQUIRED = [c for c in NUMERIC_LIMITS if c != "duration"] + CATEGORICAL
MAX_ROWS = 50000

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB upload limit


class InputError(ValueError):
    pass


def clean_frame(df):
    """Validate raw customer rows; returns a frame ready for the pipelines."""
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise InputError(f"Missing column(s): {', '.join(missing)}")
    if "duration" not in df.columns:
        df["duration"] = 0  # never used by the pre-call model
    df["duration"] = df["duration"].replace("", 0).fillna(0)
    for col, (lo, hi) in NUMERIC_LIMITS.items():
        vals = pd.to_numeric(df[col], errors="coerce")
        bad = vals.isna() | (vals < lo) | (vals > hi)
        if bad.any():
            row = int(bad.idxmax())
            raise InputError(f"Row {row + 1}: '{col}' must be a number between {lo} and {hi}")
        df[col] = vals
    for col in CATEGORICAL:
        df[col] = df[col].astype(str).str.strip().str.lower()
        bad = ~df[col].isin(CHOICES[col])
        if bad.any():
            row = int(bad.idxmax())
            raise InputError(f"Row {row + 1}: '{col}' = '{df.loc[row, col]}' is not one of {CHOICES[col]}")
    return df


def priority(p, thr):
    if p >= max(thr + 0.25, 0.75):
        return "Call first"
    if p >= thr:
        return "Call"
    return "Low priority"


@app.get("/")
def index():
    # ?static=1 renders the online version (used by scripts/build_static_site.py)
    return render_template("index.html", m=METRICS, choices=CHOICES, c=CONTENT,
                           examples=METRICS["examples"], thr=FINAL["threshold"],
                           static=request.args.get("static") == "1")


@app.get("/figures/<path:name>")
def figures(name):
    return send_from_directory(ROOT / "reports" / "figures", name)


@app.get("/sample.csv")
def sample():
    return send_from_directory(ROOT / "data", "sample_customers.csv", as_attachment=True,
                               download_name="sample_customers.csv")


@app.post("/api/predict")
def api_predict():
    data = request.get_json(silent=True) or {}
    try:
        row = clean_frame(pd.DataFrame([{k: data.get(k) for k in REQUIRED + ["duration"]}]))
    except InputError as e:
        return jsonify(error=str(e)), 400
    thr = FINAL["threshold"]
    p = float(FINAL["pipeline"].predict_proba(row)[0, 1])
    out = {"probability": p, "threshold": thr, "decision": priority(p, thr),
           "model": FINAL["label"]}
    if float(row.loc[0, "duration"]) > 0:
        out["after_call_probability"] = float(AFTER_CALL["pipeline"].predict_proba(row)[0, 1])
        out["after_call_model"] = AFTER_CALL["label"]
    return jsonify(out)


@app.post("/api/score")
def api_score():
    f = request.files.get("file")
    if f is None or not f.filename:
        return jsonify(error="Please choose a CSV file."), 400
    try:
        raw = pd.read_csv(io.BytesIO(f.read()), sep=None, engine="python")
    except Exception:
        return jsonify(error="Could not read the file as CSV."), 400
    if raw.empty:
        return jsonify(error="The file has no rows."), 400
    if len(raw) > MAX_ROWS:
        return jsonify(error=f"Too many rows (max {MAX_ROWS:,})."), 400
    raw = raw.reset_index(drop=True)
    try:
        df = clean_frame(raw)
    except InputError as e:
        return jsonify(error=str(e)), 400
    thr = FINAL["threshold"]
    p = FINAL["pipeline"].predict_proba(df)[:, 1]
    out = raw.copy()
    out.insert(0, "probability_yes", p.round(4))
    out.insert(1, "priority", [priority(x, thr) for x in p])
    out = out.sort_values("probability_yes", ascending=False)
    out.insert(0, "rank", range(1, len(out) + 1))
    summary = {"rows": len(out), "to_call": int((p >= thr).sum()),
               "call_first": int((out.priority == "Call first").sum())}
    if "deposit" in out.columns:
        y = out.deposit.astype(str).str.lower() == "yes"
        top = y.iloc[: max(1, int(round(len(out) * 0.3)))]
        summary["top30_capture"] = float(top.sum() / max(1, y.sum()))
    return jsonify(summary=summary, columns=list(out.columns),
                   rows=out.astype(object).where(out.notna(), None).values.tolist())


@app.errorhandler(413)
def too_large(_):
    return jsonify(error="File is larger than 5 MB."), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
