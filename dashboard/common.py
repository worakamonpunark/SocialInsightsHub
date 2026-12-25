"""Shared helpers for the Social Insights Hub dashboard: where the data is, and cached loading.

The dashboard reads the files each project already has. It needs no database:
  * Elderly Care Project/data/processed/*.csv      (made by Elderly Care Project/src/clean_data.py)
  * Forest Fire Analysis Project/data/raw/*.xlsx   (the cleaned incident file the v1 dashboard used)
  * NYC Subway Project/data/processed/*.csv        (made by NYC Subway Project/src/clean_data.py)
  * YouTube Sentiment Project/data/*.csv           (result tables of the TrendLens sentiment analysis)
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ELDERLY_DIR = ROOT / "Elderly Care Project" / "data" / "processed"
FIRE_DIR = ROOT / "Forest Fire Analysis Project" / "data" / "raw"
SUBWAY_DIR = ROOT / "NYC Subway Project" / "data" / "processed"
YOUTUBE_DIR = ROOT / "YouTube Sentiment Project" / "data"
SITE_DIR = ROOT / "site"

_cache: dict[str, tuple[float, pd.DataFrame]] = {}


def _cached(path: Path, reader) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    mtime = path.stat().st_mtime
    hit = _cache.get(str(path))
    if hit and hit[0] == mtime:
        return hit[1].copy()
    df = reader(path)
    _cache[str(path)] = (mtime, df)
    return df.copy()


def elderly(name: str) -> pd.DataFrame:
    """Elderly Care Project/data/processed/<name>.csv; an empty table if it is missing."""
    return _cached(ELDERLY_DIR / f"{name}.csv", lambda p: pd.read_csv(p, encoding="utf-8-sig"))


def subway(name: str) -> pd.DataFrame:
    """NYC Subway Project/data/processed/<name>.csv; an empty table if it is missing."""
    return _cached(SUBWAY_DIR / f"{name}.csv", pd.read_csv)


def youtube(name: str) -> pd.DataFrame:
    """YouTube Sentiment Project/data/<name>.csv; an empty table if it is missing."""
    return _cached(YOUTUBE_DIR / f"{name}.csv", pd.read_csv)


def fires() -> pd.DataFrame:
    """The forest fire incidents (one row per fire), with English helper columns."""
    files = sorted(FIRE_DIR.glob("ข้อมูลทรัพยากร*.xlsx"))
    if not files:
        return pd.DataFrame()
    return _cached(files[0], _read_fires)


MONTHS = {"ตุลาคม": ("Oct", 1), "พฤศจิกายน": ("Nov", 2), "ธันวาคม": ("Dec", 3), "มกราคม": ("Jan", 4), "กุมภาพันธ์": ("Feb", 5),
          "มีนาคม": ("Mar", 6), "เมษายน": ("Apr", 7), "พฤษภาคม": ("May", 8), "พฤษถาคม": ("May", 8), "มิถุนายน": ("Jun", 9), "กรกฎาคม": ("Jul", 10),
          "สิงหาคม": ("Aug", 11), "กันยายน": ("Sep", 12)}          # fiscal year starts in October

CAUSES = {"เก็บหาของป่า": "Gathering forest products", "ไม่ทราบสาเหตุ": "Unknown", "ล่าสัตว์": "Hunting", "เผาไร่": "Burning fields",
          "ความขัดแย้ง (แกล้งจุด,ขัดผลประโยชน์)": "Conflict (arson)", "ความขัดแย้ง (แกล้งจุด)": "Conflict (arson)",
          "เลี้ยงปศุสัตว์": "Grazing livestock", "อุบัติเหตุ,ประมาท,เลินเล่อ": "Accident or carelessness",
          "นักท่องเที่ยวและผู้สัญจร": "Tourists and travellers", "คึกคะนอง ,จุดเล่น": "Started for fun", "คึกคะนอง,จุดเล่น": "Started for fun",
          "ลักลอบทำไม้": "Illegal logging"}

FOREST_TYPES = {"ป่าเต็งรัง": "Dry dipterocarp", "ป่าเบญจพรรณ": "Mixed deciduous", "ป่าสน": "Pine", "ป่าดิบแล้ง": "Dry evergreen",
                "ป่าดิบชื้น": "Moist evergreen", "ป่าพรุ": "Peat swamp", "ป่าเสื่อมโทรม": "Degraded forest",
                "พื้นที่เอกชน": "Private land", "พื้นที่อื่นๆ": "Other land"}


def _read_fires(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path)
    df.columns = df.columns.str.strip()
    df["fiscal_year_be"] = pd.to_numeric(df["ปีงบประมาณ"], errors="coerce").astype("Int64")
    df["fiscal_year"] = df["fiscal_year_be"] - 543
    month = df["เดือน"].astype(str).str.strip()
    df["month"] = month.map(lambda m: MONTHS.get(m, (None, None))[0])
    df["month_order"] = month.map(lambda m: MONTHS.get(m, (None, None))[1])
    df["province"] = df["จังหวัด"].astype(str).str.strip()
    cause = df["สาเหตุการเกิด"].astype(str).str.strip()
    df["cause"] = cause.map(CAUSES).fillna("Other")          # "มาจากสาเหตุอื่นๆ ..." (other, with free-text detail) -> Other
    df["area_rai"] = pd.to_numeric(df["พื้นที่เสียหาย (ไร่)"].astype(str).str.replace(",", ""), errors="coerce").fillna(0)
    df["minutes"] = pd.to_numeric(df.get("เวลาที่ใช้ในการดับไฟ (นาที)"), errors="coerce")
    for th in FOREST_TYPES:
        if th in df:
            df[th] = pd.to_numeric(df[th].astype(str).str.replace(",", ""), errors="coerce").fillna(0)
    return df
