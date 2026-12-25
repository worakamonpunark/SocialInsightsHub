"""NYC subway delays: charts and headline numbers (NYC Subway Project).

Data: MTA Subway Trains Delayed, MTA Subway Delay-Causing Incidents and the MTA Pulse Survey (data.ny.gov),
cleaned by "NYC Subway Project/src/clean_data.py". Years are compared over the same months (January to the last
month both delay tables cover), so a part-year never looks smaller than a full one. 2022 is the baseline:
2020 and 2021 were shaped by COVID.
p["lang"] is "en" or "th".
"""
from __future__ import annotations

import plotly.graph_objects as go

from charts_base import base_layout, claim, end_labels, need
from common import subway
from i18n import BE, MONTHS_TH, label, lang_of
from palette import ACCENT, BRAND, FADED, INK, MUTED

BASE_YEAR = 2022
INFRA = "Infrastructure & Equipment"
CAUSES_TH = {"Infrastructure & Equipment": "โครงสร้างพื้นฐานและอุปกรณ์", "Operating Conditions": "สภาพการเดินรถ",
             "Police & Medical": "ตำรวจและเหตุทางการแพทย์", "Crew Availability": "พนักงานไม่พอ",
             "External Factors": "ปัจจัยภายนอก", "Planned ROW Work": "งานซ่อมบำรุงบนรางตามแผน"}
CAUSE_COLORS = {"Infrastructure & Equipment": BRAND, "Operating Conditions": "#5b6b7a", "Police & Medical": "#d9a948",
                "Crew Availability": "#9aa5b1", "External Factors": "#c98a5a", "Planned ROW Work": "#c7ccd4"}
IMPROVE_TH = {"More Reliable Service": "รถไฟตรงเวลามากขึ้น", "Reduction in QOL Concerns": "ลดปัญหาคุณภาพชีวิตในระบบ",
              "Fewer People Behaving Erratically": "คนที่มีพฤติกรรมผิดปกติน้อยลง", "More Weekend Service": "รถไฟวันหยุดมากขึ้น",
              "Cleaner Stations": "สถานีสะอาดขึ้น", "More Visible Police": "เห็นตำรวจมากขึ้น", "Cleaner Trains": "ขบวนรถสะอาดขึ้น",
              "Better Fare Enforcement": "จัดการคนไม่จ่ายค่าโดยสาร", "More Weekday Service": "รถไฟวันธรรมดามากขึ้น",
              "Personal Security Concerns": "ความปลอดภัยส่วนตัว"}
MONTH_ABBR = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTH_FULL = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MONTH_FULL_TH = ["มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน", "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
CAUSE_OPTS = [(c, (c, CAUSES_TH[c])) for c in CAUSES_TH]


def _T(lang):
    return lambda en, th: th if lang == "th" else en


def _y(y, lang):
    return int(y) + BE if lang == "th" else int(y)


def cause_name(c, lang):
    return label(c, CAUSES_TH, lang)


def data():
    """The joined delays + incidents table, limited to months both tables report."""
    df = subway("line_cause_month")
    return df[df.both_reported] if not df.empty else df


def window(df):
    """(last year, last month number): years are compared over January..that month."""
    last = df.month.max()
    return int(last[:4]), int(last[5:7])


def same_months(df):
    _, m = window(df)
    return df[df.month_num <= m]


def period(lang, short=False):
    """'January to August' / 'มกราคม-สิงหาคม' for the comparison window."""
    df = data()
    _, m = window(df)
    if lang == "th":
        return f"{MONTH_FULL_TH[0]}-{MONTH_FULL_TH[m - 1]}"
    return f"Jan-{MONTH_ABBR[m - 1]}" if short else f"January to {MONTH_FULL[m - 1]}"


def summary():
    """Headline numbers shared by the KPIs, the facts and the chart titles."""
    df = data()
    if df.empty:
        return None
    last, _ = window(df)
    w = same_months(df)
    inf = w[w.cause == INFRA]
    by_year = inf.groupby("year")[["trains_delayed", "incidents"]].sum()
    line = inf[inf.year.isin([BASE_YEAR, last])].pivot_table(index="line_label", columns="year", values="trains_delayed", aggfunc="sum").fillna(0)
    line["change"] = line[last] - line[BASE_YEAR]
    line = line.sort_values("change", ascending=False)
    pri = subway("rider_priorities")
    want = pri.groupby("improvement").pct_riders.mean().sort_values(ascending=False) if not pri.empty else None
    causes = w[w.year == last].groupby("cause").trains_delayed.sum().sort_values(ascending=False)
    return dict(df=df, last=last, by_year=by_year, line=line, want=want, pri=pri, causes=causes,
                d0=by_year.loc[BASE_YEAR, "trains_delayed"], d1=by_year.loc[last, "trains_delayed"],
                per0=by_year.loc[BASE_YEAR, "trains_delayed"] / by_year.loc[BASE_YEAR, "incidents"],
                per1=by_year.loc[last, "trains_delayed"] / by_year.loc[last, "incidents"])


def kpis(lang="en"):
    t = _T(lang)
    s = summary()
    if s is None:
        return []
    f = facts("en")
    return [(f"{f['want']}%", t("of riders want more reliable service, their top request", "ของผู้โดยสารอยากให้รถไฟตรงเวลากว่านี้ มากที่สุดในทุกข้อ")),
            (f"{f['total1']}K", t(f"trains delayed, {period(lang, True)} {s['last']} ({f['total_chg']}% vs {BASE_YEAR})",
                                   f"ขบวนที่ล่าช้า {period(lang)} {_y(s['last'], lang)} ({f['total_chg']}% เทียบปี {_y(BASE_YEAR, lang)})")),
            (f"{f['inf_share1']}%", t(f"of delays traced to infrastructure and equipment (was {f['inf_share0']}%)",
                                       f"ของความล่าช้ามาจากโครงสร้างพื้นฐานและอุปกรณ์ (เดิม {f['inf_share0']}%)")),
            (f"{f['worse']}/{f['lines']}", t(f"lines with more infrastructure delays than in {BASE_YEAR}", f"สายที่ล่าช้าจากโครงสร้างพื้นฐานมากกว่าปี {_y(BASE_YEAR, lang)}"))]


def facts(lang="en") -> dict:
    """Numbers quoted in the story text (see facts.py)."""
    s = summary()
    if s is None:
        return {}
    w = same_months(s["df"])
    tot = w.groupby("year").trains_delayed.sum()
    cy = w.pivot_table(index="year", columns="cause", values="trains_delayed", aggfunc="sum").fillna(0)
    b, l = BASE_YEAR, s["last"]
    line = s["line"]
    top3 = list(line.index[:3])
    pri = s["pri"]
    rel = pri[pri.improvement == "More Reliable Service"].set_index("month").pct_riders
    sat = subway("rider_satisfaction")
    wait = sat[(sat.measure == "Wait Time") & sat.grain.isin(["Dissatisfied", "Very Dissatisfied"])].groupby("month").score.sum().mean()
    oc = "Operating Conditions"
    return dict(
        base=_y(b, lang), last=_y(l, lang), period=period(lang), n_survey=pri.month.nunique(),
        want=f"{s['want'].get('More Reliable Service', 0):.0f}", want_lo=f"{rel.min():.0f}", want_hi=f"{rel.max():.0f}",
        wait=f"{wait:.0f}", second=label(s["want"].index[1], IMPROVE_TH, lang), second_pct=f"{s['want'].iloc[1]:.0f}",
        total0=f"{tot.loc[b] / 1000:,.0f}", total1=f"{tot.loc[l] / 1000:,.0f}", total_chg=f"{(tot.loc[l] / tot.loc[b] - 1) * 100:+.0f}",
        total_cmp=(lambda c: (f"{'น้อยกว่า' if c < 0 else 'มากกว่า'}ช่วงเดียวกันของปี {_y(b, lang)} ({tot.loc[b] / 1000:,.0f},000 ขบวน) อยู่ {abs(c):.0f}%" if lang == "th" else f"{abs(c):.0f}% {'fewer' if c < 0 else 'more'} than"))(
            (tot.loc[l] / tot.loc[b] - 1) * 100),
        inf0=f"{cy.loc[b, INFRA] / 1000:,.0f}", inf1=f"{cy.loc[l, INFRA] / 1000:,.0f}", inf_chg=f"{(cy.loc[l, INFRA] / cy.loc[b, INFRA] - 1) * 100:.0f}",
        inf_share0=f"{cy.loc[b, INFRA] / tot.loc[b] * 100:.0f}", inf_share1=f"{cy.loc[l, INFRA] / tot.loc[l] * 100:.0f}",
        oc0=f"{cy.loc[b, oc] / 1000:,.0f}", oc1=f"{cy.loc[l, oc] / 1000:,.0f}", oc_chg=f"{(1 - cy.loc[l, oc] / cy.loc[b, oc]) * 100:.0f}",
        per0=f"{s['per0']:.1f}", per1=f"{s['per1']:.1f}",
        top3=", ".join(top3), top3_share=f"{line.change.head(3).sum() / line.change.sum() * 100:.0f}",
        t1=top3[0], t1_n=f"{line.change.iloc[0]:,.0f}", t1_0=f"{line.loc[top3[0], b]:,.0f}", t1_1=f"{line.loc[top3[0], l]:,.0f}",
        worse=int((line.change > 0).sum()), lines=len(line),
    )


# ---------------------------------------------------------------- riders
def riders_want(p):
    lang = lang_of(p); t = _T(lang)
    s = summary()
    if s is None or s["want"] is None:
        return need(subway("rider_priorities"), "rider_priorities.csv")
    g = s["want"].sort_values()
    names = [label(i, IMPROVE_TH, lang) for i in g.index]
    fig = go.Figure(go.Bar(x=g.values, y=names, orientation="h", marker_color=[BRAND if i == "More Reliable Service" else FADED for i in g.index],
                           text=[f"{v:.0f}%" for v in g.values], textposition="outside", cliponaxis=False, hovertemplate="%{y}<br>%{x:.1f}%<extra></extra>"))
    n = s["pri"].month.nunique()
    fig.update_xaxes(title=t("% of riders who picked it (up to three choices)", "% ของผู้โดยสารที่เลือกข้อนี้ (เลือกได้ไม่เกิน 3 ข้อ)"),
                     ticksuffix="%", range=[0, g.max() * 1.2])
    top = g.index[-1]
    return base_layout(fig, claim(t(f"\"{top}\" is riders' top request: {g.iloc[-1]:.0f}% pick it",
                                    f"\"{label(top, IMPROVE_TH, lang)}\" คือสิ่งที่ผู้โดยสารอยากได้มากที่สุด: {g.iloc[-1]:.0f}% เลือกข้อนี้"),
                                  t(f"What would make the subway better? Average of {n} monthly MTA rider surveys",
                                    f"อะไรจะทำให้รถไฟใต้ดินดีขึ้น? ค่าเฉลี่ยจากแบบสำรวจผู้โดยสารรายเดือนของ MTA {n} ครั้ง")), 440, legend=False)


# ---------------------------------------------------------------- causes over time
def causes_trend(p):
    lang = lang_of(p); t = _T(lang)
    df = data()
    if (e := need(df, "line_cause_month.csv")) is not None:
        return e
    day = p.get("day", "all")
    w = same_months(df)
    if day in ("Weekday", "Weekend"):
        w = w[w.day_type == day]
    g = w.pivot_table(index="year", columns="cause", values="trains_delayed", aggfunc="sum").fillna(0)
    order = g.iloc[-1].sort_values(ascending=False).index
    xs = [str(_y(y, lang)) for y in g.index]
    fig = go.Figure()
    pts = []
    for c in list(order[::-1]):                    # infrastructure drawn last, on top
        hi = c == INFRA
        col = BRAND if hi else ("#6b7785" if c == "Operating Conditions" else "#aab2bc")
        fig.add_scatter(x=xs, y=g[c], name=cause_name(c, lang), mode="lines+markers", line=dict(color=col, width=4 if hi else 1.6),
                        marker=dict(size=9 if hi else 5), hovertemplate=cause_name(c, lang) + " · %{x}<br>%{y:,.0f}<extra></extra>")
        pts.append(dict(x=len(xs) - 1, y=g[c].iloc[-1], text=f"{cause_name(c, lang)} {g[c].iloc[-1] / 1000:,.0f}K", color=BRAND if hi else MUTED, bold=hi))
    end_labels(fig, pts, gap=0.075, right=230)
    last = g.index[-1]
    chg = (g.loc[last, INFRA] / g.loc[BASE_YEAR, INFRA] - 1) * 100
    top = g.loc[last].idxmax()
    fig.update_yaxes(title=t("Trains delayed", "ขบวนที่ล่าช้า"), tickformat=",d", rangemode="tozero")
    head = (t(f"Infrastructure problems are now the biggest cause of delays, up {chg:.0f}% since {BASE_YEAR}",
              f"ปัญหาโครงสร้างพื้นฐานคือสาเหตุอันดับหนึ่งของความล่าช้า เพิ่มขึ้น {chg:.0f}% จากปี {_y(BASE_YEAR, lang)}")
            if top == INFRA else
            t(f"Delays from infrastructure problems are up {chg:.0f}% since {BASE_YEAR}",
              f"ความล่าช้าจากปัญหาโครงสร้างพื้นฐานเพิ่มขึ้น {chg:.0f}% จากปี {_y(BASE_YEAR, lang)}"))
    fig.update_yaxes(tickformat="~s")
    fig.update_xaxes(type="category", range=[-0.3, len(xs) - 0.7])
    return base_layout(fig, claim(head, t(f"Trains delayed by cause, {period(lang)} of each year", f"ขบวนที่ล่าช้าแยกตามสาเหตุ ช่วง{period(lang)} ของแต่ละปี")), 440, legend=False)


def per_incident(p):
    lang = lang_of(p); t = _T(lang)
    df = data()
    if (e := need(df, "line_cause_month.csv")) is not None:
        return e
    cause = p.get("cause", INFRA)
    g = same_months(df[df.cause == cause]).groupby("year")[["trains_delayed", "incidents"]].sum()
    r = g.trains_delayed / g.incidents
    xs = [str(_y(y, lang)) for y in r.index]
    last = r.index[-1]
    fig = go.Figure(go.Bar(x=xs, y=r.values, marker_color=[BRAND if y in (BASE_YEAR, last) else FADED for y in r.index],
                           text=[f"{v:.1f}" for v in r.values], textposition="outside", cliponaxis=False,
                           customdata=g.incidents.values, hovertemplate="%{x}: %{y:.2f}<br>" + t("incidents", "จำนวนเหตุ") + " %{customdata:,}<extra></extra>"))
    fig.update_yaxes(title=t("Trains delayed per incident", "ขบวนที่ล่าช้าต่อเหตุ 1 ครั้ง"), range=[0, r.max() * 1.2])
    name = cause_name(cause, lang)
    up = r.loc[last] > r.loc[BASE_YEAR]
    head = (t(f"Each {cause.lower()} incident now delays {r.loc[last]:.1f} trains, {'up' if up else 'down'} from {r.loc[BASE_YEAR]:.1f} in {BASE_YEAR}",
              f"เหตุจาก{name} 1 ครั้งตอนนี้ทำให้รถไฟล่าช้า {r.loc[last]:.1f} ขบวน {'เพิ่มจาก' if up else 'ลดจาก'} {r.loc[BASE_YEAR]:.1f} ขบวนในปี {_y(BASE_YEAR, lang)}"))
    return base_layout(fig, claim(head, t(f"Trains delayed per incident, {period(lang)} of each year", f"ขบวนที่ล่าช้าต่อเหตุ 1 ครั้ง ช่วง{period(lang)} ของแต่ละปี")), 380, legend=False)


# ---------------------------------------------------------------- lines
def line_change(p):
    lang = lang_of(p); t = _T(lang)
    df = data()
    if (e := need(df, "line_cause_month.csv")) is not None:
        return e
    cause = p.get("cause", INFRA)
    w = same_months(df[df.cause == cause])
    last = w.year.max()
    g = w[w.year.isin([BASE_YEAR, last])].pivot_table(index="line_label", columns="year", values="trains_delayed", aggfunc="sum").fillna(0)
    g["change"] = g[last] - g[BASE_YEAR]
    g = g.sort_values("change")
    top3 = list(g.index[-3:])
    total_up = g.change[g.change > 0].sum()
    share = g.change.tail(3).sum() / g.change.sum() * 100 if g.change.sum() > 0 else 0
    worse = int((g.change > 0).sum())
    fig = go.Figure(go.Bar(x=g.change, y=g.index, orientation="h",
                           marker_color=[BRAND if i in top3 else (FADED if v >= 0 else "#e4e7eb") for i, v in zip(g.index, g.change)],
                           text=[f"{v:+,.0f}" for v in g.change], textposition="outside", cliponaxis=False,
                           customdata=list(zip(g[BASE_YEAR], g[last])),
                           hovertemplate="%{y}<br>" + f"{_y(BASE_YEAR, lang)}: " + "%{customdata[0]:,.0f}<br>" + f"{_y(last, lang)}: " + "%{customdata[1]:,.0f}<extra></extra>"))
    fig.update_xaxes(title=t(f"Change in trains delayed, {last} vs {BASE_YEAR}", f"จำนวนขบวนที่ล่าช้าเปลี่ยนไป ปี {_y(last, lang)} เทียบ {_y(BASE_YEAR, lang)}"),
                     tickformat=",d", range=[min(0, g.change.min()) - g.change.abs().max() * 0.15, g.change.max() * 1.25])
    fig.update_yaxes(tickfont=dict(size=12))
    name = cause_name(cause, lang)
    if g.change.sum() > 0:
        head = t(f"{', '.join(top3[::-1])} added {share:.0f}% of the extra delays; {worse} of {len(g)} lines are worse than in {BASE_YEAR}",
                 f"สาย {', '.join(top3[::-1])} มีส่วน {share:.0f}% ของความล่าช้าที่เพิ่มขึ้น และ {worse} จาก {len(g)} สายแย่ลงกว่าปี {_y(BASE_YEAR, lang)}")
    else:
        fewer = int((g.change < 0).sum())
        head = t(f"Delays from {cause.lower()} fell overall since {BASE_YEAR}, down on {fewer} of {len(g)} lines",
                 f"ความล่าช้าจาก{name}ลดลงโดยรวมนับจากปี {_y(BASE_YEAR, lang)} ลดลงใน {fewer} จาก {len(g)} สาย")
    return base_layout(fig, claim(head, t(f"{cause}, {period(lang)} of each year", f"{name} ช่วง{period(lang)} ของแต่ละปี")), 640, legend=False)


def line_detail(p):
    lang = lang_of(p); t = _T(lang)
    df = subway("line_cause_month")
    if (e := need(df, "line_cause_month.csv")) is not None:
        return e
    line = p.get("line", "N")
    d = df[df.line_label == line]
    if d.empty:
        return need(d, f"line {line}")
    g = d.pivot_table(index="month", columns="cause", values="trains_delayed", aggfunc="sum").fillna(0).sort_index()
    xs = [f"{label(MONTH_ABBR[int(m[5:7]) - 1], MONTHS_TH, lang)} {_y(m[:4], lang) % 100 if lang == 'th' else m[:4]}" for m in g.index]
    fig = go.Figure()
    other = g.drop(columns=[INFRA], errors="ignore").sum(axis=1)
    infra = g[INFRA] if INFRA in g else other * 0
    fig.add_bar(x=xs, y=infra, name=cause_name(INFRA, lang), marker_color=BRAND, hovertemplate=cause_name(INFRA, lang) + " · %{x}<br>%{y:,.0f}<extra></extra>")
    fig.add_bar(x=xs, y=other, name=t("All other causes", "สาเหตุอื่นทั้งหมด"), marker_color=FADED,
                hovertemplate=t("All other causes", "สาเหตุอื่นทั้งหมด") + " · %{x}<br>%{y:,.0f}<extra></extra>")
    fig.update_layout(barmode="stack", bargap=0.15)
    ticks = [x for x, m in zip(xs, g.index) if m[5:7] == "01"]
    fig.update_xaxes(tickvals=ticks, tickangle=0)
    fig.update_yaxes(title=t("Trains delayed per month", "ขบวนที่ล่าช้าต่อเดือน"), tickformat=",d")
    yearly = d[d.month_num <= window(data())[1]].groupby(["year", "cause"]).trains_delayed.sum().unstack().fillna(0)
    last = yearly.index.max()
    top = yearly.loc[last].idxmax()
    share = yearly.loc[last, top] / yearly.loc[last].sum() * 100
    return base_layout(fig, claim(t(f"On the {line} line, {top.lower()} caused {share:.0f}% of delays in {last}",
                                    f"สาย {line}: {cause_name(top, lang)}ทำให้เกิดความล่าช้า {share:.0f}% ในปี {_y(last, lang)}"),
                                  t("Trains delayed each month, by cause", "ขบวนที่ล่าช้ารายเดือน แยกตามสาเหตุ")), 440)


def line_options():
    df = subway("line_cause_month")
    if df.empty:
        return [("N", ("N", "N"))]
    order = ["1", "2", "3", "4", "5", "6", "7", "A", "B", "C", "D", "E", "F", "G", "J/Z", "L", "M", "N", "Q", "R"]
    names = [l for l in order if l in set(df.line_label)] + sorted(l for l in df.line_label.unique() if l not in order)
    return [(l, (f"{l} line" if not l.startswith("S") else l, f"สาย {l}")) for l in names]


CHARTS = {"riders_want": riders_want, "causes_trend": causes_trend, "per_incident": per_incident,
          "line_change": line_change, "line_detail": line_detail}
