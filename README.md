# AIO Case Competition: College Athletics Spending in the NIL Era

**University of Kansas School of Business, AIO Case Competition (Fall 2026)**

How have financial investments in Division I athletics influenced financial sustainability, competitive success, and institutional outcomes, and did the start of NIL (name, image, and likeness payments, July 2021) change those relationships?

We combine 21 years of athletic department finances (FY2005–FY2025) for 238 public Division I universities with game results and federal education data, then test three questions:

| Model | Question | Notebook |
|---|---|---|
| **1. Winning** | Does spending buy fewer wins after NIL? | `AIO_Model1_Winning.ipynb` |
| **2. Finances** | Did Power conference finances change differently after NIL? | `AIO_Model2_Finances.ipynb` |
| **3. Institution** | Does athletic spending relate to applications, enrollment, and graduation rates, and did that change after NIL? | `AIO_Model3_Institutional.ipynb` |

**Results and talking points for the report are in [RESULTS.md](RESULTS.md).**

---

## Data sources

| Source | What it provides | How we got it |
|---|---|---|
| [Knight-Newhouse College Athletics Database](https://knightnewhousedata.org/) | Athletic revenues, expenses, subsidies, debt, conference (FY2005–2025) | Custom report export, not included in this repo (see step 2 below) |
| ESPN game results via [sportsdataverse](https://github.com/sportsdataverse/sportsdataverse-py) | Football and men's basketball win-loss records | `AIO_get_game_records.py` → `AIO_team_records.csv` |
| IPEDS via the [Urban Institute Education Data Portal](https://educationdata.urban.org/) | Applications, admissions, first-year enrollment, enrollment (FTE), graduation rates | `AIO_get_ipeds.py` → `AIO_ipeds.csv` |
| [FRED CPI-U (CPIAUCNS)](https://fred.stlouisfed.org/series/CPIAUCNS) | Inflation adjustment to FY2025 dollars | Downloaded as CSV → `AIO_cpi_u_monthly.csv` |

Schools are linked across sources by their **IPEDS ID** (`unitid`). Game results are linked through `AIO_team_crosswalk.csv`, which matches each school to its ESPN team and was checked by hand.

---

## How to run it

### 1. Install (once)
```
/usr/local/bin/python3 -m pip install -r requirements.txt
```
(On Windows, or if your Python lives elsewhere, use `python -m pip install -r requirements.txt`.)

### 2. Rebuild the dataset and charts
The Knight-Newhouse export is not included in this repo. To rebuild from scratch, build a custom report at knightnewhousedata.org (public Division I schools, FY2005 to FY2025) and save it in this folder as Custom_Reporting_Results_Data.xlsx. You can also skip this step: the finished dataset (AIO_final_dataset.csv) is already included, so the notebooks in step 3 run as is.

Make sure `Custom_Reporting_Results_Data.xlsx` and `AIO_cpi_u_monthly.csv` are in the folder, then run:
```
/usr/local/bin/python3 AIO_run_all.py
```
This runs the five data steps in order (about a minute; the IPEDS download only runs if `AIO_ipeds.csv` is missing, and takes several minutes).

### 3. Run the models
Open each notebook in VS Code or Jupyter, choose the Python kernel, and click **Run All**:
`AIO_Model1_Winning.ipynb` → `AIO_Model2_Finances.ipynb` → `AIO_Model3_Institutional.ipynb`

All charts are saved to `AIO_figures/`.

---

## What each file does

### Data pipeline (run in this order; `AIO_run_all.py` does it for you)
| File | Does | Creates |
|---|---|---|
| `AIO_clean_knight_newhouse.py` | Cleans the finance data: drops Division II years and bad rows, adds NIL/COVID indicators and conference tier, computes ratios, adjusts for inflation | `AIO_knight_newhouse_clean.csv`, `AIO_dropped_rows.csv`, `AIO_cleaning_log.txt` |
| `AIO_add_win_pct.py` | Adds football (FBS) and basketball win % by fiscal year | `AIO_panel.csv`, `AIO_win_pct_log.txt` |
| `AIO_get_ipeds.py` | Downloads IPEDS data from the Urban Institute API | `AIO_ipeds.csv`, `AIO_ipeds_log.txt` |
| `AIO_build_final_dataset.py` | Lines IPEDS years up with fiscal years and merges everything | **`AIO_final_dataset.csv`**, `AIO_final_log.txt` |
| `AIO_eda.py` | Exploratory charts | `AIO_figures/AIO_Fig01`–`05`, `AIO_eda_summary.txt` |
| `AIO_run_all.py` | Runs all of the above in order | |
| `AIO_get_game_records.py` | Rebuilds `AIO_team_records.csv` from ESPN data (not needed; included for transparency) | `AIO_team_records.csv` |

### Models
| File | Contents |
|---|---|
| `AIO_Model1_Winning.ipynb` | Model 1A (football) and 1B (basketball) |
| `AIO_Model2_Finances.ipynb` | Model 2A (expenses), 2B (subsidies), 2C (debt) + pre-trend check |
| `AIO_Model3_Institutional.ipynb` | Model 3A (applications), 3B (enrollment), 3C (graduation rate) + Power-only check |

Every notebook follows the same process: Understand the problem & data → Model Specification → Model Estimation → Diagnostic Checking → Modeling Adjustments → Model Assessment (train/test MSE) → Model Deployment.

### Key data files
| File | Contents |
|---|---|
| `AIO_final_dataset.csv` | **The analysis dataset**: one row per school per fiscal year (4,761 rows, 238 schools) |
| `AIO_team_crosswalk.csv` | IPEDS ID ↔ ESPN team, all 240 schools |
| `AIO_team_records.csv` | Season records for every team, 2004–2025 |

---

## Key definitions
- **Fiscal year (FY):** July–June. FY2025 = July 2024–June 2025 = the 2024 football season and the 2024–25 basketball season.
- **Post-NIL:** FY2022 onward (NIL began July 1, 2021). **COVID years:** FY2020–2021.
- **Power:** SEC, Big Ten, Big 12, ACC, Pac-12 (through FY2024), Big East football (through FY2013), using each school's conference *in that year*. **Group of 5:** all other FBS schools.
- **Real dollars:** FY2025 dollars, adjusted with CPI-U averaged over each July–June fiscal year.
- **Subsidy ratio:** (student fees + institutional/government support) ÷ total athletic revenue.

## Naming
Every file and variable starts with `AIO_` / `aio_`.

## Team

Ethan Stonecipher, Santiago Servin, and Colin Sandefur, University of Kansas. 1st place, KU AIO Case Competition (November 2026).

## License

The code is released under the MIT License (see LICENSE). The data comes from the public sources listed above and stays subject to their terms.
