"""Forest fires area: charts and headline numbers (Forest Fire Analysis Project).

Source: the cleaned incident file the v1 dashboard used (13,695 fires with complete response times; see the project README,
Data quality). Fiscal years run October to September: fiscal 2023 = Oct 2022 to Sep 2023 (ปีงบประมาณ 2566).
p["lang"] is "en" or "th".
"""
from __future__ import annotations

import plotly.graph_objects as go

from charts_base import base_layout, claim, need
from common import FOREST_TYPES, fires
from i18n import CAUSES_TH, MONTHS_FULL_TH, MONTHS_TH, label, lang_of, province
from palette import ACCENT, BRAND, BRAND_DARK, FADED, YEAR_RAMP

MONTH_ORDER = ["Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep"]
FOREST_TH = {en: th for th, en in FOREST_TYPES.items()}


def _T(lang):
    return lambda en, th: th if lang == "th" else en


def _fy(y, lang, short=False):
    """Fiscal year label: FY2023 / ปีงบ 2566."""
    return f"ปีงบ {int(y) + 543}" if lang == "th" else f"FY{int(y)}"


def _years(df):
    return sorted(int(y) for y in df.fiscal_year.dropna().unique())


def _filter(df, p):
    y = p.get("year", "all")
    return df if y in ("all", "", None) else df[df.fiscal_year == int(y)]


def kpis(lang="en"):
    t = _T(lang)
    df = fires()
    if df.empty:
        return []
    area = df.area_rai.sum()
    return [(f"{len(df):,}", t("forest fires recorded", "ครั้งที่เกิดไฟป่า")),
            (t(f"{area / 1000:,.0f}K rai", f"{area / 1000:,.0f}K ไร่"), t(f"burned (~{area * 0.16 / 1000:,.0f}K ha)", "พื้นที่เสียหาย")),
            (str(df.province.nunique()), t("provinces affected", "จังหวัดที่เกิดไฟป่า")),
            (t(f"{df.minutes.median() / 60:.0f} h", f"{df.minutes.median() / 60:.0f} ชม."), t("median time to put a fire out", "เวลาดับไฟ (ค่ามัธยฐาน)"))]


# ---------------------------------------------------------------- overview
def by_year(p):
    lang = lang_of(p); t = _T(lang)
    df = fires()
    if (e := need(df, "forest fire .xlsx")) is not None:
        return e
    g = df.groupby("fiscal_year").agg(fires=("area_rai", "size"), area=("area_rai", "sum")).reset_index()
    labels = [_fy(y, lang) for y in g.fiscal_year]
    worst, low = g.sort_values("area").iloc[-1], g.sort_values("area").iloc[0]
    fig = go.Figure()
    fig.add_bar(x=labels, y=g.area, name=t("Area burned (rai)", "พื้นที่เสียหาย (ไร่)"), marker_color=[BRAND if a == worst.area else FADED for a in g.area],
                text=[t(f"<b>{a / 1000:,.0f}K rai</b><br>{n:,} fires", f"<b>{a / 1000:,.0f}K ไร่</b><br>{n:,} ครั้ง") for a, n in zip(g.area, g.fires)],
                textposition="outside", cliponaxis=False, textfont=dict(size=14),
                customdata=g.fires, hovertemplate="%{x}<br>%{y:,.0f} rai<br>%{customdata:,} fires<extra></extra>")
    fig.update_yaxes(title=t("Area burned (rai)", "พื้นที่เสียหาย (ไร่)"), range=[0, g.area.max() * 1.3], tickformat="~s")
    ratio = worst.area / low.area
    w, l = _fy(worst.fiscal_year, lang), _fy(low.fiscal_year, lang)
    return base_layout(fig, claim(t(f"{w} was the worst year: {worst.area / 1000:,.0f}K rai burned, {ratio:.1f} times {l}",
                                    f"{w} รุนแรงที่สุด: พื้นที่เสียหาย {worst.area / 1000:,.0f}K ไร่ มากกว่า{l} {ratio:.1f} เท่า"),
                                  t("Area burned and number of fires, by fiscal year", "พื้นที่เสียหายและจำนวนไฟป่า แยกตามปีงบประมาณ")), 400, legend=False)


# ---------------------------------------------------------------- where
def provinces(p):
    lang = lang_of(p); t = _T(lang)
    metric = p.get("metric", "fires")
    df = _filter(fires(), p)
    if (e := need(df, "forest fire .xlsx")) is not None:
        return e
    g = df.groupby("province").agg(fires=("area_rai", "size"), area=("area_rai", "sum")).sort_values(metric, ascending=False)
    top = g.head(15).iloc[::-1]
    share = g[metric].iloc[0] / g[metric].sum() * 100
    fmt = (lambda v: f"{v:,.0f}") if metric == "fires" else (lambda v: f"{v / 1000:,.1f}K")
    names = [province(n, lang) for n in top.index]
    fig = go.Figure(go.Bar(x=top[metric], y=names, orientation="h", marker_color=[BRAND if i == g.index[0] else FADED for i in top.index],
                           text=[fmt(v) for v in top[metric]], textposition="outside", cliponaxis=False, hovertemplate="%{y}<br>%{x:,.0f}<extra></extra>"))
    first = province(g.index[0], lang)
    what = t("of fires", "ของไฟป่าทั้งหมด") if metric == "fires" else t("of the area burned", "ของพื้นที่เสียหายทั้งหมด")
    fig.update_xaxes(title=t("Fires", "จำนวนครั้ง") if metric == "fires" else t("Area burned (rai)", "พื้นที่เสียหาย (ไร่)"), range=[0, top[metric].max() * 1.18])
    return base_layout(fig, claim(t(f"{first} alone accounts for {share:.0f}% {what}", f"{first}จังหวัดเดียวคิดเป็น {share:.0f}% {what}"),
                                  t("Top 15 provinces", "15 จังหวัดแรก")), 520, legend=False)


# ---------------------------------------------------------------- when
def months(p):
    lang = lang_of(p); t = _T(lang)
    df = fires()
    if (e := need(df, "forest fire .xlsx")) is not None:
        return e
    xs = [label(m, MONTHS_TH, lang) for m in MONTH_ORDER]
    g = df.groupby("month").size().reindex(MONTH_ORDER, fill_value=0)
    peak_months = ["Feb", "Mar", "Apr"]
    fig = go.Figure(go.Bar(x=xs, y=g.values, marker_color=[BRAND if m in peak_months else FADED for m in MONTH_ORDER],
                           text=[f"{v:,}" if v >= 100 else "" for v in g.values], textposition="outside", cliponaxis=False,
                           hovertemplate="%{x}<br>%{y:,}<extra></extra>"))
    peak = df[df.month.isin(peak_months)].shape[0] / len(df) * 100
    fig.update_yaxes(title=t("Fires", "จำนวนครั้ง"), tickformat=",d", range=[0, g.max() * 1.18])
    return base_layout(fig, claim(t(f"{peak:.0f}% of fires happen in February to April, the late dry season",
                                    f"{peak:.0f}% ของไฟป่าเกิดช่วงกุมภาพันธ์ถึงเมษายน ซึ่งเป็นปลายฤดูแล้ง"),
                                  t("Fires by month, fiscal years 2021-2023 combined (Oct-Sep)", "จำนวนไฟป่ารายเดือน รวมปีงบประมาณ 2564-2566 (ต.ค.-ก.ย.)")), 400, legend=False)


# ---------------------------------------------------------------- causes
def causes(p):
    lang = lang_of(p); t = _T(lang)
    df = _filter(fires(), p)
    if (e := need(df, "forest fire .xlsx")) is not None:
        return e
    g = df.groupby("cause").agg(fires=("area_rai", "size"), area=("area_rai", "sum"))
    g["fires_pct"] = g.fires / g.fires.sum() * 100
    g["area_pct"] = g.area / g.area.sum() * 100
    g = g.sort_values("fires_pct")
    names = [label(c, CAUSES_TH, lang) for c in g.index]
    fig = go.Figure(go.Bar(y=names, x=g.fires_pct, orientation="h", marker_color=[BRAND if c == g.index[-1] else FADED for c in g.index],
                           text=[f"{v:.1f}%" if v < 1 else f"{v:.0f}%" for v in g.fires_pct], textposition="outside", cliponaxis=False,
                           customdata=g.area_pct, hovertemplate="%{y}<br>" + t("% of fires", "% ของจำนวนครั้ง") + ": %{x:.1f}%<br>"
                           + t("% of area burned", "% ของพื้นที่เสียหาย") + ": %{customdata:.1f}%<extra></extra>"))
    fig.update_xaxes(range=[0, g.fires_pct.max() * 1.15])
    top = g.iloc[-1]
    unk = g.loc["Unknown", "fires_pct"] if "Unknown" in g.index else 0
    fig.update_xaxes(title=t("% of fires", "% ของจำนวนครั้ง"), ticksuffix="%")
    return base_layout(fig, claim(t(f"{top.fires_pct:.0f}% of fires start while people gather forest products; {unk:.0f}% have no known cause",
                                    f"{top.fires_pct:.0f}% ของไฟป่าเกิดจากการเก็บหาของป่า และ {unk:.0f}% ไม่ทราบสาเหตุ"),
                                  t("Share of fires by cause; hover for the share of area burned", "สัดส่วนจำนวนไฟป่าแยกตามสาเหตุ ชี้เมาส์เพื่อดูสัดส่วนพื้นที่เสียหาย")), 460, legend=False)


def forest_types(p):
    lang = lang_of(p); t = _T(lang)
    df = _filter(fires(), p)
    if (e := need(df, "forest fire .xlsx")) is not None:
        return e
    s = dict(sorted({en: df[th].sum() for th, en in FOREST_TYPES.items() if th in df}.items(), key=lambda kv: kv[1]))
    tot = sum(s.values())
    keys, vals = list(s), list(s.values())
    names = [FOREST_TH[k] if lang == "th" else k for k in keys]
    fig = go.Figure(go.Bar(x=vals, y=names, orientation="h", marker_color=[BRAND if v >= sorted(vals)[-2] else FADED for v in vals],
                           text=[f"{v / tot * 100:.0f}%" for v in vals], textposition="outside", cliponaxis=False, hovertemplate="%{y}<br>%{x:,.0f}<extra></extra>"))
    share2 = (vals[-1] + vals[-2]) / tot * 100
    fig.update_xaxes(title=t("Area burned (rai)", "พื้นที่เสียหาย (ไร่)"), range=[0, max(vals) * 1.18])
    return base_layout(fig, claim(t(f"{names[-1]} and {names[-2].lower()} forests make up {share2:.0f}% of the area burned",
                                    f"{names[-1]}และ{names[-2]}คิดเป็น {share2:.0f}% ของพื้นที่เสียหาย"),
                                  t("Area burned by forest type", "พื้นที่เสียหายแยกตามชนิดป่า")), 380, legend=False)


# ---------------------------------------------------------------- response
def response_hist(p):
    lang = lang_of(p); t = _T(lang)
    df = _filter(fires(), p)
    if (e := need(df, "forest fire .xlsx")) is not None:
        return e
    m = df.minutes.dropna()
    fig = go.Figure(go.Histogram(x=m.clip(upper=12 * 60) / 60, xbins=dict(start=0, end=12.01, size=0.5), marker_color=BRAND,
                                 hovertemplate="%{x}<br>%{y:,}<extra></extra>"))
    med = m.median() / 60
    fig.add_vline(x=med, line_dash="dot", line_color=BRAND_DARK, annotation_text=t(f"median {med:.0f} h", f"มัธยฐาน {med:.0f} ชม."), annotation_position="top right")
    within = (m <= 300).mean() * 100
    fig.update_xaxes(title=t("Hours from arrival to fire out (12 h or more shown at 12)", "ชั่วโมงตั้งแต่เข้าดับไฟจนดับสนิท (12 ชม. ขึ้นไปแสดงที่ 12)"))
    fig.update_yaxes(title=t("Fires", "จำนวนครั้ง"))
    return base_layout(fig, claim(t(f"Half of fires are out within {med:.0f} hours of crews arriving; {within:.0f}% within 5 hours",
                                    f"ครึ่งหนึ่งของไฟป่าดับได้ภายใน {med:.0f} ชั่วโมงหลังเจ้าหน้าที่เข้าถึง และ {within:.0f}% ภายใน 5 ชั่วโมง"),
                                  t("Time from starting to fight the fire to putting it out", "เวลาตั้งแต่เริ่มดับไฟจนดับสนิท")), 380, legend=False)


def response_by_month(p):
    lang = lang_of(p); t = _T(lang)
    df = fires()
    if (e := need(df, "forest fire .xlsx")) is not None:
        return e
    g = df.groupby("month").minutes.median().reindex(MONTH_ORDER) / 60
    n = df.groupby("month").size().reindex(MONTH_ORDER, fill_value=0)
    keep = [m for m in MONTH_ORDER if n[m] >= 30]
    peak = g[keep].idxmax()
    fig = go.Figure(go.Bar(x=[label(m, MONTHS_TH, lang) for m in keep], y=g[keep].values, marker_color=[BRAND if m == peak else FADED for m in keep],
                           customdata=n[keep].values, hovertemplate="%{x}: %{y:.1f}<br>n = %{customdata:,}<extra></extra>"))
    fig.update_yaxes(title=t("Median hours to put out", "ค่ามัธยฐานชั่วโมงในการดับไฟ"))
    pk = label(peak, MONTHS_FULL_TH, lang)
    return base_layout(fig, claim(t(f"Fires take longest to put out in {peak} (median {g[peak]:.1f} h)", f"ไฟป่าเดือน{pk}ใช้เวลาดับนานที่สุด (มัธยฐาน {g[peak]:.1f} ชม.)"),
                                  t("Median time by month; months with at least 30 fires", "ค่ามัธยฐานรายเดือน เฉพาะเดือนที่มีไฟป่าอย่างน้อย 30 ครั้ง")), 340, legend=False)


CHARTS = {"by_year": by_year, "provinces": provinces, "months": months, "causes": causes, "forest_types": forest_types,
          "response_hist": response_hist, "response_by_month": response_by_month}
