"""Exploratory data analysis: summary numbers + figures for the deck and website."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

# Validated palette (dataviz validator: all checks pass, light mode)
BLUE, ORANGE = "#257de0", "#f47230"      # yes / no
VIOLET, AQUA = "#6a4ce2", "#00b894"      # with duration / without duration
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": "#bbbbbb", "axes.labelcolor": TEXT, "axes.titlecolor": TEXT,
    "axes.titlesize": 14, "axes.titleweight": "bold", "axes.labelsize": 11,
    "xtick.color": MUTED, "ytick.color": MUTED, "font.size": 11,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False,
})


def _save(fig, out_dir, name):
    out = Path(out_dir) / f"{name}.png"
    fig.tight_layout()
    fig.savefig(out, dpi=160)
    plt.close(fig)
    return out


def yes_rate(df, col):
    return df.groupby(col)["deposit"].apply(lambda s: (s == "yes").mean())


def _rate_bars(ax, labels, rates, counts, overall, horizontal=False):
    pos = np.arange(len(labels))
    if horizontal:
        ax.barh(pos, rates * 100, color=BLUE, height=0.62, edgecolor="white", linewidth=2)
        ax.set_yticks(pos, labels)
        ax.axvline(overall * 100, color=MUTED, ls="--", lw=1.2)
        ax.text(overall * 100 + 1, -0.9, f"average {overall:.0%}", color=MUTED, fontsize=9)
        for p, r, n in zip(pos, rates, counts):
            ax.text(r * 100 + 1, p, f"{r:.0%}  (n={n})", va="center", fontsize=9, color=TEXT)
        ax.set_xlabel("Customers who opened a deposit, %")
        ax.set_xlim(0, 105)
        ax.set_ylim(-1.3, len(labels) - 0.4)
        ax.grid(axis="y", visible=False)
    else:
        ax.bar(pos, rates * 100, color=BLUE, width=0.62, edgecolor="white", linewidth=2)
        ax.set_xticks(pos, labels)
        ax.axhline(overall * 100, color=MUTED, ls="--", lw=1.2)
        ax.text(-0.45, overall * 100 + 2, f"average {overall:.0%}", color=MUTED,
                fontsize=9, ha="left")
        for p, r in zip(pos, rates):
            ax.text(p, r * 100 + 1.5, f"{r:.0%}", ha="center", fontsize=9, color=TEXT)
        ax.set_ylabel("Opened a deposit, %")
        ax.set_ylim(0, 105)
        ax.grid(axis="x", visible=False)


def summary(df):
    num = df.select_dtypes("number")
    cat = df.select_dtypes(exclude="number")
    unknown_share = {c: float((df[c] == "unknown").mean()) for c in cat.columns
                     if (df[c] == "unknown").any()}
    return {
        "rows": int(len(df)), "columns": int(df.shape[1]),
        "numeric_columns": list(num.columns), "categorical_columns": list(cat.columns),
        "missing_values": int(df.isna().sum().sum()), "duplicates": int(df.duplicated().sum()),
        "yes_rate": float((df.deposit == "yes").mean()),
        "never_contacted_share": float((df.pdays == -1).mean()),
        "unknown_share": unknown_share,
        "rate_by_month": {m: float(r) for m, r in yes_rate(df, "month").reindex(MONTHS).items()},
        "rate_by_poutcome": {k: float(v) for k, v in yes_rate(df, "poutcome").items()},
        "rate_by_job": {k: float(v) for k, v in yes_rate(df, "job").sort_values().items()},
        "median_duration": {k: float(v) for k, v in df.groupby("deposit").duration.median().items()},
    }


def make_figures(df, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    overall = (df.deposit == "yes").mean()
    made = []

    # 1. target balance
    fig, ax = plt.subplots(figsize=(7, 3.2))
    counts = df.deposit.value_counts().reindex(["no", "yes"])
    ax.barh(["no", "yes"], counts.values, color=[ORANGE, BLUE], height=0.55,
            edgecolor="white", linewidth=2)
    for i, v in enumerate(counts.values):
        ax.text(v + 80, i, f"{v:,}  ({v / len(df):.1%})", va="center", color=TEXT)
    ax.set_title("Target 'deposit' is almost balanced")
    ax.set_xlabel("Number of customers")
    ax.set_xlim(0, counts.max() * 1.3)
    ax.grid(axis="y", visible=False)
    made.append(_save(fig, out_dir, "01_target_balance"))

    # 2. rate by month
    r = yes_rate(df, "month").reindex(MONTHS)
    n = df.month.value_counts().reindex(MONTHS)
    fig, ax = plt.subplots(figsize=(9, 4.2))
    _rate_bars(ax, [m.capitalize() for m in MONTHS], r.values, n.values, overall)
    ax.set_title("Success rate by month of the last call")
    for p, cnt in enumerate(n.values):
        ax.text(p, -9, f"n={cnt}", ha="center", fontsize=7.5, color=MUTED)
    ax.set_ylim(-12, 105)
    made.append(_save(fig, out_dir, "02_rate_by_month"))

    # 3. rate by job
    r = yes_rate(df, "job").sort_values()
    n = df.job.value_counts().reindex(r.index)
    fig, ax = plt.subplots(figsize=(9, 5))
    _rate_bars(ax, list(r.index), r.values, n.values, overall, horizontal=True)
    ax.set_title("Success rate by job")
    made.append(_save(fig, out_dir, "03_rate_by_job"))

    # 4. rate by previous campaign outcome
    order = ["success", "other", "failure", "unknown"]
    r = yes_rate(df, "poutcome").reindex(order)
    n = df.poutcome.value_counts().reindex(order)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    _rate_bars(ax, [f"{o}\n(n={c})" for o, c in zip(order, n.values)], r.values, n.values, overall)
    ax.set_title("Success rate by previous campaign outcome")
    made.append(_save(fig, out_dir, "04_rate_by_poutcome"))

    # 5. pdays = -1 -> contacted before?
    flag = np.where(df.pdays == -1, "never contacted\n(pdays = -1)", "contacted before\n(pdays >= 0)")
    r = df.assign(flag=flag).groupby("flag").deposit.apply(lambda s: (s == "yes").mean())
    n = pd.Series(flag).value_counts().reindex(r.index)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    _rate_bars(ax, [f"{k}\nn={c}" for k, c in zip(r.index, n.values)], r.values, n.values, overall)
    ax.set_title("pdays = -1 is a signal, not a missing value")
    made.append(_save(fig, out_dir, "05_pdays_flag"))

    # 6. correlation heatmap (numeric + target)
    num = df.select_dtypes("number").assign(deposit=(df.deposit == "yes").astype(int))
    corr = num.corr()
    cmap = LinearSegmentedColormap.from_list("div", ["#ec4647", "#efefef", "#257de0"])
    fig, ax = plt.subplots(figsize=(7.5, 6.2))
    im = ax.imshow(corr.values, cmap=cmap, vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(corr)), corr.columns)
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, f"{corr.values[i, j]:.2f}", ha="center", va="center", fontsize=8.5, color=TEXT)
    ax.grid(False)
    ax.set_title("Correlation of numeric features with 'deposit'")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    made.append(_save(fig, out_dir, "06_correlation"))

    # 7. distributions
    fig, axes = plt.subplots(2, 3, figsize=(12, 6.2))
    specs = [("age", df.age, 30), ("balance (clipped at 99th pct)", df.balance.clip(upper=df.balance.quantile(.99)), 40),
             ("duration, sec", df.duration, 40), ("campaign (calls this campaign)", df.campaign, 30),
             ("pdays (only contacted before)", df.pdays[df.pdays != -1], 30), ("previous", df.previous.clip(upper=15), 16)]
    for ax, (title, s, bins) in zip(axes.ravel(), specs):
        ax.hist(s, bins=bins, color=BLUE, edgecolor="white", linewidth=1)
        ax.set_title(title, fontsize=11)
        ax.grid(axis="x", visible=False)
    fig.suptitle("Distributions of numeric features", fontweight="bold", fontsize=14)
    made.append(_save(fig, out_dir, "07_distributions"))

    # 8. outliers
    fig, axes = plt.subplots(2, 2, figsize=(8, 6.6))
    for ax, col in zip(axes.ravel(), ["balance", "duration", "campaign", "previous"]):
        ax.boxplot(df[col], vert=True, widths=0.5, patch_artist=True,
                   boxprops=dict(facecolor="#cce3fd", color=BLUE),
                   medianprops=dict(color=TEXT), whiskerprops=dict(color=BLUE),
                   capprops=dict(color=BLUE), flierprops=dict(marker="o", markersize=3,
                                                             markerfacecolor=ORANGE, markeredgecolor="none", alpha=.5))
        q1, q3 = df[col].quantile([.25, .75])
        share = ((df[col] > q3 + 1.5 * (q3 - q1)) | (df[col] < q1 - 1.5 * (q3 - q1))).mean()
        ax.set_title(f"{col}\n{share:.1%} outliers (IQR rule)", fontsize=11)
        ax.set_xticks([])
    fig.suptitle("Outlier detection - long right tails", fontweight="bold", fontsize=14)
    made.append(_save(fig, out_dir, "08_outliers"))

    # 9. duration leakage
    fig, ax = plt.subplots(figsize=(8, 4.2))
    bins = np.linspace(0, 1500, 50)
    ax.hist(df.duration[df.deposit == "no"], bins=bins, color=ORANGE, alpha=.75, label="no", edgecolor="white")
    ax.hist(df.duration[df.deposit == "yes"], bins=bins, color=BLUE, alpha=.75, label="yes", edgecolor="white")
    med = df.groupby("deposit").duration.median()
    ax.axvline(med["no"], color=ORANGE, lw=2, ls="--")
    ax.axvline(med["yes"], color=BLUE, lw=2, ls="--")
    ax.text(med["no"] + 15, ax.get_ylim()[1] * .9, f"median 'no' = {med['no']:.0f}s", color=TEXT, fontsize=9)
    ax.text(med["yes"] + 15, ax.get_ylim()[1] * .78, f"median 'yes' = {med['yes']:.0f}s", color=TEXT, fontsize=9)
    ax.set_xlabel("Duration of the last call, seconds")
    ax.set_ylabel("Customers")
    ax.set_title("duration separates the classes - but it is known only after the call")
    ax.legend(title="deposit")
    ax.grid(axis="x", visible=False)
    made.append(_save(fig, out_dir, "09_duration_leakage"))

    # 10. unknown share
    unk = pd.Series({c: (df[c] == "unknown").mean() for c in df.select_dtypes(exclude="number")
                     if (df[c] == "unknown").any()}).sort_values()
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ax.barh(unk.index, unk.values * 100, color=BLUE, height=.55, edgecolor="white", linewidth=2)
    for i, v in enumerate(unk.values):
        ax.text(v * 100 + 1, i, f"{v:.1%}", va="center", color=TEXT, fontsize=10)
    ax.set_xlabel("Rows with value 'unknown', %")
    ax.set_xlim(0, 100)
    ax.set_title("Where does 'unknown' appear?")
    ax.grid(axis="y", visible=False)
    made.append(_save(fig, out_dir, "10_unknown_share"))
    return made
