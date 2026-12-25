# NYC Subway Delays

**What is making New York's subway late?** A look at MTA delay data, line by line, alongside what riders say they want.

Interactive Tableau story: [NYC Subway Delays on Tableau Public](https://public.tableau.com/app/profile/veronicapunark/viz/NYCSubwayDelays/NYCSubwayDelays)

Story on the website: [English](https://socialinsightshub.com/stories/nyc-subway.html) · [ภาษาไทย](https://socialinsightshub.com/th/stories/nyc-subway.html)

## Key findings (January to August, 2026 vs 2022)

| | 2022 | 2026 |
|---|---|---|
| Trains delayed (all causes) | ~334,000 | ~312,000 (−7%) |
| Trains delayed by infrastructure & equipment | ~78,000 (23% of delays) | ~112,000 (36%), now the largest cause |
| Trains delayed per infrastructure incident | 8.0 | 9.5 |

- Riders' top request in the MTA Pulse Survey is **more reliable service**: 40% on average across 18 monthly surveys (2025–2026).
- Infrastructure delays rose on **22 of 23 lines**. **N, 6 and L** account for about a third of the increase.
- **Caution:** in mid-2023 the MTA started linking more "operating conditions" delays to their root-cause incidents. Operating-conditions delays fell by more than half over the same period, so part of the rise in infrastructure delays (and in delays per incident) reflects better attribution, not only more failures.

The website computes every number from the data when it is built, so the story always matches the files here.

## ข้อค้นพบหลัก (มกราคม-สิงหาคม ปี 2569 เทียบ 2565)

- สิ่งที่ผู้โดยสารอยากได้มากที่สุดคือ **รถไฟที่ตรงเวลากว่านี้** เฉลี่ย 40% จากแบบสำรวจรายเดือน 18 ครั้ง
- รถไฟล่าช้ารวมราว 312,000 ขบวน น้อยกว่าปี 2565 อยู่ 7% แต่ความล่าช้าจาก **โครงสร้างพื้นฐานและอุปกรณ์** เพิ่มขึ้น 44% และกลายเป็นสาเหตุอันดับหนึ่ง (36% ของทั้งหมด จากเดิม 23%)
- ความล่าช้าจากโครงสร้างพื้นฐานเพิ่มขึ้นใน 22 จาก 23 สาย โดยสาย **N, 6 และ L** คิดเป็นราวหนึ่งในสามของที่เพิ่มขึ้น
- **ข้อควรระวัง:** ตั้งแต่กลางปี 2566 MTA โยงความล่าช้าประเภท "สภาพการเดินรถ" เข้ากับเหตุต้นทางมากขึ้น ตัวเลขที่เพิ่มขึ้นส่วนหนึ่งจึงมาจากการบันทึกสาเหตุที่ละเอียดขึ้น

## Project structure

```
NYC Subway Project/
├── data/
│   ├── raw/          MTA datasets from data.ny.gov, with their data dictionaries and overviews (PDF)
│   └── processed/    tidy tables made by src/clean_data.py
├── src/clean_data.py joins delays and incidents, cleans the rider survey
└── tableau/          NYC Subway Delays.twbx (Tableau story: open in Tableau Desktop or Tableau Public)
```

## Run it

```bash
pip install -r requirements.txt            # from the SocialInsightsHub folder
python "NYC Subway Project/src/clean_data.py"
python dashboard/app.py                     # then open http://127.0.0.1:5000/stories/nyc-subway
```

To update the data, download the three datasets again from data.ny.gov into `data/raw/` (the newest file of each is used) and run the two commands above.

## Data

| Dataset | Grain | Source |
|---|---|---|
| MTA Subway Trains Delayed: Beginning 2020 | month × line × day type × cause | [data.ny.gov](https://data.ny.gov/Transportation/MTA-Subway-Trains-Delayed-Beginning-2020/9zbp-wz3y) |
| MTA Subway Delay-Causing Incidents: Beginning 2020 | month × line × day type × cause | [data.ny.gov](https://data.ny.gov/Transportation/MTA-Subway-Delay-Causing-Incidents-Beginning-2020/g937-7k7c) |
| MTA Pulse Survey: Beginning 2025 | month × question (system-wide) | data.ny.gov |

Downloaded October 2026. Delays run to September 2026 and incidents to August 2026, so years are compared over January to August.

## Limits

- Data are by line, not by station or asset, so they show *where* delays grow, not *which equipment* fails.
- Each delayed train is assigned to one incident by a dispatcher; attribution rules changed in mid-2023.
- 2020 and 2021 were shaped by COVID, so 2022 is the baseline.
- The rider survey is system-wide and cannot be linked to individual lines.
