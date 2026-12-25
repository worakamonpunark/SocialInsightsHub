# Power BI dashboard

The original interactive dashboard (`Elderly Care.pbix`) and the tables it was built from.

แดชบอร์ด Power BI เวอร์ชันแรก และตารางข้อมูลที่ใช้สร้าง

| File | What it is |
|---|---|
| `Elderly Care.pbix` | The dashboard |
| `data/` | Star-schema tables (facts, region and date dimensions, data dictionary) |
| `Basic_DAX_Measures.txt` | Starter DAX measures |
| `ElderlyThailand_Starter.xlsx` | Starter workbook |

**After moving this file:** if Refresh fails, open Transform data → Data source settings → Change Source, and point each table to the files in `powerbi/data/`.

**หลังย้ายไฟล์:** ถ้ากด Refresh แล้วไม่ได้ ให้ไปที่ Transform data → Data source settings → Change Source แล้วชี้ไปที่ไฟล์ใน `powerbi/data/`
