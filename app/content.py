"""Bilingual (English / Armenian) texts for the website, plus the real source code behind every chart.

Code is read from the project files when the site starts, so file names and line numbers are always
current. Used by app/app.py (index route) and, through it, by scripts/build_static_site.py.
"""
import ast
import json
import re
import textwrap
from pathlib import Path

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import JavascriptLexer, PythonLexer

ROOT = Path(__file__).resolve().parents[1]
FORMAT_STYLE = "one-dark"


# ------------------------------------------------------------------ locating code
def _text(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def py_def(rel, qualname):
    """Lines of a function/method, e.g. 'fig_roc' or 'BankFeatureEngineer.transform'."""
    node = ast.parse(_text(rel))
    for name in qualname.split("."):
        node = next(n for n in ast.iter_child_nodes(node)
                    if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name)
    start = min([node.lineno] + [d.lineno for d in node.decorator_list])
    return start, node.end_lineno


def eda_block(name):
    """One numbered chart block inside eda.make_figures: from '# N. ...' to its _save(...) line."""
    lines = _text("src/eda.py").splitlines()
    end = next(i for i, l in enumerate(lines, 1) if f'_save(fig, out_dir, "{name}")' in l)
    start = max(i for i, l in enumerate(lines[:end], 1) if re.match(r"\s+# \d+\. ", l))
    return start, end


def between(rel, start_pat, end_pat, extra=0):
    lines = _text(rel).splitlines()
    s = next(i for i, l in enumerate(lines, 1) if start_pat in l)
    e = next(i for i, l in enumerate(lines, 1) if i >= s and end_pat in l)
    return s, e + extra


def snippet(rel, span):
    start, end = span
    code = textwrap.dedent("\n".join(_text(rel).splitlines()[start - 1:end]))
    lexer = JavascriptLexer() if rel.endswith(".js") else PythonLexer()
    html = highlight(code, lexer, HtmlFormatter(cssclass="hl", linenos="inline", linenostart=start))
    return {"file": rel, "start": start, "end": end, "html": html}


def code_css():
    return HtmlFormatter(style=FORMAT_STYLE).get_style_defs(".hl")


# ------------------------------------------------------------------ charts
EDA = "src/eda.py · make_figures()"
TRAIN = "src/train.py"


def _thr_numbers():
    t = json.loads((ROOT / "models" / "threshold_table.json").read_text())
    rows = {f"{r['threshold']:.2f}": r for r in t["test"]}
    a, b, c = rows["0.41"], rows["0.50"], rows["0.60"]
    return {"calls41": round(a["calls_per_1000"]), "yes41": round(a["yes_per_1000"]),
            "fewer50": round(a["calls_per_1000"] - b["calls_per_1000"]),
            "lost50": round(a["yes_per_1000"] - b["yes_per_1000"]),
            "lost60": round(a["yes_per_1000"] - c["yes_per_1000"])}, t


FIGURES = {
    "02_rate_by_month": dict(
        code=lambda: snippet("src/eda.py", eda_block("02_rate_by_month")), where=EDA,
        en="March, Sep, Oct, Dec convert 82–91%, but few calls happen then. May has the most calls and the lowest rate (33%).",
        hy="Մարտ, սեպտեմբեր, հոկտեմբեր, դեկտեմբեր՝ 82–91% հաջողություն, բայց զանգերը քիչ են։ Մայիսին զանգերն ամենաշատն են, իսկ տոկոսը՝ ամենացածրը (33%)։",
        say_en="Here is the success rate by month. The dashed line is the average, 47%. March, September, October and December convert more than 80%, but very few calls happen then. May has the most calls and the lowest rate. So when the bank calls really matters - month is the strongest feature in our model.",
        say_hy="Սա հաջողության տոկոսն է ըստ ամիսների։ Կետագիծը միջինն է՝ 47%։ Մարտը, սեպտեմբերը, հոկտեմբերը և դեկտեմբերը տալիս են 80%-ից ավելի, բայց այդ ամիսներին շատ քիչ զանգեր են արվում։ Մայիսին զանգերն ամենաշատն են, իսկ տոկոսը՝ ամենացածրը։ Այսինքն՝ իսկապես կարևոր է, թե երբ է բանկը զանգում․ ամիսը մեր մոդելի ամենաուժեղ հատկանիշն է։"),
    "04_rate_by_poutcome": dict(
        code=lambda: snippet("src/eda.py", eda_block("04_rate_by_poutcome")), where=EDA,
        en="If the previous campaign succeeded, 91% say yes again - the strongest single signal.",
        hy="Եթե նախորդ արշավը հաջող է եղել, 91%-ը կրկին «այո» է ասում․ ամենաուժեղ առանձին ազդանշանը։",
        say_en="This is the result of the previous campaign. If it was a success, 91% of customers say yes again. 'unknown' here mostly means the customer was never contacted before, so it is real information, not a gap in the data.",
        say_hy="Սա նախորդ արշավի արդյունքն է։ Եթե այն հաջող է եղել, հաճախորդների 91%-ը կրկին «այո» է ասում։ Այստեղ «unknown»-ը հիմնականում նշանակում է, որ հաճախորդին նախկինում չեն զանգել, այսինքն՝ դա իրական տեղեկություն է, ոչ թե բաց թողած արժեք։"),
    "03_rate_by_job": dict(
        code=lambda: snippet("src/eda.py", eda_block("03_rate_by_job")), where=EDA,
        en="Students and retired customers say yes most; blue-collar least.",
        hy="Ուսանողներն ու թոշակառուներն ամենից հաճախ են «այո» ասում, բանվորները (blue-collar)՝ ամենաքիչը։",
        say_en="By job: students and retired people say yes most often, blue-collar workers least often. Next to every bar we show n, the number of customers in the group, so we do not over-trust small groups.",
        say_hy="Ըստ աշխատանքի՝ ուսանողներն ու թոշակառուները ամենից հաճախ են «այո» ասում, բանվորները՝ ամենաքիչը։ Յուրաքանչյուր սյան կողքին ցույց ենք տալիս n-ը՝ խմբի հաճախորդների քանակը, որպեսզի փոքր խմբերին չափից շատ չվստահենք։"),
    "05_pdays_flag": dict(
        code=lambda: snippet("src/eda.py", eda_block("05_pdays_flag")), where=EDA,
        en="pdays = −1 means ‘never contacted’. It is a signal, not a missing value: we turned it into a flag.",
        hy="pdays = −1 նշանակում է «երբեք չի զանգվել»։ Դա ազդանշան է, ոչ թե բացակայող արժեք․ այն դարձրել ենք դրոշակ (flag)։",
        say_en="pdays = −1 looks like a missing value, but it means 'never contacted before' - that is 75% of customers. Customers who were contacted before say yes much more often. So we did not delete or fill it: we made a separate flag, contacted_before.",
        say_hy="pdays = −1-ը նման է բացակայող արժեքի, բայց իրականում նշանակում է «նախկինում երբեք չի զանգվել»․ դա հաճախորդների 75%-ն է։ Նախկինում զանգված հաճախորդները շատ ավելի հաճախ են «այո» ասում։ Ուստի այն չջնջեցինք և չլրացրինք, այլ ստեղծեցինք առանձին դրոշակ՝ contacted_before։"),
    "09_duration_leakage": dict(
        code=lambda: snippet("src/eda.py", eda_block("09_duration_leakage")), where=EDA,
        en="Successful calls are ~2.6× longer. But duration is only known after the call - data leakage.",
        hy="Հաջող զանգերը ~2.6 անգամ ավելի երկար են։ Բայց duration-ը հայտնի է միայն զանգից հետո․ դա տվյալների արտահոսք է։",
        say_en="This is the most important chart. Calls that ended in yes are about 2.6 times longer. A model with duration looks great, but duration is only known after the call - when we already know the answer. Using it to decide whom to call is data leakage, so our final model does not use it.",
        say_hy="Սա ամենակարևոր գրաֆիկն է։ «Այո»-ով ավարտված զանգերը մոտ 2.6 անգամ ավելի երկար են։ duration-ով մոդելը շատ լավ է թվում, բայց զանգի տևողությունը հայտնի է միայն զանգից հետո, երբ պատասխանն արդեն գիտենք։ Դրա օգտագործումը՝ որոշելու, թե ում զանգել, տվյալների արտահոսք է (data leakage), ուստի մեր վերջնական մոդելը այն չի օգտագործում։"),
    "10_unknown_share": dict(
        code=lambda: snippet("src/eda.py", eda_block("10_unknown_share")), where=EDA,
        en="‘unknown’ is kept as its own category: for poutcome/contact it carries meaning.",
        hy="«unknown»-ը պահել ենք որպես առանձին կատեգորիա․ poutcome-ի և contact-ի համար այն իմաստ ունի։",
        say_en="'unknown' appears in four columns. In poutcome and contact it has a meaning, so we keep it as its own category. We also tested filling job and education with the most common value: cross-validated F1 was 0.694 when kept and 0.691 when filled - so keeping it is simpler and slightly better.",
        say_hy="«unknown»-ը հանդիպում է չորս սյունակում։ poutcome-ում և contact-ում այն իմաստ ունի, ուստի պահում ենք որպես առանձին կատեգորիա։ Փորձարկեցինք նաև job-ը և education-ը լրացնել ամենահաճախ հանդիպող արժեքով․ cross-validation-ի F1-ը 0.694 էր պահելու դեպքում և 0.691՝ լրացնելու դեպքում, ուստի պահելն ավելի պարզ է և մի փոքր ավելի լավ։"),
    "06_correlation": dict(
        code=lambda: snippet("src/eda.py", eda_block("06_correlation")), where=EDA,
        en="Numeric correlations with the target are weak, except the leaky duration (0.45).",
        hy="Թվային հատկանիշների կոռելյացիան թիրախի հետ թույլ է, բացի արտահոսող duration-ից (0.45)։",
        say_en="Correlation of the numeric columns with the target. They are all weak except duration, 0.45 - again the leaky one. Because the linear relationships are weak, tree models, which find non-linear patterns, work better here.",
        say_hy="Թվային սյունակների կոռելյացիան թիրախի հետ։ Բոլորն էլ թույլ են, բացի duration-ից (0.45)՝ կրկին արտահոսող հատկանիշը։ Քանի որ գծային կապերը թույլ են, այստեղ ավելի լավ են աշխատում ծառերի վրա հիմնված մոդելները, որոնք գտնում են ոչ գծային օրինաչափություններ։"),
    "08_outliers": dict(
        code=lambda: snippet("src/eda.py", eda_block("08_outliers")), where=EDA,
        en="Long right tails: we keep these real customers and use log / capping instead.",
        hy="Երկար աջ «պոչեր»․ այս իրական հաճախորդներին պահում ենք և դրա փոխարեն կիրառում ենք լոգարիթմ / սահմանափակում։",
        say_en="Outliers by the IQR rule. Balance, duration, campaign and previous have long right tails. These are real customers, not errors, so we do not delete them: balance gets a log transform, and campaign and previous are capped at 15.",
        say_hy="Արտանետումներ (outliers)՝ ըստ IQR կանոնի։ balance-ը, duration-ը, campaign-ը և previous-ը ունեն երկար աջ «պոչեր»։ Սրանք իրական հաճախորդներ են, ոչ թե սխալներ, ուստի չենք ջնջում․ balance-ի համար կիրառում ենք լոգարիթմ, իսկ campaign-ը և previous-ը սահմանափակում ենք 15-ով։"),
    # ---- model charts
    "12_model_comparison": dict(
        code=lambda: snippet(TRAIN, py_def(TRAIN, "fig_model_comparison")), where=TRAIN,
        en="Every algorithm drops ~0.15 F1 without duration - the size of the leakage.",
        hy="Առանց duration-ի յուրաքանչյուր ալգորիթմ կորցնում է ~0.15 F1․ դա արտահոսքի չափն է։",
        say_en="Four models, each trained twice: purple with duration, green without. Every model loses about 0.15 F1 without duration - that gap is the size of the leakage. Random Forest is the best honest model.",
        say_hy="Չորս մոդել, յուրաքանչյուրը ուսուցանված երկու անգամ․ մանուշակագույնը՝ duration-ով, կանաչը՝ առանց։ Առանց duration-ի յուրաքանչյուր մոդել կորցնում է մոտ 0.15 F1․ այդ տարբերությունը հենց արտահոսքի չափն է։ Random Forest-ը լավագույն ազնիվ մոդելն է։"),
    "13_roc_curves": dict(
        code=lambda: snippet(TRAIN, py_def(TRAIN, "fig_roc")), where=TRAIN,
        en="ROC on the test set: after-call benchmark vs honest pre-call model.",
        hy="ROC կորը թեստային տվյալների վրա․ «զանգից հետո» համեմատական մոդելն ընդդեմ ազնիվ նախազանգային մոդելի։",
        say_en="ROC curves on the test set. The higher the curve, the better the model separates yes from no. The after-call model reaches AUC 0.93, our honest model 0.79 - clearly better than random guessing, which is the diagonal.",
        say_hy="ROC կորերը թեստային տվյալների վրա։ Որքան բարձր է կորը, այնքան լավ է մոդելը տարբերում «այո»-ն «ոչ»-ից։ «Զանգից հետո» մոդելը հասնում է AUC 0.93-ի, մեր ազնիվ մոդելը՝ 0.79-ի․ զգալիորեն ավելի լավ, քան պատահական գուշակումը, որը անկյունագիծն է։"),
    "14_confusion_final": dict(
        code=lambda: snippet(TRAIN, py_def(TRAIN, "fig_confusion")), where=TRAIN,
        en="Final model on 2,233 test customers.",
        hy="Վերջնական մոդելը 2,233 թեստային հաճախորդի վրա։",
        say_en="The confusion matrix of the final model on 2,233 customers it never saw. It finds 780 of the 1,058 real subscribers - 74% recall. 330 calls end in no: that is the price of not missing customers.",
        say_hy="Վերջնական մոդելի շփոթության մատրիցը (confusion matrix) 2,233 հաճախորդի վրա, որոնց այն երբեք չի տեսել։ Այն գտնում է 1,058 իրական բաժանորդներից 780-ին, այսինքն՝ recall-ը 74% է։ 330 զանգ ավարտվում է «ոչ»-ով․ դա հաճախորդներին բաց չթողնելու գինն է։"),
    "17_gains": dict(
        code=lambda: snippet(TRAIN, py_def(TRAIN, "fig_gains")), where=TRAIN,
        en="Calling in model order reaches subscribers much faster than random calling.",
        hy="Մոդելի հերթականությամբ զանգելը բաժանորդներին գտնում է շատ ավելի արագ, քան պատահական զանգելը։",
        say_en="This is the business value. If the bank calls customers in our model's order, the top 30% of the list already reaches 52% of all subscribers, and the top half reaches 74%. Random calling would reach only 30% and 50%.",
        say_hy="Սա բիզնես արժեքն է։ Եթե բանկը զանգի մեր մոդելի հերթականությամբ, ցուցակի առաջին 30%-ն արդեն ընդգրկում է բոլոր բաժանորդների 52%-ը, իսկ առաջին կեսը՝ 74%-ը։ Պատահական զանգելը կտար ընդամենը 30% և 50%։"),
    "15_threshold": dict(
        code=lambda: snippet(TRAIN, py_def(TRAIN, "fig_threshold")), where=TRAIN,
        en="Threshold chosen on out-of-fold predictions, never on the test set.",
        hy="Շեմն ընտրված է out-of-fold կանխատեսումներով, երբեք՝ թեստային տվյալներով։",
        say_en="Precision, recall and F1 for every threshold. Moving the line to the right gives fewer but surer calls: precision goes up, recall goes down. F1 is highest at 0.41, so that is our threshold - chosen on training data only.",
        say_hy="Precision-ը, recall-ը և F1-ը յուրաքանչյուր շեմի համար։ Գիծը աջ տեղափոխելիս զանգերը քչանում են, բայց դառնում ավելի վստահելի․ precision-ը աճում է, recall-ը՝ նվազում։ F1-ը ամենաբարձրն է 0.41-ի դեպքում, ուստի դա է մեր շեմը՝ ընտրված միայն ուսուցման տվյալներով։"),
    "16_feature_importance": dict(
        code=lambda: snippet(TRAIN, py_def(TRAIN, "fig_importance")), where=TRAIN,
        en="Month, contact type and previous outcome drive the prediction.",
        hy="Կանխատեսումը հիմնականում որոշում են ամիսը, կապի տեսակը և նախորդ արդյունքը։",
        say_en="Permutation importance: we shuffle one column and measure how much the score drops. Month, contact type and previous outcome matter most - so when and how the bank calls matters, not only who the customer is.",
        say_hy="Permutation importance․ խառնում ենք մեկ սյունակ և չափում, թե որքան է ընկնում արդյունքը։ Ամենակարևորներն են ամիսը, կապի տեսակը և նախորդ արդյունքը․ այսինքն՝ կարևոր է, թե երբ և ինչպես է բանկը զանգում, ոչ միայն, թե ով է հաճախորդը։"),
    "11_tree_depth_curve": dict(
        code=lambda: snippet(TRAIN, py_def(TRAIN, "fig_depth_curve")), where=TRAIN,
        en="Decision tree: deeper = overfitting. Ensembles fix this.",
        hy="Որոշումների ծառ․ ավելի խորը = գերուսուցում (overfitting)։ Անսամբլները լուծում են այս խնդիրը։",
        say_en="A decision tree with different max_depth values. Training F1 keeps rising, but validation F1 peaks at depth 11 - deeper trees only memorise the training data. That is overfitting. Random Forest averages 300 trees and avoids it.",
        say_hy="Որոշումների ծառ՝ max_depth-ի տարբեր արժեքներով։ Ուսուցման F1-ը շարունակում է աճել, բայց ստուգման F1-ը առավելագույնին հասնում է 11 խորության դեպքում․ ավելի խորը ծառերը պարզապես անգիր են անում ուսուցման տվյալները։ Դա գերուսուցում է։ Random Forest-ը միջինացնում է 300 ծառ և խուսափում դրանից։"),
    "14b_confusion_with_duration": dict(
        code=lambda: snippet(TRAIN, py_def(TRAIN, "fig_confusion")), where=TRAIN,
        en="For comparison: the leaky after-call model.",
        hy="Համեմատության համար՝ արտահոսող «զանգից հետո» մոդելը։",
        say_en="For comparison, the after-call model with duration. It makes far fewer mistakes, but only because it already knows how long the call lasted. We show it to explain the leakage, not to use it.",
        say_hy="Համեմատության համար՝ duration-ով «զանգից հետո» մոդելը։ Այն շատ ավելի քիչ սխալներ է անում, բայց միայն այն պատճառով, որ արդեն գիտի զանգի տևողությունը։ Այն ցույց ենք տալիս արտահոսքը բացատրելու համար, ոչ թե օգտագործելու։"),
}

INSIGHT_FIGS = ["02_rate_by_month", "04_rate_by_poutcome", "03_rate_by_job", "05_pdays_flag",
                "09_duration_leakage", "10_unknown_share", "06_correlation", "08_outliers"]
MODEL_FIGS = ["12_model_comparison", "13_roc_curves", "14_confusion_final", "17_gains",
              "15_threshold", "16_feature_importance", "11_tree_depth_curve", "14b_confusion_with_duration"]


def threshold_block():
    n, table = _thr_numbers()
    fig = dict(
        name="18_threshold_choice", where="scripts/threshold_table.py",
        code=snippet("scripts/threshold_table.py",
                     between("scripts/threshold_table.py", "# figure: per 1,000", '"18_threshold_choice")')),
        en="Per 1,000 test customers: calls made (bar height) and how many of them end in yes (blue). F1 is highest at 0.41.",
        hy="1,000 թեստային հաճախորդի հաշվով․ զանգերի քանակը (սյան բարձրությունը) և դրանցից քանիսն են ավարտվում «այո»-ով (կապույտ)։ F1-ը ամենաբարձրն է 0.41-ի դեպքում։",
        say_en=(f"Each bar is 1,000 customers. At 0.41 we make about {n['calls41']} calls and {n['yes41']} of them end in a new deposit. "
                f"At 0.50 we save {n['fewer50']} calls but lose {n['lost50']} deposits; at 0.60 we lose {n['lost60']}. "
                "A lost deposit is worth much more than a short phone call, so we stay at 0.41."),
        say_hy=(f"Յուրաքանչյուր սյուն 1,000 հաճախորդ է։ 0.41-ի դեպքում անում ենք մոտ {n['calls41']} զանգ, և դրանցից {n['yes41']}-ը ավարտվում է նոր ավանդով։ "
                f"0.50-ի դեպքում խնայում ենք {n['fewer50']} զանգ, բայց կորցնում {n['lost50']} ավանդ, իսկ 0.60-ի դեպքում՝ {n['lost60']}։ "
                "Կորցրած ավանդը շատ ավելի թանկ է, քան կարճ հեռախոսազանգը, ուստի մնում ենք 0.41-ի վրա։"),
    )
    test = {f"{r['threshold']:.2f}": r for r in table["test"]}
    oof = {f"{r['threshold']:.2f}": r for r in table["oof"]}
    n |= {"calls30": round(test["0.30"]["calls_per_1000"]), "prec30": round(test["0.30"]["precision"] * 100)}
    rows = [dict(t=k, oof_f1=oof[k]["f1"], **test[k]) for k in test]
    return {"n": n, "rows": rows, "chosen": table["chosen"], "fig": fig}


# ------------------------------------------------------------------ code parts (the "Code" section)
def code_parts():
    return [
        dict(id="code-features", title_en="1 · Feature engineering", title_hy="1 · Հատկանիշների ձևավորում",
             where_en="src/features.py - used by training, the notebooks and the website",
             where_hy="src/features.py - օգտագործվում է ուսուցման, նոթբուքերի և կայքի կողմից",
             say_en="This is where we fix the data problems we found. pdays = −1 becomes the flag 'contacted before' instead of a missing value. Balance gets a signed log because of its long tail and negative values. Campaign and previous are capped at 15. duration is added only for the after-call benchmark - the honest model never sees it.",
             say_hy="Այստեղ ենք ուղղում տվյալների այն խնդիրները, որոնք գտել ենք։ pdays = −1-ը դառնում է «նախկինում զանգվել է» դրոշակ, այլ ոչ թե բացակայող արժեք։ balance-ի համար կիրառում ենք նշանով լոգարիթմ՝ երկար «պոչի» և բացասական արժեքների պատճառով։ campaign-ը և previous-ը սահմանափակում ենք 15-ով։ duration-ը ավելացվում է միայն «զանգից հետո» համեմատական մոդելի համար․ ազնիվ մոդելը այն երբեք չի տեսնում։",
             code=[snippet("src/features.py", py_def("src/features.py", "BankFeatureEngineer.transform"))]),
        dict(id="code-pipeline", title_en="2 · One Pipeline for every step", title_hy="2 · Մեկ Pipeline բոլոր քայլերի համար",
             where_en="src/features.py (make_preprocessor) and src/train.py (make_pipeline)",
             where_hy="src/features.py (make_preprocessor) և src/train.py (make_pipeline)",
             say_en="Everything is inside one Pipeline: feature engineering, scaling and one-hot encoding, then the model. Because of that, cross-validation fits the scaler only on the training folds - nothing leaks from the validation data - and the website uses exactly the same steps.",
             say_hy="Ամեն ինչ մեկ Pipeline-ի մեջ է․ հատկանիշների ձևավորում, մասշտաբավորում և one-hot կոդավորում, հետո՝ մոդելը։ Դրա շնորհիվ cross-validation-ի ժամանակ scaler-ը սովորում է միայն ուսուցման մասերի վրա․ ստուգման տվյալներից ոչինչ չի «արտահոսում», իսկ կայքը օգտագործում է ճիշտ նույն քայլերը։",
             code=[snippet("src/features.py", py_def("src/features.py", "make_preprocessor")),
                   snippet(TRAIN, py_def(TRAIN, "make_pipeline"))]),
        dict(id="code-grid", title_en="3 · GridSearchCV: 4 models × 2 feature sets", title_hy="3 · GridSearchCV․ 4 մոդել × 2 հատկանիշների հավաքածու",
             where_en="src/train.py - model_grid(), run_grid_searches() and the choice in main()",
             where_hy="src/train.py - model_grid(), run_grid_searches() և ընտրությունը main()-ում",
             say_en="Four algorithms, each with its own parameter grid. GridSearchCV tries every combination with 5-fold stratified cross-validation, measures F1, precision, recall and ROC AUC, and keeps the best by F1. We run it twice - with duration and without - and that is our leakage comparison. The final model is chosen by cross-validated F1, never by the test set.",
             say_hy="Չորս ալգորիթմ՝ յուրաքանչյուրն իր պարամետրերի ցանցով։ GridSearchCV-ն փորձում է բոլոր համակցությունները 5-ծալ շերտավորված cross-validation-ով, չափում է F1, precision, recall և ROC AUC, և պահում ըստ F1-ի լավագույնը։ Այն աշխատեցնում ենք երկու անգամ՝ duration-ով և առանց, և դա է մեր արտահոսքի համեմատությունը։ Վերջնական մոդելն ընտրվում է cross-validation-ի F1-ով, երբեք՝ թեստային տվյալներով։",
             code=[snippet(TRAIN, py_def(TRAIN, "model_grid")),
                   snippet(TRAIN, py_def(TRAIN, "run_grid_searches")),
                   snippet(TRAIN, between(TRAIN, "# choose final models by CV F1", 'print("final (no duration):"'))]),
        dict(id="code-threshold", title_en="4 · Choosing the threshold (0.41)", title_hy="4 · Շեմի ընտրությունը (0.41)",
             where_en="src/train.py - best_threshold(); the comparison table is scripts/threshold_table.py",
             where_hy="src/train.py - best_threshold(), իսկ համեմատական աղյուսակը՝ scripts/threshold_table.py",
             say_en="Every training customer gets a probability from a model that did not see them (out-of-fold). We try every threshold from 0.20 to 0.80 and keep the one with the best F1: 0.41. The test set is used only once, at the very end.",
             say_hy="Ուսուցման յուրաքանչյուր հաճախորդ ստանում է հավանականություն այնպիսի մոդելից, որը նրան չի տեսել (out-of-fold)։ Փորձում ենք 0.20-ից 0.80 բոլոր շեմերը և պահում լավագույն F1-ով շեմը՝ 0.41։ Թեստային տվյալները օգտագործվում են միայն մեկ անգամ՝ ամենավերջում։",
             code=[snippet(TRAIN, py_def(TRAIN, "best_threshold"))]),
        dict(id="code-web", title_en="5 · The website: one prediction", title_hy="5 · Կայքը․ մեկ կանխատեսում",
             where_en="app/app.py - the Flask server of the local version",
             where_hy="app/app.py - տեղային տարբերակի Flask սերվերը",
             say_en="The website loads the saved Pipeline and calls predict_proba on the form data. At or above the threshold the answer is 'Call'; very likely customers (75% or more) are 'Call first'. If duration is filled in, the after-call model is shown too - only for the leakage demo.",
             say_hy="Կայքը բեռնում է պահպանված Pipeline-ը և ձևաթղթի տվյալների վրա կանչում predict_proba։ Շեմին հավասար կամ բարձր դեպքում պատասխանը «Զանգել» է, իսկ շատ հավանական հաճախորդները (75% և ավելի)՝ «Զանգել առաջինը»։ Եթե duration-ը լրացված է, ցույց է տրվում նաև «զանգից հետո» մոդելը՝ միայն արտահոսքի ցուցադրման համար։",
             code=[snippet("app/app.py", py_def("app/app.py", "priority")),
                   snippet("app/app.py", py_def("app/app.py", "api_predict"))]),
        dict(id="code-browser", title_en="6 · The online version: the model in the browser", title_hy="6 · Առցանց տարբերակը․ մոդելը բրաուզերում",
             where_en="app/static/api-local.js - the trees exported by scripts/export_web_model.py",
             where_hy="app/static/api-local.js - ծառերը արտահանված են scripts/export_web_model.py-ով",
             say_en="The online site has no Python server, so we exported the 300 trees of the Random Forest and walk them in JavaScript. We checked all 11,162 customers: the browser gives the same probabilities as Python.",
             say_hy="Առցանց կայքը Python սերվեր չունի, ուստի Random Forest-ի 300 ծառերը արտահանեցինք և դրանցով անցնում ենք JavaScript-ում։ Ստուգեցինք բոլոր 11,162 հաճախորդների վրա․ բրաուզերը տալիս է նույն հավանականությունները, ինչ Python-ը։",
             code=[snippet("app/static/api-local.js",
                           between("app/static/api-local.js", "function forestProba", "return s / T;", extra=1))]),
    ]


PROJECT_MAP = [
    ("src/features.py", "feature engineering, shared by training, notebooks and website", "հատկանիշների ձևավորում՝ ընդհանուր ուսուցման, նոթբուքերի և կայքի համար"),
    ("src/eda.py", "data analysis and charts 01–10", "տվյալների վերլուծություն և 01–10 գրաֆիկները"),
    ("src/train.py", "Pipelines, GridSearchCV, threshold, charts 11–17, saved models", "Pipeline-ներ, GridSearchCV, շեմ, 11–17 գրաֆիկները, պահպանված մոդելներ"),
    ("scripts/threshold_table.py", "why 0.41: threshold comparison, chart 18", "ինչու 0.41․ շեմերի համեմատություն, գրաֆիկ 18"),
    ("notebooks/01_data_analysis.ipynb · 02_models.ipynb", "the same steps, one by one, with outputs", "նույն քայլերը՝ մեկ առ մեկ, արդյունքներով"),
    ("app/app.py · app/templates/index.html", "this website, local version (Flask)", "այս կայքը, տեղային տարբերակ (Flask)"),
    ("app/static/api-local.js · scripts/build_static_site.py", "online version: the model runs in the browser", "առցանց տարբերակ․ մոդելն աշխատում է բրաուզերում"),
    ("scripts/build_presentation.py", "the PowerPoint presentation", "PowerPoint ներկայացումը"),
]


def page_content():
    figs = {}
    for name, f in FIGURES.items():
        figs[name] = {k: v for k, v in f.items() if k != "code"} | {"name": name, "code": f["code"]()}
    return {"figs": figs, "insight_figs": INSIGHT_FIGS, "model_figs": MODEL_FIGS,
            "thr_info": threshold_block(), "parts": code_parts(), "project_map": PROJECT_MAP,
            "code_css": code_css()}
