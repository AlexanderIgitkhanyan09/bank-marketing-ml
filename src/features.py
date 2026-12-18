"""Feature engineering shared by training, notebooks and the web app.

Key decisions (see README / presentation):
* pdays = -1 means "never contacted before". It is NOT a missing value, so we
  turn it into an explicit flag `contacted_before` and set pdays to 0 for them.
* "unknown" is kept as its own category by default (for poutcome/contact it
  carries real meaning). The `unknown_strategy="impute"` option replaces
  "unknown" in job/education with the most frequent value - we test both.
* duration is only known AFTER the call (data leakage), so it is used only
  when `use_duration=True` (the "after call" benchmark model).
"""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TARGET = "deposit"
CATEGORICAL = ["job", "marital", "education", "default", "housing", "loan",
               "contact", "month", "poutcome"]
NUMERIC = ["age", "balance_log", "day", "campaign", "pdays", "previous",
           "contacted_before"]
IMPUTABLE_UNKNOWN = ["job", "education"]  # here "unknown" is truly missing info

RAW_INPUT_COLUMNS = ["age", "job", "marital", "education", "default", "balance",
                     "housing", "loan", "contact", "day", "month", "duration",
                     "campaign", "pdays", "previous", "poutcome"]


class BankFeatureEngineer(BaseEstimator, TransformerMixin):
    """Turns raw bank.csv columns into model-ready columns."""

    def __init__(self, use_duration=False, unknown_strategy="keep"):
        self.use_duration = use_duration
        self.unknown_strategy = unknown_strategy

    def fit(self, X, y=None):
        self.modes_ = {}
        for col in IMPUTABLE_UNKNOWN:
            known = X.loc[X[col] != "unknown", col]
            self.modes_[col] = known.mode().iloc[0]
        return self

    def transform(self, X):
        X = X.copy()
        X["contacted_before"] = (X["pdays"] != -1).astype(int)
        X["pdays"] = X["pdays"].where(X["pdays"] != -1, 0)
        # balance has a long tail and negative values -> signed log
        X["balance_log"] = np.sign(X["balance"]) * np.log1p(np.abs(X["balance"]))
        X["campaign"] = X["campaign"].clip(upper=15)
        X["previous"] = X["previous"].clip(upper=15)
        if self.unknown_strategy == "impute":
            for col, mode in self.modes_.items():
                X[col] = X[col].replace("unknown", mode)
        cols = NUMERIC + CATEGORICAL
        if self.use_duration:
            X["duration_log"] = np.log1p(X["duration"])
            cols = cols + ["duration_log"]
        return X[cols]


def make_preprocessor(use_duration=False):
    numeric = NUMERIC + (["duration_log"] if use_duration else [])
    return ColumnTransformer([
        ("num", StandardScaler(), numeric),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL),
    ])


def load_data(path):
    df = pd.read_csv(path)
    y = (df[TARGET] == "yes").astype(int)
    X = df.drop(columns=[TARGET])
    return df, X, y
