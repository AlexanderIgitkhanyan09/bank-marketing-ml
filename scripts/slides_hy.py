"""Armenian slide texts and the two-person speech, used by:  build_presentation.py --hy

HY maps each English slide string to Armenian. Code, column names, model names and metric names
(Precision, Recall, F1, ROC AUC ...) are left out on purpose, so they stay in English.
SPEECH has one entry per slide: [(speaker, text), ...]. It goes into the speaker notes and Speech_HY.md.
"""
A, G = "Ալեքսանդր", "Գևորգ"

HY = {
    # ---- kickers / titles
    "Brainstorm": "Խնդրի քննարկում", "Data analysis": "Տվյալների վերլուծություն",
    "Data cleaning decisions": "Տվյալների մաքրման որոշումներ", "Most important finding": "Ամենակարևոր գտածոն",
    "Modeling": "Մոդելավորում", "Evaluation": "Գնահատում", "Tuning": "Կարգավորում", "Tuning · the threshold": "Կարգավորում · շեմը",
    "Deployment · Flask": "Կիրառում · Flask",
    "Random Forest · without duration · threshold 0.41": "Random Forest · առանց duration-ի · շեմ 0.41",
    "The problem": "Խնդիրը", "Challenges we faced & our solutions": "Դժվարություններ և մեր լուծումները",
    "Used tools": "Օգտագործված գործիքներ", "Data analysis - the dataset": "Տվյալների վերլուծություն․ տվյալների հավաքածուն",
    "Success rate by month": "Հաջողության տոկոսն ըստ ամիսների",
    "Success rate by job and previous outcome": "Ըստ աշխատանքի և նախորդ արդյունքի",
    "pdays = −1 and 'unknown' are not missing values": "pdays = −1 և 'unknown'-ը բացակայող արժեքներ չեն",
    "Correlation matrix": "Կոռելյացիոն մատրից", "Distributions & outlier detection": "Բաշխումներ և արտանետումներ",
    "The duration trap: data leakage": "duration-ի թակարդը․ տվյալների արտահոսք",
    "Our method: Pipeline + GridSearchCV": "Մեր մեթոդը․ Pipeline + GridSearchCV",
    "Decision Tree: changing max_depth": "Decision Tree․ max_depth-ի փոփոխություն",
    "Base models: with vs without duration": "Հիմնական մոդելներ․ duration-ով և առանց",
    "ROC curves on the test set": "ROC կորերը թեստային տվյալների վրա",
    "What did we do to improve our model?": "Ինչպե՞ս բարելավեցինք մոդելը",
    "Why 0.41 (≈ 40%) and not 0.50 or 0.60?": "Ինչո՞ւ 0.41 (≈ 40%), և ոչ թե 0.50 կամ 0.60",
    "Final confusion matrix": "Վերջնական confusion matrix", "What drives the prediction?": "Ի՞նչն է որոշում կանխատեսումը",
    "Business value: who to call first": "Բիզնես արժեք․ ում զանգել առաջինը",
    "User interface: the website": "Ինտերֆեյս․ կայքը", "User interface: call list & model report": "Ինտերֆեյս․ ցուցակ և հաշվետվություն",
    "Conclusions": "Եզրակացություններ", "Bank Marketing · ML final project": "Բանկային մարքեթինգ · ML ավարտական նախագիծ",
    # ---- 1 title
    "MACHINE LEARNING COURSE · FINAL PROJECT": "ՄԵՔԵՆԱՅԱԿԱՆ ՈՒՍՈՒՑՄԱՆ ԴԱՍԸՆԹԱՑ · ԱՎԱՐՏԱԿԱՆ ՆԱԽԱԳԻԾ",
    "Bank Marketing": "Բանկային մարքեթինգ", "Who should the bank call?": "Ո՞ւմ զանգի բանկը",
    "Predicting term-deposit subscriptions from phone-campaign data - and deploying the model as a website.":
        "Կանխատեսում ենք ժամկետային ավանդի բացումը հեռախոսային արշավի տվյալներով և մոդելը դարձնում ենք կայք։",
    "Alexander  ·  Gevorg": "Ալեքսանդր  ·  Գևորգ",
    # ---- 2 problem
    "A bank sells **term deposits** by phone. Calls cost agent time. **Predict which customers will agree**, so the bank calls the right people first and saves time.":
        "Բանկը **ժամկետային ավանդներ** է վաճառում հեռախոսով, և զանգերը ժամանակ են խլում։ **Կանխատեսում ենք, թե որ հաճախորդները կհամաձայնեն**, որպեսզի բանկը նախ զանգի ճիշտ մարդկանց։",
    "Classification": "Classification", "type of task": "խնդրի տեսակ՝ դասակարգում", "rows (customers)": "տող (հաճախորդ)", "columns": "սյունակ",
    "+ precision & recall": "+ precision և recall", "TARGET COLUMN": "ԹԻՐԱԽԱՅԻՆ ՍՅՈՒՆԱԿ",
    "**yes / no** - did the customer open a deposit after the call?": "**yes / no** - արդյո՞ք հաճախորդը զանգից հետո ավանդ բացել է",
    "47% yes · 53% no - almost balanced, no SMOTE needed": "47% yes · 53% no - գրեթե հավասարակշռված, SMOTE պետք չէ",
    # ---- 3 challenges
    "Challenge": "Դժվարություն", "Our solution": "Մեր լուծումը",
    "duration is known only after the call → data leakage": "duration-ը հայտնի է միայն զանգից հետո → տվյալների արտահոսք",
    "Train every model with and without it; deploy only the honest one": "Ամեն մոդել ուսուցանում ենք դրանով և առանց, կիրառում ենք միայն ազնիվը",
    "pdays = −1 means 'never contacted', not missing": "pdays = −1 նշանակում է «երբեք չի զանգվել», ոչ թե բացակայող արժեք",
    "New flag contacted_before + pdays = 0 for those rows": "Նոր դրոշակ contacted_before + pdays = 0 այդ տողերի համար",
    "'unknown' in job, education, contact, poutcome": "'unknown' job, education, contact, poutcome սյունակներում",
    "Keep as its own category (tested vs imputing - keeping wins)": "Պահում ենք որպես կատեգորիա (համեմատեցինք լրացնելու հետ՝ պահելն ավելի լավն է)",
    "Long tails & outliers (balance, campaign, previous)": "Երկար «պոչեր» և արտանետումներ (balance, campaign, previous)",
    "Signed log for balance, cap campaign / previous at 15": "Լոգարիթմ balance-ի համար, campaign / previous ≤ 15",
    "The bank needs a call order, not only yes / no": "Բանկին պետք է զանգերի հերթականություն, ոչ միայն yes / no",
    "Probability ranking + tuned threshold + gains chart": "Դասավորում ըստ հավանականության + կարգավորված շեմ + gains գրաֆիկ",
    # ---- 4 tools
    "Language": "Լեզու", "Data & ML": "Տվյալներ և ML", "Visualisation": "Վիզուալիզացիա", "Work & deploy": "Կիրառում",
    "Flask (website)": "Flask (կայք)",
    "Project layout:  data/ · notebooks/ · src/ (features, eda, train) · models/ · reports/ · app/ (website) · presentation/":
        "Նախագծի կառուցվածքը․  data/ · notebooks/ · src/ (features, eda, train) · models/ · reports/ · app/ (կայք) · presentation/",
    # ---- 5 data
    "Column": "Սյունակ", "Meaning": "Իմաստ", "Type": "Տեսակ", "Age": "Տարիք",
    "Job, marital status, education": "Աշխատանք, ամուսնական կարգավիճակ, կրթություն",
    "Unpaid debt? Housing loan? Personal loan?": "Չվճարված պարտք, հիփոթեք, անձնական վարկ",
    "Account balance": "Հաշվի մնացորդ", "Contact type, day & month of last call": "Կապի տեսակ, վերջին զանգի օր և ամիս",
    "Last call length, sec  ⚠ leakage": "Վերջին զանգի տևողություն, վրկ  ⚠ արտահոսք", "Calls in this campaign": "Զանգեր այս արշավում",
    "Previous campaign data": "Նախորդ արշավի տվյալներ", "Opened a deposit · TARGET": "Բացել է ավանդ · ԹԻՐԱԽ",
    "numeric": "թվային", "categorical": "կատեգորիկ", "cat / num": "կատ. / թվ.", "num / cat": "թվ. / կատ.",
    "missing values (NaN)": "բացակայող արժեք (NaN)", "duplicate rows": "կրկնվող տող",
    "have pdays = −1 (never contacted)": "ունեն pdays = −1 (երբեք չեն զանգվել)",
    "said yes (target almost balanced)": "ասել են yes (թիրախը գրեթե հավասարակշռված է)",
    # ---- 6 month
    "**Mar, Sep, Oct, Dec**: 82–91% say yes, but few calls happen then": "**Մարտ, սեպտ., հոկտ., դեկտ.**՝ 82–91% yes, բայց զանգերը քիչ են",
    "**May**: most calls (2,824) and the lowest rate - **33%**": "**Մայիս**՝ ամենաշատ զանգերը (2,824) և ամենացածր տոկոսը՝ **33%**",
    "Mass calling lowers quality → the bank needs **targeting**": "Զանգվածային զանգերը իջեցնում են որակը → բանկին պետք է **թիրախավորում**",
    # ---- 7 job
    "Students **75%**, retired **66%**, blue-collar **36%**   ·   previous campaign success → **91%** say yes again":
        "Ուսանողներ **75%**, թոշակառուներ **66%**, բանվորներ **36%**   ·   նախորդ արշավը հաջող → **91%**-ը կրկին yes",
    # ---- 8 pdays
    "New feature **contacted_before** = (pdays ≠ −1)": "Նոր հատկանիշ **contacted_before** = (pdays ≠ −1)",
    "pdays = 0 for never-contacted customers": "pdays = 0 երբեք չզանգված հաճախորդների համար",
    "Keep **'unknown'** as its own category": "**'unknown'**-ը պահում ենք որպես առանձին կատեգորիա",
    "Tested: keep F1 **0.694** vs impute F1 0.691 (5-fold CV)": "Ստուգված է․ պահել F1 **0.694**, լրացնել F1 0.691 (5-fold CV)",
    # ---- 9 correlation
    "Most numeric features have **weak** correlation with deposit (|r| < 0.15)": "Թվային հատկանիշների մեծ մասը **թույլ** կապ ունի deposit-ի հետ (|r| < 0.15)",
    "**duration** stands out: **r = 0.45**": "**duration**-ը առանձնանում է՝ **r = 0.45**",
    "pdays ↔ previous: 0.51 - both describe the previous campaign": "pdays ↔ previous՝ 0.51, երկուսն էլ նկարագրում են նախորդ արշավը",
    "→ the signal is mostly in **categorical** columns (month, contact, poutcome)": "→ ազդանշանը հիմնականում **կատեգորիկ** սյունակներում է (month, contact, poutcome)",
    # ---- 10 outliers
    "Long right tails in **balance, campaign, previous, duration** (IQR rule: 5-11% outliers)":
        "Երկար աջ «պոչեր»՝ **balance, campaign, previous, duration** (IQR կանոն՝ 5-11% արտանետում)",
    "We keep these customers (they are real) → **signed log(balance)**, cap **campaign / previous at 15**; tree models are robust anyway":
        "Այս հաճախորդներին պահում ենք (նրանք իրական են) → **signed log(balance)**, **campaign / previous ≤ 15**, իսկ ծառերի մոդելները կայուն են",
    # ---- 11 leakage
    "median call length: yes vs no": "զանգի տևողության մեդիանը՝ yes / no",
    "The call length is known **only after** the call ends": "Զանգի տևողությունը հայտնի է **միայն** զանգից հետո",
    "Using it = using the answer to predict the answer": "Այն օգտագործել = պատասխանով գուշակել պատասխանը",
    "So we build **two** models:": "Ուստի կառուցում ենք **երկու** մոդել․",
    "**with** duration → benchmark": "duration-**ով** → համեմատական", "**without** → honest model": "**առանց** → ազնիվ մոդել",
    "“A model that looks great in the notebook but cannot be used in real life is not a good model.”":
        "«Մոդելը, որը նոթբուքում հիանալի է, բայց իրական կյանքում չի կարող օգտագործվել, լավ մոդել չէ»։",
    # ---- 12 pipeline
    "raw columns": "սկզբնական սյունակներ", "Feature\nengineering": "Հատկանիշների\nձևավորում",
    "contacted_before,\nlog balance, caps": "contacted_before,\nlog balance, սահմաններ", "Model": "Մոդել",
    "Probability": "Հավանա-\nկանություն", "→ threshold\n→ call / not": "→ շեմ\n→ զանգել / ոչ",
    "Train / test split **80 / 20**, stratified (8,929 / 2,233)": "Train / test բաժանում **80 / 20**, stratified (8,929 / 2,233)",
    "**GridSearchCV**, 5-fold stratified CV, refit on **F1**": "**GridSearchCV**, 5-fold stratified CV, ընտրություն ըստ **F1**-ի",
    "Test set used **only once**, at the very end": "Test set-ը օգտագործվում է **միայն մեկ անգամ**՝ վերջում",
    "Same for **both** feature sets: with / without duration": "Նույնը **երկու** հավաքածուի համար՝ duration-ով / առանց",
    "Grid searched": "Փորձված պարամետրեր",
    # ---- 13 tree
    "Validation F1 peaks at **max_depth = 11** (0.634)": "Validation F1-ը առավելագույնն է **max_depth = 11**-ի դեպքում (0.634)",
    "Train F1 keeps rising to **0.92** → **overfitting**": "Train F1-ը աճում է մինչև **0.92** → **overfitting**",
    "Fix: average many trees → **Random Forest**, **Gradient Boosting**": "Լուծում՝ շատ ծառերի միջինացում → **Random Forest**, **Gradient Boosting**",
    # ---- 14 comparison
        "**With duration**: best F1 **0.86**, AUC 0.93 - impressive, but **unusable** before the call":
        "**duration-ով**՝ լավագույն F1 **0.86**, AUC 0.93 - տպավորիչ է, բայց զանգից առաջ **անօգտագործելի**",
    "**Without duration**: best is **Random Forest** (chosen by CV F1) - F1 0.69, AUC 0.79":
        "**Առանց duration-ի**՝ լավագույնը **Random Forest**-ն է (ընտրված CV F1-ով) - F1 0.69, AUC 0.79",
    "Ensembles beat a single tree and logistic regression in both settings": "Անսամբլները երկու դեպքում էլ գերազանցում են մեկ ծառին և logistic regression-ին",
    # ---- 15 ROC
    "AUC with duration (after call)": "AUC duration-ով (զանգից հետո)", "AUC without duration (honest)": "AUC առանց duration-ի (ազնիվ)",
    "AUC = chance the model ranks a random 'yes' customer above a random 'no'": "AUC = հավանականությունը, որ մոդելը պատահական 'yes' հաճախորդին կդասի 'no'-ից վեր",
    "Honest model: **79%** - well above random (50%)": "Ազնիվ մոդել՝ **79%** - պատահականից (50%) զգալիորեն բարձր",
    "That is what the bank needs: a **ranking** of who to call first": "Ահա թե ինչ է պետք բանկին՝ **դասավորում**, թե ում զանգել առաջինը",
    # ---- 16 tuning
    "Hyper-parameters with **GridSearchCV** (5-fold CV)": "Հիպերպարամետրեր՝ **GridSearchCV**-ով (5-fold CV)",
    "Decision threshold **0.50 → 0.41**, chosen on out-of-fold predictions (never on test)": "Շեմ **0.50 → 0.41**, ընտրված out-of-fold կանխատեսումներով (երբեք՝ test-ով)",
    "Why? A missed subscriber costs more than one extra call → favour **recall**": "Ինչու՞։ Բաց թողած բաժանորդն ավելի թանկ է, քան ավելորդ զանգը → կարևոր է **recall**-ը",
    "BEFORE (threshold 0.50)": "ՄԻՆՉԵՎ (շեմ 0.50)", "AFTER (threshold 0.41)": "ՀԵՏՈ (շեմ 0.41)",
    # ---- 17 why 0.41
    "**0.50 is just a default**: it treats a wasted call and a lost subscriber as equally bad": "**0.50-ը պարզապես լռելյայն արժեք է**՝ ավելորդ զանգը և կորցրած բաժանորդը համարում է հավասարապես վատ",
    "We tried **0.20 → 0.80** on out-of-fold predictions (train only): **best F1 = 0.41**": "Փորձեցինք **0.20 → 0.80** out-of-fold կանխատեսումներով (միայն train)՝ **լավագույն F1 = 0.41**",
    "0.41 → 0.50: **113 fewer calls** but **54 deposits lost** per 1,000 customers": "0.41 → 0.50՝ **113 զանգ պակաս**, բայց **54 ավանդ կորցրած** 1,000 հաճախորդից",
    "Threshold = business knob; the ranking of the call list stays the same": "Շեմը բիզնես կարգավորիչ է, ցուցակի հերթականությունը չի փոխվում",
    "PER 1,000 TEST CUSTOMERS": "1,000 ԹԵՍՏԱՅԻՆ ՀԱՃԱԽՈՐԴԻ ՀԱՇՎՈՎ", "Threshold": "Շեմ", "Calls": "Զանգեր",
    "Deposits (yes)": "Ավանդներ (yes)", "Subscribers missed": "Բաց թողած",
    "0.41  (chosen)": "0.41  (ընտրված)", "0.50  (default)": "0.50  (լռելյայն)",
    # ---- 18 confusion
    "Metric": "Չափանիշ", "Test score": "Արդյունք test-ում",
    "Finds **780 of 1058** real subscribers (74%)": "Գտնում է **1058-ից 780** իրական բաժանորդին (74%)",
    "**70%** of 'call' recommendations are real subscribers (base rate 47%)": "«Զանգել» առաջարկների **70%**-ը իրական բաժանորդներ են (բազային մակարդակ 47%)",
    # ---- 19 importance
    "Top drivers: **month**, **contact**, **poutcome**": "Ամենակարևորները՝ **month**, **contact**, **poutcome**",
    "Timing (month, day) and channel (contact) matter more than demographics": "Ժամանակը (month, day) և կապուղին (contact) ավելի կարևոր են, քան դեմոգրաֆիան",
    "Previous success = strongest customer-level signal": "Նախորդ հաջողությունը՝ հաճախորդի ամենաուժեղ ազդանշանը",
    "job, education, default add almost nothing": "job, education, default-ը գրեթե ոչինչ չեն ավելացնում",
    # ---- 20 business
    "of subscribers reached by calling the top 30%": "բաժանորդներից՝ զանգելով ցուցակի առաջին 30%-ին",
    "of subscribers reached by calling the top 50%": "բաժանորդներից՝ զանգելով ցուցակի առաջին 50%-ին",
    "Random calling: 30% of calls → 30% of subscribers": "Պատահական զանգեր՝ 30% զանգ → 30% բաժանորդ",
    "With the model: **1.7×** more subscribers per call in the top 30%": "Մոդելով՝ առաջին 30%-ում **1.7×** ավելի շատ բաժանորդ մեկ զանգի հաշվով",
    # ---- 21-22 website
    "**Score one customer:** fill in what the bank knows before the call → probability, threshold, decision":
        "**Մեկ հաճախորդի գնահատում.** լրացնում ենք այն, ինչ բանկը գիտի մինչև զանգը → հավանականություն, շեմ, որոշում",
    "Optional **duration** field demonstrates the leakage live (after-call model shown separately)":
        "Ոչ պարտադիր **duration** դաշտը ցույց է տալիս արտահոսքը (զանգից հետո մոդելը՝ առանձին)",
    "**Call list:** upload a CSV → customers ranked by probability → download the ranked list":
        "**Զանգերի ցուցակ.** վերբեռնում ենք CSV → հաճախորդները դասավորվում են ըստ հավանականության → ներբեռնում ենք ցուցակը",
    "**Insights & model pages:** every chart with its code and our notes · **English / Հայերեն**":
        "**Վերլուծություն և մոդել.** յուրաքանչյուր գրաֆիկ՝ իր կոդով և մեր բացատրությամբ · **English / Հայերեն**",
    # ---- 23 conclusions
    "**duration** inflates scores (F1 0.86) but it is leakage - the honest model reaches **F1 0.72, AUC 0.79**":
        "**duration**-ը ուռճացնում է արդյունքը (F1 0.86), բայց դա արտահոսք է, ազնիվ մոդելը տալիս է **F1 0.72, AUC 0.79**",
    "Final model: **Random Forest** without duration, threshold 0.41": "Վերջնական մոդել՝ **Random Forest** առանց duration-ի, շեմ 0.41",
    "Calling the top 30% of the ranked list reaches **52%** of subscribers": "Ցուցակի առաջին 30%-ին զանգելով՝ գտնում ենք բաժանորդների **52%**-ը",
    "pdays = −1 and 'unknown' carry meaning - encode them, don't delete": "pdays = −1 և 'unknown'-ը իմաստ ունեն՝ կոդավորել, ոչ թե ջնջել",
    "Strongest signals: month, contact type, previous campaign outcome": "Ամենաուժեղ ազդանշաններ՝ month, contact, poutcome",
    "Deployed as a website: single-customer score + ranked call list": "Կիրառված է որպես կայք՝ մեկ հաճախորդի գնահատում + զանգերի ցուցակ",
    "Next steps": "Հաջորդ քայլերը", "Add economic context (interest rates, season)": "Ավելացնել տնտեսական տվյալներ (տոկոսադրույքներ, սեզոն)",
    "Cost-based threshold: price of a call vs value of a deposit": "Շեմ՝ ըստ զանգի գնի և ավանդի արժեքի",
    "Retrain on every new campaign": "Վերաուսուցանել յուրաքանչյուր նոր արշավից հետո",
    "A/B test: model order vs current order": "A/B թեստ՝ մոդելի հերթականություն ընդդեմ ներկայի",
    # ---- 24 thanks
    "THANK YOU": "ՇՆՈՐՀԱԿԱԼՈՒԹՅՈՒՆ", "Questions?": "Հարցե՞ր",
    "Run the website:  run_website.bat  →  http://127.0.0.1:5000": "Կայքը գործարկել՝  run_website.bat  →  http://127.0.0.1:5000",
    "Code & notebooks:  bank_marketing_ml/": "Կոդ և նոթբուքեր՝  bank_marketing_ml/",
}

# ---- short deck (14 slides, after the teacher's feedback)
HY.update({
    "What the data shows": "Ինչ ցույց տվեցին տվյալները",
    "**May**: most calls (2,824), only **33%** say yes  ·  **Mar, Sep, Oct, Dec**: 82–91%":
        "**Մայիս**՝ ամենաշատ զանգերը (2,824), yes՝ ընդամենը **33%**  ·  **մարտ, սեպտ., հոկտ., դեկտ.**՝ 82–91%",
    "Previous campaign success → **91%** say yes again  ·  students **75%**, retired **66%**":
        "Նախորդ արշավը հաջող → **91%**-ը կրկին yes  ·  ուսանողներ **75%**, թոշակառուներ **66%**",
    "Code 1 · Data preparation": "Կոդ 1 · Տվյալների նախապատրաստում",
    "Code 2 · Pipeline + GridSearchCV": "Կոդ 2 · Pipeline + GridSearchCV",
    "Code 3 · Choosing the threshold 0.41": "Կոդ 3 · Շեմի ընտրություն (0.41)",
    "Code 4 · The website (Flask API)": "Կոդ 4 · Կայքը (Flask API)",
    "Code · src/features.py": "Կոդ · src/features.py", "Code · src/train.py": "Կոդ · src/train.py",
    "Code · app/app.py": "Կոդ · app/app.py",
    "pdays = −1 → new flag **contacted_before**, pdays = 0": "pdays = −1 → նոր դրոշակ **contacted_before**, pdays = 0",
    "**Signed log** for balance (it has negative values)": "**Signed log** balance-ի համար (կան բացասական արժեքներ)",
    "campaign / previous capped at **15**": "campaign / previous ≤ **15**",
    "'unknown' stays a category (impute was only a test)": "'unknown'-ը մնում է կատեգորիա (լրացնելը միայն փորձ էր)",
    "duration is added **only** in the benchmark model": "duration-ը ավելացվում է **միայն** համեմատական մոդելում",
    "One **Pipeline**: features → scaling + one-hot → model": "Մեկ **Pipeline**՝ հատկանիշներ → scaling + one-hot → մոդել",
    "Preprocessing is fitted on training folds only → no leakage": "Նախամշակումը սովորում է միայն train fold-երից → արտահոսք չկա",
    "**GridSearchCV**: 4 models × 2 feature sets, 5-fold CV": "**GridSearchCV**՝ 4 մոդել × 2 հավաքածու, 5-fold CV",
    "Best model chosen by **F1** (refit='f1')": "Լավագույն մոդելը ընտրվում է ըստ **F1**-ի (refit='f1')",
    "Results: with vs without duration": "Արդյունքներ․ duration-ով և առանց",
    "Out-of-fold predictions on **train only** (never on test)": "Out-of-fold կանխատեսումներ **միայն train**-ի վրա (երբեք՝ test)",
    "Try every threshold **0.20 → 0.80**, keep the best **F1** → **0.41**": "Փորձում ենք **0.20 → 0.80** բոլոր շեմերը, ընտրում լավագույն **F1**-ը → **0.41**",
    "Final model on the test set": "Վերջնական մոդելը test set-ի վրա",
    "Loads the trained Pipeline (joblib) once at start": "Գործարկման ժամանակ բեռնում է ուսուցանված Pipeline-ը (joblib)",
    "**/api/predict**: one customer → probability → decision": "**/api/predict**՝ մեկ հաճախորդ → հավանականություն → որոշում",
    "Threshold 0.41 → Call first / Call / Low priority": "Շեմ 0.41 → Զանգել առաջինը / Զանգել / Ցածր առաջնահերթություն",
    "The online version runs the same model in the browser (JavaScript)": "Online տարբերակը նույն մոդելն աշխատեցնում է բրաուզերում (JavaScript)",
})

HY.update({
    "The raw data: bank.csv": "Հում տվյալները՝ bank.csv", "Data · what each column means": "Տվյալներ · ինչ է նշանակում յուրաքանչյուր սյունակ",
    "Values in the data": "Արժեքներ տվյալներում",
    "Client age": "Հաճախորդի տարիքը", "Type of job": "Աշխատանքի տեսակը", "Marital status": "Ամուսնական կարգավիճակ",
    "Education level": "Կրթության մակարդակ", "Has credit in default?": "Ունի՞ չվճարված պարտք",
    "Average yearly balance, €": "Միջին տարեկան մնացորդ, €", "Has a housing loan?": "Ունի՞ հիփոթեք",
    "Has a personal loan?": "Ունի՞ անձնական վարկ", "Contact type of the last call": "Վերջին զանգի կապի տեսակը",
    "Day of the month of the last call": "Վերջին զանգի ամսվա օրը", "Month of the last call": "Վերջին զանգի ամիսը",
    "Calls to this client in this campaign": "Այս արշավում զանգերի թիվը", "Days since the previous campaign call": "Օրեր նախորդ արշավի զանգից",
    "Calls before this campaign": "Զանգեր մինչև այս արշավը", "Outcome of the previous campaign": "Նախորդ արշավի արդյունքը",
    "TARGET: opened a term deposit?": "ԹԻՐԱԽ՝ բացե՞լ է ավանդ", "−1 (never contacted) … 854": "−1 (երբեք չեն զանգել) … 854",
    "yes (47%), no (53%)": "yes (47%), no (53%)", "yes / no": "yes / no", "category": "կատեգորիա",
})

SPEECH = [
    [(A, "Բարև ձեզ։ Ես Ալեքսանդրն եմ, սա Գևորգն է։ Մեր նախագիծը կանխատեսում է, թե բանկի որ հաճախորդները զանգից հետո ավանդ կբացեն, որպեսզի բանկը նախ զանգի ճիշտ մարդկանց։")],
    [(A, "Բանկը ավանդներ է վաճառում հեռախոսով, և ամեն զանգ ժամանակ է։ Սա դասակարգման խնդիր է՝ 11,162 հաճախորդ, թիրախը deposit-ն է՝ yes կամ no։ yes-ը 47% է, այսինքն տվյալները գրեթե հավասարակշռված են։")],
    [(A, "Սա հում տվյալների աղյուսակն է՝ bank.csv, 11,162 տող և 17 սյունակ։ Առաջին սյունակները հաճախորդի մասին են՝ age, job, marital, education։ Հետո ֆինանսականները՝ balance, default, housing, loan։ Հետո վերջին զանգինը՝ contact, day, month, duration, campaign, և նախորդ արշավինը՝ pdays, previous, poutcome։ Վերջին սյունակը deposit-ն է՝ yes կամ no, դա է մեր թիրախը։ duration-ը նշված է՝ դրա մասին հետո։")],
    [(A, "Տվյալներում կար հինգ խնդիր։ Ամենամեծը duration-ն է՝ այն հայտնի է միայն զանգից հետո։ pdays = −1-ը և unknown-ը բացակայող արժեքներ չեն, այլ իմաստ ունեն։ Աղյուսակում յուրաքանչյուր խնդրի կողքին մեր լուծումն է։ Վերլուծությունը կներկայացնի Գևորգը։")],
    [(G, "Մայիսին զանգերն ամենաշատն են, բայց yes-ը ընդամենը 33% է, իսկ մարտին, սեպտեմբերին, հոկտեմբերին և դեկտեմբերին՝ 80%-ից ավելի։ Եթե նախորդ արշավը հաջող է եղել, 91%-ը կրկին համաձայնում է։ Այսինքն՝ կարևոր է ոչ թե շատ զանգել, այլ ճիշտ մարդկանց զանգել։")],
    [(G, "Սա ամենակարևոր գտածոն է։ Հաջող զանգերը շատ ավելի երկար են, բայց տևողությունը հայտնի է միայն զանգից հետո։ Ուստի ամեն մոդել ուսուցանեցինք duration-ով և առանց, և օգտագործում ենք միայն ազնիվը։ Կոդը կներկայացնի Ալեքսանդրը։")],
    [(A, "Սա տվյալների նախապատրաստման կոդն է։ pdays = −1-ից ստեղծում ենք contacted_before դրոշակը, balance-ի համար օգտագործում ենք լոգարիթմ, իսկ campaign-ը և previous-ը սահմանափակում ենք 15-ով։ duration-ը ավելացվում է միայն համեմատական մոդելում։")],
    [(A, "Ամեն ինչ մեկ Pipeline-ի մեջ է՝ հատկանիշներ, մասշտաբավորում, one-hot և մոդել։ GridSearchCV-ն 5-fold cross-validation-ով փորձում է պարամետրերը և ընտրում լավագույնը ըստ F1-ի։ Test set-ը օգտագործում ենք միայն վերջում։")],
    [(A, "duration-ով մոդելները հասնում են 0.86 F1-ի, առանց դրա՝ մոտ 0.69։ Այդ տարբերությունը արտահոսքի չափն է։ Լավագույն ազնիվ մոդելը Random Forest-ն է՝ AUC 0.79։ Շեմի մասին կպատմի Գևորգը։")],
    [(G, "Լռելյայն շեմը 0.50 է, բայց մենք փորձեցինք 0.20-ից 0.80 բոլոր շեմերը միայն ուսուցման տվյալներով, և 0.41-ը տվեց լավագույն F1-ը։ 0.50-ի դեպքում 1,000 հաճախորդից կկորցնեինք 54 ավանդ, 0.60-ի դեպքում՝ 103։ Կորցրած ավանդը ավելի թանկ է, քան մեկ զանգը։")],
    [(G, "Թեստային տվյալների վրա մոդելը գտնում է 1,058 բաժանորդներից 780-ին՝ 74%։ Եթե զանգենք ցուցակի առաջին 30%-ին, կգտնենք բոլոր բաժանորդների 52%-ը, իսկ պատահական զանգելով՝ ընդամենը 30%։")],
    [(G, "Սա կայքի կոդն է։ Flask-ը բեռնում է պահպանված մոդելը, իսկ /api/predict-ը ստանում է մեկ հաճախորդի տվյալները և վերադարձնում հավանականությունը և որոշումը՝ զանգել առաջինը, զանգել կամ ցածր առաջնահերթություն։")],
    [(G, "Ցույց տամ կայքում․ հաճախորդ A՝ 98%, «զանգել առաջինը»։ Կարելի է նաև վերբեռնել CSV և ստանալ դասավորված զանգերի ցուցակ։")],
    [(A, "Եզրակացություն․ duration-ը արտահոսք է, ազնիվ մոդելը տալիս է F1 0.72 և AUC 0.79, և այն արդեն աշխատում է որպես կայք։ Հաջորդ քայլը՝ շեմն ընտրել զանգի և ավանդի իրական արժեքով։")],
    [(A, "Շնորհակալություն ուշադրության համար։"), (G, "Պատրաստ ենք պատասխանել ձեր հարցերին։")],
]

SLIDE_TITLES = ["Ներածություն", "Խնդիրը", "Հում տվյալները", "Դժվարություններ", "Տվյալների վերլուծություն", "duration-ի թակարդը",
                "Կոդ 1 · Տվյալների նախապատրաստում", "Կոդ 2 · Pipeline + GridSearchCV", "Արդյունքներ",
                "Կոդ 3 · Շեմ 0.41", "Վերջնական մոդել", "Կոդ 4 · Կայքը", "Կայքի ցուցադրում",
                "Եզրակացություններ", "Շնորհակալություն"]
