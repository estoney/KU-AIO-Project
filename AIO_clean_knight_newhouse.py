"""
AIO Project - Step 1: Clean the Knight-Newhouse data
=====================================================
Input  (same folder as this script):
    Custom_Reporting_Results_Data.xlsx   <- the Knight-Newhouse custom report
    AIO_cpi_u_monthly.csv                <- CPI-U from FRED (optional, see below)

Output:
    AIO_knight_newhouse_clean.csv        <- one row per school per fiscal year
    AIO_dropped_rows.csv                 <- every removed row and the reason
    AIO_cleaning_log.txt                 <- summary of every cleaning decision

CPI file (for inflation adjustment):
    Go to https://fred.stlouisfed.org/series/CPIAUCNS, click "Download" -> "CSV",
    rename the file to AIO_cpi_u_monthly.csv, and put it in this folder.
    Without it, the script still runs but skips the inflation-adjusted columns.

Install (in the terminal):
    /usr/local/bin/python3 -m pip install pandas openpyxl
"""

import glob
import os

import numpy as np
import pandas as pd

# ----------------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
INPUT_FILE = "Custom_Reporting_Results_Data.xlsx"
CPI_FILE = "AIO_cpi_u_monthly.csv"
BASE_FY = 2025            # all real-dollar columns are in FY2025 dollars

NIL_START_FY = 2022       # NIL began July 1, 2021 = start of fiscal year 2022
COVID_FYS = [2020, 2021]  # Knight-Newhouse FAQ flags these years as distorted

# Power conferences, by the fiscal years they counted as Power
#   Big East football was a BCS conference through the 2012 season (FY2013)
#   The Pac-12 collapsed after FY2024 (only Washington State and Oregon State left)
POWER_CONFERENCES = {
    "Southeastern Conference":   (2005, 2100),
    "Big Ten Conference":        (2005, 2100),
    "Big 12 Conference":         (2005, 2100),
    "Atlantic Coast Conference": (2005, 2100),
    "Pacific-12 Conference":     (2005, 2024),
    "Big East Conference":       (2005, 2013),
}

DOLLAR_COLS = [
    "total_expenses", "total_revenues", "subsidies", "recruiting",
    "facilities_debt_equipment", "coaches_comp", "football_spending",
    "academic_spending", "athletics_debt", "annual_debt_service",
    "scholarships_living", "nil_revenue_share",
]

RENAME = {
    "Data": "school",
    "IPEDS ID": "unitid",
    "Year": "fy",
    "NCAA Subdivision": "subdivision",
    "FBS Conference": "fbs_conference",
    "Total Expenses": "total_expenses",
    "Total Revenues": "total_revenues",
    "Total Institutional/Government Support and Student Fees": "subsidies",
    "Recruiting": "recruiting",
    "Facilities, Debt Service, and Equipment": "facilities_debt_equipment",
    "Coaches Compensation": "coaches_comp",
    "Total Football Spending": "football_spending",
    "Total Academic Spending (University-Wide)": "academic_spending",
    "Athletics Related Debt": "athletics_debt",
    "Annual Debt Service, Leases and Rental Fees on Athletic Facilities": "annual_debt_service",
    "Athlete Scholarships and Cost of Living Benefits": "scholarships_living",
    "Institutional NIL Revenue Share": "nil_revenue_share",
    "Total Unduplicated Athletes": "athletes_2025",
}

log_lines = []


def log(msg=""):
    print(msg)
    log_lines.append(msg)


def find_input():
    path = os.path.join(HERE, INPUT_FILE)
    if os.path.exists(path):
        return path
    # Mac sometimes saves it with spaces or a "(1)" on the end
    matches = glob.glob(os.path.join(HERE, "*Custom*Report*.xlsx"))
    if matches:
        return matches[0]
    raise FileNotFoundError(
        f"Couldn't find {INPUT_FILE} in {HERE}. Put the Knight-Newhouse file in this folder."
    )


# ----------------------------------------------------------------------------
# Inflation: fiscal-year CPI (July-June average)
# ----------------------------------------------------------------------------
def load_fiscal_year_cpi():
    path = os.path.join(HERE, CPI_FILE)
    if not os.path.exists(path):
        return None
    cpi = pd.read_csv(path)
    cpi.columns = ["date", "cpi"]                 # FRED: date column, then value
    cpi["date"] = pd.to_datetime(cpi["date"])
    cpi["cpi"] = pd.to_numeric(cpi["cpi"], errors="coerce")  # FRED marks gaps with "."
    cpi = cpi.dropna()
    # July 2024 - June 2025 belongs to FY2025
    cpi["fy"] = cpi["date"].dt.year + (cpi["date"].dt.month >= 7).astype(int)
    fy_cpi = cpi.groupby("fy")["cpi"].agg(["mean", "count"])
    return fy_cpi


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    raw = pd.read_excel(find_input(), sheet_name="Data")
    df = raw.rename(columns=RENAME)
    log(f"Loaded {len(df):,} rows: {df['unitid'].nunique()} schools, FY{df['fy'].min()}-FY{df['fy'].max()}")

    # --- 1. Fill missing subdivision with the school's most recent known value
    #     (5 schools are blank in FY2025)
    n_blank = df["subdivision"].isna().sum()
    df = df.sort_values(["unitid", "fy"])
    df["subdivision"] = df.groupby("unitid")["subdivision"].ffill()
    log(f"Filled {n_blank} blank subdivision values with each school's previous year")

    # --- 2. Drop rows that can't be used, keeping a record of why
    reasons = pd.Series("", index=df.index)
    reasons[df["subdivision"] == "Division II"] = "Division II year (not yet Division I)"
    reasons[(reasons == "") & df["total_expenses"].isna()] = "No financial data reported"
    reasons[(reasons == "") & (df["total_revenues"] <= 0)] = "Total revenue of $0 (data error)"

    dropped = df[reasons != ""].assign(drop_reason=reasons[reasons != ""])
    df = df[reasons == ""].copy()
    log("\nRows dropped:")
    for reason, n in dropped["drop_reason"].value_counts().items():
        log(f"  {n:>4}  {reason}")

    # --- 3. Time indicators
    df["post_nil"] = (df["fy"] >= NIL_START_FY).astype(int)
    df["covid"] = df["fy"].isin(COVID_FYS).astype(int)
    df["football_season"] = df["fy"] - 1            # FY2025 = 2024 football season
    df["basketball_season"] = (df["fy"] - 1).astype(str) + "-" + df["fy"].astype(str).str[-2:]

    # --- 4. Conference tier, using each school's conference IN THAT YEAR
    def is_power(row):
        span = POWER_CONFERENCES.get(row["fbs_conference"])
        return span is not None and span[0] <= row["fy"] <= span[1]

    df["power_conf"] = df.apply(is_power, axis=1).astype(int)
    df["conf_tier"] = np.select(
        [df["power_conf"] == 1,
         df["subdivision"] == "Football Bowl Subdivision",
         df["subdivision"] == "Football Championship Subdivision"],
        ["Power", "Group of 5", "FCS"],
        default="No Football",
    )

    # --- 5. Financial ratios (inflation cancels out, so no adjustment needed)
    df["subsidy_ratio"] = df["subsidies"] / df["total_revenues"]
    df["debt_to_revenue"] = df["athletics_debt"] / df["total_revenues"]

    # --- 6. Figure Sense flags (credibility checks, not removals)
    df["flag_rev_equals_exp"] = (df["total_revenues"] == df["total_expenses"]).astype(int)
    df["flag_zero_debt"] = (df["athletics_debt"] == 0).astype(int)

    # --- 7. Inflation adjustment to FY2025 dollars
    fy_cpi = load_fiscal_year_cpi()
    if fy_cpi is None:
        log(f"\n** {CPI_FILE} not found: skipped inflation adjustment. "
            "Download it from FRED (see top of script) and run again. **")
    else:
        if fy_cpi.loc[BASE_FY, "count"] < 12:
            log(f"\nNote: FY{BASE_FY} CPI averages {int(fy_cpi.loc[BASE_FY, 'count'])} months "
                "(BLS skipped October 2025 during the government shutdown)")
        factor = fy_cpi.loc[BASE_FY, "mean"] / df["fy"].map(fy_cpi["mean"])
        for col in DOLLAR_COLS:
            df[f"{col}_real"] = df[col] * factor
        log(f"Added inflation-adjusted '_real' columns in FY{BASE_FY} dollars "
            "(CPI-U, July-June fiscal-year averages)")

    # --- 8. Save
    df.to_csv(os.path.join(HERE, "AIO_knight_newhouse_clean.csv"), index=False)
    dropped.to_csv(os.path.join(HERE, "AIO_dropped_rows.csv"), index=False)

    log(f"\nClean dataset: {len(df):,} rows, {df['unitid'].nunique()} schools")
    log("\nSchool-years by conference tier:")
    log(df["conf_tier"].value_counts().to_string())
    log("\nPre- vs post-NIL rows:")
    log(df["post_nil"].map({0: "Pre-NIL (FY2005-2021)", 1: "Post-NIL (FY2022-2025)"}).value_counts().to_string())
    log("\nFigure Sense flags:")
    log(f"  Revenue exactly equals expenses: {df['flag_rev_equals_exp'].sum()} rows "
        f"({df['flag_rev_equals_exp'].mean():.1%}) - schools covering the gap with transfers")
    log(f"  Reported $0 athletics debt:      {df['flag_zero_debt'].sum()} rows")
    log("\nKnown gaps (handle in later steps):")
    log("  - Academic spending is blank for FY2023-2025 -> pull from IPEDS if needed")
    log("  - Athlete counts are FY2025 only -> use EADA for earlier years")
    log("  - Scholarships and NIL revenue share are FY2025 only (new NCAA categories)")
    log("  - Pittsburgh and Temple have no FY2025 data (Pennsylvania records exemption)")

    with open(os.path.join(HERE, "AIO_cleaning_log.txt"), "w") as f:
        f.write("\n".join(log_lines))
    print("\nSaved: AIO_knight_newhouse_clean.csv, AIO_dropped_rows.csv, AIO_cleaning_log.txt")


if __name__ == "__main__":
    main()
