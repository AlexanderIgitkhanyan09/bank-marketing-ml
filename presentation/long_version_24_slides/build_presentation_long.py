"""Builds presentation/Bank_Marketing_ML.pptx from models/metrics.json + reports/.

Run from the project root after training:   .venv\\Scripts\\python.exe scripts\\build_presentation.py
Armenian version (slide text in Armenian, code and technical names in English, speech in the notes):
    .venv\\Scripts\\python.exe scripts\\build_presentation.py --hy
"""
import json
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
SHOT = ROOT / "reports" / "screenshots"
OUT = ROOT / "presentation" / "Bank_Marketing_ML.pptx"
M = json.loads((ROOT / "models" / "metrics.json").read_text())
THR = json.loads((ROOT / "models" / "threshold_table.json").read_text())  # scripts/threshold_table.py

NAVY, NAVY2 = RGBColor(0x0B, 0x1F, 0x3A), RGBColor(0x14, 0x36, 0x66)
BLUE, LIGHT, MUTED = RGBColor(0x25, 0x7D, 0xE0), RGBColor(0xD7, 0xE3, 0xF4), RGBColor(0x9F, 0xB3, 0xCF)
SKY, EDGE = RGBColor(0x8F, 0xBC, 0xF5), RGBColor(0x2A, 0x4F, 0x86)
WHITE, INK = RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0x19, 0x19, 0x19)
FONT, FONT_B = "Segoe UI", "Segoe UI Semibold"

LANG = "hy" if "--hy" in sys.argv else "en"
HY, SPEECH = {}, []
if LANG == "hy":
    sys.path.insert(0, str(ROOT / "scripts"))
    from slides_hy import HY, SPEECH  # noqa: E402  (scripts/slides_hy.py)
    OUT = OUT.with_name("Bank_Marketing_ML_HY.pptx")
MISSING = []


def tr(s):
    """Armenian text for an English slide string; strings without a translation (code, names) stay English."""
    if LANG != "hy" or not isinstance(s, str):
        return s
    if s not in HY:
        MISSING.append(s)
    return HY.get(s, s)


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
F, FD = M["final"], M["final"]["test_tuned_threshold"]
B = M["benchmark"]["test"]
DS = M["dataset"]


# ----------------------------------------------------------------------------- helpers
def _runs(p, line, size, color, bold, font=None):
    """'**bold** normal' markup -> runs."""
    for j, part in enumerate(line.split("**")):
        if not part:
            continue
        r = p.add_run()
        r.text = part
        r.font.size = Pt(size)
        r.font.color.rgb = color
        is_b = bold or (j % 2 == 1)
        r.font.bold = is_b
        r.font.name = font or (FONT_B if is_b else FONT)


def text(slide, x, y, w, h, s, size=18, color=LIGHT, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, font=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.vertical_anchor = anchor
    for i, line in enumerate(s if isinstance(s, list) else [s]):
        line = tr(line)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        _runs(p, line, size, color, bold, font)
    return tb


def bullets(slide, x, y, w, h, items, size=17, color=LIGHT, gap=8):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        level = 0
        if isinstance(it, tuple):
            it, level = it
        it = tr(it)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        _runs(p, ("▸  " if level == 0 else "      –  ") + it, size - 2 * level, color, False)
    return tb


def rect(slide, x, y, w, h, fill, radius=True, line=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        shp.adjustments[0] = 0.06
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1.25)
    shp.shadow.inherit = False
    return shp


def image(slide, path, x, y, w, h, card=True, pad=0.12):
    """Fit an image inside the box (keeps aspect ratio) on a white card."""
    iw, ih = Image.open(path).size
    bw, bh = (w - 2 * pad, h - 2 * pad) if card else (w, h)
    scale = min(bw / iw, bh / ih)
    dw, dh = iw * scale, ih * scale
    px, py = x + (w - dw) / 2, y + (h - dh) / 2
    if card:
        rect(slide, px - pad, py - pad, dw + 2 * pad, dh + 2 * pad, WHITE)
    slide.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(dw), Inches(dh))


def tiles(slide, x, y, w, h, items, gap=0.22, num_size=30, fill=NAVY2):
    tw = (w - gap * (len(items) - 1)) / len(items)
    for i, item in enumerate(items):
        num, lbl = item[0], item[1]
        col = item[2] if len(item) > 2 else WHITE
        tx = x + i * (tw + gap)
        rect(slide, tx, y, tw, h, fill, line=EDGE)
        text(slide, tx + 0.18, y + 0.1, tw - 0.36, h * 0.55, num, num_size, col, True, anchor=MSO_ANCHOR.BOTTOM)
        text(slide, tx + 0.18, y + h * 0.6, tw - 0.36, h * 0.4, lbl, 12.5, MUTED)


def _isnum(v):
    try:
        float(str(v).replace("%", "").replace("▲", "").replace("▼", ""))
        return True
    except ValueError:
        return False


def table(slide, x, y, w, rows, col_w, size=12.5, row_h=0.36, highlight=None):
    shp = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w),
                                 Inches(row_h * len(rows)))
    tbl = shp.table
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            hl = highlight is not None and i in highlight
            if i == 0:
                cell.fill.fore_color.rgb = BLUE
            elif hl:
                cell.fill.fore_color.rgb = RGBColor(0xE4, 0xF0, 0xFF)
            else:
                cell.fill.fore_color.rgb = WHITE if i % 2 else RGBColor(0xF4, 0xF7, 0xFB)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if (j > 0 and _isnum(val)) or i == 0 and len(row) <= 3 and j > 0 else PP_ALIGN.LEFT
            _runs(p, tr(str(val)), size, WHITE if i == 0 else INK, i == 0 or hl)
    return tbl


def arrow(slide, x, y, w, h, color):
    ar = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    ar.fill.solid()
    ar.fill.fore_color.rgb = color
    ar.line.fill.background()


n_slide = [0]


def slide(title, kicker=None, notes=None):
    s = prs.slides.add_slide(BLANK)
    fill = s.background.fill
    fill.gradient()
    fill.gradient_angle = 135
    fill.gradient_stops[0].color.rgb = NAVY
    fill.gradient_stops[1].color.rgb = NAVY2
    n_slide[0] += 1
    deco = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10.9), Inches(-2.2), Inches(4.5), Inches(4.5))
    deco.fill.solid()
    deco.fill.fore_color.rgb = RGBColor(0x1A, 0x44, 0x7E)
    deco.line.fill.background()
    if title:
        rect(s, 0.6, 0.55, 0.09, 0.62, BLUE, radius=False)
        if kicker:
            text(s, 0.82, 0.3, 10, 0.32, tr(kicker).upper(), 11, SKY, True)
        text(s, 0.8, 0.5, 11.6, 0.8, title, 32, WHITE, True, anchor=MSO_ANCHOR.MIDDLE)
        text(s, 0.6, 7.02, 8, 0.3, "Bank Marketing · ML final project", 10, MUTED)
        text(s, 11.9, 7.02, 0.9, 0.3, str(n_slide[0]), 10, MUTED, align=PP_ALIGN.RIGHT)
    if LANG == "hy":
        notes = "\n".join(f"{who}: {line}" for who, line in SPEECH[n_slide[0] - 1])
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


pct = lambda v: f"{v * 100:.0f}%"
f2 = lambda v: f"{v:.2f}"
LAB = {"logreg": "Logistic Regression", "tree": "Decision Tree", "forest": "Random Forest",
       "boosting": "Gradient Boosting"}

# ============================================================================= 1 title
s = slide(None, notes="Hello! We are Alexander and Gevorg. Our project: predicting which bank customers will "
                      "open a term deposit after a phone call, so the bank calls the right people first.")
text(s, 0.9, 1.0, 8, 0.4, "MACHINE LEARNING COURSE · FINAL PROJECT", 14, SKY, True)
t = text(s, 0.85, 1.55, 7.6, 2.3, ["Bank Marketing", "Who should the bank call?"], 52, WHITE, True)
t.text_frame.paragraphs[1].runs[0].font.size = Pt(32)
t.text_frame.paragraphs[1].runs[0].font.color.rgb = SKY
text(s, 0.9, 4.05, 7.0, 1.0, "Predicting term-deposit subscriptions from phone-campaign data "
                             "- and deploying the model as a website.", 18, LIGHT)
rect(s, 0.9, 5.35, 3.2, 0.62, BLUE)
text(s, 0.9, 5.35, 3.2, 0.62, "Alexander  ·  Gevorg", 18, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
image(s, SHOT / "web_2_predict_yes.png", 8.1, 1.6, 4.8, 4.3)

# ============================================================================= 2 problem
s = slide("The problem", "Brainstorm",
          notes="The bank calls customers to sell term deposits. Calls cost time. If we can predict who will say yes, "
                "the call centre can start with those people. This is binary classification on about 11 thousand rows.")
text(s, 0.8, 1.5, 7.2, 1.6, "A bank sells **term deposits** by phone. Calls cost agent time. "
     "**Predict which customers will agree**, so the bank calls the right people first and saves time.", 20, LIGHT)
image(s, FIG / "01_target_balance.png", 8.3, 1.35, 4.25, 1.8)
tiles(s, 0.8, 3.35, 11.75, 1.35, [("Classification", "type of task"), (f"{DS['rows']:,}", "rows (customers)"),
                                  (str(DS["columns"]), "columns"), ("F1 · AUC", "+ precision & recall")], num_size=26)
rect(s, 0.8, 5.0, 11.75, 1.55, NAVY, line=BLUE)
text(s, 1.1, 5.12, 3, 0.4, "TARGET COLUMN", 12, SKY, True)
text(s, 1.1, 5.5, 3, 0.8, "deposit", 34, WHITE, True, font="Consolas")
text(s, 4.2, 5.25, 8.1, 1.1, ["**yes / no** - did the customer open a deposit after the call?",
                             f"{pct(DS['yes_rate'])} yes · {pct(1 - DS['yes_rate'])} no - almost balanced, no SMOTE needed"], 17, LIGHT)

# ============================================================================= 3 challenges
s = slide("Challenges we faced & our solutions", "Brainstorm",
          notes="Four traps were hidden in this dataset. The biggest is duration: it is only known after the call.")
rows = [["Challenge", "Our solution"],
        ["duration is known only after the call → data leakage", "Train every model with and without it; deploy only the honest one"],
        ["pdays = −1 means 'never contacted', not missing", "New flag contacted_before + pdays = 0 for those rows"],
        ["'unknown' in job, education, contact, poutcome", "Keep as its own category (tested vs imputing - keeping wins)"],
        ["Long tails & outliers (balance, campaign, previous)", "Signed log for balance, cap campaign / previous at 15"],
        ["The bank needs a call order, not only yes / no", "Probability ranking + tuned threshold + gains chart"]]
table(s, 0.8, 1.6, 11.75, rows, [5.45, 6.3], size=15, row_h=0.8)

# ============================================================================= 4 tools
s = slide("Used tools", notes="Everything is Python. Notebooks for analysis, scikit-learn pipelines for models, Flask for the website.")
groups = [("Language", ["Python 3.13"]), ("Data & ML", ["pandas", "NumPy", "scikit-learn", "joblib"]),
          ("Visualisation", ["matplotlib"]), ("Work & deploy", ["Jupyter Notebook", "Flask (website)", "PowerPoint"])]
for i, (g, items) in enumerate(groups):
    x = 0.8 + i * 3.02
    text(s, x, 1.7, 2.8, 0.5, g, 20, WHITE, True)
    for j, it in enumerate(items):
        rect(s, x, 2.35 + j * 0.85, 2.75, 0.65, NAVY2, line=EDGE)
        text(s, x, 2.35 + j * 0.85, 2.75, 0.65, it, 17, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
text(s, 0.8, 6.15, 11.75, 0.6, "Project layout:  data/ · notebooks/ · src/ (features, eda, train) · models/ · reports/ · app/ (website) · presentation/",
     14, MUTED)

# ============================================================================= 5 data
s = slide("Data analysis - the dataset", "Kaggle: janiobachmann/bank-marketing-dataset",
          notes="17 columns: client profile, finances, contact info of this campaign, and the previous campaign. "
                "No NaN and no duplicates, but missing information hides in 'unknown' and pdays = -1.")
rows = [["Column", "Meaning", "Type"],
        ["age", "Age", "numeric"], ["job, marital, education", "Job, marital status, education", "categorical"],
        ["default, housing, loan", "Unpaid debt? Housing loan? Personal loan?", "categorical"],
        ["balance", "Account balance", "numeric"], ["contact, day, month", "Contact type, day & month of last call", "cat / num"],
        ["duration", "Last call length, sec  ⚠ leakage", "numeric"], ["campaign", "Calls in this campaign", "numeric"],
        ["pdays, previous, poutcome", "Previous campaign data", "num / cat"], ["deposit", "Opened a deposit · TARGET", "yes / no"]]
table(s, 0.8, 1.55, 7.7, rows, [2.45, 3.95, 1.3], size=13, row_h=0.5, highlight={6, 9})
for k, (num, lbl) in enumerate([("0", "missing values (NaN)"), ("0", "duplicate rows"),
                                (pct(DS["never_contacted_share"]), "have pdays = −1 (never contacted)"),
                                (pct(DS["yes_rate"]), "said yes (target almost balanced)")]):
    tiles(s, 8.85, 1.55 + k * 1.24, 3.7, 1.08, [(num, lbl)], num_size=26)

# ============================================================================= 6 month
s = slide("Success rate by month", "Data analysis",
          notes="May has by far the most calls and the worst success rate. Rare months like March and December convert "
                "very well - fewer, better-targeted calls work better.")
image(s, FIG / "02_rate_by_month.png", 0.8, 1.45, 7.9, 5.35)
bullets(s, 8.95, 1.7, 3.75, 5, ["**Mar, Sep, Oct, Dec**: 82–91% say yes, but few calls happen then",
                              "**May**: most calls (2,824) and the lowest rate - **33%**",
                              "Mass calling lowers quality → the bank needs **targeting**"], 16)

# ============================================================================= 7 job & poutcome
s = slide("Success rate by job and previous outcome", "Data analysis",
          notes="Students and retirees say yes most often. And if a customer said yes in the previous campaign, "
                "91% say yes again - the strongest signal in the data.")
image(s, FIG / "03_rate_by_job.png", 0.8, 1.45, 6.25, 4.6)
image(s, FIG / "04_rate_by_poutcome.png", 7.3, 1.45, 5.25, 4.6)
text(s, 0.8, 6.25, 11.75, 0.6, "Students **75%**, retired **66%**, blue-collar **36%**   ·   previous campaign success → **91%** say yes again",
     16, LIGHT, align=PP_ALIGN.CENTER)

# ============================================================================= 8 pdays & unknown
ue = M["unknown_experiment"]
s = slide("pdays = −1 and 'unknown' are not missing values", "Data cleaning decisions",
          notes="pdays = -1 is a code meaning 'never contacted'. Treating it as a number would be wrong, so we made a flag. "
                "'unknown' carries meaning too, so we keep it as a category. We tested imputing it - keeping was slightly better.")
image(s, FIG / "05_pdays_flag.png", 0.8, 1.45, 5.2, 3.75)
image(s, FIG / "10_unknown_share.png", 6.3, 1.45, 6.25, 3.75)
bullets(s, 0.8, 5.4, 5.4, 1.6, ["New feature **contacted_before** = (pdays ≠ −1)", "pdays = 0 for never-contacted customers"], 15)
bullets(s, 6.3, 5.4, 6.3, 1.6, ["Keep **'unknown'** as its own category",
                                f"Tested: keep F1 **{ue['keep']:.3f}** vs impute F1 {ue['impute']:.3f} (5-fold CV)"], 15)

# ============================================================================= 9 correlation
s = slide("Correlation matrix", "Data analysis",
          notes="Numeric features correlate weakly with the target - except duration at 0.45. That is a warning sign we come back to.")
image(s, FIG / "06_correlation.png", 0.8, 1.4, 6.6, 5.45)
bullets(s, 7.8, 1.8, 4.8, 4.5, ["Most numeric features have **weak** correlation with deposit (|r| < 0.15)",
                                "**duration** stands out: **r = 0.45**",
                                "pdays ↔ previous: 0.51 - both describe the previous campaign",
                                "→ the signal is mostly in **categorical** columns (month, contact, poutcome)"], 16)

# ============================================================================= 10 distributions & outliers
s = slide("Distributions & outlier detection", "Data analysis",
          notes="balance, campaign, previous and duration have long right tails. These are real customers, so we do not delete them; "
                "we use a log transform and caps instead.")
image(s, FIG / "07_distributions.png", 0.8, 1.4, 7.3, 3.95)
image(s, FIG / "08_outliers.png", 8.3, 1.4, 4.25, 3.95)
bullets(s, 0.8, 5.45, 11.75, 1.5, ["Long right tails in **balance, campaign, previous, duration** (IQR rule: 5-11% outliers)",
                                   "We keep these customers (they are real) → **signed log(balance)**, cap **campaign / previous at 15**; tree models are robust anyway"], 15)

# ============================================================================= 11 leakage
md = DS["median_duration"]
s = slide("The duration trap: data leakage", "Most important finding",
          notes="Successful calls are much longer. But we only know the length after the call has ended - when we already know the answer. "
                "A model using duration cannot help decide whom to call. So we train every model twice.")
image(s, FIG / "09_duration_leakage.png", 0.8, 1.45, 7.4, 4.3)
tiles(s, 8.55, 1.45, 4.0, 1.25, [(f"{md['yes']:.0f}s vs {md['no']:.0f}s", "median call length: yes vs no")], num_size=26)
bullets(s, 8.55, 2.95, 4.1, 3.4, ["The call length is known **only after** the call ends",
                                  "Using it = using the answer to predict the answer",
                                  "So we build **two** models:",
                                  ("**with** duration → benchmark", 1),
                                  ("**without** → honest model", 1)], 16, gap=6)
text(s, 0.8, 6.0, 7.4, 0.8, "“A model that looks great in the notebook but cannot be used in real life is not a good model.”",
     15, SKY, align=PP_ALIGN.CENTER)

# ============================================================================= 12 pipeline
sp = M["split"]
s = slide("Our method: Pipeline + GridSearchCV", "Modeling",
          notes="Everything is one scikit-learn Pipeline, so nothing from the test set leaks into preprocessing. "
                "GridSearchCV with 5-fold stratified cross-validation tunes each model on F1.")
steps = [("bank.csv", "raw columns"), ("Feature\nengineering", "contacted_before,\nlog balance, caps"),
         ("Column\nTransformer", "StandardScaler +\nOneHotEncoder"), ("Model", "LogReg · Tree ·\nForest · Boosting"),
         ("Probability", "→ threshold\n→ call / not")]
for i, (a, b) in enumerate(steps):
    x = 0.8 + i * 2.45
    rect(s, x, 1.75, 2.05, 1.6, BLUE if i == 3 else NAVY2, line=EDGE)
    text(s, x, 1.8, 2.05, 0.85, a, 17, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    text(s, x, 2.65, 2.05, 0.65, b, 11.5, LIGHT, align=PP_ALIGN.CENTER)
    if i < len(steps) - 1:
        arrow(s, x + 2.08, 2.4, 0.34, 0.32, MUTED)
bullets(s, 0.8, 3.8, 5.8, 3, [f"Train / test split **80 / 20**, stratified ({sp['train']:,} / {sp['test']:,})",
                              "**GridSearchCV**, 5-fold stratified CV, refit on **F1**",
                              "Test set used **only once**, at the very end",
                              "Same for **both** feature sets: with / without duration"], 16)
rows = [["Model", "Grid searched"], ["Logistic Regression", "C"], ["Decision Tree", "max_depth, min_samples_leaf"],
        ["Random Forest", "max_depth, min_samples_leaf, max_features"], ["Gradient Boosting", "learning_rate, max_depth, max_iter"]]
table(s, 6.9, 3.85, 5.65, rows, [2.2, 3.45], size=13, row_h=0.5)

# ============================================================================= 13 tree depth
tc = M["tree_depth_curve"]
s = slide("Decision Tree: changing max_depth", "Modeling",
          notes="Train F1 keeps climbing with depth, but validation F1 stays flat - the tree starts memorising. "
                "This is why ensembles of trees (Random Forest, Boosting) do better.")
image(s, FIG / "11_tree_depth_curve.png", 0.8, 1.45, 8.2, 5.3)
bullets(s, 9.3, 1.7, 3.4, 5, [f"Validation F1 peaks at **max_depth = {tc['best_depth']}** ({max(tc['val_f1']):.3f})",
                              f"Train F1 keeps rising to **{tc['train_f1'][-1]:.2f}** → **overfitting**",
                              "Fix: average many trees → **Random Forest**, **Gradient Boosting**"], 16)

# ============================================================================= 14 comparison
s = slide("Base models: with vs without duration", "Modeling",
          notes="All four algorithms, both feature sets. With duration everything looks great, about 0.86 F1. "
                "Without it, about 0.69. That gap is the size of the leakage.")
image(s, FIG / "12_model_comparison.png", 0.8, 1.4, 6.5, 3.4)
rows = [["Model", "F1 with", "F1 w/o", "AUC with", "AUC w/o"]]
for n in LAB:
    w, wo = M["models"]["with_duration"][n]["test"], M["models"]["without_duration"][n]["test"]
    rows.append([LAB[n], f2(w["f1"]), f2(wo["f1"]), f2(w["roc_auc"]), f2(wo["roc_auc"])])
table(s, 7.55, 1.5, 5.0, rows, [1.96, 0.76, 0.76, 0.76, 0.76], size=12.5, row_h=0.56,
      highlight={list(LAB).index(F["model"]) + 1})
bullets(s, 0.8, 5.05, 11.8, 2, [f"**With duration**: best F1 **{f2(B['f1'])}**, AUC {f2(B['roc_auc'])} - impressive, but **unusable** before the call",
                                f"**Without duration**: best is **{F['label']}** (chosen by CV F1) - F1 {f2(F['test_default_threshold']['f1'])}, AUC {f2(FD['roc_auc'])}",
                                "Ensembles beat a single tree and logistic regression in both settings"], 16)

# ============================================================================= 15 ROC
s = slide("ROC curves on the test set", "Evaluation",
          notes="The violet curve uses duration, the green one is our honest model. Both are far above random guessing.")
image(s, FIG / "13_roc_curves.png", 0.8, 1.4, 6.3, 5.4)
tiles(s, 7.5, 1.6, 5.05, 1.35, [(f2(B["roc_auc"]), "AUC with duration (after call)", RGBColor(0xB4, 0xA6, 0xF5)),
                                (f2(FD["roc_auc"]), "AUC without duration (honest)", RGBColor(0x5E, 0xE0, 0xC0))], num_size=30)
bullets(s, 7.5, 3.3, 5.1, 3.3, ["AUC = chance the model ranks a random 'yes' customer above a random 'no'",
                                f"Honest model: **{pct(FD['roc_auc'])}** - well above random (50%)",
                                "That is what the bank needs: a **ranking** of who to call first"], 16)

# ============================================================================= 16 threshold
dd = F["test_default_threshold"]
s = slide("What did we do to improve our model?", "Tuning",
          notes="We tuned hyper-parameters with GridSearchCV, then chose the decision threshold on out-of-fold predictions. "
                "Missing a future customer costs more than one extra call, so higher recall is worth a bit of precision.")
bullets(s, 0.8, 1.55, 5.4, 2.8, ["Hyper-parameters with **GridSearchCV** (5-fold CV)",
                                 f"Decision threshold **0.50 → {F['threshold']:.2f}**, chosen on out-of-fold predictions (never on test)",
                                 "Why? A missed subscriber costs more than one extra call → favour **recall**"], 16)
image(s, FIG / "15_threshold.png", 6.5, 1.4, 6.05, 3.15)
text(s, 0.8, 4.8, 4.6, 0.4, "BEFORE (threshold 0.50)", 13, MUTED, True)
table(s, 0.8, 5.2, 4.6, [["Precision", "Recall", "F1"], [f2(dd["precision"]), f2(dd["recall"]), f2(dd["f1"])]],
      [1.53, 1.53, 1.54], size=18, row_h=0.62)
arrow(s, 5.7, 5.6, 0.9, 0.5, BLUE)
text(s, 6.85, 4.8, 5.7, 0.4, f"AFTER (threshold {F['threshold']:.2f})", 13, MUTED, True)
table(s, 6.85, 5.2, 5.7, [["Precision", "Recall", "F1"],
                          [f"▼ {f2(FD['precision'])}", f"▲ {f2(FD['recall'])}", f"▲ {f2(FD['f1'])}"]],
      [1.9, 1.9, 1.9], size=18, row_h=0.62)

# ============================================================================= 16b why 0.41
TR = {f"{r['threshold']:.2f}": r for r in THR["test"]}
r41, r50, r60 = TR["0.41"], TR["0.50"], TR["0.60"]
lost50, lost60 = round(r41["yes_per_1000"] - r50["yes_per_1000"]), round(r41["yes_per_1000"] - r60["yes_per_1000"])
fewer50 = round(r41["calls_per_1000"] - r50["calls_per_1000"])
s = slide("Why 0.41 (≈ 40%) and not 0.50 or 0.60?", "Tuning · the threshold",
          notes=(f"EN: 0.50 is only a default - it treats a wasted call and a lost subscriber as equally bad. We tried every threshold "
                 f"from 0.20 to 0.80 on out-of-fold predictions of the training data and 0.41 had the best F1. Per 1,000 customers: at 0.41 "
                 f"we make {r41['calls_per_1000']:.0f} calls and get {r41['yes_per_1000']:.0f} deposits. At 0.50 we save {fewer50} calls but "
                 f"lose {lost50} deposits, at 0.60 we lose {lost60}. A lost deposit costs more than a short call, so we stay at 0.41.\n\n"
                 f"HY: 0.50-ը պարզապես լռելյայն արժեք է․ այն ավելորդ զանգը և կորցրած բաժանորդը համարում է հավասարապես վատ։ "
                 f"Ուսուցման տվյալների out-of-fold կանխատեսումների վրա փորձեցինք 0.20-ից 0.80 բոլոր շեմերը, և 0.41-ը տվեց լավագույն F1-ը։ "
                 f"1,000 հաճախորդի հաշվով 0.41-ի դեպքում անում ենք {r41['calls_per_1000']:.0f} զանգ և ստանում {r41['yes_per_1000']:.0f} ավանդ։ "
                 f"0.50-ի դեպքում խնայում ենք {fewer50} զանգ, բայց կորցնում {lost50} ավանդ, 0.60-ի դեպքում՝ {lost60}։ "
                 f"Կորցրած ավանդը ավելի թանկ է, քան կարճ զանգը, ուստի մնում ենք 0.41-ի վրա։"))
bullets(s, 0.8, 1.5, 5.6, 2.6, ["**0.50 is just a default**: it treats a wasted call and a lost subscriber as equally bad",
                                "We tried **0.20 → 0.80** on out-of-fold predictions (train only): **best F1 = 0.41**",
                                f"0.41 → 0.50: **{fewer50} fewer calls** but **{lost50} deposits lost** per 1,000 customers",
                                "Threshold = business knob; the ranking of the call list stays the same"], 15, gap=6)
image(s, FIG / "18_threshold_choice.png", 6.6, 1.4, 5.95, 3.05)
text(s, 0.8, 4.62, 11.7, 0.4, "PER 1,000 TEST CUSTOMERS", 13, MUTED, True)
rows = [["Threshold", "Calls", "Deposits (yes)", "Subscribers missed", "Precision", "Recall", "F1"]]
for k in ["0.30", "0.41", "0.50", "0.60"]:
    r = TR[k]
    rows.append([k + ("  (chosen)" if k == "0.41" else "  (default)" if k == "0.50" else ""), f"{r['calls_per_1000']:.0f}",
                 f"{r['yes_per_1000']:.0f}", f"{r['missed_per_1000']:.0f}", pct(r["precision"]), pct(r["recall"]), f2(r["f1"])])
table(s, 0.8, 5.0, 11.75, rows, [2.35, 1.4, 1.9, 2.3, 1.3, 1.3, 1.2], size=14, row_h=0.38, highlight=[2])

# ============================================================================= 17 final confusion
cm = F["confusion_tuned"]
s = slide("Final confusion matrix", f"{F['label']} · without duration · threshold {F['threshold']:.2f}",
          notes=f"On {sum(map(sum, cm)):,} customers the model never saw, it finds {cm[1][1]} of {cm[1][0] + cm[1][1]} subscribers.")
image(s, FIG / "14_confusion_final.png", 0.8, 1.45, 5.8, 5.3)
table(s, 7.0, 1.6, 5.55, [["Metric", "Test score"], ["Precision", f2(FD["precision"])], ["Recall", f2(FD["recall"])],
                          ["F1", f2(FD["f1"])], ["ROC AUC", f2(FD["roc_auc"])], ["Accuracy", f2(FD["accuracy"])]],
      [3.0, 2.55], size=17, row_h=0.56)
bullets(s, 7.0, 5.2, 5.6, 1.7, [f"Finds **{cm[1][1]} of {cm[1][0] + cm[1][1]}** real subscribers ({pct(FD['recall'])})",
                                f"**{pct(FD['precision'])}** of 'call' recommendations are real subscribers (base rate {pct(DS['yes_rate'])})"], 15)

# ============================================================================= 18 importance
top3 = list(M["importance"])[:3]
s = slide("What drives the prediction?", "Permutation importance",
          notes="We shuffle one column at a time and measure how much the AUC drops. Month, contact type and the previous outcome matter most.")
image(s, FIG / "16_feature_importance.png", 0.8, 1.4, 7.4, 5.4)
bullets(s, 8.6, 1.7, 4.1, 5, [f"Top drivers: **{top3[0]}**, **{top3[1]}**, **{top3[2]}**",
                              "Timing (month, day) and channel (contact) matter more than demographics",
                              "Previous success = strongest customer-level signal",
                              "job, education, default add almost nothing"], 16)

# ============================================================================= 19 business
g = M["gains"]["marks"]
s = slide("Business value: who to call first", "Cumulative gains",
          notes=f"If the bank sorts customers by our probability and calls the top 30 percent, it reaches {pct(g['30'])} of all subscribers. "
                f"Random calling would reach only 30 percent.")
image(s, FIG / "17_gains.png", 0.8, 1.4, 6.6, 5.4)
tiles(s, 7.8, 1.6, 4.75, 1.4, [(pct(g["30"]), "of subscribers reached by calling the top 30%")], num_size=34)
tiles(s, 7.8, 3.2, 4.75, 1.4, [(pct(g["50"]), "of subscribers reached by calling the top 50%")], num_size=34)
bullets(s, 7.8, 4.95, 4.8, 2, ["Random calling: 30% of calls → 30% of subscribers",
                               f"With the model: **{g['30'] / 0.3:.1f}×** more subscribers per call in the top 30%"], 15)

# ============================================================================= 20 website 1
s = slide("User interface: the website", "Deployment · Flask",
          notes="Live demo: open the website, click Customer A - 98 percent, call first. Customer C - 8 percent, low priority. "
                "Then type a call duration to show how the leaky after-call model behaves.")
image(s, SHOT / "web_2_predict_yes.png", 0.8, 1.45, 5.8, 4.45)
image(s, SHOT / "web_3_predict_no.png", 6.75, 1.45, 5.8, 4.45)
text(s, 0.8, 6.05, 11.75, 0.9, ["**Score one customer:** fill in what the bank knows before the call → probability, threshold, decision",
                                "Optional **duration** field demonstrates the leakage live (after-call model shown separately)"],
     15, LIGHT, align=PP_ALIGN.CENTER)

# ============================================================================= 21 website 2
s = slide("User interface: call list & model report", "Deployment · Flask",
          notes="Upload a CSV of customers and get them ranked, with a priority label and a downloadable call list. "
                "The site also shows all charts and the full model comparison.")
image(s, SHOT / "web_4_calllist.png", 0.8, 1.45, 5.8, 4.45)
image(s, SHOT / "web_5_model.png", 6.75, 1.45, 5.8, 4.45)
text(s, 0.8, 6.05, 11.75, 0.9, ["**Call list:** upload a CSV → customers ranked by probability → download the ranked list",
                                "**Insights & model pages:** every chart with its code and our notes · **English / Հայերեն**"],
     15, LIGHT, align=PP_ALIGN.CENTER)

# ============================================================================= 22 conclusions
s = slide("Conclusions", notes="Summary: the honest model is usable, ranks customers well, and is deployed as a website.")
bullets(s, 0.8, 1.55, 7.3, 5.2, [
    f"**duration** inflates scores (F1 {f2(B['f1'])}) but it is leakage - the honest model reaches **F1 {f2(FD['f1'])}, AUC {f2(FD['roc_auc'])}**",
    f"Final model: **{F['label']}** without duration, threshold {F['threshold']:.2f}",
    f"Calling the top 30% of the ranked list reaches **{pct(g['30'])}** of subscribers",
    "pdays = −1 and 'unknown' carry meaning - encode them, don't delete",
    "Strongest signals: month, contact type, previous campaign outcome",
    "Deployed as a website: single-customer score + ranked call list"], 17, gap=10)
rect(s, 8.45, 1.6, 4.1, 4.9, NAVY2, line=EDGE)
text(s, 8.7, 1.8, 3.7, 0.5, "Next steps", 20, WHITE, True)
bullets(s, 8.7, 2.4, 3.7, 4, ["Add economic context (interest rates, season)",
                              "Cost-based threshold: price of a call vs value of a deposit",
                              "Retrain on every new campaign", "A/B test: model order vs current order"], 14)

# ============================================================================= 23 thanks
s = slide(None, notes="Thank you! Questions?")
text(s, 0.9, 2.0, 11.5, 1.6, "THANK YOU", 72, WHITE, True, PP_ALIGN.CENTER)
text(s, 0.9, 3.55, 11.5, 0.6, "Questions?", 26, SKY, False, PP_ALIGN.CENTER)
text(s, 0.9, 4.6, 11.5, 0.5, "Alexander  ·  Gevorg", 20, LIGHT, True, PP_ALIGN.CENTER)
text(s, 0.9, 5.4, 11.5, 0.9, ["Run the website:  run_website.bat  →  http://127.0.0.1:5000",
                              "Code & notebooks:  bank_marketing_ml/"], 14, MUTED, align=PP_ALIGN.CENTER, font="Consolas")

OUT.parent.mkdir(exist_ok=True)
prs.save(OUT)
print(f"saved {OUT} ({len(prs.slides)} slides)")
if LANG == "hy":
    from slides_hy import SLIDE_TITLES  # noqa: E402
    md = ["# Ելույթ · Բանկային մարքեթինգ (Ալեքսանդր և Գևորգ)", "",
          "Կարճ տեքստ յուրաքանչյուր սլայդի համար։ Նույն տեքստը կա PowerPoint-ի notes-ում։", ""]
    for i, (title, lines) in enumerate(zip(SLIDE_TITLES, SPEECH), 1):
        md += [f"## {i}. {title}", ""] + [f"**{who}:** {line}" for who, line in lines] + [""]
    (OUT.parent / "Speech_HY.md").write_text("\n".join(md), encoding="utf-8")
    left = sorted({m for m in set(MISSING) if not any("\u0530" <= ch <= "\u058f" for ch in m)})
    print(f"{len(left)} strings kept in English")
    if "--dump" in sys.argv:
        Path(sys.argv[-1]).write_text(json.dumps(left, ensure_ascii=False, indent=1), encoding="utf-8")
