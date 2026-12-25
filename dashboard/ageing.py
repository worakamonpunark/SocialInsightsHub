"""Ageing society area: charts, headline numbers and the forecast (Elderly Care Project).

Every chart is a function of the filter values (p) that returns a plotly figure; p["lang"] is "en" or "th".
Titles are claims built from the numbers, so they follow the data when it is updated.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from charts_base import base_layout, claim, empty, end_labels, need
from common import elderly
from i18n import AGE_BANDS, DEPENDENCY, MODELS_TH, REGIONS as REGIONS_TH, SEX, label, lang_of, year
from palette import ACCENT, AGE_COLORS, BRAND, BRAND_DARK, FADED, INK, MUTED, REGION_COLORS

NAT = "Whole Kingdom"
REGIONS = ["Bangkok", "Central (excl. Bangkok)", "North", "Northeast", "South"]
GROUPS = ["Spouse only", "Spouse and children (± others)", "Children without spouse (± others)",
          "Spouse and relatives/non-relatives", "Relatives or non-relatives only"]
GROUP_COLORS = {g: (BRAND if g == "Spouse only" else FADED) for g in GROUPS}
GROUP_SHORT = {"Spouse only": ("Spouse only", "คู่สมรสเท่านั้น"), "Spouse and children (± others)": ("Spouse + children", "คู่สมรสและบุตร"),
               "Children without spouse (± others)": ("Children, no spouse", "บุตร ไม่มีคู่สมรส"),
               "Spouse and relatives/non-relatives": ("Spouse + relatives", "คู่สมรสและญาติ"),
               "Relatives or non-relatives only": ("Relatives or others only", "ญาติหรือคนอื่นเท่านั้น")}
GRAY_LINE = "#9aa3ae"      # context lines: visible but quiet


def _T(lang):
    return lambda en, th: th if lang == "th" else en


def _years(values, lang):
    return [year(v, lang) for v in values]


def _region(name, lang):
    return label(name, REGIONS_TH, lang)


# ---------------------------------------------------------------- headline numbers
def kpis(lang="en") -> list[tuple[str, str]]:
    t = _T(lang)
    total, alone, dep = elderly("elderly_total"), elderly("elderly_living_alone"), elderly("elderly_dependency")
    if total.empty:
        return []
    nat = total[total.region_en == NAT].set_index("year").value
    a = alone[(alone.region_en == NAT) & (alone.household_type_en == "Living alone")].set_index("year")
    d = dep[(dep.sex_en == "Total") & (dep.age_band_en != "All 60+") & dep.dependency_en.isin(["Homebound", "Bedridden"])]
    d = d[d.year == d.year.max()]
    y0, y1, yd = year(nat.index[0], lang), year(nat.index[-1], lang), year(d.year.max(), lang)
    return [(f"{nat.iloc[-1] / 1e6:.1f}M", t(f"people aged 60+ in {y1}", f"ผู้สูงอายุ 60 ปีขึ้นไป ปี {y1}")),
            (f"+{(nat.iloc[-1] / nat.iloc[0] - 1) * 100:.0f}%", t(f"since {y0}", f"เทียบกับปี {y0}")),
            (f"{a.share_pct.iloc[-1]:.1f}%", t(f"live alone ({a.value.iloc[-1] / 1e6:.1f}M people)", f"อยู่คนเดียว ({a.value.iloc[-1] / 1e6:.1f} ล้านคน)")),
            (f"{d.value.sum() / 1000:.0f}K", t(f"homebound or bedridden ({yd})", f"ติดบ้านหรือติดเตียง (ปี {yd})"))]


# ---------------------------------------------------------------- growth
def growth(p):
    lang = lang_of(p); t = _T(lang)
    df = elderly("elderly_by_age_group")
    if (e := need(df, "elderly_by_age_group.csv")) is not None:
        return e
    piv = df[df.region_en == NAT].pivot_table(index="year", columns="age_band_en", values="value")
    xs = _years(piv.index, lang)
    fig = go.Figure()
    for band in ["60-69", "70-79", "80+"]:
        name = label(band, AGE_BANDS, lang)
        fig.add_scatter(x=xs, y=piv[band], name=name, stackgroup="one", mode="lines", line=dict(width=1, color=AGE_COLORS[band]),
                        fillcolor=AGE_COLORS[band], hovertemplate=name + "<br>%{x}: %{y:,.0f}<extra></extra>")
    tot = piv.sum(axis=1)
    a, b = tot.iloc[0] / 1e6, tot.iloc[-1] / 1e6
    cum, pts = 0, []
    for band in ["60-69", "70-79", "80+"]:
        v = piv[band].iloc[-1]
        pts.append(dict(x=xs[-1], y=cum + v / 2, text=f"{label(band, AGE_BANDS, lang)} · {v / 1e6:.1f}M", color=AGE_COLORS[band] if band != "60-69" else "#3d8f97"))
        cum += v
    end_labels(fig, pts, right=130)
    for x, v in [(xs[0], a), (xs[-1], b)]:
        fig.add_annotation(x=x, y=v * 1e6, text=f"<b>{v:.1f}M</b>", showarrow=False, yshift=12, font=dict(size=14, color=INK))
    title = claim(t(f"Thailand's 60+ population doubled in under two decades: {a:.1f}M in {xs[0]} to {b:.1f}M in {xs[-1]}",
                    f"ผู้สูงอายุไทยเพิ่มขึ้นเท่าตัวในเวลาไม่ถึง 20 ปี: จาก {a:.1f} ล้านคนในปี {xs[0]} เป็น {b:.1f} ล้านคนในปี {xs[-1]}"),
                  t("People aged 60+ by age group, whole kingdom, NSO surveys", "ผู้สูงอายุ 60 ปีขึ้นไป แยกตามกลุ่มอายุ ทั่วประเทศ"))
    fig.update_yaxes(title=t("People", "จำนวน (คน)"), tickformat="~s", range=[0, b * 1e6 * 1.12])
    return base_layout(fig, title, 400, legend=False)


def total_by_region(p):
    lang = lang_of(p); t = _T(lang)
    df = elderly("elderly_total")
    if (e := need(df, "elderly_total.csv")) is not None:
        return e
    fig = go.Figure()
    for r in REGIONS:
        d = df[df.region_en == r]
        name = _region(r, lang)
        fig.add_scatter(x=_years(d.year, lang), y=d.value, name=name, mode="lines+markers", line=dict(color=REGION_COLORS[r], width=3),
                        hovertemplate=name + "<br>%{x}: %{y:,.0f}<extra></extra>")
    last = df[(df.year == df.year.max()) & (df.region_en != NAT)].sort_values("value", ascending=False).iloc[0]
    ly, rn = year(last.year, lang), _region(last.region_en, lang)
    title = claim(t(f"Every region is ageing; the {rn} has the most older people ({last.value / 1e6:.1f}M in {ly})",
                    f"ทุกภาคมีผู้สูงอายุเพิ่มขึ้น {rn}มีมากที่สุด ({last.value / 1e6:.1f} ล้านคน ปี {ly})"),
                  t("People aged 60+ by region", "ผู้สูงอายุ 60 ปีขึ้นไป แยกตามภาค"))
    fig.update_yaxes(title=t("People", "จำนวน (คน)"))
    return base_layout(fig, title, 400)


# ---------------------------------------------------------------- regions
def region_share(p):
    lang = lang_of(p); t = _T(lang)
    df = elderly("elderly_total")
    if (e := need(df, "elderly_total.csv")) is not None:
        return e
    d = df[df.region_en != NAT]
    years = [d.year.min(), d.year.max()]
    d = d[d.year.isin(years)].copy()
    d["share"] = d.value / d.groupby("year").value.transform("sum") * 100
    d["name"] = d.region_en.map(lambda r: _region(r, lang))
    order = d[d.year == years[1]].sort_values("share").name.tolist()
    fig = go.Figure()
    for y, col in zip(years, [FADED, BRAND]):
        s = d[d.year == y].set_index("name").reindex(order)
        fig.add_bar(y=order, x=s.share, name=str(year(y, lang)), orientation="h", marker_color=col, text=[f"{v:.1f}%" for v in s.share],
                    textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{x:.1f}%<extra></extra>")
    top = d[d.year == years[1]].sort_values("share").iloc[-1]
    fig.update_xaxes(title=t("% of all people aged 60+", "% ของผู้สูงอายุทั้งหมด"), range=[0, d.share.max() * 1.2])
    y0, y1 = year(years[0], lang), year(years[1], lang)
    return base_layout(fig, claim(t(f"The {top['name']} holds {top.share:.0f}% of Thailand's older people", f"{top['name']}มีผู้สูงอายุ {top.share:.0f}% ของทั้งประเทศ"),
                                  t(f"Share by region, {y0} vs {y1}", f"สัดส่วนแยกตามภาค ปี {y0} เทียบ {y1}")), 380)


def region_growth(p):
    lang = lang_of(p); t = _T(lang)
    df = elderly("elderly_total")
    if (e := need(df, "elderly_total.csv")) is not None:
        return e
    piv = df.pivot_table(index="region_en", columns="year", values="value")
    g = ((piv[piv.columns[-1]] / piv[piv.columns[0]] - 1) * 100).drop(NAT).sort_values()
    nat = (piv.loc[NAT, piv.columns[-1]] / piv.loc[NAT, piv.columns[0]] - 1) * 100
    names = [_region(r, lang) for r in g.index]
    fig = go.Figure(go.Bar(x=g.values, y=names, orientation="h", marker_color=[BRAND if v == g.max() else FADED for v in g],
                           text=[f"+{v:.0f}%" for v in g], textposition="outside", cliponaxis=False, hovertemplate="%{y}: +%{x:.0f}%<extra></extra>"))
    fig.add_vline(x=nat, line_dash="dot", line_color="#5b636e", annotation_text=t(f"Whole kingdom +{nat:.0f}%", f"ทั่วประเทศ +{nat:.0f}%"), annotation_position="top")
    y0, y1 = year(piv.columns[0], lang), year(piv.columns[-1], lang)
    fig.update_xaxes(title=t(f"Growth of the 60+ population, {y0} to {y1}", f"การเพิ่มขึ้นของผู้สูงอายุ ปี {y0} ถึง {y1}"), range=[0, g.max() * 1.2])
    top = _region(g.idxmax(), lang)
    return base_layout(fig, claim(t(f"{top} grew fastest (+{g.max():.0f}%)", f"{top}เพิ่มเร็วที่สุด (+{g.max():.0f}%)"),
                                  t("Change in people aged 60+", "การเปลี่ยนแปลงของจำนวนผู้สูงอายุ")), 340, legend=False)


# ---------------------------------------------------------------- living arrangements
def living_alone(p):
    lang = lang_of(p); t = _T(lang)
    df = elderly("elderly_living_alone")
    if (e := need(df, "elderly_living_alone.csv")) is not None:
        return e
    a = df[df.household_type_en == "Living alone"]
    fig = go.Figure()
    style = {NAT: (INK, 4), "Bangkok": (BRAND, 3.5)}
    pts = []
    for r in REGIONS + [NAT]:                       # focus lines drawn last, on top
        d = a[a.region_en == r].sort_values("year")
        name = _region(r, lang)
        col, w = style.get(r, (GRAY_LINE, 1.6))
        fig.add_scatter(x=_years(d.year, lang), y=d.share_pct, name=name, mode="lines+markers", marker=dict(size=7 if r in style else 5),
                        line=dict(color=col, width=w), hovertemplate=name + "<br>%{x}: %{y:.1f}%<extra></extra>")
        pts.append(dict(x=_years(d.year, lang)[-1], y=d.share_pct.iloc[-1], text=f"{name} {d.share_pct.iloc[-1]:.1f}%",
                        color=col if r in style else MUTED, bold=r in style))
    end_labels(fig, pts, gap=0.07, right=190)
    n = a[a.region_en == NAT].sort_values("year")
    y0, y1 = year(n.year.iloc[0], lang), year(n.year.iloc[-1], lang)
    title = claim(t(f"The share of older people living alone rose from {n.share_pct.iloc[0]:.1f}% ({y0}) to {n.share_pct.iloc[-1]:.1f}% ({y1})",
                    f"สัดส่วนผู้สูงอายุที่อยู่คนเดียวเพิ่มจาก {n.share_pct.iloc[0]:.1f}% (ปี {y0}) เป็น {n.share_pct.iloc[-1]:.1f}% (ปี {y1})"),
                  t("% of people aged 60+ who live alone. Bangkok in teal: once the lowest, now the highest. Regional figures start in 2014",
                    "% ของผู้สูงอายุที่อยู่คนเดียว สีเขียวคือ กทม. จากเคยต่ำสุดกลายเป็นสูงสุด ข้อมูลรายภาคเริ่มปี 2557"))
    fig.update_yaxes(title=t("% living alone", "% อยู่คนเดียว"), ticksuffix="%")
    return base_layout(fig, title, 420, legend=False)


def living_with(p):
    lang = lang_of(p); t = _T(lang)
    region = p.get("region", NAT)
    df = elderly("elderly_living_with")
    if (e := need(df, "elderly_living_with.csv")) is not None:
        return e
    d = df[(df.region_en == region) & (df.group_en != "Unknown")]
    names = d.drop_duplicates("group_en").set_index("group_en").group_th.to_dict()
    d = d.groupby(["year", "group_en"], as_index=False).value.sum()
    d["share"] = d.value / d.groupby("year").value.transform("sum") * 100
    fig = go.Figure()
    pts = []
    for g in GROUPS[1:] + GROUPS[:1]:               # "Spouse only" drawn last, on top
        s = d[d.group_en == g].sort_values("year")
        name = names.get(g, g) if lang == "th" else g
        hi = g == "Spouse only"
        fig.add_scatter(x=_years(s.year, lang), y=s.share, name=name, mode="lines+markers", marker=dict(size=7 if hi else 5),
                        line=dict(color=BRAND if hi else GRAY_LINE, width=4 if hi else 1.6), hovertemplate=name + "<br>%{x}: %{y:.1f}%<extra></extra>")
        if len(s):
            short = GROUP_SHORT[g][1 if lang == "th" else 0]
            pts.append(dict(x=_years(s.year, lang)[-1], y=s.share.iloc[-1], text=f"{short} {s.share.iloc[-1]:.0f}%",
                            color=BRAND if hi else MUTED, bold=hi))
    end_labels(fig, pts, gap=0.075, right=200)
    so = d[d.group_en == "Spouse only"].sort_values("year")
    rn = _region(region, lang)
    title = claim(t(f"Living with a spouse only rose from {so.share.iloc[0]:.0f}% to {so.share.iloc[-1]:.0f}% ({rn})",
                    f"การอยู่กับคู่สมรสเพียงลำพังเพิ่มจาก {so.share.iloc[0]:.0f}% เป็น {so.share.iloc[-1]:.0f}% ({rn})"),
                  t("Who older people live with, among those who do not live alone", "ผู้สูงอายุอยู่กับใคร เฉพาะผู้ที่ไม่ได้อยู่คนเดียว"))
    fig.update_yaxes(title=t("% of older people living with others", "% ของผู้สูงอายุที่อยู่กับผู้อื่น"), ticksuffix="%")
    return base_layout(fig, title, 440, legend=False)


# ---------------------------------------------------------------- care needs
def care_by_age(p):
    lang = lang_of(p); t = _T(lang)
    sex = p.get("sex", "Total")
    df = elderly("elderly_dependency")
    if (e := need(df, "elderly_dependency.csv")) is not None:
        return e
    d = df[(df.sex_en == sex) & (df.age_band_en != "All 60+") & df.dependency_en.isin(["Homebound", "Bedridden"])]
    fig = go.Figure()
    for dep, col in [("Bedridden", BRAND_DARK), ("Homebound", "#9fd3d8")]:
        name = label(dep, DEPENDENCY, lang)
        for i, y in enumerate(sorted(d.year.unique())):
            s = d[(d.dependency_en == dep) & (d.year == y)]
            fig.add_bar(x=[[label(b, AGE_BANDS, lang) for b in s.age_band_en], [str(year(y, lang))] * len(s)], y=s.value, name=name,
                        legendgroup=dep, showlegend=i == 0, marker_color=col, hovertemplate=name + "<br>%{y:,.0f}<extra></extra>")
    fig.update_layout(barmode="stack")
    last = d[d.year == d.year.max()]
    share80 = last[last.age_band_en == "80+"].value.sum() / last.value.sum() * 100
    yl, sx = year(d.year.max(), lang), label(sex, SEX, lang)
    fig.update_yaxes(title=t("People", "จำนวน (คน)"))
    return base_layout(fig, claim(t(f"{share80:.0f}% of homebound or bedridden older people are 80 or over ({yl}, {sx.lower()})",
                                    f"{share80:.0f}% ของผู้สูงอายุที่ติดบ้านหรือติดเตียงมีอายุ 80 ปีขึ้นไป (ปี {yl}, {sx})"),
                                  t("Homebound and bedridden people aged 60+, by age group and survey year", "ผู้สูงอายุที่ติดบ้านและติดเตียง แยกตามกลุ่มอายุและปีสำรวจ")), 400)


def care_share(p):
    lang = lang_of(p); t = _T(lang)
    df = elderly("elderly_dependency")
    if (e := need(df, "elderly_dependency.csv")) is not None:
        return e
    d = df[(df.sex_en == "Total") & (df.age_band_en != "All 60+") & (df.year == df.year.max())]
    piv = d.pivot_table(index="age_band_en", columns="dependency_en", values="value", aggfunc="sum")
    share = piv[["Homebound", "Bedridden"]].sum(axis=1) / piv.sum(axis=1) * 100
    fig = go.Figure(go.Bar(x=[label(b, AGE_BANDS, lang) for b in share.index], y=share.values, marker_color=[FADED, FADED, BRAND],
                           text=[f"{v:.1f}%" for v in share], textposition="outside", cliponaxis=False, hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
    fig.update_yaxes(title=t("% homebound or bedridden", "% ติดบ้านหรือติดเตียง"), ticksuffix="%", range=[0, share.max() * 1.25])
    yl = year(d.year.max(), lang)
    return base_layout(fig, claim(t(f"Care needs rise steeply with age: {share.iloc[0]:.1f}% at 60-69 vs {share.iloc[-1]:.1f}% at 80+",
                                    f"ภาวะพึ่งพิงเพิ่มขึ้นมากตามอายุ: {share.iloc[0]:.1f}% ในกลุ่ม 60-69 ปี เทียบกับ {share.iloc[-1]:.1f}% ในกลุ่ม 80 ปีขึ้นไป"),
                                  t(f"Share of each age group that is homebound or bedridden, {yl}", f"สัดส่วนผู้ติดบ้านหรือติดเตียงในแต่ละกลุ่มอายุ ปี {yl}")), 340, legend=False)


# ---------------------------------------------------------------- forecast
HORIZON, TEST_YEARS, ALPHA = 2040, 2, 0.2


def _series() -> pd.Series:
    t = elderly("elderly_total")
    return t[t.region_en == NAT].set_index("year").value.sort_index().astype(float)


def _annual(s):
    return np.exp(np.log(s).reindex(range(s.index.min(), s.index.max() + 1)).interpolate())


def _ols(s, future, log=False):
    import statsmodels.api as sm
    y = np.log(s.values) if log else s.values
    res = sm.OLS(y, sm.add_constant(s.index.values.astype(float))).fit()
    f = res.get_prediction(sm.add_constant(np.asarray(future, dtype=float), has_constant="add")).summary_frame(alpha=ALPHA)
    out = f[["mean", "obs_ci_lower", "obs_ci_upper"]].set_axis(["mean", "lo", "hi"], axis=1)
    out.index = future
    return np.exp(out) if log else out


def _holt(s, future):
    from statsmodels.tsa.exponential_smoothing.ets import ETSModel
    a = _annual(s)
    a.index = pd.period_range(str(a.index.min()), periods=len(a), freq="Y")
    res = ETSModel(a, error="add", trend="add", damped_trend=True).fit(disp=False)
    steps = int(max(future) - s.index.max())
    f = res.get_prediction(start=len(a), end=len(a) + steps - 1).summary_frame(alpha=ALPHA)
    f.index = range(int(s.index.max()) + 1, int(max(future)) + 1)
    return f.rename(columns={"pi_lower": "lo", "pi_upper": "hi"})[["mean", "lo", "hi"]].reindex(future)


def _arima(s, future):
    from statsmodels.tsa.arima.model import ARIMA
    a = np.log(_annual(s))
    a.index = pd.period_range(str(a.index.min()), periods=len(a), freq="Y")
    res = ARIMA(a, order=(1, 1, 0), trend="t").fit()
    steps = int(max(future) - s.index.max())
    fc = res.get_forecast(steps)
    f = pd.concat([fc.predicted_mean, fc.conf_int(alpha=ALPHA)], axis=1)
    f.columns = ["mean", "lo", "hi"]
    f.index = range(int(s.index.max()) + 1, int(max(future)) + 1)
    return np.exp(f).reindex(future)


MODELS = {"Linear": lambda s, f: _ols(s, f), "Log-linear": lambda s, f: _ols(s, f, log=True), "Holt (damped)": _holt, "ARIMA(1,1,0)": _arima}
MODEL_COLORS = {"Linear": "#94a3b8", "Log-linear": "#a855f7", "Holt (damped)": BRAND, "ARIMA(1,1,0)": ACCENT}
_fc_cache: dict = {}


def forecast_results():
    """Backtest every model on the last TEST_YEARS surveys, then forecast to HORIZON (cached per data version)."""
    import warnings
    s = _series()
    if s.empty:
        return None
    key = tuple(s.round().items())
    if _fc_cache.get("key") == key:
        return _fc_cache["value"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        train, test = s.iloc[:-TEST_YEARS], s.iloc[-TEST_YEARS:]
        scores = []
        for name, fit in MODELS.items():
            pred = fit(train, list(test.index))["mean"]
            scores.append(dict(model=name, mape=float((abs(pred.values - test.values) / test.values).mean() * 100),
                               preds={int(y): float(v) for y, v in zip(test.index, pred.values)}))
        scores.sort(key=lambda r: r["mape"])
        future = list(range(int(s.index.max()) + 1, HORIZON + 1))
        forecasts = {name: fit(s, future) for name, fit in MODELS.items()}
    value = dict(series=s, test=test, train=train, scores=scores, best=scores[0]["model"], forecasts=forecasts, future=future)
    _fc_cache.update(key=key, value=value)
    return value


def forecast_chart(p):
    lang = lang_of(p); t = _T(lang)
    r = forecast_results()
    if r is None:
        return empty("No data for the forecast.")
    s, best, fcs, fut = r["series"], r["best"], r["forecasts"], r["future"]
    b = fcs[best]
    xs = _years(fut, lang)
    mname = lambda m: label(m, MODELS_TH, lang)
    fig = go.Figure()
    fig.add_scatter(x=xs + xs[::-1], y=list(b.hi) + list(b.lo)[::-1], fill="toself", fillcolor="rgba(14,124,134,0.14)",
                    line=dict(width=0), name=t(f"80% interval ({best})", f"ช่วงความเชื่อมั่น 80% ({best})"), hoverinfo="skip")
    for name, f in fcs.items():
        fig.add_scatter(x=xs, y=f["mean"], name=mname(name), mode="lines",
                        line=dict(color=BRAND if name == best else GRAY_LINE, width=4 if name == best else 1.8, dash="solid" if name == best else "dot"),
                        hovertemplate=mname(name) + "<br>%{x}: %{y:,.0f}<extra></extra>")
    fig.add_scatter(x=_years(s.index, lang), y=s.values, name=t("Survey estimate", "ข้อมูลจากการสำรวจ"), mode="lines+markers",
                    line=dict(color="#1f2328", width=3), hovertemplate="%{x}: %{y:,.0f}<extra></extra>")
    end = b.loc[HORIZON]
    others = [f.loc[HORIZON, "mean"] for n, f in fcs.items() if n != best]
    hy = year(HORIZON, lang)
    title = claim(t(f"The most accurate model, {best}, projects about {end['mean'] / 1e6:.1f}M people aged 60+ by {hy}; "
                    f"simpler trend models give {min(others) / 1e6:.0f}-{max(others) / 1e6:.0f}M",
                    f"โมเดลที่แม่นที่สุด ({best}) คาดว่าปี {hy} จะมีผู้สูงอายุราว {end['mean'] / 1e6:.1f} ล้านคน "
                    f"ส่วนโมเดลแนวโน้มอย่างง่ายให้ {min(others) / 1e6:.0f}-{max(others) / 1e6:.0f} ล้านคน"),
                  t(f"80% interval {end['lo'] / 1e6:.1f}-{end['hi'] / 1e6:.1f}M. Survey estimates 2002-2024, NSO",
                    f"ช่วงความเชื่อมั่น 80%: {end['lo'] / 1e6:.1f}-{end['hi'] / 1e6:.1f} ล้านคน ข้อมูลสำรวจปี 2545-2567 สสช."))
    end_labels(fig, [dict(x=xs[-1], y=f.loc[HORIZON, "mean"], text=f"{mname(n)} {f.loc[HORIZON, 'mean'] / 1e6:.1f}M",
                          color=BRAND if n == best else MUTED, bold=n == best) for n, f in fcs.items()], gap=0.07, right=190)
    fig.add_annotation(x=_years(s.index, lang)[-1], y=s.iloc[-1], text=t(f"<b>{s.iloc[-1] / 1e6:.1f}M</b> in {year(s.index[-1], lang)}",
                       f"<b>{s.iloc[-1] / 1e6:.1f} ล้าน</b> ปี {year(s.index[-1], lang)}"), showarrow=False, xanchor="right", xshift=-6, yshift=14, font=dict(size=13, color=INK))
    fig.update_yaxes(title=t("People aged 60+", "จำนวนผู้สูงอายุ (คน)"), tickformat="~s")
    fig.update_layout(legend=dict(traceorder="normal"))
    for tr in fig.data:                              # keep only the interval and survey in the legend; models are labelled at the end
        tr.showlegend = tr.name.startswith(("80%", "ช่วง")) or tr.name in ("Survey estimate", "ข้อมูลจากการสำรวจ")
    return base_layout(fig, title, 460)


def backtest_chart(p):
    lang = lang_of(p); t = _T(lang)
    r = forecast_results()
    if r is None:
        return empty("No data for the forecast.")
    sc = r["scores"][::-1]
    fig = go.Figure(go.Bar(x=[x["mape"] for x in sc], y=[label(x["model"], MODELS_TH, lang) for x in sc], orientation="h",
                           marker_color=[BRAND if x["model"] == r["best"] else FADED for x in sc],
                           text=[f"{x['mape']:.1f}%" for x in sc], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: %{x:.2f}%<extra></extra>"))
    tests = ", ".join(str(year(y, lang)) for y in r["test"].index)
    a, b = year(r["train"].index.min(), lang), year(r["train"].index.max(), lang)
    fig.update_xaxes(title=t("Average % error on the held-out surveys (MAPE, lower is better)", "ความคลาดเคลื่อนเฉลี่ยในปีที่กันไว้ทดสอบ (MAPE ยิ่งต่ำยิ่งดี)"),
                     range=[0, max(x["mape"] for x in sc) * 1.25])
    return base_layout(fig, claim(t(f"{r['best']} was the most accurate when tested on {tests}", f"{r['best']} แม่นที่สุดเมื่อทดสอบกับปี {tests}"),
                                  t(f"Each model trained on {a}-{b} only", f"ทุกโมเดลฝึกด้วยข้อมูลปี {a}-{b} เท่านั้น")), 300, legend=False)


CHARTS = {"growth": growth, "total_by_region": total_by_region, "region_share": region_share, "region_growth": region_growth,
          "living_alone": living_alone, "living_with": living_with, "care_by_age": care_by_age, "care_share": care_share,
          "forecast": forecast_chart, "backtest": backtest_chart}
