# คำแนะนำการจัดการข้อมูล "รวม" ใน Power BI

## ปัญหาที่พบบ่อย
- ข้อมูล "รวม" อาจทำให้การคำนวณผิดพลาด (double counting)
- การสร้าง visualization อาจแสดงผลไม่ถูกต้อง
- SUM() อาจรวมทั้งข้อมูลรายละเอียดและข้อมูลรวม

## วิธีแก้ไข

### 1. ใช้ Flag Columns
```dax
-- สำหรับข้อมูลรวมเท่านั้น
Total Population = 
CALCULATE(
    SUM(living_arrangements_fact[population_count]),
    living_arrangements_fact[is_total_record] = 1
)

-- สำหรับข้อมูลรายละเอียดเท่านั้น
Detail Population = 
CALCULATE(
    SUM(living_arrangements_fact[population_count]),
    living_arrangements_fact[is_detail_record] = 1
)
```

### 2. ใช้ Data Level Filter
```dax
-- แสดงเฉพาะข้อมูลระดับรายละเอียด
Detail Level Data = 
CALCULATE(
    SUM(living_arrangements_fact[population_count]),
    living_arrangements_fact[data_level] = "Detail"
)
```

### 3. สร้าง Slicer สำหรับเลือกระดับข้อมูล
- เพิ่ม `data_level` column ใน slicer
- ให้ผู้ใช้เลือกระหว่าง "Summary" หรือ "Detail"

### 4. ตรวจสอบความถูกต้อง
```dax
Data Quality Check = 
VAR SummaryTotal = [Total Population]
VAR DetailSum = [Living Alone] + [Living With Others]
RETURN
IF(
    ABS(SummaryTotal - DetailSum) < 1000,
    "✓ Data Consistent",
    "⚠ Check Data"
)
```

## Best Practices
1. **แยกตารางชัดเจน**: ใช้ตารางแยกสำหรับข้อมูลรวมและรายละเอียด (ถ้าเป็นไปได้)
2. **ใช้ Flag Columns**: มี is_total_record และ is_detail_record เสมอ
3. **ตั้งชื่อที่ชัดเจน**: หลีกเลี่ยง "Total", "Sum" ใช้ "All_Types", "All_Areas" แทน
4. **สร้าง Measures แยก**: มี measures แยกสำหรับข้อมูลรวมและรายละเอียด
5. **ตรวจสอบเสมอ**: ใช้ Data Quality Check measures

## ตัวอย่างการใช้งานใน Visualization
- **Cards**: ใช้ข้อมูลรวม (is_total_record = 1)
- **Bar Charts**: ใช้ข้อมูลรายละเอียด (is_detail_record = 1)  
- **Line Charts**: ใช้ข้อมูลรวมสำหรับ trend analysis
- **Pie Charts**: ใช้ข้อมูลรายละเอียดสำหรับ breakdown

## การ Filter ใน Power BI
1. เพิ่ม `is_total_record` ใน Filters pane
2. ตั้งค่า = 1 สำหรับข้อมูลรวม หรือ = 0 สำหรับข้อมูลไม่รวม
3. ใช้ `data_level` ใน page-level filter เพื่อควบคุมทั้งหน้า
