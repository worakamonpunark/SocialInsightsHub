"""The numbers quoted in the story text, computed from the data every time the site is built (never typed by hand).

facts_<story>(lang) returns a dict of ready-to-print strings; the story text in stories.py uses them as {placeholders}.
Years come out in CE for English and BE (พ.ศ.) for Thai.
"""
from __future__ import annotations

import ageing
import subway
import youtube
from common import elderly, fires
from i18n import BE, CAUSES_TH, FOREST_TYPES_TH, province

NAT = "Whole Kingdom"


def _y(y, lang):
    return int(y) + BE if lang == "th" else int(y)


def facts_ageing_alone(lang="en") -> dict:
    t, alone, lw, dep = elderly("elderly_total"), elderly("elderly_living_alone"), elderly("elderly_living_with"), elderly("elderly_dependency")
    if t.empty:
        return {}
    nat = t[t.region_en == NAT].set_index("year").value
    a = alone[alone.household_type_en == "Living alone"]
    an = a[a.region_en == NAT].set_index("year")
    bkk = a[a.region_en == "Bangkok"].set_index("year")
    reg24 = t[(t.year == t.year.max()) & (t.region_en != NAT)].set_index("region_en").value
    piv = t.pivot_table(index="region_en", columns="year", values="value")
    growth = ((piv[piv.columns[-1]] / piv[piv.columns[0]] - 1) * 100).drop(NAT)
    w = lw[(lw.region_en == NAT) & (lw.group_en != "Unknown")].groupby(["year", "group_en"]).value.sum()
    w = (w / w.groupby(level=0).transform("sum") * 100).unstack()
    d = dep[(dep.sex_en == "Total") & (dep.age_band_en != "All 60+") & (dep.year == dep.year.max())]
    dp = d.pivot_table(index="age_band_en", columns="dependency_en", values="value", aggfunc="sum")
    need = dp[["Homebound", "Bedridden"]].sum(axis=1)
    rate = need / dp.sum(axis=1) * 100
    return dict(
        y0=_y(nat.index[0], lang), y1=_y(nat.index[-1], lang), pop0=f"{nat.iloc[0] / 1e6:.1f}", pop1=f"{nat.iloc[-1] / 1e6:.1f}",
        growth=f"{(nat.iloc[-1] / nat.iloc[0] - 1) * 100:.0f}",
        ya0=_y(an.index[0], lang), alone0=f"{an.share_pct.iloc[0]:.1f}", alone1=f"{an.share_pct.iloc[-1]:.1f}",
        alone_n0=f"{an.value.iloc[0] / 1e6:.2f}", alone_n1=f"{an.value.iloc[-1] / 1e6:.1f}",
        one_in=f"{100 / an.share_pct.iloc[-1]:.0f}",
        yb0=_y(bkk.index[0], lang), bkk0=f"{bkk.share_pct.iloc[0]:.1f}", bkk1=f"{bkk.share_pct.iloc[-1]:.1f}",
        bkk_x=f"{bkk.value.iloc[-1] / bkk.value.iloc[0]:.1f}",
        ne_share=f"{reg24['Northeast'] / reg24.sum() * 100:.0f}", fastest=growth.idxmax() if lang == "en" else "ภาคกลาง (ไม่รวม กทม.)",
        fastest_pct=f"{growth.max():.0f}",
        spouse0=f"{w['Spouse only'].iloc[0]:.0f}", spouse1=f"{w['Spouse only'].iloc[-1]:.0f}",
        kids0=f"{w['Children without spouse (± others)'].iloc[0]:.0f}", kids1=f"{w['Children without spouse (± others)'].iloc[-1]:.0f}",
        yw0=_y(w.index[0], lang),
        yd=_y(d.year.max(), lang), care_n=f"{need.sum() / 1000:.0f}", bed_n=f"{dp['Bedridden'].sum() / 1000:.0f}",
        care80=f"{need['80+'] / need.sum() * 100:.0f}", rate60=f"{rate['60-69']:.1f}", rate80=f"{rate['80+']:.1f}",
    )


def facts_ageing_forecast(lang="en") -> dict:
    r = ageing.forecast_results()
    if r is None:
        return {}
    best = r["best"]
    end = r["forecasts"][best].loc[ageing.HORIZON]
    others = [f.loc[ageing.HORIZON, "mean"] for n, f in r["forecasts"].items() if n != best]
    loglin = r["forecasts"]["Log-linear"].loc[ageing.HORIZON, "mean"]
    s = r["series"]
    return dict(
        n=len(s), y0=_y(s.index[0], lang), y1=_y(s.index[-1], lang), pop1=f"{s.iloc[-1] / 1e6:.1f}",
        train0=_y(r["train"].index[0], lang), train1=_y(r["train"].index[-1], lang),
        tests=(" และ " if lang == "th" else " and ").join(str(_y(y, lang)) for y in r["test"].index),
        best=best, mape=f"{r['scores'][0]['mape']:.1f}", worst=r["scores"][-1]["model"], worst_mape=f"{r['scores'][-1]['mape']:.1f}",
        horizon=_y(ageing.HORIZON, lang), proj=f"{end['mean'] / 1e6:.1f}", lo=f"{end['lo'] / 1e6:.1f}", hi=f"{end['hi'] / 1e6:.1f}",
        omin=f"{min(others) / 1e6:.0f}", omax=f"{max(others) / 1e6:.0f}", loglin=f"{loglin / 1e6:.1f}",
        gap=f"{(max(others) - end['mean']) / 1e6:.0f}",
    )


def facts_forest_fires(lang="en") -> dict:
    df = fires()
    if df.empty:
        return {}
    by = df.groupby("fiscal_year").agg(n=("area_rai", "size"), area=("area_rai", "sum"))
    worst, low = by.area.idxmax(), by.area.idxmin()
    fy = (lambda y: f"ปีงบประมาณ {int(y) + BE}") if lang == "th" else (lambda y: f"fiscal {int(y)}")
    prov = df.province.value_counts()
    causes = df.cause.value_counts(normalize=True) * 100
    forest = {en: df[th].sum() for th, en in __import__("common").FOREST_TYPES.items() if th in df}
    ft = sorted(forest.items(), key=lambda kv: kv[1], reverse=True)
    tot = sum(forest.values())
    north5 = prov.head(5).sum() / len(df) * 100
    m = df.minutes.dropna()
    fname = (lambda en: FOREST_TYPES_TH.get(en, en)) if lang == "th" else (lambda en: en.lower())
    return dict(
        n=f"{len(df):,}", area=f"{df.area_rai.sum() / 1000:,.0f}", ha=f"{df.area_rai.sum() * 0.16 / 1000:,.0f}", provinces=df.province.nunique(),
        worst=fy(worst), worst_n=f"{by.loc[worst, 'n']:,}", worst_area=f"{by.loc[worst, 'area'] / 1000:,.0f}", low=fy(low),
        ratio=f"{by.loc[worst, 'area'] / by.loc[low, 'area']:.1f}",
        peak=f"{df.month.isin(['Feb', 'Mar', 'Apr']).mean() * 100:.0f}", march=f"{(df.month == 'Mar').sum():,}",
        top=province(prov.index[0], lang), top_n=f"{prov.iloc[0]:,}", top_share=f"{prov.iloc[0] / len(df) * 100:.0f}",
        top5=f"{north5:.0f}", gather=f"{causes.get('Gathering forest products', 0):.0f}", unknown=f"{causes.get('Unknown', 0):.0f}",
        hunting=f"{causes.get('Hunting', 0):.0f}", fields=f"{causes.get('Burning fields', 0):.0f}",
        f1=fname(ft[0][0]), f2=fname(ft[1][0]), f12=f"{(ft[0][1] + ft[1][1]) / tot * 100:.0f}",
        median_h=f"{m.median() / 60:.0f}", within5=f"{(m <= 300).mean() * 100:.0f}",
    )


FACTS = {"ageing-alone": facts_ageing_alone, "ageing-forecast": facts_ageing_forecast, "forest-fires": facts_forest_fires, "nyc-subway": subway.facts, "youtube-watching": youtube.facts_watching, "youtube-categories": youtube.facts, "youtube-trending": youtube.facts, "youtube-viewers": youtube.facts}
