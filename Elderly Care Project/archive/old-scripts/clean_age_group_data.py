import pandas as pd
import numpy as np


def clean_age_group_data(csv_file_path):
    """
    ฟังก์ชันสำหรับทำความสะอาดข้อมูลกลุ่มอายุ
    - ปรับให้กลุ่มอายุเป็น 60-69, 70-79, 80+
    - เอาคำว่า "รวม" ออกจากทุกคอลัมน์
    """

    # อ่านข้อมูล
    df = pd.read_csv(csv_file_path)

    print(f"ข้อมูลเริ่มต้น: {len(df)} แถว")
    print(f"กลุ่มอายุเดิม: {sorted(df['age_group'].unique())}")

    # ลบแถวที่มีคำว่า "รวม" ในคอลัมน์ต่างๆ
    df_cleaned = df[
        (df['region'] != 'รวม') &
        (df['area'] != 'รวม') &
        (df['age_group'] != 'รวม') &
        (df['sex'] != 'รวม')
        ].copy()

    print(f"หลังลบ 'รวม': {len(df_cleaned)} แถว")

    # ฟังก์ชันสำหรับแปลงกลุ่มอายุ
    def standardize_age_group(age_str):
        if pd.isna(age_str):
            return None

        age_str = str(age_str).strip()

        # กลุ่ม 60-69 (รวม 60-64 และ 65-69)
        if any(pattern in age_str for pattern in [
            '60-64', '65-69', '60-69',
            '60 - 64', '65 -69', '60 - 69'
        ]):
            return '60-69'

        # กลุ่ม 70-79 (รวม 70-74 และ 75-79)
        elif any(pattern in age_str for pattern in [
            '70-74', '75-79', '70-79',
            '70 - 74', '75 - 79', '70 - 79'
        ]):
            return '70-79'

        # กลุ่ม 80+ (รวม 75 ปีขึ้นไป และ 80 ปีขึ้นไป)
        elif any(pattern in age_str for pattern in [
            '75 ปีขึ้นไป', '80 ปีขึ้นไป', '80ขึ้นไป', '80+'
        ]):
            return '80+'

        else:
            # หากไม่ตรงกับเงื่อนไขใด ให้แสดงเตือน
            print(f"พบกลุ่มอายุที่ไม่คาดคิด: '{age_str}'")
            return age_str

    # ใช้ฟังก์ชันแปลงกลุ่มอายุ
    df_cleaned['age_group_standardized'] = df_cleaned['age_group'].apply(standardize_age_group)

    # รวมข้อมูลตามกลุ่มอายุใหม่
    df_final = df_cleaned.groupby([
        'year', 'region', 'area', 'age_group_standardized', 'sex', 'unit', 'source'
    ], as_index=False)['value'].sum()

    # เปลี่ยนชื่อคอลัมน์
    df_final.rename(columns={'age_group_standardized': 'age_group'}, inplace=True)

    # จัดลำดับคอลัมน์ให้เหมือนเดิม
    df_final = df_final[['year', 'region', 'area', 'age_group', 'sex', 'value', 'unit', 'source']]

    # จัดเรียงข้อมูล
    df_final = df_final.sort_values(['year', 'region', 'area', 'age_group', 'sex']).reset_index(drop=True)

    print(f"ข้อมูลสุดท้าย: {len(df_final)} แถว")
    print(f"กลุ่มอายุใหม่: {sorted(df_final['age_group'].unique())}")

    return df_final


def save_cleaned_data(df, output_path):
    """บันทึกข้อมูลที่ทำความสะอาดแล้ว"""
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"บันทึกข้อมูลแล้วที่: {output_path}")


def analyze_age_trends(df):
    """
    วิเคราะห์แนวโน้มประชากรสูงอายุตามกลุ่มอายุและปี
    """
    print("\n" + "=" * 60)
    print("การวิเคราะห์แนวโน้มประชากรสูงอายุ")
    print("=" * 60)

    # สรุปตามปีและกลุ่มอายุ
    yearly_summary = df.groupby(['year', 'age_group'])['value'].sum().reset_index()
    pivot_data = yearly_summary.pivot(index='year', columns='age_group', values='value')

    print("\nประชากรสูงอายุในแต่ละปี (หน่วย: คน)")
    print(pivot_data.to_string())

    # คำนวณอัตราการเปลี่ยนแปลง
    print("\nอัตราการเปลี่ยนแปลงประชากร (% เปรียบเทียบกับปีก่อนหน้า)")
    pct_change = pivot_data.pct_change() * 100
    print(pct_change.fillna(0).round(2).to_string())

    return pivot_data


def compare_regions(df):
    """
    เปรียบเทียบประชากรสูงอายุระหว่างภูมิภาค
    """
    print("\n" + "=" * 60)
    print("การเปรียบเทียบประชากรสูงอายุระหว่างภูมิภาค")
    print("=" * 60)

    # สรุปตามภูมิภาคและกลุ่มอายุ (ไม่รวม "ทั่วประเทศ")
    regional_data = df[df['region'] != 'ทั่วประเทศ'].groupby(['region', 'age_group'])['value'].sum().reset_index()
    regional_pivot = regional_data.pivot(index='region', columns='age_group', values='value')

    print("\nประชากรสูงอายุในแต่ละภูมิภาค (หน่วย: คน)")
    print(regional_pivot.fillna(0).astype(int).to_string())

    # คำนวณสัดส่วนของแต่ละกลุ่มอายุในแต่ละภูมิภาค
    regional_pct = regional_pivot.div(regional_pivot.sum(axis=1), axis=0) * 100
    print("\nสัดส่วนของแต่ละกลุ่มอายุในแต่ละภูมิภาค (%)")
    print(regional_pct.fillna(0).round(2).to_string())

    return regional_pivot


# ตัวอย่างการใช้งาน
if __name__ == "__main__":
    # ชื่อไฟล์ input และ output
    input_file = "จำนวนประชากรอายุ 60 ปีขึ้นไป จากการสำรวจ จำแนกตามกลุ่มอายุ เพ.csv"
    output_file = "cleaned_population_data.csv"

    try:
        # ทำความสะอาดข้อมูล
        cleaned_df = clean_age_group_data(input_file)

        # บันทึกข้อมูล
        save_cleaned_data(cleaned_df, output_file)

        # แสดงข้อมูลสถิติ
        print("\n" + "=" * 60)
        print("สรุปข้อมูลที่ทำความสะอาดแล้ว")
        print("=" * 60)

        # สรุปตามปี
        print("\nจำนวนแถวข้อมูลในแต่ละปี:")
        year_counts = cleaned_df['year'].value_counts().sort_index()
        for year, count in year_counts.items():
            print(f"  ปี {year}: {count} แถว")

        # สรุปตามภูมิภาค
        print(f"\nภูมิภาคในข้อมูล ({len(cleaned_df['region'].unique())} ภูมิภาค):")
        for region in sorted(cleaned_df['region'].unique()):
            count = len(cleaned_df[cleaned_df['region'] == region])
            print(f"  {region}: {count} แถว")

        # สรุปตามพื้นที่
        print(f"\nประเภทพื้นที่ ({len(cleaned_df['area'].unique())} ประเภท):")
        for area in sorted(cleaned_df['area'].unique()):
            count = len(cleaned_df[cleaned_df['area'] == area])
            print(f"  {area}: {count} แถว")

        # สรุปตามเพศ
        print(f"\nเพศ ({len(cleaned_df['sex'].unique())} ประเภท):")
        for sex in sorted(cleaned_df['sex'].unique()):
            count = len(cleaned_df[cleaned_df['sex'] == sex])
            total_pop = cleaned_df[cleaned_df['sex'] == sex]['value'].sum()
            print(f"  {sex}: {count} แถว, รวม {total_pop:,} คน")

        # สรุปตามกลุ่มอายุ (แสดงจำนวนประชากรรวม)
        print(f"\nกลุ่มอายุ ({len(cleaned_df['age_group'].unique())} กลุ่ม):")
        age_summary = cleaned_df.groupby('age_group')['value'].agg(['count', 'sum']).reset_index()
        age_summary.columns = ['age_group', 'record_count', 'total_population']
        age_summary = age_summary.sort_values('age_group')

        for _, row in age_summary.iterrows():
            print(f"  {row['age_group']}: {row['record_count']} แถว, รวม {row['total_population']:,} คน")

        # แสดงตัวอย่างข้อมูล
        print(f"\n--- ตัวอย่างข้อมูลที่ทำความสะอาดแล้ว (10 แถวแรก) ---")
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', None)
        print(cleaned_df.head(10).to_string(index=False))

        # ตรวจสอบข้อมูลที่อาจมีปัญหา
        print(f"\n--- การตรวจสอบคุณภาพข้อมูล ---")

        # ตรวจสอบค่า null
        null_counts = cleaned_df.isnull().sum()
        if null_counts.sum() > 0:
            print("พบค่า null ในคอลัมน์:")
            for col, count in null_counts[null_counts > 0].items():
                print(f"  {col}: {count} แถว")
        else:
            print("ไม่พบค่า null ในข้อมูล ✓")

        # ตรวจสอบค่าติดลบ
        negative_values = cleaned_df[cleaned_df['value'] < 0]
        if len(negative_values) > 0:
            print(f"พบค่าติดลบ: {len(negative_values)} แถว")
        else:
            print("ไม่พบค่าติดลบ ✓")

        # ตรวจสอบค่าศูนย์
        zero_values = cleaned_df[cleaned_df['value'] == 0]
        if len(zero_values) > 0:
            print(f"พบค่าศูนย์: {len(zero_values)} แถว")
        else:
            print("ไม่พบค่าศูนย์ ✓")

        print(f"\n--- การประมวลผลสำเร็จ ---")
        print(f"ไฟล์ข้อมูลที่ทำความสะอาดแล้วถูกบันทึกที่: {output_file}")

        # เรียกใช้ฟังก์ชันวิเคราะห์เพิ่มเติม (ตัวเลือก)
        print("\n" + "=" * 60)
        print("ต้องการวิเคราะห์แนวโน้มและเปรียบเทียบภูมิภาคหรือไม่?")
        print("หากต้องการ ให้เรียกใช้:")
        print("analyze_age_trends(cleaned_df)")
        print("compare_regions(cleaned_df)")
        print("=" * 60)

    except FileNotFoundError:
        print(f"ไม่พบไฟล์: {input_file}")
        print("กรุณาตรวจสอบชื่อไฟล์และ path ให้ถูกต้อง")
    except Exception as e:
        print(f"เกิดข้อผิดพลาด: {str(e)}")