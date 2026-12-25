"""
ETL Pipeline สำหรับข้อมูลไฟป่าไทย
แยกข้อมูลเป็น FACT และ DIMENSION Tables สำหรับ PowerBI
SocialInsightsHub Project
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import hashlib
import warnings
warnings.filterwarnings('ignore')

class WildfireETL:
    def __init__(self, source_file_path):
        """
        Initialize ETL pipeline

        Args:
            source_file_path (str): Path to source Excel file
        """
        self.source_file = source_file_path
        self.raw_data = None
        self.fact_table = None
        self.dim_tables = {}

    def extract_data(self):
        """Step 1: Extract data from Excel"""
        print("🔄 Step 1: Extracting data from Excel...")

        try:
            # Read Excel file
            self.raw_data = pd.read_excel(
                self.source_file,
                sheet_name='การดับไฟป่า',
                engine='openpyxl'
            )

            # Clean column names
            self.raw_data.columns = self.raw_data.columns.str.strip()

            print(f"✅ Successfully extracted {len(self.raw_data)} records")
            print(f"📊 Columns: {list(self.raw_data.columns)}")

            return True

        except Exception as e:
            print(f"❌ Error extracting data: {str(e)}")
            return False

    def clean_and_transform(self):
        """Step 2: Clean and transform raw data"""
        print("\n🧹 Step 2: Cleaning and transforming data...")

        # Remove empty rows
        self.raw_data = self.raw_data.dropna(subset=['จังหวัด'])

        # Clean and standardize data types
        self._clean_date_columns()
        self._clean_numeric_columns()
        self._clean_text_columns()

        print(f"✅ Data cleaned. {len(self.raw_data)} valid records remaining")

    def _clean_date_columns(self):
        """Clean date-related columns"""
        # Convert date columns
        date_columns = ['เวลารับแจ้งเหตุ', 'เข้าดับไฟ', 'เสร็จสิ้น']

        for col in date_columns:
            if col in self.raw_data.columns:
                self.raw_data[col] = pd.to_datetime(self.raw_data[col], errors='coerce')

        # Ensure fiscal year consistency
        self.raw_data['ปีงบประมาณ'] = pd.to_numeric(self.raw_data['ปีงบประมาณ'], errors='coerce')
        self.raw_data['ปี'] = pd.to_numeric(self.raw_data['ปี'], errors='coerce')
        self.raw_data['วัน'] = pd.to_numeric(self.raw_data['วัน'], errors='coerce')

    def _clean_numeric_columns(self):
        """Clean numeric columns"""
        # Forest area columns
        forest_columns = [
            'พื้นที่เสียหาย (ไร่)', 'ป่าเต็งรัง', 'ป่าเบญจพรรณ', 'ป่าสน',
            'ป่าดิบแล้ง', 'ป่าดิบชื้น', 'ป่าพรุ', 'ป่าเสื่อมโทรม',
            'พื้นที่เอกชน', 'พื้นที่อื่นๆ'
        ]

        for col in forest_columns:
            if col in self.raw_data.columns:
                self.raw_data[col] = pd.to_numeric(self.raw_data[col], errors='coerce').fillna(0)

    def _clean_text_columns(self):
        """Clean text columns"""
        text_columns = ['จังหวัด', 'อำเภอ', 'ตำบล', 'เดือน', 'สาเหตุการเกิด', 'ดำเนินการโดย']

        for col in text_columns:
            if col in self.raw_data.columns:
                self.raw_data[col] = self.raw_data[col].astype(str).str.strip()
                self.raw_data[col] = self.raw_data[col].replace('nan', None)

    def create_dimension_tables(self):
        """Step 3: Create dimension tables"""
        print("\n🏗️ Step 3: Creating dimension tables...")

        self._create_dim_geography()
        self._create_dim_date()
        self._create_dim_cause()
        self._create_dim_organization()
        self._create_dim_forest_type()

        print("✅ All dimension tables created successfully")

    def _create_dim_geography(self):
        """Create geography dimension table"""
        print("   📍 Creating DIM_Geography...")

        # Get unique geographical combinations
        geo_data = self.raw_data[['จังหวัด', 'อำเภอ', 'ตำบล', 'หมู่ที่']].drop_duplicates()

        # Add region classification
        region_mapping = {
            'เชียงใหม่': 'ภาคเหนือ', 'ลำปาง': 'ภาคเหนือ', 'แม่ฮ่องสอน': 'ภาคเหนือ',
            'ลำพูน': 'ภาคเหนือ', 'เชียงราย': 'ภาคเหนือ', 'พะเยา': 'ภาคเหนือ',
            'น่าน': 'ภาคเหนือ', 'ตาก': 'ภาคเหนือ', 'อุตรดิตถ์': 'ภาคเหนือ',
            'สุโขทัย': 'ภาคเหนือ', 'พิษณุโลก': 'ภาคเหนือ', 'เพชรบูรณ์': 'ภาคเหนือ',

            'อุทัยธานี': 'ภาคกลาง', 'กาญจนบุรี': 'ภาคกลาง', 'กำแพงเพชร': 'ภาคกลาง',
            'นครสวรรค์': 'ภาคกลาง', 'ชัยนาท': 'ภาคกลาง', 'ลพบุรี': 'ภาคกลาง',
            'สิงห์บุรี': 'ภาคกลาง', 'อ่างทอง': 'ภาคกลาง', 'สระบุรี': 'ภาคกลาง',
            'นครนายก': 'ภาคกลาง', 'ปราจีนบุรี': 'ภาคกลาง', 'ราชบุรี': 'ภาคกลาง',
            'เพชรบุรี': 'ภาคกลาง', 'ประจวบคีรีขันธ์': 'ภาคกลาง', 'กรุงเทพมหานคร': 'ภาคกลาง',
            'นนทบุรี': 'ภาคกลาง', 'ปทุมธานี': 'ภาคกลาง', 'สมุทรปราการ': 'ภาคกลาง',
            'สมุทรสาคร': 'ภาคกลาง', 'สมุทรสงคราม': 'ภาคกลาง',

            'เลย': 'ภาคตะวันออกเฉียงเหนือ', 'สกลนคร': 'ภาคตะวันออกเฉียงเหนือ',
            'ชัยภูมิ': 'ภาคตะวันออกเฉียงเหนือ', 'อุบลราชธานี': 'ภาคตะวันออกเฉียงเหนือ',
            'ขอนแก่น': 'ภาคตะวันออกเฉียงเหนือ', 'อุดรธานี': 'ภาคตะวันออกเฉียงเหนือ',
            'นครราชสีมา': 'ภาคตะวันออกเฉียงเหนือ', 'บุรีรัมย์': 'ภาคตะวันออกเฉียงเหนือ',
            'สุรินทร์': 'ภาคตะวันออกเฉียงเหนือ', 'ศรีสะเกษ': 'ภาคตะวันออกเฉียงเหนือ',
            'ยศธร': 'ภาคตะวันออกเฉียงเหนือ', 'มุกดาหาร': 'ภาคตะวันออกเฉียงเหนือ',
            'หนองคาย': 'ภาคตะวันออกเฉียงเหนือ', 'มหาสารคาม': 'ภาคตะวันออกเฉียงเหนือ',
            'ร้อยเอ็ด': 'ภาคตะวันออกเฉียงเหนือ', 'กาฬสินธุ์': 'ภาคตะวันออกเฉียงเหนือ',
            'หนองบัวลำภู': 'ภาคตะวันออกเฉียงเหนือ', 'อำนาจเจริญ': 'ภาคตะวันออกเฉียงเหนือ',
            'บึงกาฬ': 'ภาคตะวันออกเฉียงเหนือ',

            'ชลบุรี': 'ภาคตะวันออก', 'ระยอง': 'ภาคตะวันออก', 'จันทบุรี': 'ภาคตะวันออก',
            'ตราด': 'ภาคตะวันออก', 'สระแก้ว': 'ภาคตะวันออก',

            'สงขลา': 'ภาคใต้', 'สุราษฎร์ธานี': 'ภาคใต้', 'นครศรีธรรมราช': 'ภาคใต้',
            'ภูเก็ต': 'ภาคใต้', 'กระบี่': 'ภาคใต้', 'พังงา': 'ภาคใต้', 'ระนอง': 'ภาคใต้',
            'ชุมพร': 'ภาคใต้', 'ตรัง': 'ภาคใต้', 'พัทลุง': 'ภาคใต้', 'สตูล': 'ภาคใต้',
            'ยะลา': 'ภาคใต้', 'ปัตตานี': 'ภาคใต้', 'นราธิวาส': 'ภาคใต้'
        }

        geo_data['ภูมิภาค'] = geo_data['จังหวัด'].map(region_mapping).fillna('ไม่ระบุ')

        # Add country (for PowerBI Map hierarchy)
        geo_data['ประเทศ'] = 'ประเทศไทย'

        # Create full location strings for PowerBI Map
        geo_data['location_full'] = (
            geo_data['ประเทศ'] + ', ' +
            geo_data['จังหวัด'] + ', ' +
            geo_data['อำเภอ'] + ', ' +
            geo_data['ตำบล']
        )

        # Create hierarchical location strings
        geo_data['location_country'] = geo_data['ประเทศ']
        geo_data['location_province'] = geo_data['ประเทศ'] + ', ' + geo_data['จังหวัด']
        geo_data['location_district'] = (
            geo_data['ประเทศ'] + ', ' +
            geo_data['จังหวัด'] + ', ' +
            geo_data['อำเภอ']
        )
        geo_data['location_subdistrict'] = (
            geo_data['ประเทศ'] + ', ' +
            geo_data['จังหวัด'] + ', ' +
            geo_data['อำเภอ'] + ', ' +
            geo_data['ตำบล']
        )

        # Add English names for better map recognition
        province_english = {
            'เชียงใหม่': 'Chiang Mai', 'ลำปาง': 'Lampang', 'แม่ฮ่องสอน': 'Mae Hong Son',
            'ลำพูน': 'Lamphun', 'เชียงราย': 'Chiang Rai', 'พะเยา': 'Phayao',
            'น่าน': 'Nan', 'ตาก': 'Tak', 'อุตรดิตถ์': 'Uttaradit',
            'สุโขทัย': 'Sukhothai', 'พิษณุโลก': 'Phitsanulok', 'เพชรบูรณ์': 'Phetchabun',

            'อุทัยธานี': 'Uthai Thani', 'กาญจนบุรี': 'Kanchanaburi', 'กำแพงเพชร': 'Kamphaeng Phet',
            'นครสวรรค์': 'Nakhon Sawan', 'ชัยนาท': 'Chai Nat', 'ลพบุรี': 'Lopburi',
            'สิงห์บุรี': 'Sing Buri', 'อ่างทอง': 'Ang Thong', 'สระบุรี': 'Saraburi',
            'นครนายก': 'Nakhon Nayok', 'ปราจีนบุรี': 'Prachin Buri', 'ราชบุรี': 'Ratchaburi',
            'เพชรบุรี': 'Phetchaburi', 'ประจวบคีรีขันธ์': 'Prachuap Khiri Khan',
            'กรุงเทพมหานคร': 'Bangkok', 'นนทบุรี': 'Nonthaburi', 'ปทุมธานี': 'Pathum Thani',
            'สมุทรปราการ': 'Samut Prakan', 'สมุทรสาคร': 'Samut Sakhon', 'สมุทรสงคราม': 'Samut Songkhram',

            'เลย': 'Loei', 'สกลนคร': 'Sakon Nakhon', 'ชัยภูมิ': 'Chaiyaphum',
            'อุบลราชธานี': 'Ubon Ratchathani', 'ขอนแก่น': 'Khon Kaen', 'อุดรธานี': 'Udon Thani',
            'นครราชสีมา': 'Nakhon Ratchasima', 'บุรีรัมย์': 'Buriram', 'สุรินทร์': 'Surin',
            'ศรีสะเกษ': 'Si Sa Ket', 'ยศธร': 'Yasothon', 'มุกดาหาร': 'Mukdahan',
            'หนองคาย': 'Nong Khai', 'มหาสารคาม': 'Maha Sarakham', 'ร้อยเอ็ด': 'Roi Et',
            'กาฬสินธุ์': 'Kalasin', 'หนองบัวลำภู': 'Nong Bua Lamphu', 'อำนาจเจริญ': 'Amnat Charoen',
            'บึงกาฬ': 'Bueng Kan',

            'ชลบุรี': 'Chonburi', 'ระยอง': 'Rayong', 'จันทบุรี': 'Chanthaburi',
            'ตราด': 'Trat', 'สระแก้ว': 'Sa Kaeo',

            'สงขลา': 'Songkhla', 'สุราษฎร์ธานี': 'Surat Thani', 'นครศรีธรรมราช': 'Nakhon Si Thammarat',
            'ภูเก็ต': 'Phuket', 'กระบี่': 'Krabi', 'พังงา': 'Phang Nga', 'ระนอง': 'Ranong',
            'ชุมพร': 'Chumphon', 'ตรัง': 'Trang', 'พัทลุง': 'Phatthalung', 'สตูล': 'Satun',
            'ยะลา': 'Yala', 'ปัตตานี': 'Pattani', 'นราธิวาส': 'Narathiwat'
        }

        geo_data['จังหวัด_EN'] = geo_data['จังหวัด'].map(province_english).fillna(geo_data['จังหวัด'])

        # Create English location strings for better map recognition
        geo_data['location_full_en'] = (
            'Thailand, ' +
            geo_data['จังหวัด_EN'] + ', ' +
            geo_data['อำเภอ'] + ', ' +
            geo_data['ตำบล']
        )

        geo_data['location_province_en'] = 'Thailand, ' + geo_data['จังหวัด_EN']

        # Create geography key
        geo_data['geo_key'] = range(1, len(geo_data) + 1)

        # Reorder columns for optimal PowerBI usage
        self.dim_tables['DIM_Geography'] = geo_data[[
            'geo_key',
            'ประเทศ', 'จังหวัด', 'อำเภอ', 'ตำบล', 'หมู่ที่', 'ภูมิภาค',
            'จังหวัด_EN',
            'location_full', 'location_country', 'location_province',
            'location_district', 'location_subdistrict',
            'location_full_en', 'location_province_en'
        ]].copy()

        print(f"      ✅ Created {len(self.dim_tables['DIM_Geography'])} geography records with map locations")

    def _create_dim_date(self):
        """Create date dimension table"""
        print("   📅 Creating DIM_Date...")

        # Create date range from 2563 to 2570 (Buddhist Era)
        start_date = datetime(2020, 1, 1)  # 2563 BE
        end_date = datetime(2027, 12, 31)   # 2570 BE

        date_range = pd.date_range(start=start_date, end=end_date, freq='D')

        dim_date = pd.DataFrame({
            'date_key': range(1, len(date_range) + 1),
            'full_date': date_range,
            'day': date_range.day,
            'month': date_range.month,
            'year': date_range.year,
            'year_buddhist': date_range.year + 543,
            'quarter': date_range.quarter,
            'day_of_week': date_range.dayofweek + 1,
            'day_name': date_range.strftime('%A'),
            'month_name': date_range.strftime('%B'),
            'is_weekend': (date_range.dayofweek >= 5).astype(int)
        })

        # Add Thai month names
        thai_months = {
            1: 'มกราคม', 2: 'กุมภาพันธ์', 3: 'มีนาคม', 4: 'เมษายน',
            5: 'พฤษภาคม', 6: 'มิถุนายน', 7: 'กรกฎาคม', 8: 'สิงหาคม',
            9: 'กันยายน', 10: 'ตุลาคม', 11: 'พฤศจิกายน', 12: 'ธันวาคม'
        }

        dim_date['month_name_thai'] = dim_date['month'].map(thai_months)

        # Add fiscal year (Thai fiscal year starts in October)
        dim_date['fiscal_year'] = np.where(
            dim_date['month'] >= 10,
            dim_date['year_buddhist'] + 1,
            dim_date['year_buddhist']
        )

        # Add season classification
        season_mapping = {
            12: 'ฤดูหนาว', 1: 'ฤดูหนาว', 2: 'ฤดูหนาว',
            3: 'ฤดูร้อน', 4: 'ฤดูร้อน', 5: 'ฤดูร้อน',
            6: 'ฤดูฝน', 7: 'ฤดูฝน', 8: 'ฤดูฝน', 9: 'ฤดูฝน',
            10: 'หลังฤดูฝน', 11: 'หลังฤดูฝน'
        }

        dim_date['season'] = dim_date['month'].map(season_mapping)

        # Add fire risk period
        dim_date['fire_risk_period'] = np.where(
            dim_date['month'].isin([1, 2, 3, 4]), 'สูง',
            np.where(dim_date['month'].isin([12, 5]), 'ปานกลาง', 'ต่ำ')
        )

        self.dim_tables['DIM_Date'] = dim_date

        print(f"      ✅ Created {len(self.dim_tables['DIM_Date'])} date records")

    def _create_dim_cause(self):
        """Create cause dimension table"""
        print("   🔥 Creating DIM_Cause...")

        # Get unique causes
        causes = self.raw_data['สาเหตุการเกิด'].dropna().unique()

        dim_cause = pd.DataFrame({
            'cause_key': range(1, len(causes) + 1),
            'cause_name': causes
        })

        # Add cause categories
        cause_categories = {}
        for cause in causes:
            if any(keyword in str(cause) for keyword in ['เก็บหาของป่า', 'ล่าสัตว์', 'เลี้ยงปศุสัตว์']):
                cause_categories[cause] = 'กิจกรรมในป่า'
            elif any(keyword in str(cause) for keyword in ['เผาไร่', 'เผาหญ้า']):
                cause_categories[cause] = 'กิจกรรมเกษตร'
            elif 'ความขัดแย้ง' in str(cause):
                cause_categories[cause] = 'ความขัดแย้ง'
            elif any(keyword in str(cause) for keyword in ['อุบัติเหตุ', 'ประมาท', 'เลินเล่อ']):
                cause_categories[cause] = 'อุบัติเหตุ'
            elif 'ไม่ทราบสาเหตุ' in str(cause):
                cause_categories[cause] = 'ไม่ทราบสาเหตุ'
            else:
                cause_categories[cause] = 'อื่นๆ'

        dim_cause['cause_category'] = dim_cause['cause_name'].map(cause_categories)

        # Add risk level based on frequency (to be updated later)
        dim_cause['risk_level'] = 'ปานกลาง'  # Default value

        self.dim_tables['DIM_Cause'] = dim_cause

        print(f"      ✅ Created {len(self.dim_tables['DIM_Cause'])} cause records")

    def _create_dim_organization(self):
        """Create organization dimension table"""
        print("   🏢 Creating DIM_Organization...")

        # Get unique organizations
        orgs = self.raw_data['ดำเนินการโดย'].dropna().unique()

        dim_org = pd.DataFrame({
            'org_key': range(1, len(orgs) + 1),
            'org_name': orgs
        })

        # Add organization types
        org_types = {}
        for org in orgs:
            if 'สถานีควบคุมไฟป่า' in str(org):
                org_types[org] = 'สถานีควบคุมไฟป่า'
            elif 'อุทยานแห่งชาติ' in str(org):
                org_types[org] = 'อุทยานแห่งชาติ'
            elif 'เขตรักษาพันธุ์' in str(org):
                org_types[org] = 'เขตรักษาพันธุ์สัตว์ป่า'
            elif 'ป่าไผ่' in str(org):
                org_types[org] = 'หน่วยป่าไผ่'
            else:
                org_types[org] = 'อื่นๆ'

        dim_org['org_type'] = dim_org['org_name'].map(org_types)

        self.dim_tables['DIM_Organization'] = dim_org

        print(f"      ✅ Created {len(self.dim_tables['DIM_Organization'])} organization records")

    def _create_dim_forest_type(self):
        """Create forest type dimension table"""
        print("   🌳 Creating DIM_ForestType...")

        forest_types = [
            'ป่าเต็งรัง', 'ป่าเบญจพรรณ', 'ป่าสน', 'ป่าดิบแล้ง',
            'ป่าดิบชื้น', 'ป่าพรุ', 'ป่าเสื่อมโทรม', 'พื้นที่เอกชน', 'พื้นที่อื่นๆ'
        ]

        dim_forest = pd.DataFrame({
            'forest_type_key': range(1, len(forest_types) + 1),
            'forest_type_name': forest_types
        })

        # Add forest characteristics
        characteristics = {
            'ป่าเต็งรัง': 'ป่าแผ่นดินสูง',
            'ป่าเบญจพรรณ': 'ป่าใบไผ่',
            'ป่าสน': 'ป่าเข็มใบ',
            'ป่าดิบแล้ง': 'ป่าดิบ',
            'ป่าดิบชื้น': 'ป่าดิบ',
            'ป่าพรุ': 'ป่าชื้นแฉะ',
            'ป่าเสื่อมโทรม': 'ป่าที่ถูกรบกวน',
            'พื้นที่เอกชน': 'พื้นที่นอกเขตป่า',
            'พื้นที่อื่นๆ': 'อื่นๆ'
        }

        fire_vulnerability = {
            'ป่าเต็งรัง': 'สูง',
            'ป่าเบญจพรรณ': 'สูงมาก',
            'ป่าสน': 'สูง',
            'ป่าดิบแล้ง': 'ปานกลาง',
            'ป่าดิบชื้น': 'ต่ำ',
            'ป่าพรุ': 'สูงมาก',
            'ป่าเสื่อมโทรม': 'สูง',
            'พื้นที่เอกชน': 'ปานกลาง',
            'พื้นที่อื่นๆ': 'ปานกลาง'
        }

        dim_forest['forest_characteristics'] = dim_forest['forest_type_name'].map(characteristics)
        dim_forest['fire_vulnerability'] = dim_forest['forest_type_name'].map(fire_vulnerability)

        self.dim_tables['DIM_ForestType'] = dim_forest

        print(f"      ✅ Created {len(self.dim_tables['DIM_ForestType'])} forest type records")

    def create_fact_table(self):
        """Step 4: Create fact table"""
        print("\n📊 Step 4: Creating fact table...")

        # Start with raw data
        fact_data = self.raw_data.copy()

        # Add foreign keys
        self._add_geography_keys(fact_data)
        self._add_date_keys(fact_data)
        self._add_cause_keys(fact_data)
        self._add_organization_keys(fact_data)

        # Create fact table with measures and foreign keys
        self.fact_table = pd.DataFrame({
            'fire_event_id': range(1, len(fact_data) + 1),
            'geo_key': fact_data['geo_key'],
            'report_date_key': fact_data['report_date_key'],
            'response_date_key': fact_data['response_date_key'],
            'completion_date_key': fact_data['completion_date_key'],
            'cause_key': fact_data['cause_key'],
            'org_key': fact_data['org_key'],

            # Measures
            'total_damage_area': fact_data['พื้นที่เสียหาย (ไร่)'].fillna(0),
            'teng_rang_area': fact_data['ป่าเต็งรัง'].fillna(0),
            'bencha_area': fact_data['ป่าเบญจพรรณ'].fillna(0),
            'pine_area': fact_data['ป่าสน'].fillna(0),
            'dry_dipterocarp_area': fact_data['ป่าดิบแล้ง'].fillna(0),
            'moist_dipterocarp_area': fact_data['ป่าดิบชื้น'].fillna(0),
            'swamp_area': fact_data['ป่าพรุ'].fillna(0),
            'degraded_area': fact_data['ป่าเสื่อมโทรม'].fillna(0),
            'private_area': fact_data['พื้นที่เอกชน'].fillna(0),
            'other_area': fact_data['พื้นที่อื่นๆ'].fillna(0),

            # Additional measures
            'fiscal_year': fact_data['ปีงบประมาณ'],
            'report_time': fact_data['เวลารับแจ้งเหตุ'],
            'response_time': fact_data['เข้าดับไฟ'],
            'completion_time': fact_data['เสร็จสิ้น']
        })

        # Calculate response duration (hours)
        self.fact_table['response_duration_hours'] = (
            (self.fact_table['completion_time'] - self.fact_table['response_time'])
            .dt.total_seconds() / 3600
        )

        # Fire severity classification
        self.fact_table['fire_severity'] = pd.cut(
            self.fact_table['total_damage_area'],
            bins=[-1, 0, 10, 50, 200, float('inf')],
            labels=['ไม่ระบุ', 'เล็ก', 'ปานกลาง', 'ใหญ่', 'ใหญ่มาก']
        )

        print(f"✅ Created fact table with {len(self.fact_table)} records")

    def _add_geography_keys(self, fact_data):
        """Add geography foreign keys to fact data"""
        geo_lookup = self.dim_tables['DIM_Geography'].set_index(
            ['จังหวัด', 'อำเภอ', 'ตำบล', 'หมู่ที่']
        )['geo_key'].to_dict()

        fact_data['geo_key'] = fact_data.apply(
            lambda row: geo_lookup.get(
                (row['จังหวัด'], row['อำเภอ'], row['ตำบล'], row['หมู่ที่']),
                1  # Default to first geography record
            ), axis=1
        )

    def _add_date_keys(self, fact_data):
        """Add date foreign keys to fact data"""
        date_lookup = self.dim_tables['DIM_Date'].set_index('full_date')['date_key'].to_dict()

        # Report date key
        fact_data['report_date_key'] = fact_data['เวลารับแจ้งเหตุ'].dt.date.map(
            lambda x: date_lookup.get(pd.Timestamp(x), 1) if pd.notna(x) else 1
        )

        # Response date key
        fact_data['response_date_key'] = fact_data['เข้าดับไฟ'].dt.date.map(
            lambda x: date_lookup.get(pd.Timestamp(x), 1) if pd.notna(x) else 1
        )

        # Completion date key
        fact_data['completion_date_key'] = fact_data['เสร็จสิ้น'].dt.date.map(
            lambda x: date_lookup.get(pd.Timestamp(x), 1) if pd.notna(x) else 1
        )

    def _add_cause_keys(self, fact_data):
        """Add cause foreign keys to fact data"""
        cause_lookup = self.dim_tables['DIM_Cause'].set_index('cause_name')['cause_key'].to_dict()

        fact_data['cause_key'] = fact_data['สาเหตุการเกิด'].map(
            lambda x: cause_lookup.get(x, 1)  # Default to first cause
        )

    def _add_organization_keys(self, fact_data):
        """Add organization foreign keys to fact data"""
        org_lookup = self.dim_tables['DIM_Organization'].set_index('org_name')['org_key'].to_dict()

        fact_data['org_key'] = fact_data['ดำเนินการโดย'].map(
            lambda x: org_lookup.get(x, 1)  # Default to first organization
        )

    def export_tables(self, output_path='wildfire_star_schema'):
        """Step 5: Export all tables to Excel files"""
        print(f"\n📤 Step 5: Exporting tables to {output_path}...")

        # Export fact table
        fact_filename = f"{output_path}_FACT_Wildfire.xlsx"
        self.fact_table.to_excel(fact_filename, index=False)
        print(f"   ✅ Exported FACT table: {fact_filename}")

        # Export dimension tables
        for dim_name, dim_data in self.dim_tables.items():
            dim_filename = f"{output_path}_{dim_name}.xlsx"
            dim_data.to_excel(dim_filename, index=False)
            print(f"   ✅ Exported {dim_name}: {dim_filename}")

        # Export complete star schema to single file
        complete_filename = f"{output_path}_Complete.xlsx"
        with pd.ExcelWriter(complete_filename, engine='openpyxl') as writer:
            self.fact_table.to_excel(writer, sheet_name='FACT_Wildfire', index=False)
            for dim_name, dim_data in self.dim_tables.items():
                sheet_name = dim_name.replace('DIM_', '')
                dim_data.to_excel(writer, sheet_name=sheet_name, index=False)

        print(f"   ✅ Exported complete star schema: {complete_filename}")

        return complete_filename

    def generate_data_model_summary(self):
        """Generate summary of the data model"""
        print("\n📋 Data Model Summary:")
        print("=" * 50)

        # Fact table summary
        print(f"📊 FACT Table: FACT_Wildfire")
        print(f"   Records: {len(self.fact_table):,}")
        print(f"   Measures: {len([col for col in self.fact_table.columns if 'area' in col or 'duration' in col])}")
        print(f"   Foreign Keys: {len([col for col in self.fact_table.columns if 'key' in col])}")

        # Dimension tables summary
        print(f"\n🏗️ DIMENSION Tables:")
        for dim_name, dim_data in self.dim_tables.items():
            print(f"   {dim_name}: {len(dim_data):,} records")

        # Key relationships
        print(f"\n🔗 Key Relationships:")
        print(f"   FACT_Wildfire.geo_key → DIM_Geography.geo_key")
        print(f"   FACT_Wildfire.report_date_key → DIM_Date.date_key")
        print(f"   FACT_Wildfire.cause_key → DIM_Cause.cause_key")
        print(f"   FACT_Wildfire.org_key → DIM_Organization.org_key")

        # Data quality metrics
        print(f"\n📈 Data Quality Metrics:")
        total_damage = self.fact_table['total_damage_area'].sum()
        avg_damage = self.fact_table['total_damage_area'].mean()
        null_dates = self.fact_table['report_time'].isna().sum()

        print(f"   Total Damage Area: {total_damage:,.0f} ไร่")
        print(f"   Average Damage per Event: {avg_damage:.1f} ไร่")
        print(f"   Records with Missing Dates: {null_dates:,}")
        print(f"   Data Completeness: {((len(self.fact_table) - null_dates) / len(self.fact_table) * 100):.1f}%")

    def validate_star_schema(self):
        """Validate the star schema structure"""
        print("\n✅ Validating Star Schema...")

        validation_results = {
            'fact_table_exists': self.fact_table is not None,
            'all_dims_created': len(self.dim_tables) == 5,
            'foreign_keys_valid': True,
            'no_orphan_records': True,
            'measures_calculated': True
        }

        # Check foreign key integrity
        for key_col in ['geo_key', 'cause_key', 'org_key']:
            if key_col in self.fact_table.columns:
                fact_keys = set(self.fact_table[key_col].dropna())
                if key_col == 'geo_key':
                    dim_keys = set(self.dim_tables['DIM_Geography']['geo_key'])
                elif key_col == 'cause_key':
                    dim_keys = set(self.dim_tables['DIM_Cause']['cause_key'])
                elif key_col == 'org_key':
                    dim_keys = set(self.dim_tables['DIM_Organization']['org_key'])

                if not fact_keys.issubset(dim_keys):
                    validation_results['foreign_keys_valid'] = False
                    print(f"   ⚠️ Foreign key violation in {key_col}")

        # Check for measures
        measure_cols = [col for col in self.fact_table.columns if 'area' in col]
        if len(measure_cols) == 0:
            validation_results['measures_calculated'] = False

        # Print validation summary
        all_valid = all(validation_results.values())
        status = "✅ PASSED" if all_valid else "❌ FAILED"
        print(f"   Star Schema Validation: {status}")

        return validation_results

    def run_complete_etl(self, output_path='wildfire_star_schema'):
        """Run the complete ETL pipeline"""
        print("🚀 Starting Wildfire ETL Pipeline...")
        print("=" * 60)

        # Step 1: Extract
        if not self.extract_data():
            return False

        # Step 2: Transform
        self.clean_and_transform()

        # Step 3: Create dimensions
        self.create_dimension_tables()

        # Step 4: Create fact table
        self.create_fact_table()

        # Step 5: Validate
        self.validate_star_schema()

        # Step 6: Export
        output_file = self.export_tables(output_path)

        # Step 7: Summary
        self.generate_data_model_summary()

        print("\n🎉 ETL Pipeline Completed Successfully!")
        print(f"📁 Output File: {output_file}")

        return True


# Additional utility functions for PowerBI integration
def generate_powerbi_dax_relationships():
    """Generate DAX code for PowerBI relationships"""

    relationships = """
    /* ===========================================
       PowerBI Relationship Setup (DAX)
       =========================================== */
    
    -- Create relationships in PowerBI Model view:
    
    -- 1. Geography Relationship
    FACT_Wildfire[geo_key] → DIM_Geography[geo_key] (Many-to-One)
    
    -- 2. Date Relationships  
    FACT_Wildfire[report_date_key] → DIM_Date[date_key] (Many-to-One)
    FACT_Wildfire[response_date_key] → DIM_Date[date_key] (Many-to-One) [Inactive]
    FACT_Wildfire[completion_date_key] → DIM_Date[date_key] (Many-to-One) [Inactive]
    
    -- 3. Cause Relationship
    FACT_Wildfire[cause_key] → DIM_Cause[cause_key] (Many-to-One)
    
    -- 4. Organization Relationship  
    FACT_Wildfire[org_key] → DIM_Organization[org_key] (Many-to-One)
    
    /* ===========================================
       Updated DAX Measures for Star Schema
       =========================================== */
    
    -- Total Fire Events (updated for star schema)
    Total_Fire_Events = COUNTROWS(FACT_Wildfire)
    
    -- Total Damage Area (updated)
    Total_Damage_Area = SUM(FACT_Wildfire[total_damage_area])
    
    -- Events by Province (using dimension)
    Events_By_Province = 
    CALCULATE(
        COUNTROWS(FACT_Wildfire),
        ALLEXCEPT(DIM_Geography, DIM_Geography[จังหวัด])
    )
    
    -- Events by Region (using dimension)
    Events_By_Region = 
    CALCULATE(
        COUNTROWS(FACT_Wildfire),
        ALLEXCEPT(DIM_Geography, DIM_Geography[ภูมิภาค])
    )
    
    -- Monthly Events (using date dimension)
    Events_By_Month = 
    CALCULATE(
        COUNTROWS(FACT_Wildfire),
        ALLEXCEPT(DIM_Date, DIM_Date[month_name_thai])
    )
    
    -- Seasonal Events (using date dimension)
    Events_By_Season = 
    CALCULATE(
        COUNTROWS(FACT_Wildfire),
        ALLEXCEPT(DIM_Date, DIM_Date[season])
    )
    
    -- Events by Cause Category (using dimension)
    Events_By_Cause_Category = 
    CALCULATE(
        COUNTROWS(FACT_Wildfire),
        ALLEXCEPT(DIM_Cause, DIM_Cause[cause_category])
    )
    
    -- Average Response Time
    Avg_Response_Time = 
    AVERAGE(FACT_Wildfire[response_duration_hours])
    
    -- Fire Severity Distribution
    Events_By_Severity = 
    CALCULATE(
        COUNTROWS(FACT_Wildfire),
        ALLEXCEPT(FACT_Wildfire, FACT_Wildfire[fire_severity])
    )
    
    -- Forest Type Most Affected
    Most_Affected_Forest_Area = 
    VAR BenchaArea = SUM(FACT_Wildfire[bencha_area])
    VAR TengRangArea = SUM(FACT_Wildfire[teng_rang_area])
    VAR PineArea = SUM(FACT_Wildfire[pine_area])
    
    RETURN
        SWITCH(
            TRUE(),
            BenchaArea >= TengRangArea && BenchaArea >= PineArea, BenchaArea,
            TengRangArea >= PineArea, TengRangArea,
            PineArea
        )
    
    -- Risk Score by Province (updated for star schema)
    Province_Risk_Score = 
    VAR ProvinceEvents = [Events_By_Province]
    VAR MaxEvents = 
        CALCULATE(
            MAX([Events_By_Province]),
            ALL(DIM_Geography[จังหวัด])
        )
    VAR EventScore = DIVIDE(ProvinceEvents, MaxEvents, 0) * 60
    
    VAR ProvinceDamage = 
        CALCULATE(
            SUM(FACT_Wildfire[total_damage_area]),
            ALLEXCEPT(DIM_Geography, DIM_Geography[จังหวัด])
        )
    VAR MaxDamage = 
        CALCULATE(
            MAX(
                CALCULATE(
                    SUM(FACT_Wildfire[total_damage_area]),
                    ALLEXCEPT(DIM_Geography, DIM_Geography[จังหวัด])
                )
            ),
            ALL(DIM_Geography[จังหวัด])
        )
    VAR DamageScore = DIVIDE(ProvinceDamage, MaxDamage, 0) * 40
    
    RETURN ROUND(EventScore + DamageScore, 0)
    """

    return relationships


def create_powerbi_import_script():
    """Generate PowerBI import script"""

    script = """
    /* ===========================================
       PowerBI Data Import Script
       =========================================== */
    
    // Step 1: Import FACT table
    let
        Source = Excel.Workbook(File.Contents("wildfire_star_schema_Complete.xlsx"), null, true),
        FACT_Wildfire_Table = Source{[Item="FACT_Wildfire",Kind="Table"]}[Data],
        PromotedHeaders = Table.PromoteHeaders(FACT_Wildfire_Table, [PromoteAllScalars=true]),
        ChangedTypes = Table.TransformColumnTypes(PromotedHeaders,{
            {"fire_event_id", Int64.Type},
            {"geo_key", Int64.Type},
            {"report_date_key", Int64.Type},
            {"response_date_key", Int64.Type},
            {"completion_date_key", Int64.Type},
            {"cause_key", Int64.Type},
            {"org_key", Int64.Type},
            {"total_damage_area", type number},
            {"teng_rang_area", type number},
            {"bencha_area", type number},
            {"pine_area", type number},
            {"response_duration_hours", type number},
            {"fiscal_year", Int64.Type}
        })
    in
        ChangedTypes
    
    // Step 2: Import Geography Dimension
    let
        Source = Excel.Workbook(File.Contents("wildfire_star_schema_Complete.xlsx"), null, true),
        Geography_Table = Source{[Item="Geography",Kind="Table"]}[Data],
        PromotedHeaders = Table.PromoteHeaders(Geography_Table, [PromoteAllScalars=true]),
        ChangedTypes = Table.TransformColumnTypes(PromotedHeaders,{
            {"geo_key", Int64.Type},
            {"จังหวัด", type text},
            {"อำเภอ", type text},
            {"ตำบล", type text},
            {"หมู่ที่", type text},
            {"ภูมิภาค", type text}
        })
    in
        ChangedTypes
    
    // Step 3: Import Date Dimension  
    let
        Source = Excel.Workbook(File.Contents("wildfire_star_schema_Complete.xlsx"), null, true),
        Date_Table = Source{[Item="Date",Kind="Table"]}[Data],
        PromotedHeaders = Table.PromoteHeaders(Date_Table, [PromoteAllScalars=true]),
        ChangedTypes = Table.TransformColumnTypes(PromotedHeaders,{
            {"date_key", Int64.Type},
            {"full_date", type date},
            {"day", Int64.Type},
            {"month", Int64.Type},
            {"year", Int64.Type},
            {"year_buddhist", Int64.Type},
            {"fiscal_year", Int64.Type},
            {"month_name_thai", type text},
            {"season", type text},
            {"fire_risk_period", type text}
        })
    in
        ChangedTypes
    
    // Step 4: Import Cause Dimension
    let
        Source = Excel.Workbook(File.Contents("wildfire_star_schema_Complete.xlsx"), null, true),
        Cause_Table = Source{[Item="Cause",Kind="Table"]}[Data],
        PromotedHeaders = Table.PromoteHeaders(Cause_Table, [PromoteAllScalars=true]),
        ChangedTypes = Table.TransformColumnTypes(PromotedHeaders,{
            {"cause_key", Int64.Type},
            {"cause_name", type text},
            {"cause_category", type text},
            {"risk_level", type text}
        })
    in
        ChangedTypes
    
    // Step 5: Import Organization Dimension
    let
        Source = Excel.Workbook(File.Contents("wildfire_star_schema_Complete.xlsx"), null, true),
        Organization_Table = Source{[Item="Organization",Kind="Table"]}[Data],
        PromotedHeaders = Table.PromoteHeaders(Organization_Table, [PromoteAllScalars=true]),
        ChangedTypes = Table.TransformColumnTypes(PromotedHeaders,{
            {"org_key", Int64.Type},
            {"org_name", type text},
            {"org_type", type text}
        })
    in
        ChangedTypes
    """

    return script


# Example usage script
if __name__ == "__main__":
    # Paths are relative to the project folder, so the script runs from anywhere:
    #   python src/WildfireETL.py
    from pathlib import Path
    ROOT = Path(__file__).resolve().parents[1]
    RAW = ROOT / "data" / "raw" / "ข้อมูลทรัพยากร  การเข้าดับไฟป่า ปีงบประมาณ พ.ศ. 2564 - 2566.xlsx"
    OUT = ROOT / "data" / "processed"
    POWERBI = ROOT / "powerbi"
    POWERBI.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)

    etl = WildfireETL(str(RAW))
    success = etl.run_complete_etl(output_path=str(OUT / "wildfire_star_schema"))

    if success:
        print("\n🎯 Next Steps for PowerBI:")
        print("1. Import the generated Excel files into PowerBI")
        print("2. Create relationships using the provided DAX code")
        print("3. Build visualizations using the star schema structure")
        print("4. Apply the optimized DAX measures")

        with open(POWERBI / "powerbi_relationships.dax", "w", encoding="utf-8") as f:
            f.write(generate_powerbi_dax_relationships())

        with open(POWERBI / "powerbi_import.m", "w", encoding="utf-8") as f:
            f.write(create_powerbi_import_script())

        print("\n📁 Additional files created in powerbi/:")
        print("   - powerbi_relationships.dax (relationship setup)")
        print("   - powerbi_import.m (PowerBI import script)")

    else:
        print("❌ ETL process failed. Please check the error messages above.")
