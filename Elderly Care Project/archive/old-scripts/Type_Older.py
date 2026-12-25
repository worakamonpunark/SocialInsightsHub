import pandas as pd
import numpy as np


def clean_older_persons_data(csv_file_path):
    """
    ฟังก์ชันสำหรับทำความสะอาดข้อมูลผู้สูงอายุ
    - เอาคำว่า "รวม" ออกจากทุกคอลัมน์
    - ปรับกลุ่มอายุให้เป็นมาตรฐาน (ตัวเลือก)
    """

    # อ่านข้อมูล
    df = pd.read_csv(csv_file_path)

    print(f"ข้อมูลเริ่มต้น: {len(df)} แถว")

    # แสดงค่าเฉพาะในแต่ละคอลัมน์ก่อนทำความสะอาด
    print("\n--- ข้อมูลก่อนทำความสะอาด ---")
    print(f"sex: {sorted(df['sex'].unique())}")
    print(f"age_group: {sorted(df['age_group'].unique())}")
    print(f"type_older_persons: {sorted(df['type_older_persons'].unique())}")

    # นับจำนวนแถวที่มีคำว่า "รวม" ในแต่ละคอลัมน์
    sex_total_count = len(df[df['sex'] == 'รวม'])
    age_total_count = len(df[df['age_group'] == 'รวม'])
    type_total_count = len(df[df['type_older_persons'] == 'รวม'])

    print(f"\nจำนวนแถวที่มี 'รวม':")
    print(f"  sex: {sex_total_count} แถว")
    print(f"  age_group: {age_total_count} แถว")
    print(f"  type_older_persons: {type_total_count} แถว")

    # ลบแถวที่มีคำว่า "รวม" ในคอลัมน์ต่างๆ
    df_cleaned = df[
        (df['sex'] != 'รวม') &
        (df['age_group'] != 'รวม') &
        (df['type_older_persons'] != 'รวม')
        ].copy()

    print(f"\nหลังลบ 'รวม': {len(df_cleaned)} แถว")

    # แสดงค่าเฉพาะในแต่ละคอลัมน์หลังทำความสะอาด
    print("\n--- ข้อมูลหลังทำความสะอาด ---")
    print(f"sex: {sorted(df_cleaned['sex'].unique())}")
    print(f"age_group: {sorted(df_cleaned['age_group'].unique())}")
    print(f"type_older_persons: {sorted(df_cleaned['type_older_persons'].unique())}")

    # จัดเรียงข้อมูล
    df_cleaned = df_cleaned.sort_values(['year', 'sex', 'age_group', 'type_older_persons']).reset_index(drop=True)

    return df_cleaned


def standardize_age_groups_older_persons(df):
    """
    ฟังก์ชันเพิ่มเติมสำหรับปรับกลุ่มอายุให้เป็นมาตรฐาน (ถ้าต้องการ)
    """

    def clean_age_group(age_str):
        if pd.isna(age_str):
            return None

        age_str = str(age_str).strip()

        # แปลงให้เป็นรูปแบบมาตรฐาน
        if '60 - 69' in age_str or '60-69' in age_str:
            return '60-69'
        elif '70 - 79' in age_str or '70-79' in age_str:
            return '70-79'
        elif '80' in age_str and 'ขึ้นไป' in age_str:
            return '80+'
        else:
            return age_str

    df_copy = df.copy()
    df_copy['age_group'] = df_copy['age_group'].apply(clean_age_group)

    print("\nกลุ่มอายุหลังปรับให้เป็นมาตรฐาน:")
    print(sorted(df_copy['age_group'].unique()))

    return df_copy


def save_cleaned_data(df, output_path):
    """บันทึกข้อมูลที่ทำความสะอาดแล้ว"""
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"บันทึกข้อมูลแล้วที่: {output_path}")


def analyze_older_persons_data(df):
    """
    วิเคราะห์ข้อมูลผู้สูงอายุ
    """
    print("\n" + "=" * 60)
    print("การวิเคราะห์ข้อมูลผู้สูงอายุ")
    print("=" * 60)

    # สรุปตามประเภทผู้สูงอายุ
    print("\nสรุปตามประเภทผู้สูงอายุ:")
    type_summary = df.groupby('type_older_persons')['value'].agg(['count', 'sum']).reset_index()
    type_summary.columns = ['type_older_persons', 'record_count', 'total_population']
    type_summary = type_summary.sort_values('total_population', ascending=False)

    for _, row in type_summary.iterrows():
        print(f"  {row['type_older_persons']}: {row['total_population']:,} คน ({row['record_count']} แถว)")

    # สรุปตามเพศ
    print("\nสรุปตามเพศ:")
    sex_summary = df.groupby('sex')['value'].agg(['count', 'sum']).reset_index()
    sex_summary.columns = ['sex', 'record_count', 'total_population']

    for _, row in sex_summary.iterrows():
        print(f"  {row['sex']}: {row['total_population']:,} คน ({row['record_count']} แถว)")

    # สรุปตามกลุ่มอายุ
    print("\nสรุปตามกลุ่มอายุ:")
    age_summary = df.groupby('age_group')['value'].agg(['count', 'sum']).reset_index()
    age_summary.columns = ['age_group', 'record_count', 'total_population']
    age_summary = age_summary.sort_values('age_group')

    for _, row in age_summary.iterrows():
        print(f"  {row['age_group']}: {row['total_population']:,} คน ({row['record_count']} แถว)")

    # สร้าง Cross-tabulation
    print("\n--- ตารางไขว้: ประเภทผู้สูงอายุ vs กลุ่มอายุ ---")
    cross_tab = df.pivot_table(
        index='type_older_persons',
        columns='age_group',
        values='value',
        aggfunc='sum',
        fill_value=0
    )
    print(cross_tab.to_string())

    # คำนวณสัดส่วน
    print("\n--- สัดส่วนประเภทผู้สูงอายุในแต่ละกลุ่มอายุ (%) ---")
    cross_tab_pct = cross_tab.div(cross_tab.sum(axis=0), axis=1) * 100
    print(cross_tab_pct.round(2).to_string())

    return type_summary, cross_tab


# ตัวอย่างการใช้งาน
if __name__ == "__main__":
    # ชื่อไฟล์ input และ output
    input_file = "จำนวนประชากรอายุ 60 ปีขึ้นไป จำแนกตามประเภทผู้สูงอายุ เพศ และกลุ่มอายุ.csv"
    output_file = "cleaned_older_persons_data.csv"

    try:
        # ทำความสะอาดข้อมูล
        cleaned_df = clean_older_persons_data(input_file)

        # (ตัวเลือก) ปรับกลุ่มอายุให้เป็นมาตรฐาน
        standardized_df = standardize_age_groups_older_persons(cleaned_df)

        # บันทึกข้อมูล
        save_cleaned_data(standardized_df, output_file)

        # แสดงข้อมูลสถิติ
        print("\n" + "=" * 60)
        print("สรุปข้อมูลที่ทำความสะอาดแล้ว")
        print("=" * 60)

        # แสดงตัวอย่างข้อมูล
        print(f"\n--- ตัวอย่างข้อมูลที่ทำความสะอาดแล้ว (10 แถวแรก) ---")
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', None)
        print(standardized_df.head(10).to_string(index=False))

        # ตรวจสอบคุณภาพข้อมูล
        print(f"\n--- การตรวจสอบคุณภาพข้อมูล ---")

        # ตรวจสอบค่า null
        null_counts = standardized_df.isnull().sum()
        if null_counts.sum() > 0:
            print("พบค่า null ในคอลัมน์:")
            for col, count in null_counts[null_counts > 0].items():
                print(f"  {col}: {count} แถว")
        else:
            print("ไม่พบค่า null ในข้อมูล ✓")

        # ตรวจสอบค่าติดลบ
        negative_values = standardized_df[standardized_df['value'] < 0]
        if len(negative_values) > 0:
            print(f"พบค่าติดลบ: {len(negative_values)} แถว")
        else:
            print("ไม่พบค่าติดลบ ✓")

        # ตรวจสอบค่าศูนย์
        zero_values = standardized_df[standardized_df['value'] == 0]
        if len(zero_values) > 0:
            print(f"พบค่าศูนย์: {len(zero_values)} แถว")
        else:
            print("ไม่พบค่าศูนย์ ✓")

        # วิเคราะห์ข้อมูล
        type_summary, cross_tab = analyze_older_persons_data(standardized_df)

        print(f"\n--- การประมวลผลสำเร็จ ---")
        print(f"ไฟล์ข้อมูลที่ทำความสะอาดแล้วถูกบันทึกที่: {output_file}")

    except FileNotFoundError:
        print(f"ไม่พบไฟล์: {input_file}")
        print("กรุณาตรวจสอบชื่อไฟล์และ path ให้ถูกต้อง")
    except Exception as e:
        print(f"เกิดข้อผิดพลาด: {str(e)}")