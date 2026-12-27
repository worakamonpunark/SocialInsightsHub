"""Save the whole dashboard as plain HTML files that open without Python, Flask or internet (from the TrendLens dashboard).

    python dashboard/export_static.py          # writes site/ for the web (published by GitHub Pages, see .github/workflows/pages.yml)
    python dashboard/export_static.py --local  # same, but with links that also work when you double-click the files

Links between pages are clean by default (stories/nyc-subway, not stories/nyc-subway.html): GitHub Pages finds the .html
file by itself. Opened straight from the disk, clean links do not work, so use --local to preview without a web server.

How it works: every page is requested from the Flask app (so it shows the same numbers), every chart a page can ask for
(each filter choice) is built in advance and stored inside the page, and a small script (assets/static_shim.js) answers the
page's chart requests from that store; the filters keep working.
"""
from __future__ import annotations

import itertools
import json
import os
import posixpath
import re
import sys
import time
import traceback
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

HERE = Path(__file__).resolve().parent
MAX_COMBINATIONS = 300     # most filter combinations stored for one chart

SHIM = """(function () {
  var store = window.TL_STATIC || {}, real = window.fetch;
  function key(u) {
    try {
      var x = new URL(u, "http://x"), e = [];
      x.searchParams.forEach(function (v, k) { e.push([k, v]); });
      e.sort(function (a, b) { return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0; });
      return x.pathname + "|" + JSON.stringify(e);
    } catch (err) { return u; }
  }
  window.fetch = function (u) {
    var k = key(String(u));
    if (k in store) return Promise.resolve(new Response(store[k], {status: 200, headers: {"Content-Type": "application/json"}}));
    return real ? real.apply(this, arguments) : Promise.reject(new Error("This chart is only available in the live dashboard."));
  };
})();
"""


class _Scan(HTMLParser):
    """Finds the charts of a page and the filter values that can change them."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.charts, self.controls, self._select = {}, [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        if "chart" in cls and a.get("data-chart"):
            try:
                params = json.loads(a.get("data-params") or "{}")
            except ValueError:
                params = {}
            self.charts[a.get("id")] = (a["data-chart"], params)
        elif tag == "select" and a.get("data-param"):
            self._select = dict(charts=(a.get("data-charts") or "").split(), param=a["data-param"], values=[])
            self.controls.append(self._select)
        elif tag == "option" and self._select is not None and "value" in a:
            self._select["values"].append(a["value"])
        elif a.get("data-param") and a.get("data-value") is not None:
            self.controls.append(dict(charts=(a.get("data-charts") or "").split(), param=a["data-param"], values=[a["data-value"]]))

    def handle_endtag(self, tag):
        if tag == "select":
            self._select = None


def _key(path, params):
    return path + "|" + json.dumps(sorted((str(k), str(v)) for k, v in params.items()), separators=(",", ":"), ensure_ascii=False)


def _file_for(url: str) -> str:
    path = url.split("#")[0].split("?")[0]
    if path in ("", "/"):
        return "index.html"
    parts = [p for p in path.strip("/").split("/") if p]
    return "/".join(parts) + ("/index.html" if path.endswith("/") else ".html")


def _clear(folder: Path) -> None:
    """Empty a folder. OneDrive can lock files and folders for a moment, so try again, and leave an empty folder if it stays locked."""
    for p in sorted(folder.rglob("*"), key=lambda q: len(q.parts), reverse=True):      # deepest first
        is_dir = p.is_dir()
        for wait in (0, 0.3, 1, 2):
            time.sleep(wait)
            try:
                os.chmod(p, 0o777)                                                     # OneDrive marks folders read-only
                p.rmdir() if is_dir else p.unlink()
                break
            except FileNotFoundError:
                break
            except OSError as error:
                problem = error
        else:
            if not is_dir:
                raise SystemExit(f"Could not delete {p}\n{problem}\nClose any program that has it open, pause OneDrive, and run this again.")


def _write_sitemap(out: Path, urls: list) -> None:
    """sitemap.xml and robots.txt, so search engines find every page (and know each page's Thai/English twin)."""
    from app import SITE_URL
    def twin(u):                                           # /stories/x <-> /th/stories/x
        return u[3:] or "/" if u.startswith("/th/") else "/th" + u
    rows = []
    for u in urls:
        en, th = (twin(u), u) if u.startswith("/th/") else (u, twin(u))
        alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE_URL}{v}"/>' for l, v in (("en", en), ("th", th)) if v in urls)
        rows.append(f"  <url><loc>{SITE_URL}{u}</loc>{alt}</url>")
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(rows) + "\n</urlset>\n", encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")


def export_static(out_dir=None, clean: bool = True) -> Path:
    """Write the dashboard as HTML files into out_dir (default site/) and return the folder."""
    import common
    from app import create_app
    from stories import PLACES, STORIES
    from plotly.offline import get_plotlyjs

    app = create_app()
    app.config["PROPAGATE_EXCEPTIONS"] = True                # errors reach the export loop with their traceback
    client = app.test_client()
    out = Path(out_dir) if out_dir else common.SITE_DIR
    if out.exists():
        _clear(out)
    (out / "assets").mkdir(parents=True, exist_ok=True)

    urls = []                                  # English (default) and Thai
    with app.test_request_context():
        from flask import url_for
        for suffix in ("", "_th"):
            urls += [url_for("home" + suffix), url_for("about" + suffix), url_for("profile" + suffix)]
            urls += [url_for("place" + suffix, place=p) for p in PLACES]
            urls += [url_for("story" + suffix, key=s["key"]) for s in STORIES if s["status"] == "ready"]
    files = {u: _file_for(u) for u in urls}

    assets = {"/plotly.min.js": "assets/plotly.min.js"}
    (out / "assets" / "plotly.min.js").write_text(get_plotlyjs(), encoding="utf-8")
    for f in (HERE / "static").rglob("*"):                     # stylesheet, scripts, covers
        if f.is_file():
            rel = f.relative_to(HERE / "static").as_posix()
            assets["/static/" + rel] = "assets/" + rel
            (out / "assets" / rel).parent.mkdir(parents=True, exist_ok=True)
            (out / "assets" / rel).write_bytes(f.read_bytes())
    (out / "assets" / "static_shim.js").write_text(SHIM, encoding="utf-8")

    def relink(html: str, here: str) -> str:
        base = posixpath.dirname(here) or "."

        def fix(m):
            attr, value = m.group(1), m.group(2)
            if value.startswith("//") or not value.startswith("/"):
                return m.group(0)
            pure = value.split("#")[0].split("?")[0]
            if pure in assets:
                target = assets[pure]
            elif pure in files:
                target = files[pure]
            else:
                return f'{attr}="#"'
            frag = ("#" + value.split("#", 1)[1]) if "#" in value else ""
            if clean and pure in files:                          # stories/nyc-subway.html -> stories/nyc-subway; th/index.html -> th/
                if posixpath.basename(target) == "index.html":
                    rel = posixpath.relpath(posixpath.dirname(target) or ".", base)
                    link = "./" if rel == "." else rel + "/"
                else:
                    link = posixpath.relpath(target[:-5], base)
                return f'{attr}="{link}{frag}"'
            query = ("?" + value.split("#")[0].split("?", 1)[1]) if pure in assets and "?" in value.split("#")[0] else ""   # keeps ?v=… so browsers fetch a changed file
            return f'{attr}="{posixpath.relpath(target, base)}{query}{frag}"'
        return re.sub(r'\b(href|src|srcset)="([^"]*)"', fix, html)

    def inject(html: str, here: str, store: dict) -> str:
        base = posixpath.dirname(here) or "."
        shim = posixpath.relpath("assets/static_shim.js", base)
        data = json.dumps(store, ensure_ascii=False).replace("</", "<\\/")
        head = f"<script>window.TL_STATIC={data};</script>\n<script src=\"{shim}\"></script>\n"
        return html.replace("</head>", head + "</head>", 1)

    def chart_store(html: str, api: str) -> dict:
        scan = _Scan()
        scan.feed(html)
        store = {}
        for cid, (name, fixed) in scan.charts.items():
            options: dict[str, list[str]] = {k: [str(v)] for k, v in fixed.items()}
            for control in scan.controls:
                if cid in control["charts"]:
                    options.setdefault(control["param"], [])
                    for v in control["values"]:
                        if v not in options[control["param"]]:
                            options[control["param"]].append(v)
            keys = list(options)
            combos = list(itertools.product(*[options[k] for k in keys])) or [()]
            for combo in combos[:MAX_COMBINATIONS]:
                params = dict(zip(keys, combo))
                try:
                    res = client.get(api + name, query_string=params)
                except Exception:                          # a chart that fails: report it, keep exporting
                    failed.append(f"{api + name} {params}")
                    traceback.print_exc()
                    continue
                if res.status_code == 200:
                    store[_key(api + name, params)] = res.get_data(as_text=True)
        return store

    written = 0
    failed: list[str] = []
    for url, file in files.items():
        try:
            res = client.get(url)
        except Exception:                                  # show why a page failed instead of skipping it silently
            print(f"\nERROR while building {url}:")
            traceback.print_exc()
            failed.append(url)
            continue
        if res.status_code != 200:
            print("skipped", url, res.status_code)
            failed.append(url)
            continue
        html = res.get_data(as_text=True)
        m = re.search(r'data-api="([^"]+)"', html)
        store = chart_store(html, m.group(1)) if m else {}
        html = inject(relink(html, file), file, store)
        target = out / file
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
        written += 1

    (out / ".nojekyll").write_text("", encoding="utf-8")       # GitHub Pages: serve the files as they are
    _write_sitemap(out, [u for u, f in files.items() if (out / f).exists()])
    (out / "README.txt").write_text(
        "Social Insights Hub, saved as HTML for socialinsightshub.com (GitHub Pages).\n\n"
        "Links leave out .html, which works on the web server. To browse these files by double-clicking, rebuild with\n"
        "  python dashboard/export_static.py --local\n", encoding="utf-8")
    print(f"Saved {written} pages to {out}")
    if failed:
        print(f"\n{len(failed)} page(s) or chart(s) FAILED, see the errors above:")
        for f in failed:
            print("  -", f)
        sys.exit(1)
    return out


if __name__ == "__main__":
    export_static(clean="--local" not in sys.argv[1:])
