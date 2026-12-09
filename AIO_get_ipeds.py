"""
AIO Project - Step 3: Download IPEDS data for Model 3
=====================================================
Pulls applications, enrollment, and graduation rates for every school in the
project from the Urban Institute's Education Data Portal (a free, public API
that republishes U.S. Department of Education IPEDS data). No downloads by hand.

Input  (same folder as this script):
    AIO_team_crosswalk.csv          <- list of the project's schools (IPEDS IDs)

Output:
    AIO_ipeds.csv                   <- one row per school per IPEDS year
    AIO_ipeds_raw/                  <- raw API downloads, kept for replicability
    AIO_ipeds_log.txt               <- coverage summary and diagnostics

Takes a few minutes. If it stops partway, run it again: years already downloaded
are skipped. Install first (in the terminal):
    /usr/local/bin/python3 -m pip install requests pandas
"""

import os
import time

import pandas as pd
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(HERE, "AIO_ipeds_raw")
BASE = "https://educationdata.urban.org/api/v1/college-university/ipeds"
YEARS = range(2004, 2025)       # the portal's IPEDS data currently runs through 2024
CHECK_UNITID = 155317           # University of Kansas, printed as a spot check

# Each topic: the URL pattern, and which column(s) we want out of it.
# Candidate names are listed in order of preference.
TOPICS = {
    "admissions": {
        "url": BASE + "/admissions-enrollment/{year}/",
        "values": {
            "applications": ["number_applied"],
            "admitted": ["number_admitted"],
            "enrolled_first_year": ["number_enrolled_total", "number_enrolled"],
        },
    },
    # Undergraduate enrollment comes from the full-time-equivalent file: one row per
    # school. (The fall-enrollment headcount file is split by race, sex, and more,
    # which makes it far too slow to download.)
    "fte": {
        "url": BASE + "/enrollment-full-time-equivalent/{year}/undergraduate/",
        "values": {"ug_fte": ["est_fte", "rep_fte", "fte"]},
    },
    "grad_rates": {
        "url": BASE + "/grad-rates/{year}/?race=99&sex=99",
        "values": {
            "grad_rate_150": ["completion_rate_150pct", "grad_rate_150pct", "completion_rate"],
            "grad_cohort": ["cohort_adj_150pct", "cohort_rev", "cohort_size"],
        },
    },
}

# Columns that split one school's numbers into groups. 99 = "total" in the portal.
GROUP_COLS = ["sex", "race", "ftpt", "degree_seeking", "class_level", "subcohort", "age"]

log_lines = []


def log(msg=""):
    print(msg)
    log_lines.append(str(msg))


def get_json(url, tries=4):
    for attempt in range(tries):
        try:
            r = requests.get(url, timeout=60)
            if r.status_code == 200:
                return r.json()
            if r.status_code == 404:
                return None
        except requests.RequestException:
            pass
        time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"Couldn't reach {url} after {tries} tries. Check your internet and run again.")


def fetch_all_pages(url):
    data = get_json(url)
    if data is None:
        return pd.DataFrame()
    frames = [pd.DataFrame(data.get("results", []))]
    total = data.get("count", 0)
    while data.get("next"):
        time.sleep(0.5)
        data = get_json(data["next"])
        frames.append(pd.DataFrame(data.get("results", [])))
        print(f"    page {len(frames)} ({sum(len(f) for f in frames):,} of {total:,} rows)", end="\r")
    return pd.concat(frames, ignore_index=True)


def download_topic(name, spec):
    """Download one topic for all years, caching each year so reruns are fast."""
    os.makedirs(RAW_DIR, exist_ok=True)
    frames = []
    for year in YEARS:
        cache = os.path.join(RAW_DIR, f"{name}_{year}.csv")
        if os.path.exists(cache):
            df = pd.read_csv(cache)
        else:
            url = spec["url"].format(year=year)
            df = fetch_all_pages(url)
            if df.empty and "?" in url:                  # filter not accepted: get everything
                print(f"  {name} {year}: filter not accepted, downloading the full year (slower)")
                df = fetch_all_pages(url.split("?")[0])
            if df.empty:
                print(f"  {name} {year}: no data")
                continue
            df.to_csv(cache, index=False)
        print(f"  {name} {year}: {len(df):,} rows")
        frames.append(df)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def keep_totals(df):
    """Keep only the all-students row for each school (group columns = 99)."""
    for col in GROUP_COLS:
        if col in df.columns and (df[col] == 99).any():
            df = df[df[col] == 99]
    return df


def summarize(name, spec, raw, unitids):
    log(f"\n[{name}] columns from the portal: {', '.join(raw.columns)}")
    df = keep_totals(raw[raw["unitid"].isin(unitids)].copy())

    out = df[["unitid", "year"]].copy()
    for new_name, candidates in spec["values"].items():
        found = next((c for c in candidates if c in df.columns), None)
        if found is None:
            log(f"  ** Couldn't find a column for {new_name} (looked for {candidates}). "
                "Check the column names in AIO_ipeds_log.txt. **")
            continue
        values = pd.to_numeric(df[found], errors="coerce")
        # The portal codes missing values as negative numbers (-1, -2, -3)
        out[new_name] = values.where(values >= 0)
        log(f"  {new_name} <- {found}")

    dups = out.duplicated(["unitid", "year"]).sum()
    if dups:
        log(f"  Note: {dups} school-years still had more than one row; kept the largest value")
        out = out.sort_values(list(out.columns[2:])).drop_duplicates(["unitid", "year"], keep="last")
    return out


def main():
    crosswalk = pd.read_csv(os.path.join(HERE, "AIO_team_crosswalk.csv"))
    unitids = set(crosswalk["unitid"])
    log(f"Downloading IPEDS data for {len(unitids)} schools, years {YEARS.start}-{YEARS.stop - 1}")

    merged = None
    for name, spec in TOPICS.items():
        print(f"\nDownloading {name} ...")
        raw = download_topic(name, spec)
        if raw.empty:
            log(f"\n[{name}] ** nothing downloaded **")
            continue
        table = summarize(name, spec, raw, unitids)
        merged = table if merged is None else merged.merge(table, on=["unitid", "year"], how="outer")

    merged = merged.rename(columns={"year": "ipeds_year"}).sort_values(["unitid", "ipeds_year"])
    if {"admitted", "applications"} <= set(merged.columns):
        merged["admit_rate"] = merged["admitted"] / merged["applications"]
    if {"enrolled_first_year", "admitted"} <= set(merged.columns):
        merged["yield_rate"] = merged["enrolled_first_year"] / merged["admitted"]
    merged.to_csv(os.path.join(HERE, "AIO_ipeds.csv"), index=False)

    log("\nCoverage (schools with data) by IPEDS year:")
    value_cols = [c for c in merged.columns if c not in ("unitid", "ipeds_year")]
    log(merged.groupby("ipeds_year")[value_cols].count().to_string())

    log(f"\nSpot check - University of Kansas (unitid {CHECK_UNITID}):")
    log(merged[merged["unitid"] == CHECK_UNITID].tail(5).to_string(index=False))

    with open(os.path.join(HERE, "AIO_ipeds_log.txt"), "w") as f:
        f.write("\n".join(log_lines))
    print("\nSaved: AIO_ipeds.csv, AIO_ipeds_log.txt, and raw downloads in AIO_ipeds_raw/")


if __name__ == "__main__":
    main()
