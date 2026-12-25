# Social Insights Hub

A collection of small, self-contained data projects about how society is changing, built on public data from Thailand, New York City and online platforms. Each project answers one question, with its data, code, analysis and findings in one folder. More places, and comparisons between them, will be added over time.

คลังโปรเจควิเคราะห์ข้อมูลขนาดเล็กเกี่ยวกับความเปลี่ยนแปลงของสังคม จากข้อมูลเปิดภาครัฐของไทยและนิวยอร์ก และข้อมูลจากแพลตฟอร์มออนไลน์ แต่ละโปรเจคตอบคำถามหนึ่งข้อ และมีข้อมูล โค้ด การวิเคราะห์ และข้อค้นพบอยู่ในโฟลเดอร์เดียว

**Links.** Website: **https://socialinsightshub.com/** · Code: **https://github.com/worakamonpunark/SocialInsightsHub**

**Quick start**

```bash
pip install -r requirements.txt
python dashboard/app.py               # live site: open http://127.0.0.1:5000
python dashboard/export_static.py     # save it as a website in site/ (GitHub Pages publishes this folder)
```

## Projects · โปรเจค

| Project | Country | Theme | Tools | Status |
|---|---|---|---|---|
| [Thailand's Ageing Society: Who Do Older People Live With?](Elderly%20Care%20Project/) | 🇹🇭 | Ageing, households | Python, Plotly, statsmodels, Quarto, Power BI | ✅ Analysis + forecast |
| [Thailand's Forest Fires: Where, When and Why](Forest%20Fire%20Analysis%20Project/) | 🇹🇭 | Environment | Python ETL, star schema, Power BI | ✅ Dashboard |
| [What Is Making New York's Subway Late?](NYC%20Subway%20Project/) | 🇺🇸 | Transport | Python, Plotly, Tableau | ✅ Story + Tableau |
| [YouTube: What People Watched and Said](YouTube%20Sentiment%20Project/) | 🌐 Digital Life | Social media | Python, XLM-RoBERTa, Gemini API, Plotly | ✅ 4-part story (from team project TrendLens) |

## Headline findings · ข้อค้นพบเด่น

- **Ageing:** People aged 60+ more than doubled from 5.97M (2002) to 14.03M (2024), and the share living alone rose from 7.7% to 12.9%.
  ผู้สูงอายุเพิ่มจาก 5.97 ล้าน (2545) เป็น 14.03 ล้านคน (2567) และสัดส่วนที่อยู่คนเดียวเพิ่มจาก 7.7% เป็น 12.9%
- **Forest fires:** 13,695 fires burned ~321,000 rai in 2021–2023; 92% happen in February–April, and 53% start from gathering forest products.
  ไฟป่า 13,695 ครั้ง เสียหายราว 321,000 ไร่ ในปีงบประมาณ 2564–2566 โดย 92% เกิดช่วง ก.พ.–เม.ย. และ 53% เกิดจากการเก็บหาของป่า
- **NYC subway:** 40% of riders want more reliable service. Delays are 7% below 2022 (Jan–Aug), but infrastructure and equipment now cause 36% of them, up from 23%; N, 6 and L carry a third of that rise.
  ผู้โดยสาร 40% อยากให้รถไฟตรงเวลากว่านี้ ความล่าช้ารวมน้อยกว่าปี 2565 อยู่ 7% แต่สัดส่วนที่มาจากโครงสร้างพื้นฐานและอุปกรณ์เพิ่มจาก 23% เป็น 36% โดยสาย N, 6 และ L คิดเป็นหนึ่งในสามของที่เพิ่มขึ้น

- **YouTube comments:** Music videos get the warmest comments (21% negative); other categories sit at 38–42%. Trending videos drew warmer comments than matched non-trending ones in 66% of 4,540 pairs.
  คอมเมนต์มิวสิกวิดีโออบอุ่นที่สุด (เชิงลบ 21%) หมวดอื่นอยู่ที่ 38–42% และวิดีโอติดเทรนด์ได้คอมเมนต์อบอุ่นกว่าคู่ที่ไม่ติดเทรนด์ใน 66% ของ 4,540 คู่

## Version history · ประวัติเวอร์ชัน

- **v1 (2025):** Power BI dashboards published on the [Social Insights Hub website](https://sites.google.com/socialinsightshub.com/socialinsights/%E0%B8%AB%E0%B8%99%E0%B8%B2%E0%B9%81%E0%B8%A3%E0%B8%81) (Google Sites).
- **v2 (2026, this repo):** each project restructured into a reproducible pipeline with bilingual data, written findings and, for ageing, forecasting. Details in each project's README.

## Repository structure · โครงสร้าง

```
SocialInsightsHub/
├── README.md
├── requirements.txt             # packages for the dashboard and every project
├── dashboard/                   # the website: Flask app, stories, charts, covers
├── site/                        # the website saved as HTML, published by GitHub Pages
├── .github/workflows/pages.yml  # publishes site/ when it changes
├── Elderly Care Project/
├── Forest Fire Analysis Project/
├── NYC Subway Project/
└── YouTube Sentiment Project/   # result tables only (team project TrendLens)
```

Every project follows the same layout:

```
<Project>/
├── README.md        # question, key findings (EN + TH), method, how to run
├── data/raw/        # original files, never edited by hand
├── data/processed/  # cleaned output of src/
├── src/             # cleaning / ETL code
├── analysis/        # Quarto (.qmd) analyses
└── powerbi/ or tableau/   # dashboards, where there is one
```

## Website · เว็บไซต์

The website tells each project as a data story, news-site style: a home page with a featured story, filters by place and theme, and one article per story with interactive charts woven into the text. Every page has an English and a Thai version (EN / TH switch, English by default), and every number in the text is computed from the data when the site is built.

| File | What it does |
|---|---|
| `dashboard/app.py` | Flask app: `python dashboard/app.py`, then open http://127.0.0.1:5000 (Thai: /th/) |
| `dashboard/stories.py` | The stories: titles, text (EN + TH), charts and their order |
| `dashboard/facts.py` | The numbers quoted in the text, computed from each project's data |
| `dashboard/ageing.py`, `dashboard/wildfire.py`, `dashboard/subway.py` | The charts, and the ageing forecast |
| `dashboard/i18n.py` | Thai and English labels |
| `dashboard/templates/`, `dashboard/static/` | Layout, style and cover illustrations (`static/covers/`) |
| `dashboard/export_static.py` | Saves every page to `site/`, with every filter choice built in, so it works without Python |

**Add a story**: add it to `stories.py` (set `status="soon"` to show it as coming soon), its numbers to `facts.py`, its charts to a new module like `wildfire.py`, and a cover to `static/covers/`.

**Publish an update:** run `python dashboard/export_static.py`, then commit and push `site/`. GitHub Actions publishes it. One-time setup: on GitHub, Settings → Pages → Source: **GitHub Actions**.

## Conventions · แนวทางร่วม

- **Bilingual data:** text columns come as `_en` and `_th`; years as CE (`year`) and Buddhist Era (`year_be`).
- **Reproducible:** every processed file can be rebuilt from `data/raw/` by running the project's `src/` script.
- **Honest limits:** each README lists what the data cannot tell us.

## Data sources · แหล่งข้อมูล

- National Statistical Office of Thailand (สำนักงานสถิติแห่งชาติ)
- Department of National Parks, Wildlife and Plant Conservation (กรมอุทยานแห่งชาติ สัตว์ป่า และพันธุ์พืช)
- Metropolitan Transportation Authority (MTA), New York
- Via the [Thailand Open Government Data portal](https://data.go.th) and [Open NY](https://data.ny.gov)
- YouTube Data API v3, collected by the [TrendLens](https://github.com/worakamonpunark/TrendLens) team

---
**Veronica (Roni) Punark** · MS Applied Analytics, Columbia University
