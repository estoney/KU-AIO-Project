"""
AIO Project - Step 4: Build the final dataset for all three models
==================================================================
Input  (same folder as this script):
    AIO_panel.csv            <- from AIO_add_win_pct.py (finances + win percentages)
    AIO_ipeds.csv            <- from AIO_get_ipeds.py (applications, enrollment, grad rates)
    AIO_ipeds_raw/           <- raw graduation-rate files (used to read each cohort's entry year)

Output:
    AIO_final_dataset.csv    <- one row per school per fiscal year, ready for modeling
    AIO_final_log.txt        <- how each source was lined up, and coverage

How IPEDS years line up with fiscal years (FY = July-June):
    Applications / admissions, IPEDS year Y = students entering in fall Y.
        They applied from about November Y-1 to February Y, which is fiscal year Y:
        the same fiscal year as football season Y-1 and basketball season Y-1/Y.
        -> matched to FY Y
    Undergraduate FTE, IPEDS year Y -> matched to FY Y
    Graduation rate, IPEDS year Y = students who entered about six years earlier.
        -> matched to FY Y as the rate the school REPORTED that year, with the
           cohort's entry year kept in grad_cohort_entry_year.
        Note: the latest rates describe students who started before NIL existed,
        so graduation rates cannot yet show an NIL-era effect.

Install (in the terminal):
    /usr/local/bin/python3 -m pip install pandas
"""

import glob
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_GRAD_LAG = 6      # 4-year schools: rate is measured 6 years after entry

log_lines = []


def log(msg=""):
    print(msg)
    log_lines.append(str(msg))


def load(name):
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        hint = {
            "AIO_panel.csv": "Run AIO_add_win_pct.py first.",
            "AIO_ipeds.csv": "Run AIO_get_ipeds.py first.",
        }.get(name, "")
        raise FileNotFoundError(f"Couldn't find {name} in {HERE}. {hint}")
    return pd.read_csv(path)


def grad_cohort_lag():
    """Read how many years separate the reporting year from the cohort's entry year."""
    files = glob.glob(os.path.join(HERE, "AIO_ipeds_raw", "grad_rates_*.csv"))
    if not files:
        log(f"Raw graduation files not found: assuming a {DEFAULT_GRAD_LAG}-year lag")
        return DEFAULT_GRAD_LAG
    raw = pd.read_csv(sorted(files)[-1], usecols=lambda c: c in ("year", "cohort_year"))
    if "cohort_year" not in raw.columns:
        log(f"No cohort_year column: assuming a {DEFAULT_GRAD_LAG}-year lag")
        return DEFAULT_GRAD_LAG
    lag = int((raw["year"] - raw["cohort_year"]).mode().iloc[0])
    log(f"Graduation rates: reporting year minus cohort entry year = {lag} (read from the raw files)")
    return lag


def main():
    panel = load("AIO_panel.csv")
    ipeds = load("AIO_ipeds.csv").rename(columns={"ipeds_year": "fy"})

    lag = grad_cohort_lag()
    ipeds["grad_cohort_entry_year"] = ipeds["fy"] - lag

    # Rename so every IPEDS column is easy to recognize in the final file
    ipeds = ipeds.rename(columns={
        "applications": "ipeds_applications",
        "admitted": "ipeds_admitted",
        "enrolled_first_year": "ipeds_first_year_enrolled",
        "ug_fte": "ipeds_ug_fte",
        "grad_rate_150": "ipeds_grad_rate",
        "grad_cohort": "ipeds_grad_cohort",
        "admit_rate": "ipeds_admit_rate",
        "yield_rate": "ipeds_yield_rate",
    })

    final = panel.merge(ipeds, on=["unitid", "fy"], how="left")
    assert len(final) == len(panel), "Merge created extra rows - check for duplicate school-years"

    # Spending per student, a common scale across schools of different size
    spend_col = "total_expenses_real" if "total_expenses_real" in final.columns else "total_expenses"
    final["athletic_spend_per_fte"] = final[spend_col] / final["ipeds_ug_fte"]

    # Figure Sense flags
    final["flag_grad_rate_extreme"] = (
        (final["ipeds_grad_rate"] < 0.15) | (final["ipeds_grad_rate"] > 0.98)
    ).astype(int)

    final.to_csv(os.path.join(HERE, "AIO_final_dataset.csv"), index=False)

    # --- Coverage report
    log(f"\nFinal dataset: {len(final):,} school-years, {final['unitid'].nunique()} schools, "
        f"{final.shape[1]} columns")
    if spend_col.endswith("_real"):
        log("Spending per student uses inflation-adjusted (FY2025) dollars")
    else:
        log("** Spending per student uses NOMINAL dollars - add the CPI file and rerun steps 1-2 **")

    cols = ["fb_win_pct", "bb_win_pct", "ipeds_applications", "ipeds_ug_fte", "ipeds_grad_rate"]
    log("\nShare of school-years with each variable, by period:")
    period = final["post_nil"].map({0: "Pre-NIL FY2005-21", 1: "Post-NIL FY2022-25"})
    log(final.groupby(period)[cols].apply(lambda g: g.notna().mean()).round(2).T.to_string())

    newest = final.dropna(subset=["ipeds_grad_rate"])["fy"].max()
    log(f"\nNewest graduation rate: FY{newest}, describing students who entered in fall "
        f"{newest - lag} - before NIL began (July 2021).")
    log("Applications and enrollment run through FY2024; FY2025 rows have no IPEDS data yet.")
    log(f"Extreme graduation rates flagged (<15% or >98%): {final['flag_grad_rate_extreme'].sum()} rows")

    with open(os.path.join(HERE, "AIO_final_log.txt"), "w") as f:
        f.write("\n".join(log_lines))
    print("\nSaved: AIO_final_dataset.csv, AIO_final_log.txt")


if __name__ == "__main__":
    main()
