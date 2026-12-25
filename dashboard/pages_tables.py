"""Tables shown in the forecast story."""
from __future__ import annotations

import ageing
from i18n import MODELS_TH, label, year


def backtest_table(lang):
    r = ageing.forecast_results()
    if r is None:
        return dict(cols=[], rows=[])
    yrs = list(r["test"].index)
    th = lang == "th"
    cols = ["โมเดล" if th else "Model", "MAPE"] + [(f"ปี {year(y, lang)}: ค่าทำนาย เทียบ ค่าสำรวจ" if th else f"{y}: predicted vs survey") for y in yrs]
    rows = [[label(x["model"], MODELS_TH, lang) + (" ✓" if x["model"] == r["best"] else ""), f"{x['mape']:.2f}%"] +
            [f"{x['preds'][y] / 1e6:.2f}M vs {r['test'][y] / 1e6:.2f}M" for y in yrs] for x in r["scores"]]
    return dict(cols=cols, rows=rows)


def forecast_table(lang):
    r = ageing.forecast_results()
    if r is None:
        return dict(cols=[], rows=[])
    yrs = [y for y in (2030, 2035, 2040) if y in r["future"]]
    cols = ["ปี" if lang == "th" else "Year"] + [label(m, MODELS_TH, lang) + (" ✓" if m == r["best"] else "") for m in r["forecasts"]]
    rows = [[(f"{y + 543} ({y})" if lang == "th" else f"{y} (พ.ศ. {y + 543})")] + [f"{f.loc[y, 'mean'] / 1e6:.1f}M" for f in r["forecasts"].values()] for y in yrs]
    return dict(cols=cols, rows=rows)


