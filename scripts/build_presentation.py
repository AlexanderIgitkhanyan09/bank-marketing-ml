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
# Short deck (14 slides, 4 of them code) after the teacher's feedback; the 24-slide version is in
# presentation/long_version_24_slides/.
from pygments import lex  # noqa: E402
from pygments.lexers import PythonLexer  # noqa: E402
from pygments.token import Comment, Keyword, Name, Number, Operator, String  # noqa: E402

CODE_BG = RGBColor(0x1E, 0x24, 0x30)


def _tok_color(tt):
    for kind, hexv in [(Comment, "7F848E"), (String, "98C379"), (Number, "D19A66"), (Keyword, "C678DD"),
                       (Name.Function, "61AFEF"), (Name.Class, "61AFEF"), (Name.Builtin, "E5C07B"),
                       (Name.Decorator, "E5C07B"), (Operator, "56B6C2")]:
        if tt in kind:
            return RGBColor.from_string(hexv)
    return RGBColor.from_string("ABB2BF")


def code_box(slide, x, y, w, h, rel, chunks, size=12):
    """Real lines of a project file, with their line numbers and colours. chunks = [(first, last), ...]."""
    src = (ROOT / rel).read_text(encoding="utf-8").splitlines()
    parts = [(a, src[a - 1:b]) for a, b in chunks]
    rect(slide, x, y, w, h, CODE_BG, line=EDGE)
    word = "տողեր" if LANG == "hy" else "lines"
    label = f"{rel}  ·  {word} " + ", ".join(f"{a}–{b}" for a, b in chunks)
    lb = slide.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.08), Inches(w - 0.4), Inches(0.35))
    _runs(lb.text_frame.paragraphs[0], label, 12, SKY, True, "Consolas")
    tb = slide.shapes.add_textbox(Inches(x + 0.15), Inches(y + 0.48), Inches(w - 0.3), Inches(h - 0.6))
    tf = tb.text_frame
    tf.word_wrap = False
    first = True
    for k, (a, lines) in enumerate(parts):
        if k:
            p = tf.add_paragraph()
            _runs(p, "   ⋮", size, MUTED, False, "Consolas")
        ind = min(len(l) - len(l.lstrip()) for l in lines if l.strip())
        lexed = [[]]
        for tt, val in lex("\n".join(l[ind:] for l in lines) + "\n", PythonLexer()):
            for i, piece in enumerate(val.split("\n")):
                if i:
                    lexed.append([])
                if piece:
                    lexed[-1].append((tt, piece))
        for n, toks in enumerate(lexed[:len(lines)]):
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            r = p.add_run()
            r.text = f"{a + n:>3}  "
            r.font.size, r.font.name, r.font.color.rgb = Pt(size), "Consolas", RGBColor(0x5C, 0x63, 0x70)
            for tt, piece in toks:
                r = p.add_run()
                r.text = piece
                r.font.size, r.font.name, r.font.color.rgb = Pt(size), "Consolas", _tok_color(tt)
                r.font.italic = tt in Comment


s = slide(None, notes="Hello! We are Alexander and Gevorg. Our project predicts which bank customers will "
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
          notes="The bank sells term deposits by phone and calls cost time. We predict who will say yes. "
                "Binary classification, about 11 thousand customers, 47% yes.")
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

# ============================================================================= 2b raw data (columns)
s = slide("The raw data: bank.csv", "Data · what each column means",
          notes="bank.csv: 11,162 rows, 17 columns. Customer profile, finances, contact info of this campaign, and the previous campaign. "
                "The last column, deposit, is the target we predict. duration is marked: it is only known after the call.")
rows = [["Column", "Meaning", "Type", "Values in the data"],
        ["age", "Client age", "numeric", "18 … 95"],
        ["job", "Type of job", "category", "12: management, blue-collar, technician, admin., services, retired, student, … unknown"],
        ["marital", "Marital status", "category", "married, single, divorced"],
        ["education", "Education level", "category", "primary, secondary, tertiary, unknown"],
        ["default", "Has credit in default?", "yes / no", "yes, no"],
        ["balance", "Average yearly balance, €", "numeric", "−6,847 … 81,204"],
        ["housing", "Has a housing loan?", "yes / no", "yes, no"],
        ["loan", "Has a personal loan?", "yes / no", "yes, no"],
        ["contact", "Contact type of the last call", "category", "cellular, telephone, unknown"],
        ["day", "Day of the month of the last call", "numeric", "1 … 31"],
        ["month", "Month of the last call", "category", "jan … dec"],
        ["duration", "Last call length, sec  ⚠ leakage", "numeric", "2 … 3,881"],
        ["campaign", "Calls to this client in this campaign", "numeric", "1 … 63"],
        ["pdays", "Days since the previous campaign call", "numeric", "−1 (never contacted) … 854"],
        ["previous", "Calls before this campaign", "numeric", "0 … 58"],
        ["poutcome", "Outcome of the previous campaign", "category", "success, failure, other, unknown"],
        ["deposit", "TARGET: opened a term deposit?", "yes / no", "yes (47%), no (53%)"]]
table(s, 0.6, 1.4, 12.15, rows, [1.35, 4.0, 1.2, 5.6], size=11.5, row_h=0.305, highlight={12, 17})

# ============================================================================= 3 challenges
s = slide("Challenges we faced & our solutions", "Brainstorm",
          notes="Five problems in the data, each with our solution. The biggest is duration, known only after the call.")
rows = [["Challenge", "Our solution"],
        ["duration is known only after the call → data leakage", "Train every model with and without it; deploy only the honest one"],
        ["pdays = −1 means 'never contacted', not missing", "New flag contacted_before + pdays = 0 for those rows"],
        ["'unknown' in job, education, contact, poutcome", "Keep as its own category (tested vs imputing - keeping wins)"],
        ["Long tails & outliers (balance, campaign, previous)", "Signed log for balance, cap campaign / previous at 15"],
        ["The bank needs a call order, not only yes / no", "Probability ranking + tuned threshold + gains chart"]]
table(s, 0.8, 1.6, 11.75, rows, [5.45, 6.3], size=15, row_h=0.8)

# ============================================================================= 4 data analysis
s = slide("What the data shows", "Data analysis",
          notes="May has the most calls and the worst success rate; rare months convert much better. "
                "A success in the previous campaign gives 91% yes.")
image(s, FIG / "02_rate_by_month.png", 0.8, 1.4, 6.6, 4.5)
image(s, FIG / "04_rate_by_poutcome.png", 7.65, 1.4, 4.9, 4.5)
bullets(s, 0.8, 6.05, 11.75, 0.9, ["**May**: most calls (2,824), only **33%** say yes  ·  **Mar, Sep, Oct, Dec**: 82–91%",
                                   "Previous campaign success → **91%** say yes again  ·  students **75%**, retired **66%**"], 15, gap=4)

# ============================================================================= 5 leakage
md = DS["median_duration"]
s = slide("The duration trap: data leakage", "Most important finding",
          notes="Successful calls are much longer, but the length is known only after the call. "
                "So every model is trained with and without duration and only the honest one is used.")
image(s, FIG / "09_duration_leakage.png", 0.8, 1.45, 7.4, 4.3)
tiles(s, 8.55, 1.45, 4.0, 1.25, [(f"{md['yes']:.0f}s vs {md['no']:.0f}s", "median call length: yes vs no")], num_size=26)
bullets(s, 8.55, 2.95, 4.1, 3.4, ["The call length is known **only after** the call ends",
                                  "Using it = using the answer to predict the answer",
                                  "So we build **two** models:",
                                  ("**with** duration → benchmark", 1),
                                  ("**without** → honest model", 1)], 16, gap=6)
text(s, 0.8, 6.0, 7.4, 0.8, "“A model that looks great in the notebook but cannot be used in real life is not a good model.”",
     15, SKY, align=PP_ALIGN.CENTER)

# ============================================================================= 6 code 1: features
s = slide("Code 1 · Data preparation", "Code · src/features.py",
          notes="Our transformer: pdays flag, signed log for balance, caps at 15; duration only for the benchmark.")
code_box(s, 0.8, 1.5, 8.05, 5.3, "src/features.py", [(44, 59)], size=11.5)
bullets(s, 9.1, 1.6, 3.55, 5.2, ["pdays = −1 → new flag **contacted_before**, pdays = 0",
                                 "**Signed log** for balance (it has negative values)",
                                 "campaign / previous capped at **15**",
                                 "'unknown' stays a category (impute was only a test)",
                                 "duration is added **only** in the benchmark model"], 15, gap=10)

# ============================================================================= 7 code 2: pipeline + grid search
sp = M["split"]
s = slide("Code 2 · Pipeline + GridSearchCV", "Code · src/train.py",
          notes="One pipeline from raw columns to the model. GridSearchCV with 5-fold CV picks the parameters by F1.")
code_box(s, 0.8, 1.5, 8.05, 5.3, "src/train.py", [(44, 49), (60, 63), (82, 86)], size=11)
bullets(s, 9.1, 1.6, 3.55, 5.2, ["One **Pipeline**: features → scaling + one-hot → model",
                                 "Preprocessing is fitted on training folds only → no leakage",
                                 "**GridSearchCV**: 4 models × 2 feature sets, 5-fold CV",
                                 "Best model chosen by **F1** (refit='f1')",
                                 "Test set used **only once**, at the very end"], 15, gap=10)

# ============================================================================= 8 results
s = slide("Results: with vs without duration", "Modeling",
          notes="With duration everything reaches about 0.86 F1, without it about 0.69: that gap is the leakage. "
                "Best honest model: Random Forest, AUC 0.79.")
image(s, FIG / "12_model_comparison.png", 0.8, 1.4, 6.5, 3.4)
rows = [["Model", "F1 with", "F1 w/o", "AUC with", "AUC w/o"]]
for n in LAB:
    w, wo = M["models"]["with_duration"][n]["test"], M["models"]["without_duration"][n]["test"]
    rows.append([LAB[n], f2(w["f1"]), f2(wo["f1"]), f2(w["roc_auc"]), f2(wo["roc_auc"])])
table(s, 7.55, 1.5, 5.0, rows, [1.96, 0.76, 0.76, 0.76, 0.76], size=12.5, row_h=0.56,
      highlight={list(LAB).index(F["model"]) + 1})
bullets(s, 0.8, 5.05, 11.8, 2, [f"**With duration**: best F1 **{f2(B['f1'])}**, AUC {f2(B['roc_auc'])} - impressive, but **unusable** before the call",
                                f"**Without duration**: best is **{F['label']}** (chosen by CV F1) - F1 {f2(F['test_default_threshold']['f1'])}, AUC {f2(FD['roc_auc'])}",
                                f"Honest model: **{pct(FD['roc_auc'])}** - well above random (50%)"], 16)

# ============================================================================= 9 code 3: threshold
TR = {f"{r['threshold']:.2f}": r for r in THR["test"]}
r41, r50, r60 = TR["0.41"], TR["0.50"], TR["0.60"]
lost50, lost60 = round(r41["yes_per_1000"] - r50["yes_per_1000"]), round(r41["yes_per_1000"] - r60["yes_per_1000"])
fewer50 = round(r41["calls_per_1000"] - r50["calls_per_1000"])
s = slide("Code 3 · Choosing the threshold 0.41", "Code · src/train.py",
          notes=f"Thresholds 0.20 to 0.80 on out-of-fold predictions; 0.41 has the best F1. At 0.50 we would lose "
                f"{lost50} deposits per 1,000 customers, at 0.60 {lost60}.")
code_box(s, 0.8, 1.4, 11.75, 2.35, "src/train.py", [(123, 128)], size=12)
bullets(s, 0.8, 3.82, 11.75, 0.9, ["Out-of-fold predictions on **train only** (never on test)",
                                  "Try every threshold **0.20 → 0.80**, keep the best **F1** → **0.41**",
                                  f"0.41 → 0.50: **{fewer50} fewer calls** but **{lost50} deposits lost** per 1,000 customers"], 13.5, gap=1)
text(s, 0.8, 4.68, 11.7, 0.3, "PER 1,000 TEST CUSTOMERS", 13, MUTED, True)
rows = [["Threshold", "Calls", "Deposits (yes)", "Subscribers missed", "Precision", "Recall", "F1"]]
for k in ["0.30", "0.41", "0.50", "0.60"]:
    r = TR[k]
    rows.append([k + ("  (chosen)" if k == "0.41" else "  (default)" if k == "0.50" else ""), f"{r['calls_per_1000']:.0f}",
                 f"{r['yes_per_1000']:.0f}", f"{r['missed_per_1000']:.0f}", pct(r["precision"]), pct(r["recall"]), f2(r["f1"])])
table(s, 0.8, 5.0, 11.75, rows, [2.35, 1.4, 1.9, 2.3, 1.3, 1.3, 1.2], size=14, row_h=0.38, highlight=[2])

# ============================================================================= 10 final result
cm = F["confusion_tuned"]
g = M["gains"]["marks"]
s = slide("Final model on the test set", f"{F['label']} · without duration · threshold {F['threshold']:.2f}",
          notes=f"On customers the model never saw it finds {cm[1][1]} of {cm[1][0] + cm[1][1]} subscribers. "
                f"Calling the top 30% of the list reaches {pct(g['30'])} of them.")
image(s, FIG / "14_confusion_final.png", 0.8, 1.45, 5.5, 5.35)
tiles(s, 6.65, 1.45, 5.9, 1.2, [(f2(FD["precision"]), "Precision"), (f2(FD["recall"]), "Recall"),
                                (f2(FD["f1"]), "F1"), (f2(FD["roc_auc"]), "ROC AUC")], gap=0.15, num_size=26)
bullets(s, 6.65, 2.95, 5.95, 2.3, [f"Finds **{cm[1][1]} of {cm[1][0] + cm[1][1]}** real subscribers ({pct(FD['recall'])})",
                                   f"**{pct(FD['precision'])}** of 'call' recommendations are real subscribers (base rate {pct(DS['yes_rate'])})",
                                   "Random calling: 30% of calls → 30% of subscribers"], 15, gap=6)
tiles(s, 6.65, 5.35, 2.85, 1.4, [(pct(g["30"]), "of subscribers reached by calling the top 30%")], num_size=30)
tiles(s, 9.7, 5.35, 2.85, 1.4, [(pct(g["50"]), "of subscribers reached by calling the top 50%")], num_size=30)

# ============================================================================= 11 code 4: website
s = slide("Code 4 · The website (Flask API)", "Code · app/app.py",
          notes="The Flask app loads the saved pipeline once; /api/predict scores one customer and returns the decision.")
code_box(s, 0.8, 1.5, 8.35, 5.3, "app/app.py", [(71, 76), (98, 108), (112, 112)], size=10.5)
bullets(s, 9.4, 1.6, 3.25, 5.2, ["Loads the trained Pipeline (joblib) once at start",
                                 "**/api/predict**: one customer → probability → decision",
                                 "Threshold 0.41 → Call first / Call / Low priority",
                                 "The online version runs the same model in the browser (JavaScript)"], 15, gap=10)

# ============================================================================= 12 website
s = slide("User interface: the website", "Deployment · Flask",
          notes="Live demo: Customer A gives 98 percent, call first. Then upload a CSV and get the ranked call list.")
image(s, SHOT / "web_2_predict_yes.png", 0.8, 1.45, 5.8, 4.45)
image(s, SHOT / "web_4_calllist.png", 6.75, 1.45, 5.8, 4.45)
text(s, 0.8, 6.0, 11.75, 0.9, ["**Score one customer:** fill in what the bank knows before the call → probability, threshold, decision",
                               "**Call list:** upload a CSV → customers ranked by probability → download the ranked list"],
     13, LIGHT, align=PP_ALIGN.CENTER)

# ============================================================================= 13 conclusions
s = slide("Conclusions", notes="The honest model is usable, ranks customers well and is deployed as a website.")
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

# ============================================================================= 14 thanks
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
