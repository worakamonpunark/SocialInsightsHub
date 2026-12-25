import pandas as pd
import numpy as np
from datetime import datetime
import os


def clean_elderly_care_data():
    """
    ทำความสะอาดข้อมูลคนที่ผู้สูงอายุอยู่ด้วย
    """
    print("🔄 กำลังประมวลผลข้อมูลคนที่ผู้สูงอายุอยู่ด้วย...")

    # อ่านข้อมูล
    df_elderly = pd.read_excel('clean_คนที่ผู้สูงอายุอยู่ด้วย.xlsx')

    # สร้าง DataFrame สำหรับ Power BI
    df_cleaned = df_elderly.copy()

    # 1. แปลงปี พ.ศ. เป็น ค.ศ.
    df_cleaned['year_ad'] = df_cleaned['year'] - 543
    df_cleaned['year_buddhist'] = df_cleaned['year']

    # 2. สร้าง Date column สำหรับ Power BI (วันที่ 1 มกราคม ของแต่ละปี)
    df_cleaned['date'] = pd.to_datetime(df_cleaned['year_ad'].astype(str) + '-01-01')

    # 3. แปลชื่อคอลัมน์เป็นภาษาอังกฤษ
    column_mapping = {
        'year': 'year_buddhist',
        'region': 'region_thai',
        'type_of_con_mat': 'living_arrangement_type',
        'person_res_eld': 'person_living_with_elderly',
        'value': 'population_count',
        'unit': 'unit',
        'source': 'data_source'
    }
    df_cleaned = df_cleaned.rename(columns=column_mapping)

    # 4. สร้างคอลัมน์ region ภาษาอังกฤษ
    region_translation = {
        'ทั่วประเทศ': 'Nationwide',
        'กรุงเทพมหานคร': 'Bangkok',
        'ภาคกลาง': 'Central',
        'ภาคเหนือ': 'Northern',
        'ภาคตะวันออกเฉียงเหนือ': 'Northeastern',
        'ภาคใต้': 'Southern'
    }
    df_cleaned['region_english'] = df_cleaned['region_thai'].map(region_translation)

    # 5. จัดกลุ่มประเภทผู้ที่อยู่ด้วย
    def categorize_living_with(person_type):
        if pd.isna(person_type):
            return 'Unknown'
        elif 'คู่สมรส' in person_type and 'บุตร' not in person_type:
            return 'Spouse Only'
        elif 'คู่สมรส' in person_type and 'บุตร' in person_type:
            return 'Spouse and Children'
        elif 'บุตร' in person_type and 'คู่สมรส' not in person_type:
            return 'Children Only'
        elif 'ญาติ' in person_type and 'คู่สมรส' not in person_type and 'บุตร' not in person_type:
            return 'Relatives Only'
        else:
            return 'Multiple Family Members'

    df_cleaned['living_arrangement_category'] = df_cleaned['person_living_with_elderly'].apply(categorize_living_with)

    # 6. สร้าง ID สำหรับแต่ละ record
    df_cleaned['record_id'] = range(1, len(df_cleaned) + 1)

    # 7. เพิ่มข้อมูล metadata
    df_cleaned['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    df_cleaned['data_category'] = 'Elderly Living Arrangements'

    # 8. จัดเรียงคอลัมน์
    column_order = [
        'record_id', 'date', 'year_ad', 'year_buddhist',
        'region_english', 'region_thai',
        'living_arrangement_type', 'living_arrangement_category',
        'person_living_with_elderly', 'population_count',
        'unit', 'data_source', 'data_category', 'last_updated'
    ]
    df_cleaned = df_cleaned[column_order]

    # 9. ตรวจสอบและจัดการ missing values
    df_cleaned = df_cleaned.fillna('Unknown')

    print(f"✅ ประมวลผลเสร็จสิ้น: {len(df_cleaned)} records")
    return df_cleaned


def clean_living_arrangements_data():
    """
    ทำความสะอาดข้อมูลวิธีการอยู่อาศัย
    """
    print("🔄 กำลังประมวลผลข้อมูลวิธีการอยู่อาศัย...")

    # อ่านข้อมูล
    df_living = pd.read_excel('clean_วิธีการอยู่อาศัย.xlsx')

    # สร้าง DataFrame สำหรับ Power BI
    df_cleaned = df_living.copy()

    # 1. แปลงปี พ.ศ. เป็น ค.ศ.
    df_cleaned['year_ad'] = df_cleaned['year'] - 543
    df_cleaned['year_buddhist'] = df_cleaned['year']

    # 2. สร้าง Date column
    df_cleaned['date'] = pd.to_datetime(df_cleaned['year_ad'].astype(str) + '-01-01')

    # 3. แปลชื่อคอลัมน์เป็นภาษาอังกฤษ
    column_mapping = {
        'year': 'year_buddhist',
        'region': 'region_thai',
        'area': 'area_type_thai',
        'type_of_con_mat': 'living_arrangement_thai',
        'value': 'population_count',
        'unit': 'unit',
        'source': 'data_source'
    }
    df_cleaned = df_cleaned.rename(columns=column_mapping)

    # 4. สร้างคอลัมน์แปลภาษาอังกฤษ
    region_translation = {
        'ทั่วประเทศ': 'Nationwide',
        'กรุงเทพมหานคร': 'Bangkok',
        'ภาคกลาง': 'Central',
        'ภาคเหนือ': 'Northern',
        'ภาคตะวันออกเฉียงเหนือ': 'Northeastern',
        'ภาคใต้': 'Southern'
    }

    area_translation = {
        'รวม': 'All_Areas',  # เปลี่ยนจาก 'Total' เป็น 'All_Areas'
        'ในเขตเทศบาล': 'Municipal_Area',
        'นอกเขตเทศบาล': 'Non_Municipal_Area'
    }

    living_translation = {
        'รวม': 'All_Types',  # เปลี่ยนจาก 'Total' เป็น 'All_Types'
        'อยู่คนเดียว': 'Living_Alone',
        'อยู่หลายคน': 'Living_With_Others'
    }

    df_cleaned['region_english'] = df_cleaned['region_thai'].map(region_translation)
    df_cleaned['area_type_english'] = df_cleaned['area_type_thai'].map(area_translation)
    df_cleaned['living_arrangement_english'] = df_cleaned['living_arrangement_thai'].map(living_translation)

    # 5.1 สร้างคอลัมน์แยกประเภทข้อมูล (Total vs Detail)
    df_cleaned['data_level'] = df_cleaned['living_arrangement_english'].apply(
        lambda x: 'Summary' if x == 'All_Types' else 'Detail'
    )

    # 5.2 สร้าง flag สำหรับการกรองข้อมูล
    df_cleaned['is_total_record'] = (df_cleaned['living_arrangement_english'] == 'All_Types').astype(int)
    df_cleaned['is_detail_record'] = (df_cleaned['living_arrangement_english'] != 'All_Types').astype(int)

    # 5. สร้างตัวแปรจัดหมวดหมู่
    def categorize_area_urbanization(area):
        if area == 'Municipal_Area':
            return 'Urban'
        elif area == 'Non_Municipal_Area':
            return 'Rural'
        else:
            return 'All_Areas'

    df_cleaned['urbanization_level'] = df_cleaned['area_type_english'].apply(categorize_area_urbanization)

    # 6. สร้าง ID และ metadata
    df_cleaned['record_id'] = range(1, len(df_cleaned) + 1)
    df_cleaned['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    df_cleaned['data_category'] = 'Living Arrangements'

    # 7. จัดเรียงคอลัมน์
    column_order = [
        'record_id', 'date', 'year_ad', 'year_buddhist',
        'region_english', 'region_thai',
        'area_type_english', 'area_type_thai', 'urbanization_level',
        'living_arrangement_english', 'living_arrangement_thai',
        'data_level', 'is_total_record', 'is_detail_record',
        'population_count', 'unit', 'data_source',
        'data_category', 'last_updated'
    ]
    df_cleaned = df_cleaned[column_order]

    # 8. จัดการ missing values
    df_cleaned = df_cleaned.fillna('Unknown')

    print(f"✅ ประมวลผลเสร็จสิ้น: {len(df_cleaned)} records")
    return df_cleaned


def create_dimension_tables():
    """
    สร้างตาราง dimension สำหรับ Power BI
    """
    print("🔄 สร้างตาราง dimension...")

    # Date Dimension
    years = range(2014, 2025)  # 2014-2024
    date_dim = []
    for year in years:
        date_dim.append({
            'date': f'{year}-01-01',
            'year_ad': year,
            'year_buddhist': year + 543,
            'year_label': f'{year} (BE {year + 543})',
            'decade': f'{year // 10 * 10}s',
            'is_latest_year': year == max(years)
        })

    df_date_dim = pd.DataFrame(date_dim)
    df_date_dim['date'] = pd.to_datetime(df_date_dim['date'])

    # Region Dimension
    regions = [
        {'region_id': 1, 'region_thai': 'ทั่วประเทศ', 'region_english': 'Nationwide', 'region_type': 'National'},
        {'region_id': 2, 'region_thai': 'กรุงเทพมหานคร', 'region_english': 'Bangkok', 'region_type': 'Capital'},
        {'region_id': 3, 'region_thai': 'ภาคกลาง', 'region_english': 'Central', 'region_type': 'Regional'},
        {'region_id': 4, 'region_thai': 'ภาคเหนือ', 'region_english': 'Northern', 'region_type': 'Regional'},
        {'region_id': 5, 'region_thai': 'ภาคตะวันออกเฉียงเหนือ', 'region_english': 'Northeastern',
         'region_type': 'Regional'},
        {'region_id': 6, 'region_thai': 'ภาคใต้', 'region_english': 'Southern', 'region_type': 'Regional'}
    ]
    df_region_dim = pd.DataFrame(regions)

    print("✅ สร้างตาราง dimension เสร็จสิ้น")
    return df_date_dim, df_region_dim


def export_for_powerbi():
    """
    Export ข้อมูลเป็นไฟล์สำหรับ Power BI
    """
    print("🚀 เริ่มต้นการประมวลผลข้อมูลสำหรับ Power BI")

    # สร้างโฟลเดอร์สำหรับ output
    output_dir = 'powerbi_data'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # ประมวลผลข้อมูล
    df_elderly_clean = clean_elderly_care_data()
    df_living_clean = clean_living_arrangements_data()
    df_date_dim, df_region_dim = create_dimension_tables()

    # Export เป็น CSV (แนะนำสำหรับ Power BI)
    print("💾 กำลัง export ไฟล์...")

    df_elderly_clean.to_csv(f'{output_dir}/elderly_care_fact.csv', index=False, encoding='utf-8-sig')
    df_living_clean.to_csv(f'{output_dir}/living_arrangements_fact.csv', index=False, encoding='utf-8-sig')
    df_date_dim.to_csv(f'{output_dir}/date_dimension.csv', index=False, encoding='utf-8-sig')
    df_region_dim.to_csv(f'{output_dir}/region_dimension.csv', index=False, encoding='utf-8-sig')

    # Export เป็น Excel (สำรอง)
    with pd.ExcelWriter(f'{output_dir}/thailand_elderly_data_powerbi.xlsx', engine='openpyxl') as writer:
        df_elderly_clean.to_excel(writer, sheet_name='Elderly_Care_Fact', index=False)
        df_living_clean.to_excel(writer, sheet_name='Living_Arrangements_Fact', index=False)
        df_date_dim.to_excel(writer, sheet_name='Date_Dimension', index=False)
        df_region_dim.to_excel(writer, sheet_name='Region_Dimension', index=False)

    # สร้าง Data Dictionary
    create_data_dictionary(output_dir)

    print("🎉 เสร็จสิ้น! ไฟล์ทั้งหมดถูกบันทึกในโฟลเดอร์ 'powerbi_data'")
    print(f"📊 Elderly Care Records: {len(df_elderly_clean):,}")
    print(f"📊 Living Arrangements Records: {len(df_living_clean):,}")
    print(f"📅 Date Dimension Records: {len(df_date_dim):,}")
    print(f"🗺️ Region Dimension Records: {len(df_region_dim):,}")
    print("\n💡 สำคัญ: ข้อมูล 'รวม' ถูกจัดการแล้ว!")
    print("   - ใช้ is_total_record = 1 สำหรับข้อมูลรวม")
    print("   - ใช้ is_detail_record = 1 สำหรับข้อมูลรายละเอียด")
    print("   - ดูไฟล์ total_handling_guide.md สำหรับรายละเอียด")


def create_total_handling_guide(output_dir):
    """
    สร้างไฟล์คำแนะนำการจัดการข้อมูล "รวม" ใน Power BI
    """
    guide_content = """# คำแนะนำการจัดการข้อมูล "รวม" ใน Power BI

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
"""

    with open(f'{output_dir}/total_handling_guide.md', 'w', encoding='utf-8') as f:
        f.write(guide_content)


def create_data_dictionary(output_dir):
    """
    สร้าง Data Dictionary สำหรับการใช้งานใน Power BI (รวมการจัดการข้อมูล "รวม")
    """
    data_dict = {
        'Table': [],
        'Column': [],
        'Data_Type': [],
        'Description_English': [],
        'Description_Thai': [],
        'Example_Values': [],
        'Usage_Notes': []
    }

    # ข้อมูลคำอธิบายคอลัมน์
    columns_info = [
        # Elderly Care Fact Table
        ('elderly_care_fact', 'record_id', 'Integer', 'Unique record identifier', 'รหัสประจำข้อมูล', '1, 2, 3',
         'Primary Key'),
        ('elderly_care_fact', 'date', 'Date', 'Date (January 1st of each year)', 'วันที่ (1 มกราคม ของแต่ละปี)',
         '2024-01-01', 'For time intelligence'),
        ('elderly_care_fact', 'year_ad', 'Integer', 'Year in Gregorian calendar', 'ปี ค.ศ.', '2024',
         'Join with date dimension'),
        ('elderly_care_fact', 'population_count', 'Integer', 'Number of elderly people', 'จำนวนผู้สูงอายุ (คน)',
         '1000000', 'Measure field'),

        # Living Arrangements Fact Table
        ('living_arrangements_fact', 'data_level', 'Text', 'Data aggregation level', 'ระดับการรวมข้อมูล',
         'Summary, Detail', 'Use for filtering'),
        ('living_arrangements_fact', 'is_total_record', 'Integer', 'Flag for total/summary records (1=Yes, 0=No)',
         'ธงข้อมูลรวม (1=ใช่, 0=ไม่)', '1, 0', 'Filter: =1 for totals'),
        ('living_arrangements_fact', 'is_detail_record', 'Integer', 'Flag for detail records (1=Yes, 0=No)',
         'ธงข้อมูลรายละเอียด (1=ใช่, 0=ไม่)', '1, 0', 'Filter: =1 for details'),
        ('living_arrangements_fact', 'living_arrangement_english', 'Text', 'Living arrangement type',
         'ประเภทการอยู่อาศัย', 'All_Types, Living_Alone', 'All_Types = summary level'),
        ('living_arrangements_fact', 'area_type_english', 'Text', 'Area type classification', 'ประเภทพื้นที่',
         'All_Areas, Municipal_Area', 'All_Areas = summary level'),

        # Date Dimension
        ('date_dimension', 'date', 'Date', 'Date key for relationships', 'คีย์วันที่สำหรับเชื่อมโยง', '2024-01-01',
         'Primary Key'),
        ('date_dimension', 'year_ad', 'Integer', 'Gregorian year', 'ปี ค.ศ.', '2024', 'For filtering'),
        ('date_dimension', 'is_latest_year', 'Boolean', 'Flag for most recent year', 'ธงปีล่าสุด', 'True, False',
         'Highlight current data'),

        # Region Dimension
        ('region_dimension', 'region_id', 'Integer', 'Region identifier', 'รหัสภูมิภาค', '1, 2, 3', 'Primary Key'),
        ('region_dimension', 'region_type', 'Text', 'Type of region', 'ประเภทภูมิภาค', 'National, Capital, Regional',
         'For grouping')
    ]

    for table, column, dtype, desc_en, desc_th, example, usage in columns_info:
        data_dict['Table'].append(table)
        data_dict['Column'].append(column)
        data_dict['Data_Type'].append(dtype)
        data_dict['Description_English'].append(desc_en)
        data_dict['Description_Thai'].append(desc_th)
        data_dict['Example_Values'].append(example)
        data_dict['Usage_Notes'].append(usage)

    df_dict = pd.DataFrame(data_dict)
    df_dict.to_csv(f'{output_dir}/data_dictionary.csv', index=False, encoding='utf-8-sig')

    # สร้างไฟล์คำแนะนำพิเศษสำหรับการจัดการข้อมูล "รวม"
    create_total_handling_guide(output_dir)


def create_powerbi_measures():
    """
    สร้างตัวอย่าง DAX measures สำหรับ Power BI พร้อมการจัดการข้อมูล "รวม"
    """
    measures = """
# Power BI DAX Measures for Thailand Elderly Data
# จัดการข้อมูล "รวม" อย่างเหมาะสม

## Basic Measures

### Total Elderly Population (Detail Level Only)
Total Elderly Detail = 
CALCULATE(
    SUM(elderly_care_fact[population_count]),
    elderly_care_fact[living_arrangement_category] <> "Total_Records"
)

### Total Elderly Population (Summary Level)
Total Elderly Summary = 
CALCULATE(
    SUM(living_arrangements_fact[population_count]),
    living_arrangements_fact[is_total_record] = 1
)

### Living Alone Count (Detail Only)
Living Alone = 
CALCULATE(
    SUM(living_arrangements_fact[population_count]),
    living_arrangements_fact[living_arrangement_english] = "Living_Alone",
    living_arrangements_fact[is_detail_record] = 1
)

### Living with Others Count (Detail Only)
Living with Others = 
CALCULATE(
    SUM(living_arrangements_fact[population_count]),
    living_arrangements_fact[living_arrangement_english] = "Living_With_Others",
    living_arrangements_fact[is_detail_record] = 1
)

## Percentage Measures (ใช้เฉพาะข้อมูลระดับ Detail)

### Percentage Living Alone
% Living Alone = 
VAR DetailTotal = 
    CALCULATE(
        SUM(living_arrangements_fact[population_count]),
        living_arrangements_fact[is_detail_record] = 1
    )
RETURN
    DIVIDE([Living Alone], DetailTotal, 0)

### Year over Year Growth (ใช้ข้อมูล Summary)
YoY Growth = 
VAR CurrentYear = [Total Elderly Summary]
VAR PreviousYear = 
    CALCULATE(
        [Total Elderly Summary],
        PREVIOUSYEAR(date_dimension[date])
    )
RETURN
    DIVIDE(CurrentYear - PreviousYear, PreviousYear, 0)

## Regional Measures

### Bangkok Population (Summary Level)
Bangkok Population = 
CALCULATE(
    [Total Elderly Summary],
    region_dimension[region_english] = "Bangkok"
)

### Urban vs Rural Split (Detail Level เท่านั้น)
Urban Population = 
CALCULATE(
    SUM(living_arrangements_fact[population_count]),
    living_arrangements_fact[urbanization_level] = "Urban",
    living_arrangements_fact[is_detail_record] = 1
)

Rural Population = 
CALCULATE(
    SUM(living_arrangements_fact[population_count]),
    living_arrangements_fact[urbanization_level] = "Rural",
    living_arrangements_fact[is_detail_record] = 1
)

## Data Quality Measures

### Check Total vs Detail Consistency
Data Consistency Check = 
VAR SummaryTotal = [Total Elderly Summary]
VAR DetailSum = [Living Alone] + [Living with Others]
VAR Difference = SummaryTotal - DetailSum
RETURN
    IF(ABS(Difference) < 1000, "✓ Consistent", "⚠ Check Data: " & FORMAT(Difference, "#,0"))

## Filter Helpers (สำหรับใช้ใน Slicer)

### Detail Records Only Filter
Detail Records Filter = "Show Detail Level Data"

### Summary Records Only Filter  
Summary Records Filter = "Show Summary Level Data"

## เคล็ดลับการใช้งาน:
-- ใช้ is_total_record = 1 เมื่อต้องการข้อมูลรวม
-- ใช้ is_detail_record = 1 เมื่อต้องการข้อมูลแยกย่อย
-- ใช้ data_level column ใน slicer เพื่อเลือกระดับข้อมูล
-- ตรวจสอบความถูกต้องด้วย Data Consistency Check measure
    """

    return measures


# เรียกใช้ฟังก์ชันหลัก
if __name__ == "__main__":
    export_for_powerbi()

    # แสดงตัวอย่าง DAX measures
    print("\n📝 ตัวอย่าง DAX Measures สำหรับ Power BI:")
    print("=" * 50)
    print(create_powerbi_measures())