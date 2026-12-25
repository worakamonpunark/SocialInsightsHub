# Thailand's Forest Fires: Where, When and Why
# ไฟป่าในพื้นที่ป่าอนุรักษ์ของไทย: เกิดที่ไหน เมื่อไร และเพราะอะไร

🇹🇭 Thailand · Environment · Part of **Social Insights Hub**
Data: Forest Fire Control Division, Department of National Parks (ส่วนควบคุมไฟป่า กรมอุทยานแห่งชาติฯ), via [data.go.th](https://data.go.th) · Fiscal years 2021–2023 (ปีงบประมาณ 2564–2566)

## Question · คำถาม

Where and when do forest fires happen in Thailand's protected forests, what causes them, and how quickly do fire crews respond?
ไฟป่าในพื้นที่ป่าอนุรักษ์เกิดที่ไหน ช่วงไหน สาเหตุอะไร และเจ้าหน้าที่เข้าดับไฟได้เร็วแค่ไหน

## Key findings · ข้อค้นพบสำคัญ

Based on the cleaned `.xlsx` used by the v1 dashboard (13,695 fires with complete response times). See *Data quality* below.
อ้างอิงจากไฟล์ `.xlsx` ที่ clean แล้วและใช้ในแดชบอร์ด v1 (13,695 ครั้ง) ดูหัวข้อคุณภาพข้อมูลด้านล่าง

| | English | ไทย |
|---|---|---|
| **Scale** | **13,695 fires** burned about **321,000 rai** (~51,000 ha) over three fiscal years, in 57 provinces. | ไฟป่า **13,695 ครั้ง** พื้นที่เสียหายราว **321,000 ไร่** ใน 3 ปีงบประมาณ ครอบคลุม 57 จังหวัด |
| **Trend** | 2023 was the worst year: 7,133 fires and 177,000 rai, more than three times 2022 (48,000 rai). | ปีงบประมาณ 2566 รุนแรงที่สุด: 7,133 ครั้ง 177,000 ไร่ มากกว่า 3 เท่าของปี 2565 (48,000 ไร่) |
| **Cause** | **53%** started from gathering forest products; 32% had no known cause; 8% from hunting. | **53%** เกิดจากการเก็บหาของป่า 32% ไม่ทราบสาเหตุ 8% จากการล่าสัตว์ |
| **Where** | Chiang Mai alone had **3,654 fires** (27%), followed by Lampang, Mae Hong Son, Tak and Lamphun. | เชียงใหม่จังหวัดเดียวมี **3,654 ครั้ง** (27%) ตามด้วยลำปาง แม่ฮ่องสอน ตาก และลำพูน |
| **When** | February–April account for **92%** of fires; March alone has 5,989. | **92%** ของไฟป่าเกิดช่วงกุมภาพันธ์–เมษายน เฉพาะมีนาคมมี 5,989 ครั้ง |
| **Response** | Half of fires were put out within **2 hours** of crews arriving (median 120 min); 88% within 5 hours. | ครึ่งหนึ่งของไฟป่าดับได้ภายใน **2 ชั่วโมง** หลังเข้าถึงพื้นที่ (มัธยฐาน 120 นาที) และ 88% ภายใน 5 ชั่วโมง |

## Version history · ประวัติเวอร์ชัน

| | v1 · 2025 | v2 · 2026 (this repo) |
|---|---|---|
| **Where** | [Power BI dashboard on the Social Insights Hub site](https://sites.google.com/socialinsightshub.com/socialinsights/%E0%B8%AB%E0%B8%99%E0%B8%B2%E0%B9%81%E0%B8%A3%E0%B8%81/%E0%B8%AA%E0%B8%87%E0%B9%81%E0%B8%A7%E0%B8%94%E0%B8%A5%E0%B8%AD%E0%B8%A1/%E0%B8%AA%E0%B8%96%E0%B8%B2%E0%B8%99%E0%B8%81%E0%B8%B2%E0%B8%A3%E0%B8%93%E0%B9%84%E0%B8%9F%E0%B8%9B%E0%B8%B2%E0%B9%83%E0%B8%99%E0%B9%84%E0%B8%97%E0%B8%A2) | This repo: reproducible ETL + documented findings |
| **Structure** | Files in one folder, script paths tied to the working folder | `data/raw` → `src/` → `data/processed` → `powerbi/`, runs from anywhere |
| **Docs** | None | README with findings in English and Thai |

![v1 Power BI dashboard: forest fire incidents and causes in Thailand](docs/v1-dashboard.png)
*v1 dashboard (2025) · แดชบอร์ดเวอร์ชันแรก*

## Project structure · โครงสร้างโปรเจค

```
Forest Fire Analysis Project/
├── README.md
├── data/
│   ├── raw/          # original data.go.th download (.csv, .xlsx) + metadata (.txt)
│   └── processed/    # star schema made by src/WildfireETL.py (not used by the v1 dashboard)
├── src/
│   └── WildfireETL.py   # raw → FACT + 5 DIM tables
├── powerbi/
│   ├── Forest Fire Analysis.pbix   # v1 dashboard, kept as is
│   ├── powerbi_import.m
│   └── powerbi_relationships.dax
└── docs/v1-dashboard.png
```

## Method · วิธีการ

- **v1 dashboard** (`powerbi/Forest Fire Analysis.pbix`) reads the cleaned `.xlsx` in `data/raw/` directly. It is kept as a snapshot of v1 and is no longer updated.
  แดชบอร์ด v1 อ่านไฟล์ `.xlsx` ใน `data/raw/` โดยตรง เก็บไว้เป็นเวอร์ชันเดิมและไม่อัปเดตแล้ว
- **`src/WildfireETL.py`** builds a star schema from the same `.xlsx`: one fact table (one row per fire, with damage area by forest type and response time) and five dimensions — date, geography, cause, forest type and reporting organisation.

## Reproduce · วิธีรัน

```bash
pip install pandas openpyxl numpy
python src/WildfireETL.py
```

To open the v1 dashboard after moving folders, point its Source step to `data/raw/ข้อมูลทรัพยากร  การเข้าดับไฟป่า ปีงบประมาณ พ.ศ. 2564 - 2566.xlsx` (note the double space).

## Data quality · คุณภาพข้อมูล

The original `.csv` from data.go.th has 13,911 rows. The cleaned `.xlsx` has 13,695, after removing:

- **16 blank rows** and **12 duplicates**, which should be removed in any case;
- about **190 real fires with no response or completion time**, removed so response time could be calculated.

Dropping that last group understates fire counts and damage area by about 1.6% (~3,600 rai). **Planned for v2:** clean from the `.csv`, count every valid fire for totals, and use only rows with times for response-time analysis. One response time is 383,270 minutes (~266 days), almost certainly an entry error, so response times are reported as medians.

ไฟล์ `.csv` ต้นฉบับมี 13,911 แถว ส่วน `.xlsx` ที่ clean แล้วเหลือ 13,695 แถว โดยตัดแถวว่าง 16 แถว แถวซ้ำ 12 แถว และไฟป่าราว 190 ครั้งที่ไม่มีบันทึกเวลาเข้าดับไฟ ทำให้ยอดจำนวนครั้งและพื้นที่เสียหายต่ำกว่าจริงราว 1.6% **v2 จะแก้:** นับไฟป่าทุกครั้งที่ข้อมูลถูกต้องสำหรับยอดรวม และใช้เฉพาะแถวที่มีเวลาครบสำหรับวิเคราะห์เวลาดับไฟ เวลาดับไฟมีค่าผิดปกติ (383,270 นาที) จึงรายงานเป็นค่ามัธยฐาน

## Notes · หมายเหตุ

- Covers protected forests only, not all forest land. · ครอบคลุมเฉพาะพื้นที่ป่าอนุรักษ์
- Damage area in rai (1 rai = 0.16 ha). · พื้นที่เสียหายหน่วยเป็นไร่

---
Veronica (Roni) Punark · MS Applied Analytics, Columbia University
