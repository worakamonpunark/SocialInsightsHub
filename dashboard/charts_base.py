"""One look for every chart (taken from the TrendLens dashboard): larger text, soft grid, legend above, claim titles."""
from __future__ import annotations

import re
import textwrap

import plotly.graph_objects as go

from palette import GRID, INK, MUTED


def base_layout(fig: go.Figure, title: str | None = None, height: int = 380, legend: bool = True) -> go.Figure:
    extra = 24 * title.count("<br>") if title else 0
    right = max(24, fig.layout.margin.r or 0)          # keep room made for direct labels
    fig.update_layout(
        template="plotly_white", height=int(height * 1.12) + extra,
        title=dict(text=f"<b>{title}</b>", x=0, xanchor="left", y=0.98, yref="container", yanchor="top", pad=dict(t=12),
                   font=dict(size=17, color=INK)) if title else None,
        margin=dict(l=12, r=right, t=((112 if legend else 62) + extra) if title else (50 if legend else 24), b=14),
        font=dict(family="Inter, Segoe UI, Sarabun, system-ui, sans-serif", size=14, color=INK),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, traceorder="normal", font=dict(size=14), itemsizing="constant"),
        showlegend=legend,
        hoverlabel=dict(font_size=14, bgcolor="#202124", bordercolor="#202124", font_color="white"), bargap=0.32, bargroupgap=0.06,
        plot_bgcolor="white", paper_bgcolor="white", uniformtext=dict(minsize=12, mode="hide"))
    axis = dict(gridcolor=GRID, zerolinecolor="#aab1bb", automargin=True, tickfont=dict(size=13, color=INK),
                title_font=dict(size=13, color=MUTED), linecolor="#d9dde3", ticks="outside", tickcolor="#d9dde3")
    fig.update_xaxes(**axis)
    fig.update_yaxes(**axis)
    return fig


def empty(message: str, height: int = 240) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=message, showarrow=False, font=dict(size=14, color=MUTED), x=0.5, y=0.5, xref="paper", yref="paper")
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return base_layout(fig, height=height, legend=False)


def claim(text: str, sub: str | None = None, width: int = 62) -> str:
    """A claim title: one sentence saying what to see, built from the numbers (never typed by hand)."""
    text = str(text)
    lines = "<br>".join(textwrap.wrap(text[:1].upper() + text[1:], width, break_on_hyphens=False))
    if sub:
        lines += f'</b><br><span style="font-size:13px;font-weight:normal;color:{MUTED}">{sub}</span><b>'
    return lines


def need(df, what: str):
    return empty(f"Data not found: {what}. Run the project's cleaning script first.") if df.empty else None


def millions(x: float) -> str:
    return f"{x / 1e6:.2f}M"


def end_labels(fig: go.Figure, points: list[dict], gap: float = 0.06, size: int = 13, right: int = 150) -> go.Figure:
    """Direct labels at the right end of lines, so readers do not need a legend.

    points: dicts with x, y, text, color and optionally bold. Labels are nudged apart (by `gap` of the y span)
    so they never overlap, and the right margin is widened to make room for them.
    """
    if not points:
        return fig
    ys = [p["y"] for p in points]
    span = (max(ys) - min(ys)) or abs(max(ys)) or 1
    pts = sorted(points, key=lambda p: p["y"])
    placed = []
    for p in pts:
        y = p["y"]
        if placed and y - placed[-1] < gap * span:
            y = placed[-1] + gap * span
        placed.append(y)
    for p, y in zip(pts, placed):
        txt = f"<b>{p['text']}</b>" if p.get("bold") else p["text"]
        fig.add_annotation(name="endlabel", x=p["x"], y=y, text=txt, showarrow=False, xanchor="left", xshift=8, align="left",
                           font=dict(size=size, color=p.get("color", INK)))
    longest = max(len(re.sub("<[^>]+>", "", p["text"])) for p in points)
    fig.update_layout(margin=dict(r=max(right, min(320, int(longest * size * 0.62) + 20))))
    xs = [x for tr in fig.data if getattr(tr, "x", None) is not None for x in tr.x]
    if fig.layout.xaxis.type == "category":
        xs = []
    if xs and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in xs):   # labels must not stretch a numeric axis
        lo, hi = min(xs), max(xs)
        pad = (hi - lo) * 0.03 or 1
        fig.update_xaxes(range=[lo - pad, hi + pad])
    return fig
