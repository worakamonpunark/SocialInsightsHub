# Thailand's Ageing Society: Who Do Older People Live With?
# สังคมสูงวัยไทย: ผู้สูงอายุอยู่กับใคร

🇹🇭 Thailand · Ageing, households · Part of **Social Insights Hub**
Data: National Statistical Office of Thailand (NSO), via [data.go.th](https://data.go.th) · Surveys 2002–2024 (พ.ศ. 2545–2567)

## Why this matters · ทำไมเรื่องนี้สำคัญ

Thailand is one of the fastest-ageing countries in Asia. As families get smaller, more older people live alone or only with a spouse — which changes what care, housing and services the country needs.

ไทยเป็นหนึ่งในประเทศที่เข้าสู่สังคมสูงวัยเร็วที่สุดในเอเชีย เมื่อครอบครัวเล็กลง ผู้สูงอายุจำนวนมากขึ้นต้องอยู่คนเดียวหรืออยู่กับคู่สมรสเพียงลำพัง ซึ่งส่งผลต่อความต้องการด้านการดูแล ที่อยู่อาศัย และบริการของประเทศ

## Key findings · ข้อค้นพบสำคัญ

| | English | ไทย |
|---|---|---|
| **Growth** | People aged 60+ rose from **5.97M (2002) to 14.03M (2024)**, +135% or about 4% a year. | ผู้สูงอายุเพิ่มจาก **5.97 ล้านคน (2545) เป็น 14.03 ล้านคน (2567)** เพิ่มขึ้น 135% หรือราว 4% ต่อปี |
| **Regions** | The Northeast holds **30%** of all older people; Central (excl. Bangkok) grew fastest (+147%). | ภาคตะวันออกเฉียงเหนือมีผู้สูงอายุ **30%** ของทั้งประเทศ ภาคกลาง (ไม่รวม กทม.) เพิ่มเร็วที่สุด (+147%) |
| **Living alone** | The share living alone rose from **7.7% (2007) to 12.9% (2024)** — from 0.54M to **1.81M people**. Bangkok went from the lowest share (7.4%, 2014) to the highest (14.6%, 2024). | สัดส่วนผู้สูงอายุที่อยู่คนเดียวเพิ่มจาก **7.7% (2550) เป็น 12.9% (2567)** หรือจาก 0.54 ล้านเป็น **1.81 ล้านคน** กทม. เปลี่ยนจากต่ำสุด (7.4% ปี 2557) เป็นสูงสุด (14.6% ปี 2567) |
| **Who they live with** | Among those not living alone, "spouse only" rose from **17% to 26%**, while living with children but no spouse fell from 28% to 23%. | ในกลุ่มที่ไม่ได้อยู่คนเดียว การอยู่กับ "คู่สมรสเท่านั้น" เพิ่มจาก **17% เป็น 26%** ส่วนการอยู่กับบุตรโดยไม่มีคู่สมรสลดจาก 28% เหลือ 23% |
| **Care needs** | About **338,000** older people were homebound or bedridden in 2024 (155,000 bedridden); **55%** of them were 80+. | ปี 2567 มีผู้สูงอายุติดบ้านหรือติดเตียงราว **338,000 คน** (ติดเตียง 155,000 คน) โดย **55%** อายุ 80 ปีขึ้นไป |
| **Forecast** | The most accurate model in backtesting (damped Holt, 1.9% error) projects **~16.7M people aged 60+ by 2040** (80% range 12.9–20.5M). Simple trend models give 20–29M, so the answer depends heavily on whether growth slows. | โมเดลที่แม่นที่สุดในการทดสอบย้อนหลัง (Holt แบบ damped คลาดเคลื่อน 1.9%) คาดว่าปี 2583 จะมีผู้สูงอายุ **ราว 16.7 ล้านคน** (ช่วง 80%: 12.9–20.5 ล้าน) ขณะที่โมเดลแนวโน้มอย่างง่ายให้ 20–29 ล้าน ผลจึงขึ้นกับว่าการเพิ่มขึ้นจะชะลอตัวหรือไม่ |

## Version history · ประวัติเวอร์ชัน

| | v1 · 2025 | v2 · 2026 (this repo) |
|---|---|---|
| **Where** | [Power BI dashboard on the Social Insights Hub site](https://sites.google.com/socialinsightshub.com/socialinsights/%E0%B8%AB%E0%B8%99%E0%B8%B2%E0%B9%81%E0%B8%A3%E0%B8%81/%E0%B8%AA%E0%B8%87%E0%B8%84%E0%B8%A1/%E0%B8%9C%E0%B8%AA%E0%B8%87%E0%B8%AD%E0%B8%B2%E0%B8%A2%E0%B9%84%E0%B8%97%E0%B8%A2%E0%B8%AD%E0%B8%A2%E0%B8%81%E0%B8%9A%E0%B9%83%E0%B8%84%E0%B8%A3%E0%B8%9A%E0%B8%B2%E0%B8%87) | Python + Quarto pages in `analysis/` |
| **Data prep** | Partly cleaned by hand in Excel | One script rebuilds everything from the raw files, with a check that regions add up |
| **Language** | Thai | Thai + English |
| **Analysis** | Descriptive dashboard: living arrangements by region | + growth by age band, living alone, care needs, and a 4-model forecast with backtesting |

The v1 dashboard files are kept in `powerbi/`, and the v1 scripts in `archive/`.
ไฟล์แดชบอร์ด v1 อยู่ใน `powerbi/` และสคริปต์ v1 อยู่ใน `archive/`

![v1 Power BI dashboard: living arrangements of older Thais](docs/v1-dashboard.png)
*v1 dashboard (2025) · แดชบอร์ดเวอร์ชันแรก*

## Project structure · โครงสร้างโปรเจค

```
Elderly Care Project/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/                  # original NSO downloads — never edited by hand
│   ├── processed/            # clean bilingual tables (made by src/clean_data.py)
│   └── labels_th_en.csv      # Thai ↔ English label dictionary
├── src/
│   └── clean_data.py         # raw → processed
├── analysis/
│   ├── analysis.qmd          # questions 1–5, charts
│   └── forecast.qmd          # 4 models, backtest, forecast to 2040
├── powerbi/                  # the original Power BI dashboard and its data
└── archive/                  # earlier scripts and intermediate files, kept for reference
```

## Data · ข้อมูล

| Processed table | Contents | Years |
|---|---|---|
| `elderly_total.csv` | People aged 60+ by region | 2002–2024 |
| `elderly_by_age_group.csv` | Age bands 60–69 / 70–79 / 80+ by region | 2007–2024 |
| `elderly_living_alone.csv` | Living alone vs. with others, by region | 2007–2024 (regions 2014+) |
| `elderly_living_with.csv` | Who older people live with (15 categories, 5 groups) | 2002–2024 |
| `elderly_dependency.csv` | Socially active / homebound / bedridden, by age and sex | 2021, 2024 |

Every table has English (`_en`) and Thai (`_th`) labels, and both CE (`year`) and Buddhist Era (`year_be`) years.
ทุกตารางมีชื่อหมวดทั้งภาษาอังกฤษ (`_en`) และไทย (`_th`) และมีทั้งปี ค.ศ. (`year`) และ พ.ศ. (`year_be`)

## Method · วิธีการ

1. **Cleaning** (`src/clean_data.py`): harmonises age bands that differ between surveys, fills Bangkok totals that older surveys only report by municipal area, merges 36 spelling variants of "who they live with" into 15 categories, and adds English labels. A check confirms regions add up to the national total.
2. **Analysis** (`analysis/analysis.qmd`): five questions, interactive Plotly charts.
3. **Forecast** (`analysis/forecast.qmd`): linear, log-linear, damped Holt and ARIMA models are trained on 2002–2017, scored on 2021 and 2024 (MAPE), and the best one forecasts to 2040.

Charts switch to Thai with `LANG = "th"` at the top of each `.qmd` file.

## Reproduce · วิธีรัน

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
python src/clean_data.py
quarto preview analysis/analysis.qmd
quarto preview analysis/forecast.qmd
```

## Limitations · ข้อจำกัด

- Survey estimates (weighted counts), not a census. · ตัวเลขจากการสำรวจ ไม่ใช่สำมะโน
- Age bands differ by survey year; 2002 is left out of age-band comparisons. · กลุ่มอายุต่างกันในแต่ละปีสำรวจ
- The 80+ count and the number of dependent older people fall between 2021 and 2024; this may reflect survey design rather than a real decline. · ตัวเลข 80+ และผู้สูงอายุที่มีภาวะพึ่งพิงลดลงระหว่าง 2564–2567 อาจเกิดจากวิธีสำรวจ
- Only seven survey years, so forecasts are uncertain. Next step: a cohort-component model and comparison with NESDC (สศช.) projections. · มีข้อมูลเพียง 7 ปี ขั้นต่อไปคือโมเดล cohort-component และเทียบกับประมาณการของ สศช.

---
Veronica (Roni) Punark · MS Applied Analytics, Columbia University
