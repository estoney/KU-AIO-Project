"""
AIO Project - Rebuild the full dataset and exploratory charts in one step
=========================================================================
Runs the data scripts in the correct order. Each step only reads files the
step before it created, so the order matters.

Before running, this folder needs:
    Custom_Reporting_Results_Data.xlsx   <- Knight-Newhouse custom report
    AIO_cpi_u_monthly.csv                <- CPI-U from FRED (CPIAUCNS, CSV)
    AIO_team_records.csv                 <- game records (in the repo)
    AIO_team_crosswalk.csv               <- school-to-team links (in the repo)

The IPEDS download (AIO_get_ipeds.py) only runs if AIO_ipeds.csv is missing,
because it takes several minutes.

After this finishes, open the three model notebooks and click Run All.

Install everything first (in the terminal):
    /usr/local/bin/python3 -m pip install -r requirements.txt
"""

import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

STEPS = [
    ("Step 1: clean Knight-Newhouse finances", "AIO_clean_knight_newhouse.py"),
    ("Step 2: add football and basketball win %", "AIO_add_win_pct.py"),
    ("Step 3: download IPEDS (only if needed)", "AIO_get_ipeds.py"),
    ("Step 4: build the final dataset", "AIO_build_final_dataset.py"),
    ("Step 5: exploratory charts", "AIO_eda.py"),
]


def check_inputs():
    problems = []
    if not glob.glob(os.path.join(HERE, "*Custom*Report*.xlsx")):
        problems.append("Knight-Newhouse file (Custom_Reporting_Results_Data.xlsx) is missing")
    if not os.path.exists(os.path.join(HERE, "AIO_cpi_u_monthly.csv")):
        problems.append("AIO_cpi_u_monthly.csv is missing (download CPIAUCNS as CSV from FRED)")
    for name in ["AIO_team_records.csv", "AIO_team_crosswalk.csv"]:
        if not os.path.exists(os.path.join(HERE, name)):
            problems.append(f"{name} is missing")
    if problems:
        print("Can't start yet:")
        for p in problems:
            print("  -", p)
        sys.exit(1)


def main():
    check_inputs()
    for label, script in STEPS:
        if script == "AIO_get_ipeds.py" and os.path.exists(os.path.join(HERE, "AIO_ipeds.csv")):
            print(f"\n{label}: skipped (AIO_ipeds.csv already exists)")
            continue
        print(f"\n{'=' * 60}\n{label}\n{'=' * 60}")
        result = subprocess.run([sys.executable, os.path.join(HERE, script)], cwd=HERE)
        if result.returncode != 0:
            print(f"\n** {script} stopped with an error. Fix it, then run this file again. **")
            sys.exit(1)
    print("\nAll steps finished. Next: open the model notebooks and click Run All.")


if __name__ == "__main__":
    main()
