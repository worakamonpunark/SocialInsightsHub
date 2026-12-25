"""
Clean the raw NSO elderly datasets (data/raw/) into bilingual tidy tables
(data/processed/). Every text column comes as an `_en` and a `_th` version,
and every table has both CE (`year`) and Buddhist Era (`year_be`) years.

Outputs
    elderly_total.csv            people aged 60+, by region, all survey years
    elderly_by_age_group.csv     harmonised age bands 60-69 / 70-79 / 80+ (2007+)
    elderly_living_alone.csv     living alone vs. with others, by region
    elderly_living_with.csv      who older people live with (among those not alone)
    elderly_dependency.csv       socially active / homebound / bedridden (2021, 2024)

Translations live in data/labels_th_en.csv. Any Thai label without an English
translation is listed when the script runs.

Usage:  python src/clean_data.py
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
LABELS = pd.read_csv(ROOT / "data" / "labels_th_en.csv")

BE_OFFSET = 543
SOURCE = "National Statistical Office of Thailand (data.go.th)"
THAI = re.compile(r"[\u0E00-\u0E7F]")
MISSING: set[tuple[str, str]] = set()


# ---------------------------------------------------------------- helpers
def lookup(field: str) -> dict[str, str]:
    rows = LABELS[LABELS.field == field]
    return dict(zip(rows.th.str.strip(), rows.en.str.strip()))


def translate(s: pd.Series, field: str) -> pd.Series:
    out = s.map(lookup(field))
    for th in s[out.isna()].dropna().unique():
        MISSING.add((field, th))
    return out.fillna(s)


def read_raw(keyword: str) -> pd.DataFrame:
    files = sorted(RAW.glob(f"*{keyword}*.csv"))
    if not files:
        raise SystemExit(f"No raw file containing '{keyword}' in {RAW}")
    df = pd.read_csv(files[0], encoding="utf-8-sig")
    for col in df.columns:
        if df[col].dtype == object or pd.api.types.is_string_dtype(df[col]):
            df[col] = df[col].astype(str).str.strip()
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    return df


def finish(df: pd.DataFrame, year_col: str = "year") -> pd.DataFrame:
    """Add CE/BE years, bilingual region and unit, source."""
    df = df.copy()
    be = df[year_col].astype(int)
    df["year"], df["year_be"] = be - BE_OFFSET, be
    if "region" in df:
        df["region_th"] = df["region"]
        df["region_en"] = translate(df["region"], "region")
    df["unit_th"], df["unit_en"] = "คน", "persons"
    df["source"] = SOURCE
    return df


def region_totals(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Use area == 'รวม' where it exists. Some region-years (Bangkok before 2021)
    only have municipal / non-municipal rows, so sum those instead."""
    total = df[df.area == "รวม"]
    parts = df[df.area != "รวม"].groupby(keys, as_index=False)["value"].sum()
    have = total[keys].drop_duplicates()
    parts = parts.merge(have, on=keys, how="left", indicator=True)
    parts = parts[parts._merge == "left_only"].drop(columns="_merge")
    return pd.concat([total[keys + ["value"]], parts], ignore_index=True)


# ---------------------------------------------------------------- age groups
# Age bands differ by survey year. These sets do not overlap within a year.
EXCLUSIVE = {
    2545: ["60-64", "65-69", "70-74", "75+"],
    2550: ["60-69", "70-79", "80+"], 2554: ["60-69", "70-79", "80+"],
    2557: ["60-64", "65-69", "70-74", "75-79", "80+"],
    2560: ["60-64", "65-69", "70-74", "75-79", "80+"],
    2564: ["60-64", "65-69", "70-74", "75-79", "80+"],
    2567: ["60-69", "70-79", "80+"],
}
TO_10YR = {"60-64": "60-69", "65-69": "60-69", "70-74": "70-79", "75-79": "70-79",
           "60-69": "60-69", "70-79": "70-79", "80+": "80+"}


def clean_age_groups() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = read_raw("กลุ่มอายุ เพ")
    df = df[df.sex == "รวม"]
    df["band"] = (df.age_group.str.replace(r"\s+", "", regex=True)
                  .str.replace("ปีขึ้นไป", "+").str.replace("ปี", ""))
    df = df[df.apply(lambda r: r.band in EXCLUSIVE.get(r.year, []), axis=1)]
    df = region_totals(df, ["year", "region", "band"])

    total = df.groupby(["year", "region"], as_index=False)["value"].sum()
    total = finish(total)
    total["metric"] = "elderly_population"
    total = total[["year", "year_be", "region_en", "region_th", "metric",
                   "value", "unit_en", "unit_th", "source"]]

    # 2002 (2545) only splits 70+ as 70-74 / 75+, so it can't map to 70-79 / 80+
    bands = df[df.year != 2545].copy()
    bands["age_band"] = bands.band.map(TO_10YR)
    bands = bands.groupby(["year", "region", "age_band"], as_index=False)["value"].sum()
    bands = finish(bands)
    bands["age_band_en"] = bands.age_band
    bands["age_band_th"] = bands.age_band.str.replace("+", " ปีขึ้นไป", regex=False)
    bands.loc[~bands.age_band.str.contains(r"\+"), "age_band_th"] = bands.age_band + " ปี"
    bands = bands[["year", "year_be", "region_en", "region_th", "age_band_en",
                   "age_band_th", "value", "unit_en", "unit_th", "source"]]
    return total, bands


# ---------------------------------------------------------------- living alone
def clean_living_alone() -> pd.DataFrame:
    df = read_raw("ลักษณะการอยู่อาศัย")
    df = df[df.type_of_con_mat != "รวม"]
    df = region_totals(df, ["year", "region", "type_of_con_mat"])
    df = finish(df)
    df["household_type_th"] = df.type_of_con_mat
    df["household_type_en"] = translate(df.type_of_con_mat, "household_type")
    df["share_pct"] = (df.value / df.groupby(["year", "region"]).value.transform("sum")
                       * 100).round(2)
    return df[["year", "year_be", "region_en", "region_th", "household_type_en",
               "household_type_th", "value", "share_pct", "unit_en", "unit_th", "source"]]


# ---------------------------------------------------------------- living with
def normalise_living_with(th: str) -> str:
    """Fix spelling variants: 'คู่สมรส และ บุตร' / 'คู่สมรส และบุตร', and the
    short form 'ไม่ใช่ญาติ' for 'บุคคลอื่นที่ไม่ใช่ญาติ'."""
    s = re.sub(r"\s+", " ", th).strip()
    s = re.sub(r"และ\s+", "และ", s)
    s = re.sub(r"(?<!บุคคลอื่นที่)ไม่ใช่ญาติ", "บุคคลอื่นที่ไม่ใช่ญาติ", s)
    return s


def living_with_en(th: str) -> str:
    exact, parts = lookup("living_with"), lookup("living_with_part")
    if th in exact:
        return exact[th]
    found, rest = [], th
    for p in sorted(parts, key=len, reverse=True):
        if p in rest:
            found.append((th.find(p), parts[p]))
            rest = rest.replace(p, " ")
    if not found or THAI.search(re.sub(r"\s|และ", "", rest)):
        MISSING.add(("living_with", th))
        return th
    words = [w for _, w in sorted(found)]
    text = words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]
    return text[0].upper() + text[1:]


def living_with_group(th: str) -> str:
    if th == "ไม่ทราบ":
        return "unknown"
    if th == "คู่สมรส":
        return "spouse_only"
    if "คู่สมรส" in th and "บุตร" in th:
        return "spouse_children"
    if "บุตร" in th:
        return "children"
    if "คู่สมรส" in th:
        return "spouse_others"
    return "other"


def clean_living_with() -> pd.DataFrame:
    df = read_raw("บุคคลที่ผู้สูงอายุอยู่ด้วย")
    df = df[df.person_res_eld != "รวม"]  # drop subtotal rows
    df["category_th"] = df.person_res_eld.map(normalise_living_with)
    df = df.groupby(["year", "region", "category_th"], as_index=False)["value"].sum()
    df = finish(df)
    df["category_en"] = df.category_th.map(living_with_en)
    grp = df.category_th.map(living_with_group)
    df["group_en"] = grp.map(lookup("living_with_group"))
    df["group_th"] = grp.map(lookup("living_with_group_th"))
    df["share_pct"] = (df.value / df.groupby(["year", "region"]).value.transform("sum")
                       * 100).round(2)
    return df[["year", "year_be", "region_en", "region_th", "group_en", "group_th",
               "category_en", "category_th", "value", "share_pct",
               "unit_en", "unit_th", "source"]]


# ---------------------------------------------------------------- dependency
def clean_dependency() -> pd.DataFrame:
    df = read_raw("ประเภทผู้สูงอายุ")
    df = finish(df)
    df["sex_th"], df["sex_en"] = df.sex, translate(df.sex, "sex")
    band = df.age_group.str.replace(r"\s+", "", regex=True)
    df["age_band_th"] = band.str.replace("ปีขึ้นไป", " ปีขึ้นไป").str.replace(
        r"(\d)ปี$", r"\1 ปี", regex=True)
    df["age_band_en"] = (band.str.replace("ปีขึ้นไป", "+").str.replace("ปี", "")
                         .replace({"รวม": "All 60+"}))
    df["dependency_th"] = df.type_older_persons
    df["dependency_en"] = translate(df.type_older_persons, "dependency")
    return df[["year", "year_be", "sex_en", "sex_th", "age_band_en", "age_band_th",
               "dependency_en", "dependency_th", "value", "unit_en", "unit_th", "source"]]


# ---------------------------------------------------------------- main
def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    total, bands = clean_age_groups()
    tables = {
        "elderly_total.csv": total,
        "elderly_by_age_group.csv": bands,
        "elderly_living_alone.csv": clean_living_alone(),
        "elderly_living_with.csv": clean_living_with(),
        "elderly_dependency.csv": clean_dependency(),
    }
    for name, df in tables.items():
        df.sort_values([c for c in ("year", "region_en") if c in df]).to_csv(
            OUT / name, index=False, encoding="utf-8-sig")  # BOM: Thai opens fine in Excel
        print(f"{name:28s} {len(df):5,} rows  {df.year.min()}–{df.year.max()}")

    # sanity check: regions add up to the national total
    reg = total[total.region_en != "Whole Kingdom"].groupby("year").value.sum()
    nat = total[total.region_en == "Whole Kingdom"].set_index("year").value
    gap = (reg - nat).abs().max()
    print(f"\nRegions vs. national total, max gap: {gap:,.0f} people")

    if MISSING:
        print("\n⚠ No English label yet (kept in Thai) — add to data/labels_th_en.csv:")
        for field, th in sorted(MISSING):
            print(f"  {field},{th},")


if __name__ == "__main__":
    main()
