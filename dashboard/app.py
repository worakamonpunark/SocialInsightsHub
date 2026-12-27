"""Social Insights Hub (Flask): data stories, news-site style. Charts follow the TrendLens dashboard's chart code.

Run from the SocialInsightsHub folder:   python dashboard/app.py      then open http://127.0.0.1:5000  (Thai: /th/)
Save as a website:                       python dashboard/export_static.py   (writes site/, which GitHub Pages publishes)
Needs:                                   pip install -r requirements.txt

What is where: stories.py (the stories and their text), facts.py (numbers in the text), ageing.py / wildfire.py (charts),
i18n.py (Thai and English labels), templates/ and static/ (the look).
"""
from __future__ import annotations

import hashlib
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from flask import Flask, Response, abort, render_template, request, url_for  # noqa: E402

import ageing  # noqa: E402
import subway  # noqa: E402
import wildfire  # noqa: E402
import youtube  # noqa: E402
from charts_base import empty  # noqa: E402
from facts import FACTS  # noqa: E402
from i18n import UI, tx  # noqa: E402
from stories import BY_KEY, PLACES, STORIES, THEMES  # noqa: E402

CHART_MODULES = {"ageing": ageing.CHARTS, "wildfire": wildfire.CHARTS, "subway": subway.CHARTS, "youtube": youtube.CHARTS}
GITHUB = "https://github.com/worakamonpunark/SocialInsightsHub"
SITE_URL = "https://socialinsightshub.com"   # public address: share cards (og:url, og:image) and sitemap.xml


def _load_env(path: Path) -> None:
    """Read KEY=value lines from the project's inf.env file (kept out of git) into the environment."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env(Path(__file__).resolve().parents[1] / "inf.env")
# Google Analytics 4 measurement ID, from inf.env (see .env.example). Not set = no tracking code on the pages.
GA_ID = os.getenv("GA_ID", "")


def _fill(text, facts):
    try:
        return text.format(**facts)
    except (KeyError, IndexError, ValueError):
        return text


def read_minutes(story, lang):
    words = sum(len(str(tx(b[1], "en")).split()) for b in story["blocks"] if b[0] in ("p", "h2"))
    charts = sum(1 for b in story["blocks"] if b[0] == "chart")
    return max(2, math.ceil(words / 200 + charts * 0.5))


def create_app() -> Flask:
    app = Flask(__name__)

    @app.context_processor
    def inject():
        ep = request.endpoint or ""
        lang = "th" if ep.endswith("_th") else "en"
        base = ep.removesuffix("_th")
        args = dict(request.view_args or {})

        def link(page="home", to=None, **kw):
            to = to or lang
            return url_for(page + ("_th" if to == "th" else ""), **kw)

        def T(value):
            return tx(value, lang)

        def asset(name):   # file link with a version from its content, so browsers fetch the new file after each change
            data = (Path(app.static_folder) / name).read_bytes()
            return url_for("static", filename=name, v=hashlib.md5(data).hexdigest()[:8])

        return dict(lang=lang, T=T, UI=UI, link=link, asset=asset, has_static=lambda name: (Path(app.static_folder) / name).exists(), PLACES=PLACES, THEMES=THEMES, GITHUB=GITHUB, GA_ID=GA_ID, SITE_URL=SITE_URL, page_path=request.path,
                    en_url=link(base or "home", "en", **args), th_url=link(base or "home", "th", **args),
                    minutes=lambda s: read_minutes(s, lang))

    def home():
        ready = [s for s in STORIES if s["status"] == "ready"]
        featured = next((s for s in ready if s.get("featured")), ready[0])
        return render_template("home.html", featured=featured, stories=STORIES)

    def story(key):
        s = BY_KEY.get(key)
        if s is None or s["status"] != "ready":
            abort(404)
        lang = "th" if (request.endpoint or "").endswith("_th") else "en"
        facts = FACTS.get(key, lambda lang: {})(lang)
        blocks = []
        for b in s["blocks"]:
            if b[0] in ("kpis", "table", "tips", "lessons", "clips"):
                blocks.append((b, b[1](lang)))
            elif b[0] in ("p", "h2", "note"):
                blocks.append((b, _fill(tx(b[1], lang), facts)))
            elif b[0] == "next":
                blocks.append((b, BY_KEY.get(b[1])))
            elif b[0] == "method":
                blocks.append((b, [_fill(tx(m, lang), facts) for m in b[1]]))
            else:
                blocks.append((b, None))
        nxt = {b[1] for b in s["blocks"] if b[0] == "next"}
        pool = [o for o in STORIES if o["key"] != key and o["key"] not in nxt and o["status"] == "ready"]
        more, places = [], [p for p in PLACES if p != s["place"]] + [s["place"]]   # one row: other places first, for variety
        while pool and len(more) < 3:
            for pl in places:
                pick = next((o for o in pool if o["place"] == pl), None)
                if pick and len(more) < 3:
                    more.append(pick)
                    pool.remove(pick)
        return render_template("story.html", s=s, blocks=blocks, more=more)

    def place(place):
        return render_template("place.html", place=place, stories=[s for s in STORIES if s["place"] == place])

    def about():
        return render_template("about.html", stories=STORIES)

    def profile():
        return render_template("profile.html")

    for suffix, prefix in (("", ""), ("_th", "/th")):
        app.add_url_rule(f"{prefix}/", "home" + suffix, home)
        app.add_url_rule(f"{prefix}/stories/<key>", "story" + suffix, story)
        app.add_url_rule(f"{prefix}/<any({', '.join(repr(k) for k in PLACES)}):place>", "place" + suffix, place)   # /thailand, /nyc
        app.add_url_rule(f"{prefix}/about", "about" + suffix, about)
        app.add_url_rule(f"{prefix}/veronicapunark", "profile" + suffix, profile)

    @app.route("/api/<module>/<name>")
    def chart_api(module, name):
        func = CHART_MODULES.get(module, {}).get(name)
        if func is None:
            abort(404)
        try:
            fig = func(request.args.to_dict())
        except Exception as error:  # show the problem in the chart instead of a broken page
            fig = empty(f"This chart could not be drawn: {error}")
        return Response(fig.to_json(), mimetype="application/json")

    @app.route("/plotly.min.js")
    def plotly_js():
        from plotly.offline import get_plotlyjs
        return Response(get_plotlyjs(), mimetype="application/javascript", headers={"Cache-Control": "max-age=86400"})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("DASHBOARD_PORT", "5000")), debug=False)
