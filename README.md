# Bank Marketing: Who should the bank call?

**ML final project · Team: Alexander, Gevorg**

A bank sells term deposits by phone. We predict which customers will say **yes** (`deposit`), so the
call centre can call the right people first. The project covers data analysis, models, a
presentation and a working website.

| | |
|---|---|
| Task | Binary classification (`deposit` yes / no) |
| Data | [Kaggle: bank-marketing-dataset](https://www.kaggle.com/datasets/janiobachmann/bank-marketing-dataset), `bank.csv`, 11,162 rows × 17 columns |
| Metrics | F1, Precision, Recall, ROC AUC |
| Final model | Random Forest **without `duration`**, threshold 0.41 |

## Results (test set, 2,233 customers never seen in training)

| Model | Features | F1 | Precision | Recall | ROC AUC |
|---|---|---|---|---|---|
| **Random Forest (final)** | before the call (no `duration`), threshold 0.41 | **0.72** | 0.70 | 0.74 | **0.79** |
| Random Forest | before the call, threshold 0.50 | 0.69 | 0.77 | 0.62 | 0.79 |
| Gradient Boosting (benchmark) | after the call (**with `duration`**, leakage) | 0.86 | 0.83 | 0.88 | 0.93 |

* **Business value:** calling the top 30% of customers ranked by the model reaches **52%** of all
  subscribers (random calling reaches 30%). The top 50% reaches 74%.
* All 8 model × feature-set combinations are in `models/metrics.json` and on the website's *Model* page.

## Key decisions

1. **`duration` is data leakage.** A call's length is only known after the call ends. Every model was
   trained with and without it. With it, F1 is 0.86; without it, 0.69–0.72. Only the honest model is deployed.
2. **`pdays = -1` means "never contacted"**, not a missing value. We turn it into the flag
   `contacted_before` and set `pdays = 0` for those rows.
3. **`unknown` is kept as its own category.** For `poutcome` and `contact` it carries meaning. We tested
   imputing `job` and `education` instead, and keeping `unknown` scored slightly higher (CV F1 0.694 vs 0.691).
4. **Outliers are kept** (they are real customers). We use a signed log for `balance` and cap `campaign`
   and `previous` at 15.
5. **Pipeline + GridSearchCV** (5-fold stratified CV, refit on F1) for Logistic Regression, Decision
   Tree, Random Forest and Gradient Boosting. The test set is used only once, at the end.
6. **Threshold tuning** on out-of-fold predictions: 0.50 → 0.41 raises recall from 0.62 to 0.74,
   because missing a future customer costs more than one extra call. Every threshold from 0.20 to 0.80
   was tried and 0.41 has the best F1. Per 1,000 customers, 0.50 makes 113 fewer calls but loses 54
   deposits; 0.60 loses 103 (`scripts/threshold_table.py`, chart 18).

## Project structure

```
bank_marketing_ml/
├── data/
│   ├── bank.csv                  # raw dataset
│   └── sample_customers.csv      # 200 test-set customers to try the "call list" feature
├── notebooks/
│   ├── 01_data_analysis.ipynb    # EDA: rates by month/job/poutcome, pdays, unknown, outliers, leakage
│   └── 02_models.ipynb           # GridSearchCV, max_depth curve, leakage comparison, threshold, final model
├── src/
│   ├── features.py               # feature engineering (shared by training and the website)
│   ├── eda.py                    # EDA figures and summary numbers
│   └── train.py                  # full training pipeline -> models/ + reports/figures/
├── models/
│   ├── final_model.joblib        # deployed model (no duration) + threshold
│   ├── model_with_duration.joblib# after-call benchmark (for the leakage demo)
│   └── metrics.json              # every number used in the slides and the website
├── reports/figures/              # all charts (PNG)
├── reports/screenshots/          # website screenshots used in the slides
├── app/                          # Flask website (app.py, content.py = EN/HY texts + code snippets, templates/, static/)
├── scripts/build_presentation.py # builds the PowerPoint from metrics.json
├── scripts/threshold_table.py    # why 0.41: threshold comparison -> models/threshold_table.json + chart 18
├── scripts/build_static_site.py  # online version (model runs in the browser) -> site/
├── presentation/                 # slides, speech and study notes (see "Presentation" below)
├── requirements.txt
└── run_website.bat               # double-click to start the website
```

## How to run

```powershell
# 1. one-time setup (Python 3.10+)
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. (optional) retrain everything: models, metrics, figures (~3 min)
.venv\Scripts\python.exe -m src.train

# 3. start the website, then open http://127.0.0.1:5000
.venv\Scripts\python.exe app\app.py        # or double-click run_website.bat

# 4. (optional) rebuild the presentation after retraining (add --hy for the Armenian deck + speech)
.venv\Scripts\python.exe scripts\build_presentation.py
.venv\Scripts\python.exe scripts\build_presentation.py --hy
```

## The website

* **Score one customer:** fill in what the bank knows before the call and get the probability,
  threshold and a decision (*Call first / Call / Low priority*). Three real test customers can be
  loaded with one click. The optional *duration* field shows the leaky after-call model side by side.
* **Build a call list:** upload a CSV with the same columns as `bank.csv` (max 5 MB / 50,000 rows).
  Customers come back ranked, and the full list can be downloaded.
  *Use sample* runs it on 200 test customers.
* **Insights** and **Model:** every chart and the full comparison table. Next to each chart: what we
  say about it and a *Show code* button with the exact code (file and line numbers) that draws it.
  The **Why 0.41** block explains the threshold, and the **Code** section shows the main project code.
* **English / Հայերեն:** the button in the top bar switches the whole site (or open `/?lang=hy`).
* Demo links for presenting: `/?demo=likely_yes`, `/?demo=likely_no`, `/?sample=1`, and
  `/?only=model` (shows only one section), `/?code=1` (opens every code box), `/?lang=hy`.

## Presentation

Folder `presentation/` (15 slides, 4 of them code slides):

| File | What it is |
|---|---|
| `Bank_Marketing_ML.pptx` / `.pdf` | English slides |
| `Bank_Marketing_ML_HY.pptx` / `.pdf` | Armenian slides (code and technical names stay English), speech in the speaker notes |
| `Speech_HY.docx` / `.pdf` / `.md` | Short speech for two speakers (Alexander and Gevorg), Armenian |
| `Teacher_Questions_HY.*`, `Teacher_Questions_Short_HY.*` | Study guide: where each code is, hard questions with answers, general ML |
| `Website_HY.*` | How to open the website and how it is connected to the ML model |
| `long_version_24_slides/` | Earlier, longer version of the deck |

Online version of the website (the model runs in the browser): the `site/` folder is a static copy built by
`scripts/build_static_site.py`; open `site/index.html` through any static file server.


## Authors

Alexander Igitkhanyan and Gevorg, ML final project.
