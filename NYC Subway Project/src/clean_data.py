"""Clean the three MTA open datasets into tidy tables for the story, the website and Tableau.

Run from anywhere:   python "NYC Subway Project/src/clean_data.py"

Inputs  (data/raw, downloaded from data.ny.gov):
  MTA_Subway_Trains_Delayed__Beginning_2020_*.csv          trains delayed, by month, line, day type and cause
  MTA_Subway_Delay-Causing_Incidents__Beginning_2020_*.csv  incidents that caused those delays, same grain
  MTA_Pulse_Survey__Beginning_2025_*.csv                    monthly rider survey (subway and bus)

Outputs (data/processed, UTF-8 CSV):
  line_cause_month.csv   month, line, day type, cause, trains delayed, incidents  (the two MTA tables joined)
  rider_priorities.csv   subway riders' answers to "what needs to improve?", by month
  rider_satisfaction.csv subway satisfaction and safety scores, by month
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"

SHUTTLES = {"S 42nd": "S (42 St)", "S Fkln": "S (Franklin Av)", "S Rock": "S (Rockaway Park)"}
DAY_TYPE = {1: "Weekday", 2: "Weekend"}


def _one(pattern: str) -> Path:
    files = sorted(RAW.glob(pattern))
    if not files:
        raise FileNotFoundError(f"No file matching {pattern} in {RAW}")
    return files[-1]          # the newest download if there are several


def _number(s: pd.Series) -> pd.Series:
    """'1,234' -> 1234 (the delays column comes as text with thousands separators)."""
    return pd.to_numeric(s.astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce")


def delays_and_incidents() -> pd.DataFrame:
    d = pd.read_csv(_one("MTA_Subway_Trains_Delayed__*.csv"))
    d = d.rename(columns={"reporting_category": "cause"})
    d["trains_delayed"] = _number(d.pop("delays"))

    i = pd.read_csv(_one("MTA_Subway_Delay-Causing_Incidents__*.csv"))
    i.columns = [c.strip().lower().replace(" ", "_") for c in i.columns]
    i = i.rename(columns={"reporting_category": "cause"})
    i["incidents"] = _number(i["incidents"])
    i = i[i.cause.notna()]                   # rows with no category hold 0 incidents

    keys = ["month", "division", "line", "day_type", "cause"]
    for df in (d, i):
        df["month"] = pd.to_datetime(df["month"]).dt.strftime("%Y-%m-%d")
        df["line"] = df["line"].astype(str).str.strip()
        df["division"] = df["division"].str.strip().str.title()
    m = d[keys + ["trains_delayed"]].merge(i[keys + ["incidents"]], on=keys, how="outer")
    m[["trains_delayed", "incidents"]] = m[["trains_delayed", "incidents"]].fillna(0).astype(int)
    m["line_label"] = m["line"].map(SHUTTLES).fillna(m["line"].replace({"JZ": "J/Z"}))
    m["day_type"] = m["day_type"].map(DAY_TYPE)
    m["year"] = m["month"].str[:4].astype(int)
    m["month_num"] = m["month"].str[5:7].astype(int)
    last_delay = d["month"].max()
    last_incident = i["month"].max()
    m["both_reported"] = m["month"] <= min(last_delay, last_incident)   # months where both tables have data
    return m.sort_values(keys).reset_index(drop=True)


def survey() -> tuple[pd.DataFrame, pd.DataFrame]:
    s = pd.read_csv(_one("MTA_Pulse_Survey__*.csv"))
    s = s[s["Mode"] == "Subway"].copy()
    s["month"] = pd.to_datetime(s["Month"]).dt.strftime("%Y-%m-%d")
    s["sample_size"] = _number(s["Sample Size"])
    keep = ["month", "Measure", "Score Grain", "Time Period", "Score Type", "Score", "sample_size"]
    s = s[keep].rename(columns={"Measure": "measure", "Score Grain": "grain", "Time Period": "time_period",
                                "Score Type": "score_type", "Score": "score"})
    pri = s[s.measure == "Improve to Increase Satisfaction"].drop(columns=["measure", "time_period", "score_type"])
    pri = pri.rename(columns={"grain": "improvement", "score": "pct_riders"})
    sat = s[s.measure != "Improve to Increase Satisfaction"]
    return pri.sort_values(["month", "improvement"]), sat.sort_values(["month", "measure", "grain"])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    m = delays_and_incidents()
    m.to_csv(OUT / "line_cause_month.csv", index=False)
    pri, sat = survey()
    pri.to_csv(OUT / "rider_priorities.csv", index=False)
    sat.to_csv(OUT / "rider_satisfaction.csv", index=False)
    print(f"line_cause_month: {len(m):,} rows, {m.month.min()} to {m.month.max()}, {m.line.nunique()} lines, "
          f"{m.trains_delayed.sum():,} trains delayed, {m.incidents.sum():,} incidents")
    print(f"rider_priorities: {pri.month.nunique()} survey months; rider_satisfaction: {len(sat):,} rows")


if __name__ == "__main__":
    main()
