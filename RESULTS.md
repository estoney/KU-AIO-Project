# AIO Results Summary (for writing the report)

Everything the report needs, in one place. Numbers come from the notebooks; chart files are in `AIO_figures/`. The headline numbers use the **75% training set** (the course's validation set approach); the **all-data** refit is reported alongside as a robustness check.

---

## Executive summary (start here)
Using 21 years of finances for 238 public Division I universities, we find that since NIL began in 2021:

1. **Spending buys fewer wins.** Each extra dollar is linked to 16% fewer additional football wins and 23% fewer basketball wins than before NIL.
2. **The richest programs are pulling away.** Power conference schools grew their spending about 5–14% faster than Group of 5 schools, speeding up a gap that was already widening. Their reliance on student fees and debt did not change differently.
3. **Athletic spending is more tied to attracting students, not graduating them.** Higher athletic spending goes with more applications in the NIL era, especially at Power schools, but shows no link to graduation rates.

**Bottom line:** schools are paying more for less on the field, and the main institutional return appears to be visibility with applicants, not academic outcomes.

## How to read the numbers
- **"10% more spending → +2.1 win % points"** compares a school with *itself* in years when it spent more vs. less. It is not a comparison of rich schools with poor schools.
- **Before vs. after NIL:** each model estimates the relationship before July 2021 and how much it **changed** after. The change is the key result.
- **p-value:** below 0.05 = statistically significant (unlikely to be chance). Between 0.05 and 0.10 = "suggestive" or "borderline." Above 0.10 = no evidence of a change.
- **Training vs. all data:** the course method fits models on 75% of the data and tests on the rest. Using all the data gives more precise estimates, so some results are borderline in one and significant in the other. Report both.
- **These are associations, not proof of cause and effect.** Write "is linked to" or "goes with," not "causes."

---

## 1. The problem
College athletics has become an arms race in coaching, facilities, and recruiting. In July 2021, NIL rules let athletes earn money from their name, image, and likeness, followed by direct revenue sharing in 2025. Our question: **did the NIL era change what athletic spending buys, on the field, on the balance sheet, and for the university?**

## 2. Data and processing (judging: "data processing and integration")

| Step | Detail |
|---|---|
| Knight-Newhouse export | 5,040 rows: 240 public D-I schools × 21 fiscal years (FY2005–2025) |
| Removed | 173 Division II years, 105 years with no financial data, 1 year with $0 revenue (New Orleans FY2023, data error) |
| Clean panel | **4,761 school-years, 238 schools** |
| Inflation | All dollars converted to FY2025 dollars with CPI-U, averaged July–June to match fiscal years. October 2025 CPI was never published (federal shutdown), so FY2025 averages 11 months |
| Game results | 20,656 team-seasons from ESPN data. **36 duplicate games found and removed** (e.g., Florida A&M's 2004 season was listed twice) |
| School matching | All 240 schools matched to ESPN teams by hand-checked crosswalk (fuzzy matching alone mismatched e.g. Miami (OH) → Miami (FL)) |
| Coverage | Football win %: 99.6% of FBS school-years. Basketball win %: 100% |
| IPEDS | Applications 223–236 schools/year; enrollment and graduation rates 239–240 schools/year |
| Year alignment | Applications for fall Y are submitted during FY Y, alongside that fiscal year's football season |

**Figure Sense checks worth mentioning (credibility of the evidence):**
- Revenue exactly equals expenses in 11.5% of rows: schools balance the books with university transfers, so "profit" is not meaningful at many schools.
- 1,089 rows report $0 athletics debt; kept, but flagged.
- Graduation rates lag 5 years behind reporting (the FY2023 rate describes students who entered in fall 2018), so **graduation rates cannot yet reflect NIL-era students**.
- Football records for FCS schools are incomplete before 2021 in the source, so football models use FBS only.
- COVID-shortened 2020 seasons (38 football teams played fewer than 8 games) are flagged, not removed.
- Only 18 schools reported any "Institutional NIL Revenue Share" in FY2025 (led by Penn State $18.4M, Oklahoma State $16.0M, Louisville $12.7M); the database does not include third-party (collective) NIL money.

## 3. What the data show (exploratory charts)

| Chart | Finding |
|---|---|
| `AIO_Fig01_spending_by_tier.png` | Median Power school spending: $78.5M (FY2005) → $178.3M (FY2025), real dollars. The Power–Group of 5 gap grew from **$51M → $84M (FY2021) → $128M (FY2025)** |
| `AIO_Fig02_subsidy_reliance.png` | Power schools get **6%** of athletic revenue from student fees/university support; Group of 5 **61%**, FCS 72%, no-football schools 80% |
| `AIO_Fig03_debt_to_revenue.png` | Power schools carry the most debt relative to revenue (0.83× in FY2025); the COVID spike reflects collapsed revenue, not new borrowing |
| `AIO_Fig04_spending_vs_football_wins.png` | Top-spending FBS schools won 59% after NIL vs. 65% before |
| `AIO_Fig05_applications_index.png` | Applications since FY2019: Power **+48%**, others +26–32% |

![Median athletic spending by conference tier](AIO_figures/AIO_Fig01_spending_by_tier.png)

![Share of athletic revenue from subsidies](AIO_figures/AIO_Fig02_subsidy_reliance.png)

## 4. Methods (all three models)

Each model is a multiple linear regression with **school fixed effects** (each school is compared only with itself over time) and **year fixed effects** (absorb anything that affected every school in a year: inflation, COVID, the arrival of NIL). The key term is an **interaction with post-NIL**, which measures how a relationship *changed* after July 2021. Standard errors are clustered by school. Following the course process, each model is checked with residual plots, histograms, probability plots, and Shapiro-Wilk; Box-Cox transformations are used where the residuals call for them (raw expenses and applications showed funnel shapes; Box-Cox λ ≈ 0 → log transformation). Models are fit on a 75/25 train/test split and compared on training vs. test MSE.

## 5. Findings

### Model 1: Spending buys fewer wins after NIL
Effect of **10% more spending** on win %, in percentage points:

| Model | Before NIL | After NIL | Change | p (training / all data) |
|---|---|---|---|---|
| 1A Football (FBS), football spending | +2.54 | +2.14 | −16% | 0.065 / **0.046** |
| 1B Basketball (all D-I), athletic spending | +0.74 | +0.58 | −23% | 0.078 / **0.014** |

- Spending clearly relates to winning (p < 0.01 in all versions), but the payoff per dollar fell after NIL in every version.
- Significant with all data; borderline on the 75% training set (less data). Holds when COVID years are dropped.
- Training vs. test MSE: football 0.031 vs. 0.032; basketball 0.019 vs. 0.021 (no overfitting).
- Charts: `AIO_M1_Fig09_spending_payoff.png` (best chart for the report), `AIO_M1_Fig01`–`08`.

![Win payoff from spending before vs. after NIL](AIO_figures/AIO_M1_Fig09_spending_payoff.png)

### Model 2: Power schools pulled further ahead in spending; subsidies and debt did not change
Power conference vs. Group of 5 schools, before vs. after NIL:

| Model | Did Power schools change differently after NIL? | p |
|---|---|---|
| **2A Total expenses (log)** | **+14.4%** more spending growth than Group of 5 | < 0.001 |
| 2A, allowing for the pre-NIL trend | **+5.1%** | 0.033 |
| 2B Subsidy reliance | No difference (+0.07 points) | 0.96 |
| 2C Debt ÷ revenue | No difference | 0.61 |

- **Important nuance:** the Power spending advantage was already growing in FY2014–2018, then held flat until NIL, then grew each year after: +3% (FY2022), +6%, +7%, **+10% (FY2025)** relative to FY2019 (`AIO_M2_Fig14_yearly_gap.png`). So NIL accelerated a gap that was already widening.
- Raw expenses model showed a funnel shape; Box-Cox λ = 0.008 → log, which fixed it. Training vs. test MSE 0.0137 vs. 0.0140.

![Year-by-year Power spending gap](AIO_figures/AIO_M2_Fig14_yearly_gap.png)

### Model 3: In the NIL era, athletic spending is more tied to attracting students, but not to graduation rates
Effect of **10% more athletic spending (previous year)**:

| Model | Before NIL | After NIL | p for change (training / all data) |
|---|---|---|---|
| **3A Applications** | +2.0% | +2.6% | **0.008 / 0.001** |
| **3B First-year enrollment** | +2.5% | +3.2% | **< 0.001 / < 0.001** |
| 3C Graduation rate | +0.20 pts | +0.20 pts | 0.88 / 0.44 |

**Robustness, Power schools only.** At non-Power schools ~71% of athletic revenue comes from student fees and university support, so more students → more fee money → more spending (enrollment can drive spending). Power schools get only ~5% that way:
- Applications: the post-NIL link is *stronger* at Power schools (change +0.18, p = 0.076, suggestive).
- Enrollment: no NIL-era change at Power schools (p = 0.71) → the all-schools result is likely the student-fee effect.
- Graduation rate: no link to athletic spending at Power schools at all.

Supplement (`AIO_Model3_Students.ipynb`): *winning* had no link to applications before NIL, but after NIL a 25-point better win % goes with ~5–6% more applications.

## 6. Bringing it together
In the NIL era:
1. **Money buys wins less efficiently** (Model 1).
2. **The richest programs are spending even further ahead** of everyone else, extending a trend that predates NIL (Model 2), but their reliance on subsidies and debt did not change differently (Models 2B–2C).
3. **Athletic investment is more closely tied to drawing applicants**, especially at Power schools, with no sign it affects graduation rates (Model 3).

### What it means for decision makers
- **Athletic directors:** budget increases now buy smaller competitive gains. Spending should be justified by specific goals (e.g., a facility tied to recruiting) rather than by the assumption that more money means more wins.
- **University leaders and boards at non-Power schools:** athletics already depends on student fees and university support for 60–80% of revenue, and the spending gap with Power schools is widening. Chasing Power-level spending is a losing race; the case for athletic investment rests more on visibility with applicants than on winning.
- **Students and families:** athletic spending shows no link to graduation rates, so it should not be read as a signal of academic quality.
- **Policymakers and conferences:** the widening spending gap after NIL raises competitive-balance concerns worth monitoring as revenue sharing begins in FY2026.

*(These are framed from our results; the report should present them as implications, not proven causes.)*

## 7. Limitations
- Only 3–4 post-NIL years (FY2022–2025; IPEDS through FY2024).
- Public universities only (private schools such as USC, Notre Dame, and Stanford are exempt from records requests); Pittsburgh and Temple have no FY2025 data.
- The data include only institutional spending, **not third-party NIL money from collectives**, the largest part of NIL.
- Results are associations, not proof of cause and effect (e.g., winning also raises revenue and spending; growing universities may raise athletic spending and enrollment together).
- Graduation rates cannot yet reflect students who enrolled under NIL.
- Knight-Newhouse data are self-reported by institutions.

## 8. Ideas for extending the analysis
- Add third-party NIL collective data (e.g., On3 rankings) to measure NIL resources directly.
- Re-run Model 3C once graduation rates for NIL-era cohorts are released (~2027+).
- Track the FY2026+ revenue-sharing era (House settlement), when schools began paying athletes directly.
- A machine learning check (e.g., XGBoost trained on pre-NIL years, tested on post-NIL years) as an independent test of whether the spending–winning relationship shifted.

---

## Suggested report outline (mapped to the judging criteria)
| Report section | Use from this page | Judging criterion |
|---|---|---|
| 1. Introduction & research questions | §1, Executive summary | Problem design |
| 2. Data & integration | §2 (table + Figure Sense checks) | Data processing and integration |
| 3. What the data show | §3 (Figs 01, 02, 05) | Findings and insights |
| 4. Methods | §4, "How to read the numbers" | Analytics methods |
| 5. Results (one subsection per model) | §5 (tables + charts) | Analytics methods; Findings |
| 6. Implications | §6 incl. "What it means for decision makers" | Findings and insights; Innovation |
| 7. Limitations & next steps | §7, §8 | Generalizability and replicability |
| Appendix | Link to the GitHub repo; README explains how to reproduce everything | Replicability |
