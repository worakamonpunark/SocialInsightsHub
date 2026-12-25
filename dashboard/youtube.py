"""YouTube comment sentiment: charts, headline numbers and tips (YouTube Sentiment Project, from the TrendLens team project).

Data: the result tables of the TrendLens sentiment analysis (Roni's part), copied to "YouTube Sentiment Project/data/".
They come from YouTube Data API v3: trending and control (not trending) videos in the US, Canada, the UK and Australia,
about ten random comments per video, scored by VADER, XLM-RoBERTa and Gemini. Raw comments stay in the TrendLens repository.
Scores run from -1 (all negative) to +1 (all positive). XLM-R compares groups; Gemini gives the overall shares.
p["lang"] is "en" or "th".
"""
from __future__ import annotations

from datetime import date

import plotly.graph_objects as go

from charts_base import base_layout, claim, need
from common import youtube
from i18n import BE, lang_of
from palette import ACCENT, BRAND, FADED, INK, MUTED

CATS_TH = {"Gaming": "เกม", "Music": "เพลง", "Entertainment": "บันเทิง", "People & Blogs": "บุคคลและบล็อก",
           "Film & Animation": "ภาพยนตร์และแอนิเมชัน", "All categories": "ทุกหมวด"}
KINDS = {"music video": ("Music videos", "มิวสิกวิดีโอ"), "movie or series trailer": ("Movie and series trailers", "ตัวอย่างหนังและซีรีส์"),
         "gameplay or stream": ("Gameplay and streams", "เกมเพลย์และสตรีม"), "news or commentary": ("News and commentary", "ข่าวและคอมเมนต์")}
RANKS = {"best rank 1-10": ("Top 10", "ติด 10 อันดับแรก"), "11-50": ("Rank 11-50", "อันดับ 11-50"), "51 or lower": ("Never above 51", "ไม่เคยขึ้นเกิน 51")}
GROUPS = {"both": ("All videos", "วิดีโอทั้งหมด"), "trending": ("Trending", "ติดเทรนด์"), "control": ("Not trending", "ไม่ติดเทรนด์")}
GROUP_OPTS = [(k, v) for k, v in GROUPS.items()]
MONTHS_TH = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]


def _T(lang):
    return lambda en, th: th if lang == "th" else en


def cat(c, lang):
    return CATS_TH.get(c, c) if lang == "th" else c


def pct(x, d=0):
    return f"{x * 100:.{d}f}"


def score(x):
    return f"{x:+.2f}".replace("-", "−")


def _day(s, lang):
    d = date.fromisoformat(s)
    return f"{d.day} {MONTHS_TH[d.month - 1]} {d.year + BE}" if lang == "th" else f"{d.strftime('%B')} {d.day}, {d.year}"


def coverage() -> dict:
    df = youtube("overview_data_coverage")
    return dict(zip(df.iloc[:, 0].str.strip(), df.iloc[:, 1].astype(str))) if not df.empty else {}


# ---------- charts ----------

def mood(p):
    """Positive / neutral / negative comment shares by category (XLM-R)."""
    lang = lang_of(p)
    T = _T(lang)
    group = p.get("group", "both")
    df = youtube("sentiment_feeling_shares_by_category")
    if (e := need(df, "sentiment_feeling_shares_by_category.csv")):
        return e
    d = df[(df.group == group) & (df.category_name != "All categories")].sort_values("negative", ascending=False)   # warmest on top
    names = [cat(c, lang) for c in d.category_name]
    fig = go.Figure()
    for col, color, name in (("positive", BRAND, T("Positive", "เชิงบวก")), ("neutral", FADED, T("Neutral", "กลางๆ")),
                             ("negative", ACCENT, T("Negative", "เชิงลบ"))):
        fig.add_bar(y=names, x=d[col] * 100, orientation="h", name=name, marker_color=color,
                    text=[f"{v * 100:.0f}%" for v in d[col]], textposition="inside", insidetextanchor="middle",
                    textfont=dict(color="white" if col != "neutral" else INK, size=13),
                    hovertemplate="%{y}: %{x:.0f}% " + name.lower() + "<extra></extra>")
    warm, cold = d.iloc[-1], d.iloc[0]
    title = claim(T(f"{warm.category_name} comments are the warmest; {cold.category_name} draws the most negative",
                    f"คอมเมนต์หมวด{cat(warm.category_name, lang)}อบอุ่นที่สุด หมวด{cat(cold.category_name, lang)}เชิงลบมากที่สุด"),
                  T(f"Share of comments by tone, {GROUPS[group][0].lower()}, XLM-RoBERTa", f"สัดส่วนคอมเมนต์ตามอารมณ์ {GROUPS[group][1]} วัดด้วย XLM-RoBERTa"))
    fig.update_layout(barmode="stack")
    fig.update_xaxes(range=[0, 100], ticksuffix="%", showgrid=False)
    return base_layout(fig, title, height=330)


def _dumbbell(d, names, title, sub, T):
    fig = go.Figure()
    for n, a, b, clear in zip(names, d.xlmr_control, d.xlmr_trending, d.clear_difference):
        fig.add_scatter(x=[a, b], y=[n, n], mode="lines", line=dict(color=BRAND if clear else FADED, width=4), showlegend=False, hoverinfo="skip")
    fig.add_scatter(x=d.xlmr_control, y=names, mode="markers+text", name=T("Not trending", "ไม่ติดเทรนด์"), marker=dict(color="#8a929c", size=14),
                    text=[score(v) for v in d.xlmr_control], textposition="middle left", textfont=dict(color=MUTED, size=13),
                    hovertemplate="%{y}, " + T("not trending", "ไม่ติดเทรนด์") + ": %{x:+.2f}<extra></extra>")
    fig.add_scatter(x=d.xlmr_trending, y=names, mode="markers+text", name=T("Trending", "ติดเทรนด์"), marker=dict(color=BRAND, size=14),
                    text=[score(v) for v in d.xlmr_trending], textposition="middle right", textfont=dict(color=BRAND, size=13),
                    hovertemplate="%{y}, " + T("trending", "ติดเทรนด์") + ": %{x:+.2f}<extra></extra>")
    fig.update_xaxes(range=[-0.4, 0.52], zeroline=True, tickvals=[-0.2, 0, 0.2, 0.4], ticktext=["−0.2", "0", "+0.2", "+0.4"])
    return base_layout(fig, claim(title, sub), height=90 + 60 * len(names))


def trending_gap(p):
    """Mean score, trending vs matched control, by category (categories with enough videos)."""
    lang = lang_of(p)
    T = _T(lang)
    df = youtube("sentiment_trending_vs_control_by_category")
    if (e := need(df, "sentiment_trending_vs_control_by_category.csv")):
        return e
    d = df[df.enough_videos].sort_values("xlmr_trending")
    clear = d[d.clear_difference]
    return _dumbbell(d, [cat(c, lang) for c in d.category_name],
                     T(f"Trending videos drew warmer comments in {len(clear)} of {len(d)} categories", f"วิดีโอติดเทรนด์ได้คอมเมนต์อบอุ่นกว่าใน {len(clear)} จาก {len(d)} หมวด"),
                     T("Average comment score, −1 (all negative) to +1 (all positive); grey line = no clear difference",
                       "คะแนนคอมเมนต์เฉลี่ย −1 (ลบทั้งหมด) ถึง +1 (บวกทั้งหมด) เส้นสีเทา = ต่างกันไม่ชัด"), T)


LENGTHS = {"1-5 min": ("1-5 minutes", "1-5 นาที"), "5-15 min": ("5-15 minutes", "5-15 นาที"), "over 15 min": ("Over 15 minutes", "เกิน 15 นาที")}


def by_length(p):
    """Mean score, trending vs control, by video length (lengths with enough videos)."""
    lang = lang_of(p)
    T = _T(lang)
    df = youtube("sentiment_trending_vs_control_by_video_length")
    if (e := need(df, "sentiment_trending_vs_control_by_video_length.csv")):
        return e
    d = df[df.enough_videos & df.video_length.isin(LENGTHS)].iloc[::-1]
    i = 1 if lang == "th" else 0
    clear = d[d.clear_difference]
    top = clear.iloc[0] if len(clear) else d.iloc[0]
    return _dumbbell(d, [LENGTHS[v][i] for v in d.video_length],
                     T(f"Only {LENGTHS[top.video_length][0].lower()} videos show a clear lift from trending ({score(top.xlmr_difference)})",
                       f"มีแค่วิดีโอยาว {LENGTHS[top.video_length][1]} ที่ติดเทรนด์แล้วคอมเมนต์ดีขึ้นชัดเจน ({score(top.xlmr_difference)})"),
                     T("Average comment score by video length; grey line = no clear difference", "คะแนนคอมเมนต์เฉลี่ยตามความยาววิดีโอ เส้นสีเทา = ต่างกันไม่ชัด"), T)


def by_kind(p):
    """Mean score by kind of video (kinds with enough videos)."""
    lang = lang_of(p)
    T = _T(lang)
    df = youtube("sentiment_content_sentiment")
    if (e := need(df, "sentiment_content_sentiment.csv")):
        return e
    d = df[(df.field == "kind") & df.label.isin(KINDS) & df.enough_videos].sort_values("xlmr_mean")
    names = [KINDS[k][1 if lang == "th" else 0] for k in d.label]
    colors = [BRAND if v == d.xlmr_mean.max() else ACCENT if v == d.xlmr_mean.min() else FADED for v in d.xlmr_mean]
    fig = go.Figure(go.Bar(y=names, x=d.xlmr_mean, orientation="h", marker_color=colors, text=[score(v) for v in d.xlmr_mean],
                           textposition="outside", cliponaxis=False, customdata=d.videos,
                           hovertemplate="%{y}: %{x:+.2f} (%{customdata} " + T("videos", "วิดีโอ") + ")<extra></extra>"))
    best, worst = d.iloc[-1], d.iloc[0]
    title = claim(T(f"{KINDS[best.label][0]} draw the warmest comments, {KINDS[worst.label][0].lower()} the coldest",
                    f"{KINDS[best.label][1]}ได้คอมเมนต์อบอุ่นที่สุด {KINDS[worst.label][1]}เย็นชาที่สุด"),
                  T("Average comment score by kind of trending video", "คะแนนคอมเมนต์เฉลี่ยตามประเภทวิดีโอติดเทรนด์"))
    fig.update_xaxes(range=[-0.34, 0.46], zeroline=True, tickvals=[-0.2, 0, 0.2, 0.4], ticktext=["−0.2", "0", "+0.2", "+0.4"])
    return base_layout(fig, title, height=300, legend=False)


def gaming_best(p):
    """What the most and least positive quarter of Gaming videos have in common."""
    lang = lang_of(p)
    T = _T(lang)
    df = youtube("sentiment_gaming_best_vs_worst_features")
    if (e := need(df, "sentiment_gaming_best_vs_worst_features.csv")):
        return e
    d = df[df.winner_definition.str.startswith("sentiment")].set_index("feature")
    feats = [("share gameplay or stream", ("Gameplay or stream", "เกมเพลย์หรือสตรีม")), ("share about GTA 6", ("About GTA 6", "เกี่ยวกับ GTA 6")),
             ("share news or commentary", ("News or commentary", "ข่าวหรือคอมเมนต์")), ("median engagement rate", ("Engagement rate (median)", "อัตรา engagement (มัธยฐาน)"))]
    names = [f[1][1 if lang == "th" else 0] for f in feats][::-1]
    fig = go.Figure()
    for col, color, name in (("bottom_group", FADED, T("Least positive quarter", "กลุ่มบวกน้อยสุด 25%")),
                             ("top_group", BRAND, T("Most positive quarter", "กลุ่มบวกที่สุด 25%"))):
        vals = [d.loc[f[0], col] * 100 for f in feats][::-1]
        fig.add_bar(y=names, x=vals, orientation="h", name=name, marker_color=color, cliponaxis=False,
                    text=[f"{v:.1f}%" if v < 10 else f"{v:.0f}%" for v in vals], textposition="outside",
                    hovertemplate="%{y}: %{x:.1f}%<extra>" + name + "</extra>")
    title = claim(T("The best-received Gaming videos are more gameplay, less commentary and less GTA 6",
                    "วิดีโอเกมที่คนชอบที่สุดเน้นเกมเพลย์ คอมเมนต์ข่าวน้อย และพูดถึง GTA 6 น้อยกว่า"),
                  T(f"Most vs least positive quarter of {int(d.loc['videos', 'all_gaming'])} trending Gaming videos, share of videos",
                    f"เทียบกลุ่มบวกที่สุดกับบวกน้อยสุดอย่างละ 25% จากวิดีโอเกมติดเทรนด์ {int(d.loc['videos', 'all_gaming'])} คลิป (% ของวิดีโอ)"))
    fig.update_layout(barmode="group", legend=dict(traceorder="reversed"))
    fig.update_xaxes(range=[0, 100], ticksuffix="%", showgrid=False)
    return base_layout(fig, title, height=380)


def rank(p):
    """Share of negative comments by the best rank a video reached."""
    lang = lang_of(p)
    T = _T(lang)
    df = youtube("sentiment_by_best_rank")
    if (e := need(df, "sentiment_by_best_rank.csv")):
        return e
    names = [RANKS[r][1 if lang == "th" else 0] for r in df.rank_group]
    colors = [BRAND if i == 0 else FADED for i in range(len(df))]
    fig = go.Figure(go.Bar(x=names, y=df.xlmr_negative * 100, marker_color=colors, text=[f"{v * 100:.0f}%" for v in df.xlmr_negative],
                           textposition="outside", cliponaxis=False, customdata=df.videos,
                           hovertemplate="%{x}: %{y:.0f}% " + T("negative", "เชิงลบ") + " (%{customdata} " + T("videos", "วิดีโอ") + ")<extra></extra>"))
    title = claim(T(f"Top-10 videos had the fewest negative comments: {pct(df.xlmr_negative.iloc[0])}% against {pct(df.xlmr_negative.iloc[-1])}%",
                    f"วิดีโอที่ติด 10 อันดับแรกมีคอมเมนต์เชิงลบน้อยที่สุด {pct(df.xlmr_negative.iloc[0])}% เทียบกับ {pct(df.xlmr_negative.iloc[-1])}%"),
                  T("Share of negative comments, by the best rank a trending video reached", "สัดส่วนคอมเมนต์เชิงลบ ตามอันดับสูงสุดที่วิดีโอเคยขึ้นถึง"))
    fig.update_yaxes(range=[0, 50], ticksuffix="%")
    return base_layout(fig, title, height=320, legend=False)


METHODS = {"VADER": ("VADER (word lists)", "VADER (ใช้รายการคำ)"), "XLM-RoBERTa": ("XLM-RoBERTa (multilingual model)", "XLM-RoBERTa (โมเดลหลายภาษา)"),
           "Gemini": ("Gemini (LLM)", "Gemini (LLM)")}


def _mname(m, lang):
    return METHODS[m][1 if lang == "th" else 0]


def accuracy(p):
    """Share of hand-labelled comments each model got right."""
    lang = lang_of(p)
    T = _T(lang)
    df = youtube("sentiment_method_accuracy_vs_hand_labels")
    if (e := need(df, "sentiment_method_accuracy_vs_hand_labels.csv")):
        return e
    d = df.sort_values("accuracy")
    best = d.iloc[-1]
    fig = go.Figure(go.Bar(y=[_mname(m, lang) for m in d.method], x=d.accuracy * 100, orientation="h",
                           marker_color=[BRAND if m == best.method else FADED for m in d.method],
                           text=[f"{v * 100:.0f}%" for v in d.accuracy], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: %{x:.0f}%<extra></extra>"))
    n = int(d.labelled_by_you.iloc[0])
    title = claim(T(f"Gemini matched my labels on {pct(best.accuracy)}% of comments; VADER, barely more than half",
                    f"Gemini ตอบตรงกับป้ายของฉัน {pct(best.accuracy)}% ส่วน VADER ถูกแค่ราวครึ่งเดียว"),
                  T(f"Share of {n} hand-labelled comments (positive, neutral or negative) each model got right",
                    f"สัดส่วนที่แต่ละโมเดลตอบถูก จากคอมเมนต์ {n} ข้อความที่ฉันติดป้ายเอง (บวก กลางๆ หรือลบ)"))
    fig.update_xaxes(range=[0, 100], ticksuffix="%", showgrid=False)
    return base_layout(fig, title, height=260, legend=False)


def neg_by_method(p):
    """Share of the same 500 comments each model calls negative."""
    lang = lang_of(p)
    T = _T(lang)
    df = youtube("sentiment_gemini_shares_random_sample")
    if (e := need(df, "sentiment_gemini_shares_random_sample.csv")):
        return e
    r = df.set_index("group").loc["both"]
    vals = {"VADER": r.vader_negative_same_comments, "Gemini": r.gemini_negative, "XLM-RoBERTa": r.xlmr_negative_same_comments}
    names = [_mname(m, lang) for m in vals]
    fig = go.Figure(go.Bar(x=names, y=[v * 100 for v in vals.values()], marker_color=[FADED, BRAND, FADED],
                           text=[f"{v * 100:.0f}%" for v in vals.values()], textposition="outside", cliponaxis=False,
                           hovertemplate="%{x}: %{y:.0f}%<extra></extra>"))
    lo, hi = min(vals.values()), max(vals.values())
    title = claim(T(f"Same {int(r.comments)} comments, three answers: {pct(lo)}% to {pct(hi)}% negative",
                    f"คอมเมนต์ {int(r.comments)} ข้อความชุดเดียวกัน ได้สามคำตอบ: เชิงลบตั้งแต่ {pct(lo)}% ถึง {pct(hi)}%"),
                  T("Share of a random sample of comments each model calls negative", "สัดส่วนคอมเมนต์ที่แต่ละโมเดลบอกว่าเป็นเชิงลบ จากตัวอย่างสุ่ม"))
    fig.update_yaxes(range=[0, 50], ticksuffix="%")
    return base_layout(fig, title, height=320, legend=False)


def hype_check(p):
    """How Gemini read the 10 popular videos XLM-R scored most negative, and the 10 most positive."""
    lang = lang_of(p)
    T = _T(lang)
    df = youtube("sentiment_popular_videos_gemini_reading")
    if (e := need(df, "sentiment_popular_videos_gemini_reading.csv")):
        return e
    c = df.groupby(["group", "tone"]).size().unstack(fill_value=0).reindex(columns=["positive", "mixed", "negative"], fill_value=0)
    groups = [("positive", T("10 most positive (XLM-R)", "10 คลิปที่บวกที่สุด (XLM-R)")), ("negative", T("10 most negative (XLM-R)", "10 คลิปที่ลบที่สุด (XLM-R)"))]
    fig = go.Figure()
    for tone, color, name in (("positive", BRAND, T("Gemini: positive", "Gemini: บวก")), ("mixed", FADED, T("Gemini: mixed", "Gemini: ปนกัน")),
                              ("negative", ACCENT, T("Gemini: negative", "Gemini: ลบ"))):
        vals = [int(c.loc[g, tone]) for g, _ in groups]
        fig.add_bar(y=[n for _, n in groups], x=vals, orientation="h", name=name, marker_color=color,
                    text=[str(v) if v else "" for v in vals], textposition="inside", insidetextanchor="middle",
                    textfont=dict(color="white" if tone != "mixed" else INK, size=14), hovertemplate="%{y}: %{x} " + name + "<extra></extra>")
    neg = df[df.group == "negative"]
    gta = int(neg.title.str.contains("GTA|Grand Theft Auto", case=False).sum())
    title = claim(T(f"Gemini found none of the 10 \"most negative\" popular videos negative; {gta} were about GTA 6",
                    f"Gemini ไม่เห็นว่าคลิปยอดนิยม 10 คลิปที่ \"ลบที่สุด\" เป็นลบเลยสักคลิป และ {gta} คลิปเป็นเรื่อง GTA 6"),
                  T("Gemini's reading of the most-liked comments on popular videos, by XLM-RoBERTa's ranking", "Gemini อ่านคอมเมนต์ที่มีคนกดไลก์มากที่สุดของคลิปยอดนิยม แบ่งตามอันดับของ XLM-RoBERTa"))
    fig.update_layout(barmode="stack")
    fig.update_xaxes(range=[0, 10], dtick=2, showgrid=False)
    return base_layout(fig, title, height=280)


def method_gap(p):
    """Trending minus control, share of negative comments, by model."""
    lang = lang_of(p)
    T = _T(lang)
    df = youtube("sentiment_trending_vs_control_xlmr_difference")
    g = youtube("sentiment_gemini_shares_random_sample")
    if (e := need(df, "sentiment_trending_vs_control_xlmr_difference.csv")):
        return e
    d = df.set_index("metric")
    gg = g.set_index("group")
    rows = [("VADER", d.loc["vader_negative"]), ("XLM-RoBERTa", d.loc["xlmr_negative"])]
    gem = (gg.loc["trending", "gemini_negative"] - gg.loc["control", "gemini_negative"]) * 100
    names = [_mname("Gemini", lang)] + [_mname(m, lang) for m, _ in rows]
    xs = [gem] + [r.trending_minus_control * 100 for _, r in rows]
    lo = [None] + [r.ci_low * 100 for _, r in rows]
    hi = [None] + [r.ci_high * 100 for _, r in rows]
    clear = [False] + [bool(r.clear_difference) for _, r in rows]
    fig = go.Figure()
    for n, x, a, b, c in zip(names, xs, lo, hi, clear):
        if a is not None:
            fig.add_scatter(x=[a, b], y=[n, n], mode="lines", line=dict(color=BRAND if c else FADED, width=6), showlegend=False, hoverinfo="skip")
        fig.add_scatter(x=[x], y=[n], mode="markers+text", marker=dict(color=BRAND if c else "#8a929c", size=15), showlegend=False,
                        text=[f"{x:+.1f} pts".replace("-", "−") if lang == "en" else f"{x:+.1f} จุด".replace("-", "−")], textposition="top center",
                        textfont=dict(color=BRAND if c else MUTED, size=13), hovertemplate="%{y}: %{x:+.1f}<extra></extra>")
    n_clear = sum(clear)
    title = claim(T(f"Only {n_clear} of 3 models sees fewer negative comments on trending videos",
                    f"มีแค่ {n_clear} ใน 3 โมเดลที่เห็นว่าวิดีโอติดเทรนด์มีคอมเมนต์เชิงลบน้อยกว่า"),
                  T("Trending minus not trending, share of negative comments (percentage points); bar = 95% interval",
                    "ส่วนต่างสัดส่วนคอมเมนต์เชิงลบ ติดเทรนด์ลบไม่ติดเทรนด์ (จุดเปอร์เซ็นต์) แถบ = ช่วงความเชื่อมั่น 95%"))
    fig.update_xaxes(range=[-9, 4], zeroline=True, zerolinewidth=2, ticksuffix="")
    fig.update_yaxes(range=[2.5, -0.75])
    return base_layout(fig, title, height=280, legend=False)


CLEN = {"20-99": ("Under 100 characters", "ไม่ถึง 100 ตัวอักษร"), "100-299": ("100-299 characters", "100-299 ตัวอักษร"), "300 or more": ("300 or more", "300 ตัวอักษรขึ้นไป")}


def comment_length(p):
    """Share of negative comments by comment length (trending and control pooled)."""
    lang = lang_of(p)
    T = _T(lang)
    df = youtube("sentiment_by_comment_length_xlmr")
    if (e := need(df, "sentiment_by_comment_length_xlmr.csv")):
        return e
    g = df.groupby("comment_length").apply(lambda d: (d.xlmr_negative * d.comments).sum() / d.comments.sum()).reindex(list(CLEN))
    i = 1 if lang == "th" else 0
    fig = go.Figure(go.Bar(x=[CLEN[k][i] for k in g.index], y=g * 100, marker_color=[FADED, FADED, ACCENT],
                           text=[f"{v * 100:.0f}%" for v in g], textposition="outside", cliponaxis=False,
                           hovertemplate="%{x}: %{y:.0f}%<extra></extra>"))
    title = claim(T(f"The longer the comment, the more critical: {pct(g.iloc[-1])}% of long comments are negative",
                    f"คอมเมนต์ยิ่งยาวยิ่งวิจารณ์: คอมเมนต์ยาวเป็นเชิงลบ {pct(g.iloc[-1])}%"),
                  T("Share of negative comments by comment length", "สัดส่วนคอมเมนต์เชิงลบตามความยาวคอมเมนต์"))
    fig.update_yaxes(range=[0, 80], ticksuffix="%")
    return base_layout(fig, title, height=320, legend=False)


# ---------- part 1: what YouTube was watching ----------
KEYWORDS = {"gta": ("GTA", "GTA"), "doomsday": ("Doomsday", "Doomsday"), "avengers": ("Avengers", "Avengers"), "trailer": ("trailer", "trailer (ตัวอย่าง)"),
            "reaction": ("reaction", "reaction (รีแอค)"), "breakdown": ("breakdown", "breakdown (เจาะลึก)"), "robbing": ("robbing", "robbing (ปล้น)"),
            "lucia": ("Lucia (GTA 6 lead)", "Lucia (ตัวเอก GTA 6)"), "glitch": ("glitch", "glitch (บั๊ก)"), "easter": ("easter (eggs)", "easter (egg)")}
TOPIC_TH = {"gta 6": "GTA 6", "roblox": "Roblox", "minecraft": "Minecraft", "gaming": "เกมทั่วไป", "gta 6 gameplay": "เกมเพลย์ GTA 6", "ea sports fc": "EA Sports FC",
            "football manager": "Football Manager", "league of legends": "League of Legends", "avengers doomsday": "Avengers: Doomsday", "chess": "หมากรุก",
            "netflix series": "ซีรีส์ Netflix", "avengers": "Avengers", "music": "เพลงทั่วไป", "hip hop": "ฮิปฮอป", "punjabi music": "เพลงปัญจาบ",
            "christmas music": "เพลงคริสต์มาส", "latin music": "เพลงละติน", "jazz music": "แจ๊ส", "reggaeton": "เร็กเกตอน"}
TOPIC_EN = {"gta 6": "GTA 6", "gta 6 gameplay": "GTA 6 gameplay", "ea sports fc": "EA Sports FC", "avengers doomsday": "Avengers: Doomsday", "roblox": "Roblox",
            "minecraft": "Minecraft", "football manager": "Football Manager", "league of legends": "League of Legends", "netflix series": "Netflix series"}
TOPIC_CATS = [("Gaming", ("Gaming", "เกม")), ("Entertainment", ("Entertainment", "บันเทิง")), ("Music", ("Music", "เพลง"))]


def rising(p):
    """Keywords in trending titles that grew most from the first to the second week."""
    lang = lang_of(p)
    T = _T(lang)
    df = youtube("trends_emerging_keywords")
    if (e := need(df, "trends_emerging_keywords.csv")):
        return e
    d = df[df.keyword.isin(KEYWORDS)].sort_values("growth_percentage_points")
    i = 1 if lang == "th" else 0
    names = [KEYWORDS[k][i] for k in d.keyword]
    colors = [BRAND if k == "gta" else ACCENT if k in ("doomsday", "avengers") else FADED for k in d.keyword]
    fig = go.Figure(go.Bar(y=names, x=d.growth_percentage_points, orientation="h", marker_color=colors, cliponaxis=False,
                           text=[f"+{v:.1f}" for v in d.growth_percentage_points], textposition="outside",
                           customdata=list(zip(d.early_prevalence_pct, d.late_prevalence_pct)),
                           hovertemplate="%{y}: %{customdata[0]:.1f}% → %{customdata[1]:.1f}% " + T("of titles", "ของชื่อคลิป") + "<extra></extra>"))
    top = df.sort_values("growth_percentage_points").iloc[-1]
    title = claim(T(f"GTA took over: it went from {top.early_prevalence_pct:.0f}% to {top.late_prevalence_pct:.0f}% of trending titles in a week",
                    f"GTA ยึดหน้าจอ: จาก {top.early_prevalence_pct:.0f}% เป็น {top.late_prevalence_pct:.0f}% ของชื่อคลิปติดเทรนด์ในสัปดาห์เดียว"),
                  T("Rise in the share of trending video titles with each word, first week to second week (percentage points)",
                    "ส่วนที่เพิ่มขึ้นของสัดส่วนชื่อคลิปติดเทรนด์ที่มีคำนั้น จากสัปดาห์แรกถึงสัปดาห์ที่สอง (จุดเปอร์เซ็นต์)"))
    fig.update_xaxes(range=[0, 11], showgrid=False)
    return base_layout(fig, title, height=420, legend=False)


def daily_keywords(p):
    """Share of trending titles mentioning GTA, Doomsday and trailer, day by day."""
    lang = lang_of(p)
    T = _T(lang)
    df = youtube("trends_daily_keyword_trends")
    if (e := need(df, "trends_daily_keyword_trends.csv")):
        return e
    fig = go.Figure()
    pts = []
    for k, color, width in (("trailer", FADED, 3), ("doomsday", ACCENT, 3.5), ("gta", BRAND, 4)):
        d = df[df.keyword == k].sort_values("extraction_date")
        xs = [(_day(x, lang).rsplit(" ", 1)[0] if lang == "th" else date.fromisoformat(x).strftime("%b ") + str(date.fromisoformat(x).day)) for x in d.extraction_date]
        fig.add_scatter(x=xs, y=d.prevalence_pct, mode="lines", line=dict(color=color, width=width), name=KEYWORDS[k][1 if lang == "th" else 0],
                        hovertemplate="%{x}: %{y:.1f}%<extra>" + KEYWORDS[k][0] + "</extra>")
        pts.append(dict(x=len(xs) - 1, y=d.prevalence_pct.iloc[-1], text=f"{KEYWORDS[k][0]} {d.prevalence_pct.iloc[-1]:.0f}%", color=color if k != "trailer" else MUTED, bold=k == "gta"))
    g = df[df.keyword == "gta"].sort_values("extraction_date")
    peak = g.loc[g.prevalence_pct.idxmax()]
    title = claim(T(f"GTA videos peaked at {peak.prevalence_pct:.0f}% of the trending list on {_day(peak.extraction_date, lang).rsplit(',', 1)[0]}",
                    f"คลิป GTA พุ่งสูงสุดที่ {peak.prevalence_pct:.0f}% ของรายการติดเทรนด์ เมื่อ {_day(peak.extraction_date, lang).rsplit(' ', 1)[0]}"),
                  T("Share of trending video titles mentioning each word, by day", "สัดส่วนชื่อคลิปติดเทรนด์ที่มีคำนั้น รายวัน"))
    fig.update_xaxes(type="category", range=[-0.3, len(g) - 0.7], nticks=6)
    fig.update_yaxes(ticksuffix="%", rangemode="tozero")
    from charts_base import end_labels
    end_labels(fig, pts)
    return base_layout(fig, title, height=360, legend=False)


def topics(p):
    """Most common topics among trending videos in one category (Gemini labels from titles)."""
    lang = lang_of(p)
    T = _T(lang)
    c = p.get("category", "Gaming")
    df = youtube("sentiment_content_topics_by_category")
    if (e := need(df, "sentiment_content_topics_by_category.csv")):
        return e
    d = df[df.category_name == c].copy()
    d["topic"] = d.topic.replace({"gta 6 gameplay": "gta 6"})          # one topic, two labels
    d = d.groupby("topic", as_index=False).videos.sum().sort_values("videos", ascending=False).head(6).iloc[::-1]
    names = [(TOPIC_TH if lang == "th" else TOPIC_EN).get(t, t.capitalize() if lang == "en" else t) for t in d.topic]
    top = d.iloc[-1]
    fig = go.Figure(go.Bar(y=names, x=d.videos, orientation="h", marker_color=[FADED] * (len(d) - 1) + [BRAND], cliponaxis=False,
                           text=[f"{v:,}" for v in d.videos], textposition="outside", hovertemplate="%{y}: %{x:,} " + T("videos", "คลิป") + "<extra></extra>"))
    tname = (TOPIC_TH if lang == "th" else TOPIC_EN).get(top.topic, top.topic)
    second = d.iloc[-2]
    title = claim(T(f"In {c}, {tname} led with {int(top.videos):,} trending videos, {top.videos / second.videos:.1f} times the next topic",
                    f"หมวด{cat(c, lang)} {tname} นำด้วยคลิปติดเทรนด์ {int(top.videos):,} คลิป มากกว่าหัวข้อถัดไป {top.videos / second.videos:.1f} เท่า"),
                  T("Trending videos by topic (Gemini label from each title), US, CA, GB and AU", "คลิปติดเทรนด์แยกตามหัวข้อ (Gemini ติดป้ายจากชื่อคลิป) สหรัฐฯ แคนาดา สหราชอาณาจักร ออสเตรเลีย"))
    fig.update_xaxes(range=[0, top.videos * 1.18], showgrid=False)
    return base_layout(fig, title, height=330, legend=False)


CHARTS = {"rising": rising, "daily_keywords": daily_keywords, "topics": topics, "comment_length": comment_length, "mood": mood, "trending_gap": trending_gap, "by_length": by_length, "by_kind": by_kind, "gaming_best": gaming_best, "rank": rank,
          "accuracy": accuracy, "neg_by_method": neg_by_method, "hype_check": hype_check, "method_gap": method_gap}


# ---------- numbers for the text ----------

def _summary():
    sh = youtube("sentiment_feeling_shares_by_category")
    if sh.empty:
        return None
    s = sh.set_index(["category_name", "group"])
    cov = coverage()
    tvc = youtube("sentiment_trending_vs_control_by_category")
    pairs = youtube("sentiment_matched_pairs_trending_vs_control").set_index("method").loc["xlmr"]
    gem = youtube("sentiment_gemini_shares_random_sample").set_index("group").loc["both"]
    acc = youtube("sentiment_method_accuracy_vs_hand_labels").set_index("method").accuracy
    cs = youtube("sentiment_content_sentiment").set_index(["field", "label"])
    gb = youtube("sentiment_gaming_best_vs_worst_features")
    gb = gb[gb.winner_definition.str.startswith("sentiment")].set_index("feature")
    rk = youtube("sentiment_by_best_rank").set_index("rank_group")
    corr = youtube("sentiment_performance_correlation").set_index("performance").spearman
    ln = youtube("sentiment_trending_vs_control_by_video_length").set_index("video_length")
    cl = youtube("sentiment_by_comment_length_xlmr")
    clp = cl.groupby("comment_length").apply(lambda g: (g.xlmr_negative * g.comments).sum() / g.comments.sum())
    labels = int(youtube("sentiment_method_accuracy_vs_hand_labels").labelled_by_you.iloc[0])
    return dict(s=s, cov=cov, tvc=tvc, pairs=pairs, gem=gem, acc=acc, cs=cs, gb=gb, rk=rk, corr=corr, ln=ln, clp=clp, labels=labels,
                comments=int(cl.comments.sum()))


def _coldest(s, lang):
    """The most negative category and the range of the categories other than Music (all videos)."""
    b = s.xs("both", level="group").drop("All categories").negative
    rest = b.drop("Music")
    return dict(coldest=cat(b.idxmax(), lang), coldest_neg=pct(b.max()), rest_lo=pct(rest.min()), rest_hi=pct(rest.max()))


def _ai_facts():
    ag = youtube("sentiment_method_agreement").set_index("pair").agreement
    g = youtube("sentiment_gemini_shares_random_sample").set_index("group")
    r = g.loc["both"]
    neg = [r.vader_negative_same_comments, r.gemini_negative, r.xlmr_negative_same_comments]
    d = youtube("sentiment_trending_vs_control_xlmr_difference").set_index("metric").trending_minus_control
    pr = youtube("sentiment_popular_videos_gemini_reading")
    ng = pr[pr.group == "negative"]
    return dict(agree_xg=pct(ag["XLM-RoBERTa vs Gemini"]), agree_vg=pct(ag["VADER vs Gemini"]), agree_vx=pct(ag["VADER vs XLM-RoBERTa"]),
                neg_lo=pct(min(neg)), neg_hi=pct(max(neg)), neg_vader=pct(neg[0]), neg_gem=pct(neg[1]), neg_xlmr=pct(neg[2]), sample=int(r.comments),
                gem_tr=pct(g.loc["trending", "gemini_negative"], 1), gem_ct=pct(g.loc["control", "gemini_negative"], 1),
                xlmr_gap=f"{abs(d['xlmr_negative']) * 100:.1f}", vader_gap=f"{abs(d['vader_negative']) * 100:.1f}",
                hype_gta=int(ng.title.str.contains("GTA|Grand Theft Auto", case=False).sum()), hype_neg=int((ng.tone == "negative").sum()),
                hype_pos=int((ng.tone == "positive").sum()), hype_mixed=int((ng.tone == "mixed").sum()))


def kpis_categories(lang="en"):
    m = _summary()
    if m is None:
        return []
    T = _T(lang)
    s, c, f = m["s"], _coldest(m["s"], lang), facts(lang)
    return [(f"{pct(s.loc[('Music', 'both'), 'negative'])}%", T("negative comments on music videos", "คอมเมนต์เชิงลบในมิวสิกวิดีโอ")),
            (f"{c['rest_lo']}-{c['rest_hi']}%", T("negative in every other category", "คอมเมนต์เชิงลบในหมวดอื่นทั้งหมด")),
            (f"{f['gta_n']}", T(f"of {f['trend']} trending videos scored were about GTA 6", f"จาก {f['trend']} คลิปติดเทรนด์ที่วิเคราะห์ เป็นเรื่อง GTA 6")),
            (f"{f['comments']}", T("comments read by three AI models", "คอมเมนต์ที่ให้ AI 3 โมเดลอ่าน"))]


def kpis_trending(lang="en"):
    f = facts(lang)
    if not f:
        return []
    T = _T(lang)
    return [(f"{f['pair_share']}%", T("of matched pairs: the trending video drew warmer comments", "ของคู่ที่จับคู่กัน วิดีโอติดเทรนด์ได้คอมเมนต์อบอุ่นกว่า")),
            (f["pairs"], T("trending and non-trending pairs compared", "คู่วิดีโอติดเทรนด์และไม่ติดเทรนด์ที่เปรียบเทียบ")),
            (f"{f['top10']}%", T("negative comments on top-10 videos", "คอมเมนต์เชิงลบในวิดีโอที่ติด 10 อันดับแรก")),
            (f["views_r"], T("correlation between views and mood: none", "สหสัมพันธ์ระหว่างยอดวิวกับอารมณ์คอมเมนต์: ไม่มี"))]


def kpis_ai(lang="en"):
    f = facts(lang)
    if not f:
        return []
    T = _T(lang)
    return [(f"{f['acc_gem']}%", T("Gemini's match with my hand labels", "Gemini ตอบตรงกับป้ายที่ฉันติดเอง")),
            (f"{f['acc_vader']}%", T("VADER's, the classic word-list method", "VADER วิธีรายการคำแบบดั้งเดิม")),
            (f"{f['neg_lo']}-{f['neg_hi']}%", T("negative, depending on the model", "เชิงลบ แล้วแต่ว่าใช้โมเดลไหน")),
            (f"{f['hype_neg']} / 10", T("\"most negative\" popular videos Gemini read as negative", "คลิปยอดนิยมที่ \"ลบที่สุด\" ที่ Gemini อ่านว่าลบจริง"))]


def kpis_viewers(lang="en"):
    f = facts(lang)
    if not f:
        return []
    T = _T(lang)
    return [(f"{f['gem_pos']}%", T("of comments are positive (Gemini)", "ของคอมเมนต์เป็นเชิงบวก (Gemini)")),
            (f"{f['gem_neg']}%", T("are negative: most comments are not hostile", "เป็นเชิงลบ คอมเมนต์ส่วนใหญ่ไม่ได้ร้าย")),
            (f"{f['long_neg']}%", T("of long comments are critical", "ของคอมเมนต์ยาวเป็นการวิจารณ์")),
            (f"{f['hype_neg']} / 10", T("\"most negative\" popular videos that were really negative", "คลิปยอดนิยมที่ \"ลบที่สุด\" ที่ลบจริง"))]


kpis = kpis_categories


def facts(lang="en") -> dict:
    m = _summary()
    if m is None:
        return {}
    s, cs, gb, rk, ln, clp, cov = m["s"], m["cs"], m["gb"], m["rk"], m["ln"], m["clp"], m["cov"]
    sep = "และ" if lang == "th" else " and "
    clear = m["tvc"][m["tvc"].clear_difference & m["tvc"].enough_videos].category_name.tolist()
    clear_txt = (", ".join(cat(c, lang) for c in clear[:-1]) + sep + cat(clear[-1], lang)) if lang == "en" else " ".join(cat(c, lang) for c in clear[:-1]) + " และ" + cat(clear[-1], lang)
    trend_n = int(s.loc[("All categories", "trending"), "videos"])
    videos = int(s.loc[("All categories", "both"), "videos"])
    return dict(
        countries=cov.get("Countries (regions)", "24"), days=cov.get("Days collected", "16"),
        d0=_day(cov["First day of trending data"], lang), d1=_day(cov["Last day of trending data"], lang),
        videos=f"{videos:,}", trend=f"{trend_n:,}", ctrl=f"{int(s.loc[('All categories', 'control'), 'videos']):,}",
        per=f"{m['comments'] / videos:.0f}", comments=f"{m['comments']:,}",
        music_neg=pct(s.loc[("Music", "both"), "negative"]), music_pos=pct(s.loc[("Music", "both"), "positive"]),
        gaming_neg=pct(s.loc[("Gaming", "both"), "negative"]), **_coldest(s, lang),
        gem_pos=pct(m["gem"].gemini_positive), gem_neu=pct(m["gem"].gemini_neutral), gem_neg=pct(m["gem"].gemini_negative),
        pair_share=pct(m["pairs"].share_pairs_trending_more_positive), pairs=f"{int(m['pairs'].pairs):,}", clear_list=clear_txt,
        gta_n=f"{int(cs.loc[('gta6', 'yes'), 'videos']):,}", gta_neg=pct(cs.loc[("gta6", "yes"), "xlmr_negative"]),
        other_neg=pct(cs.loc[("gta6", "no"), "xlmr_negative"]),
        g_n=f"{int(gb.loc['videos', 'all_gaming']):,}",
        gp_top=pct(gb.loc["share gameplay or stream", "top_group"]), gp_bot=pct(gb.loc["share gameplay or stream", "bottom_group"]),
        nc_top=pct(gb.loc["share news or commentary", "top_group"]), nc_bot=pct(gb.loc["share news or commentary", "bottom_group"]),
        eng_top=pct(gb.loc["median engagement rate", "top_group"], 1), eng_bot=pct(gb.loc["median engagement rate", "bottom_group"], 1),
        views_top=f"{gb.loc['median views', 'top_group'] / 1000:.0f}", views_bot=f"{gb.loc['median views', 'bottom_group'] / 1000:.0f}",
        mv=score(cs.loc[("kind", "music video"), "xlmr_mean"]), news=score(cs.loc[("kind", "news or commentary"), "xlmr_mean"]),
        top10=pct(rk.loc["best rank 1-10", "xlmr_negative"]), low=pct(rk.loc["51 or lower", "xlmr_negative"]),
        views_r=f"{m['corr']['log_views']:.2f}", eng_r=f"{m['corr']['engagement_rate']:.2f}",
        short_gap=score(ln.loc["1-5 min", "xlmr_difference"]),
        long_neg=pct(clp["300 or more"]), short_neg=pct(clp["20-99"]),
        **_ai_facts(),
        acc_vader=pct(m["acc"]["VADER"]), acc_xlmr=pct(m["acc"]["XLM-RoBERTa"]), acc_gem=pct(m["acc"]["Gemini"]), labels=m["labels"],
    )


# ---------- tips ----------
# Category notes are Roni's short summary of the Gemini reading in category_insights.csv and sentiment_gaming_winning_factors.csv
# (the 50 most-liked comments of 15 videos per category). Ideas from the data, not tested advice.
CATEGORY_TIPS = [
    dict(cat="Gaming",
         feel=("Excited and nostalgic around the GTA 6 launch, loyal to creators who cover it in depth, but critical of slow pacing and technical problems.",
               "ตื่นเต้นและคิดถึงความหลังกับการเปิดตัว GTA 6 ภักดีกับครีเอเตอร์ที่ทำคอนเทนต์ลึก แต่วิจารณ์จังหวะเกมที่ช้าและปัญหาทางเทคนิค"),
         love=[("Long, immersive streams and marathons", "สตรีมยาวๆ ที่อินไปด้วยได้ และมาราธอน"),
               ("High-end visuals and technical detail", "ภาพสวยระดับสูงและรายละเอียดทางเทคนิค"),
               ("Genuine, high-energy creators who upload on time", "ครีเอเตอร์ที่เป็นตัวเอง มีพลัง และอัปโหลดตรงเวลา")],
         dislike=[("Slow, dull stretches of gameplay", "ช่วงเกมเพลย์ที่ช้าและน่าเบื่อ"),
                  ("Pressure or secrecy around challenges and prize money", "ความกดดันหรือความไม่โปร่งใสเรื่องชาเลนจ์และเงินรางวัล"),
                  ("Choppy edits and streams that end abruptly", "ตัดต่อกระตุก ข้ามบางช่วง หรือจบสตรีมกะทันหัน")],
         creators=[("Treat big launches as events: long, uncut streams and community watch parties.", "ทำให้การเปิดตัวเกมใหญ่เป็นอีเวนต์: สตรีมยาวไม่ตัด และ watch party กับคอมมูนิตี้"),
                   ("Keep commentary light and the chat calm; pin timestamps for viewers who want the game.", "พูดให้น้อย ดูแลแชทไม่ให้สแปม และปักหมุด timestamp ให้คนที่อยากดูแค่เกม"),
                   ("Upload on a steady schedule; viewers reward reliability.", "อัปโหลดสม่ำเสมอ คนดูให้รางวัลกับความเชื่อถือได้")],
         brands=[("Sponsor long event streams rather than short clips.", "สนับสนุนสตรีมอีเวนต์ยาวๆ มากกว่าคลิปสั้น"),
                 ("Skip scripted, high-pressure segments: viewers notice when a creator is forced.", "เลี่ยงช่วงโฆษณาที่มีสคริปต์หรือกดดัน คนดูรู้ทันทีว่าครีเอเตอร์ถูกบังคับ"),
                 ("Work with long-trusted creators; they drive the most genuine engagement.", "ร่วมงานกับครีเอเตอร์ที่คนดูไว้ใจมานาน จะได้ engagement ที่จริงใจที่สุด")]),
    dict(cat="Music",
         feel=("Loyal and emotional: fans see the music as part of their own story and rally to stream together.",
               "ภักดีและผูกพันทางอารมณ์ แฟนๆ มองเพลงเป็นส่วนหนึ่งของชีวิตตัวเอง และรวมพลังกันสตรีม"),
         love=[("Cinematic videos that tie into the artist's story", "MV แบบภาพยนตร์ที่ต่อกับเรื่องราวของศิลปิน"),
               ("Honest lyrics about growing up and modern stress", "เนื้อเพลงจริงใจเรื่องการเติบโตและความเครียดในชีวิต"),
               ("Collaborations with real vocal chemistry", "การร่วมงานที่เสียงเข้ากันจริงๆ")],
         dislike=[("Weak mastering, flat studio versions", "มาสเตอร์ไม่ดี เวอร์ชันสตูดิโอแบนกว่าตอนแสดงสด"),
                  ("Watered-down or inauthentic cultural elements", "ใส่วัฒนธรรมแบบไม่จริงใจหรือลดทอนจนจืด"),
                  ("Cheap-looking visuals that miss the song's mood", "ภาพดูราคาถูกและไม่เข้ากับอารมณ์เพลง")],
         creators=[("Reward long-time fans with callbacks to earlier work and eras.", "ให้รางวัลแฟนเก่าด้วยการอ้างถึงผลงานหรือยุคก่อนๆ"),
                   ("Invest in sound: fans notice weak mastering.", "ลงทุนกับเสียง แฟนๆ จับได้ถ้ามิกซ์หรือมาสเตอร์ไม่ดี"),
                   ("Treat regional and folk roots with respect.", "นำเสนอรากวัฒนธรรมท้องถิ่นหรือดนตรีพื้นบ้านอย่างให้เกียรติ")],
         brands=[("Partner with artists who have a long history with their fans.", "จับมือกับศิลปินที่ผูกพันกับแฟนมานาน"),
                 ("Avoid gimmicks that clash with the artist's identity.", "เลี่ยงการตลาดแบบลูกเล่นที่ไม่เข้ากับตัวตนของศิลปิน"),
                 ("Lean into cinematic, fashion-forward visuals; fans share them.", "เน้นภาพแบบภาพยนตร์และแฟชั่น แฟนๆ จะช่วยแชร์ต่อ")]),
    dict(cat="Entertainment",
         feel=("Nostalgic with high expectations: deeply invested in characters, and quick to call out content that feels misleading or unoriginal.",
               "คิดถึงความหลังและคาดหวังสูง ผูกพันกับตัวละคร และพร้อมวิจารณ์ทันทีถ้าคอนเทนต์ดูหลอกหรือไม่สร้างสรรค์"),
         love=[("Reunions of iconic characters and casts", "การกลับมารวมตัวของตัวละครและนักแสดงในตำนาน"),
               ("Cinema-level production", "งานสร้างระดับภาพยนตร์"),
               ("Grounded, relatable storytelling", "การเล่าเรื่องที่จับต้องได้และเข้าถึงง่าย")],
         dislike=[("Trailers that give away the plot, and clickbait", "ตัวอย่างที่สปอยล์เนื้อเรื่อง และ clickbait"),
                  ("Losing a series' original charm", "ซีรีส์ที่เสียเสน่ห์เดิมไป"),
                  ("Endless remakes", "รีเมกไม่รู้จบ")],
         creators=[("Tease, don't reveal: trailers that give away the plot get pushback.", "ปล่อยให้ลุ้น อย่าเฉลย ตัวอย่างที่สปอยล์เนื้อเรื่องโดนวิจารณ์"),
                   ("Honour the series' history and lore.", "เคารพประวัติและเรื่องราวเดิมของซีรีส์"),
                   ("Engage with fan theories so viewers feel part of it.", "ร่วมเล่นกับทฤษฎีของแฟนๆ ให้คนดูรู้สึกมีส่วนร่วม")],
         brands=[("Nostalgia and legacy talent work well.", "ความคิดถึงและนักแสดงรุ่นเก๋าได้ผลดี"),
                 ("Avoid ragebait marketing; it builds resentment.", "เลี่ยงการตลาดแบบยั่วให้โกรธ เพราะสร้างความไม่พอใจ"),
                 ("Make the promo match the product; misleading clickbait backfires.", "ให้โปรโมตตรงกับของจริง clickbait ที่หลอกคนดูจะย้อนกลับมาทำร้าย")]),
]


def lessons(lang="en") -> dict:
    f = facts(lang)
    if not f:
        return {}
    T = _T(lang)
    return dict(general=[
        (T("Track engagement, not views", "ดู engagement ไม่ใช่ยอดวิว"),
         T(f"Views say nothing about how people feel (correlation {f['views_r']}). Engagement rate goes with warmer comments ({f['eng_r']}), so likes and replies are the better sign of a happy audience.",
           f"ยอดวิวไม่ได้บอกว่าคนรู้สึกอย่างไร (สหสัมพันธ์ {f['views_r']}) แต่อัตรา engagement ไปด้วยกันกับคอมเมนต์ที่อบอุ่นกว่า ({f['eng_r']}) ยอดไลก์และการตอบกลับจึงเป็นสัญญาณที่ดีกว่าว่าคนดูพอใจ")),
        (T("Show more, talk less", "โชว์ให้มาก พูดให้น้อย"),
         T(f"The best-received Gaming videos were {f['gp_top']}% straight gameplay and only {f['nc_top']}% news or commentary. Across YouTube, opinion content draws the coldest comments of any kind ({f['news']}).",
           f"วิดีโอเกมที่คนชอบที่สุดเป็นเกมเพลย์ล้วน {f['gp_top']}% และเป็นข่าวหรือคอมเมนต์แค่ {f['nc_top']}% ทั่วทั้ง YouTube คอนเทนต์แนวแสดงความเห็นได้คอมเมนต์เย็นชาที่สุด ({f['news']})")),
        (T("Short videos gain the most from trending", "วิดีโอสั้นได้ประโยชน์จากการติดเทรนด์มากที่สุด"),
         T(f"Trending videos of 1 to 5 minutes scored {f['short_gap']} above similar videos that did not trend, the clearest gap of any length.",
           f"วิดีโอติดเทรนด์ยาว 1-5 นาทีได้คะแนนสูงกว่าวิดีโอที่ไม่ติดเทรนด์ {f['short_gap']} เป็นช่องว่างที่ชัดที่สุดในทุกความยาว")),
        (T("Read long comments as free feedback", "อ่านคอมเมนต์ยาวเป็น feedback ฟรี"),
         T(f"{f['long_neg']}% of comments of 300 characters or more are negative, against {f['short_neg']}% of short ones. Long comments are where viewers explain what to fix.",
           f"คอมเมนต์ที่ยาว 300 ตัวอักษรขึ้นไปเป็นเชิงลบ {f['long_neg']}% เทียบกับ {f['short_neg']}% ของคอมเมนต์สั้น คอมเมนต์ยาวคือที่ที่คนดูบอกว่าควรแก้อะไร")),
    ])


def tips(lang="en") -> dict:
    T = _T(lang)
    i = 1 if lang == "th" else 0
    cats = [dict(name=cat(c["cat"], lang), feel=c["feel"][i], love=[t[i] for t in c["love"]], dislike=[t[i] for t in c["dislike"]],
                 creators=[t[i] for t in c["creators"]], brands=[t[i] for t in c["brands"]]) for c in CATEGORY_TIPS]
    return dict(general=[], cats=cats, label=T("Gemini API result", "ผลจาก Gemini API"),
                love=T("Viewers love", "คนดูชอบ"), dislike=T("Viewers push back on", "คนดูไม่ปลื้ม"),
                creators=T("For creators", "สำหรับครีเอเตอร์"), brands=T("For brands", "สำหรับแบรนด์"))


# Clips picked to show each topic; viewer notes are Roni's short summary of the Gemini reading in category_video_summaries.csv
# (the 50 most-liked comments of each video). The quote is a real comment, checked by code to appear in the comments.
CLIPS = {
    "Gaming": [
        dict(id="qSyo5d-dVzA", what=("A 24-hour launch stream. Viewers were amazed by the endurance and felt part of a historic night.",
                                     "สตรีมเปิดตัว 24 ชั่วโมง คนดูทึ่งกับความอึด และรู้สึกได้เป็นส่วนหนึ่งของคืนประวัติศาสตร์")),
        dict(id="ymCHX_Dcc-U", what=("Starting with nothing and building up. Fans who waited 13 years said it felt exactly how GTA 6 should.",
                                     "เริ่มจากศูนย์แล้วไต่ขึ้นไป แฟนที่รอมา 13 ปีบอกว่านี่แหละความรู้สึกที่ GTA 6 ควรเป็น")),
        dict(id="_yl5ELcmugI", what=("The official launch video became a meeting point for a whole generation celebrating, and joking about who did not make it.",
                                     "คลิปเปิดตัวอย่างเป็นทางการกลายเป็นที่รวมตัวของคนทั้งรุ่นที่มาฉลอง และแซวกันว่าใครรอไม่ไหว")),
    ],
    "Entertainment": [
        dict(id="Wb8Tq_HD4E8", what=("Nostalgia at full volume: the Avengers, X-Men and Fantastic Four together. The main worry is too many characters.",
                                     "ความคิดถึงเต็มพิกัด Avengers, X-Men และ Fantastic Four มาเจอกัน ความกังวลหลักคือตัวละครเยอะเกินไป")),
        dict(id="Fg0jyss_YnU", what=("A second, shorter teaser drew more mixed comments: fans joked that Marvel was teasing them too much.",
                                     "ทีเซอร์สั้นตัวที่สองได้คอมเมนต์ปนกันมากขึ้น แฟนๆ แซวว่า Marvel แกล้งให้ลุ้นมากเกินไป")),
    ],
    "Music": [
        dict(id="SGovymtCzvA", what=("Fans praised a music video that felt like a high-budget action film, and rallied to stream it.",
                                     "แฟนๆ ชม MV ที่ดูเหมือนหนังแอ็กชันทุนสูง และรวมพลังกันสตรีม")),
        dict(id="dE_Ro8Sac2M", what=("Viewers loved the storytelling, the contrast between a sweet world and a dark past.",
                                     "คนดูชอบการเล่าเรื่อง ความต่างระหว่างโลกที่หวานกับอดีตที่มืดมน")),
        dict(id="zdz8swOQUqw", what=("A Punjabi hit welcomed as proof the singer never went away.", "เพลงฮิตปัญจาบที่แฟนๆ ต้อนรับว่าเป็นหลักฐานว่าศิลปินไม่เคยหายไปไหน")),
    ],
}


def clips(category):
    def build(lang="en"):
        df = youtube("category_video_summaries")
        if df.empty:
            return []
        rows = df.set_index("video_id")
        i = 1 if lang == "th" else 0
        out = []
        for c in CLIPS[category]:
            if c["id"] not in rows.index:
                continue
            r = rows.loc[c["id"]]
            q = str(r.quote) if str(r.quote) != "nan" else ""
            words = q.split()
            if len(words) > 22:
                q = " ".join(words[:22]) + "…"
            out.append(dict(title=r.title, channel=r.channel, tone=r.tone, what=c["what"][i], quote=q,
                            url=f"https://www.youtube.com/watch?v={c['id']}",
                            tone_label={"positive": ("Mostly positive", "ส่วนใหญ่บวก"), "mixed": ("Mixed", "ปนกัน"), "negative": ("Mostly negative", "ส่วนใหญ่ลบ")}.get(r.tone, (r.tone, r.tone))[i]))
        return out
    return build


def kpis_watching(lang="en"):
    cb = youtube("content_by_category")
    tp = youtube("sentiment_content_topics_by_category")
    kw = youtube("trends_emerging_keywords").set_index("keyword")
    if cb.empty:
        return []
    T = _T(lang)
    total = int(cb.videos.sum())
    g = int(cb.set_index("category_name").videos["Gaming"])
    dd = int(tp[tp.topic == "avengers doomsday"].videos.sum())
    return [(f"{total:,}", T("trending videos, US, CA, GB and AU", "คลิปติดเทรนด์ใน 4 ประเทศ")),
            (f"{g / total * 100:.0f}%", T("of them were Gaming", "เป็นหมวดเกม")),
            (f"+{kw.loc['gta', 'growth_percentage_points']:.1f} pts", T("rise of GTA in trending titles in a week", "GTA ในชื่อคลิปติดเทรนด์เพิ่มขึ้นในหนึ่งสัปดาห์")),
            (f"{dd}", T("trending videos about Avengers: Doomsday", "คลิปติดเทรนด์เรื่อง Avengers: Doomsday"))]


def facts_watching(lang="en"):
    f = facts(lang)
    cb = youtube("content_by_category").set_index("category_name")
    tp = youtube("sentiment_content_topics_by_category")
    kw = youtube("trends_emerging_keywords").set_index("keyword")
    t = tp.set_index(["category_name", "topic"]).videos
    total = int(cb.videos.sum())
    f.update(
        w_total=f"{total:,}", w_gaming=f"{int(cb.videos['Gaming']):,}", w_gaming_share=f"{cb.videos['Gaming'] / total * 100:.0f}",
        w_music=f"{int(cb.videos['Music']):,}", w_ent=f"{int(cb.videos['Entertainment']):,}",
        w_music_views=f"{cb.avg_views['Music'] / 1e6:.1f}", w_gaming_views=f"{cb.avg_views['Gaming'] / 1e6:.2f}", w_ent_views=f"{cb.avg_views['Entertainment'] / 1e6:.1f}",
        w_gta=f"{int(t[('Gaming', 'gta 6')] + t.get(('Gaming', 'gta 6 gameplay'), 0)):,}", w_roblox=f"{int(t[('Gaming', 'roblox')]):,}", w_mc=f"{int(t[('Gaming', 'minecraft')]):,}",
        w_dd_ent=f"{int(t[('Entertainment', 'avengers doomsday')]):,}", w_dd_all=f"{int(tp[tp.topic == 'avengers doomsday'].videos.sum()):,}",
        w_gta_ent=f"{int(t[('Entertainment', 'gta 6')]):,}",
        w_gta0=f"{kw.loc['gta', 'early_prevalence_pct']:.0f}", w_gta1=f"{kw.loc['gta', 'late_prevalence_pct']:.0f}",
        w_dd0=f"{kw.loc['doomsday', 'early_prevalence_pct']:.1f}", w_dd1=f"{kw.loc['doomsday', 'late_prevalence_pct']:.1f}",
        w_react=f"{kw.loc['reaction', 'early_prevalence_pct']:.1f}", w_react1=f"{kw.loc['reaction', 'late_prevalence_pct']:.1f}",
        w_eng_music=f"{cb.avg_engagement_rate['Music'] * 100:.1f}", w_eng_gaming=f"{cb.avg_engagement_rate['Gaming'] * 100:.1f}",
    )
    return f
