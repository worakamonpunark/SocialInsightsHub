"""Thai and English text for the dashboard. English is the default; Thai pages live under /th/.

Anything shown to readers can be written as a plain string (same in both languages) or as a pair ("English", "ไทย").
tx(value, lang) picks the right one. Chart functions get the language as p["lang"].
"""
from __future__ import annotations

LANGS = ("en", "th")
BE = 543   # Buddhist Era = CE + 543


def tx(value, lang: str = "en"):
    """("English", "ไทย") -> the one for lang; a plain string stays as it is."""
    if isinstance(value, (tuple, list)) and len(value) == 2 and all(isinstance(v, str) for v in value):
        return value[1] if lang == "th" else value[0]
    return value


def lang_of(p) -> str:
    return "th" if (p or {}).get("lang") == "th" else "en"


def year(y, lang: str) -> int:
    """A year as readers expect it: CE in English, BE (พ.ศ.) in Thai."""
    return int(y) + BE if lang == "th" else int(y)


UI = {
    "all_projects": ("All projects", "โปรเจคทั้งหมด"),
    "projects": ("Projects", "โปรเจค"),
    "tagline": ("THAI SOCIETY IN DATA", "สังคมไทยในมุมข้อมูล"),
    "ready": ("Ready", "พร้อมแล้ว"),
    "soon": ("Coming soon", "เร็วๆ นี้"),
    "soon_short": ("soon", "เร็วๆ นี้"),
    "scope": ("Scope", "ขอบเขต"),
    "code": ("Code on GitHub", "โค้ดบน GitHub"),
    "author_role": ("MS Applied Analytics, Columbia University", "MS Applied Analytics, Columbia University"),
    "foot_data": ("Data.", "ข้อมูล:"),
    "foot_portal": ("via open government data portals (data.go.th, data.ny.gov). Findings are descriptive: they show what changed, not why.",
                    "จากศูนย์ข้อมูลเปิดภาครัฐ (data.go.th, data.ny.gov) ข้อค้นพบเป็นการบรรยายข้อมูล บอกว่าอะไรเปลี่ยนไป แต่ไม่ได้บอกสาเหตุ"),
    "foot_auto": ("Every number is computed from the project's data each time the site is built; chart titles are written from the numbers, not by hand.",
                  "ตัวเลขทุกตัวคำนวณจากข้อมูลของโปรเจคทุกครั้งที่สร้างเว็บ และหัวข้อกราฟเขียนจากตัวเลขอัตโนมัติ ไม่ได้พิมพ์เอง"),
    "home_sub": ("คลังโปรเจควิเคราะห์ข้อมูลเกี่ยวกับความเปลี่ยนแปลงของสังคมไทย", "Data projects on how Thai society is changing"),
    "home_lead": ("Short, visual stories about Thailand, New York City and life online. Each one is built on open data and answers one question.",
                  "เรื่องสั้น ๆ พร้อมภาพ เกี่ยวกับประเทศไทย นิวยอร์ก และชีวิตออนไลน์ แต่ละเรื่องสร้างจากข้อมูลเปิดและตอบคำถามหนึ่งข้อ"),
    # Home cover paragraph. Contains HTML (coloured key words); the template prints it with |safe.
    "home_about": ('We all have <b class="hl">everyday questions</b> we never quite get answered, like why the subway is late again or what everyone is watching online right now. Social Insights Hub answers them with <b class="hl">public data</b>, in short visual stories about <b class="p-th">Thailand</b>, <b class="p-nyc">New York City</b> and <b class="p-dig">Digital Life</b>, each one built to answer a question from everyday life.',
                   'เราทุกคนมี<b class="hl">คำถามในชีวิตประจำวัน</b>ที่ไม่เคยได้คำตอบชัด ๆ เช่น ทำไมรถไฟใต้ดินมาช้าอีกแล้ว หรือช่วงนี้คนดูอะไรกันบนโลกออนไลน์ Social Insights Hub ตอบคำถามเหล่านั้นด้วย<b class="hl">ข้อมูลสาธารณะ</b> ผ่านเรื่องสั้น ๆ พร้อมภาพ เกี่ยวกับ<b class="p-th">ประเทศไทย</b> <b class="p-nyc">นิวยอร์ก</b> และ<b class="p-dig">ชีวิตดิจิทัล</b> แต่ละเรื่องสร้างขึ้นเพื่อตอบคำถามหนึ่งข้อจากชีวิตจริง'),
    "home_v1": ("Version 2 (2026). The first version, Power BI dashboards on Google Sites, is kept for reference:",
                "เวอร์ชัน 2 (2569) เวอร์ชันแรกซึ่งเป็นแดชบอร์ด Power BI บน Google Sites ยังเปิดดูได้ที่"),
}

REGIONS = {"Whole Kingdom": "ทั่วประเทศ", "Bangkok": "กรุงเทพมหานคร", "Central (excl. Bangkok)": "ภาคกลาง (ไม่รวม กทม.)",
           "North": "ภาคเหนือ", "Northeast": "ภาคตะวันออกเฉียงเหนือ", "South": "ภาคใต้"}
AGE_BANDS = {"60-69": "60-69 ปี", "70-79": "70-79 ปี", "80+": "80 ปีขึ้นไป"}
DEPENDENCY = {"Bedridden": "ติดเตียง", "Homebound": "ติดบ้าน", "Socially active": "ติดสังคม", "Unknown": "ไม่ทราบ"}
SEX = {"Total": "รวม", "Female": "หญิง", "Male": "ชาย"}
MONTHS_TH = {"Oct": "ต.ค.", "Nov": "พ.ย.", "Dec": "ธ.ค.", "Jan": "ม.ค.", "Feb": "ก.พ.", "Mar": "มี.ค.", "Apr": "เม.ย.",
             "May": "พ.ค.", "Jun": "มิ.ย.", "Jul": "ก.ค.", "Aug": "ส.ค.", "Sep": "ก.ย."}
MONTHS_FULL_TH = {"Oct": "ตุลาคม", "Nov": "พฤศจิกายน", "Dec": "ธันวาคม", "Jan": "มกราคม", "Feb": "กุมภาพันธ์", "Mar": "มีนาคม",
                  "Apr": "เมษายน", "May": "พฤษภาคม", "Jun": "มิถุนายน", "Jul": "กรกฎาคม", "Aug": "สิงหาคม", "Sep": "กันยายน"}
CAUSES_TH = {"Gathering forest products": "เก็บหาของป่า", "Unknown": "ไม่ทราบสาเหตุ", "Hunting": "ล่าสัตว์", "Burning fields": "เผาไร่",
             "Conflict (arson)": "ความขัดแย้ง (แกล้งจุด)", "Grazing livestock": "เลี้ยงปศุสัตว์", "Accident or carelessness": "อุบัติเหตุ, ประมาท",
             "Tourists and travellers": "นักท่องเที่ยวและผู้สัญจร", "Started for fun": "คึกคะนอง, จุดเล่น", "Illegal logging": "ลักลอบทำไม้",
             "Other": "สาเหตุอื่นๆ"}
MODELS_TH = {"Linear": "เส้นตรง (Linear)", "Log-linear": "Log-linear", "Holt (damped)": "Holt (damped)", "ARIMA(1,1,0)": "ARIMA(1,1,0)"}

PROVINCES_EN = {
    "กรุงเทพมหานคร": "Bangkok", "กระบี่": "Krabi", "กาญจนบุรี": "Kanchanaburi", "กาฬสินธุ์": "Kalasin", "กำแพงเพชร": "Kamphaeng Phet",
    "ขอนแก่น": "Khon Kaen", "จันทบุรี": "Chanthaburi", "ฉะเชิงเทรา": "Chachoengsao", "ชลบุรี": "Chonburi", "ชัยนาท": "Chai Nat",
    "ชัยภูมิ": "Chaiyaphum", "ชุมพร": "Chumphon", "เชียงราย": "Chiang Rai", "เชียงใหม่": "Chiang Mai", "ตรัง": "Trang", "ตราด": "Trat",
    "ตาก": "Tak", "นครนายก": "Nakhon Nayok", "นครปฐม": "Nakhon Pathom", "นครพนม": "Nakhon Phanom", "นครราชสีมา": "Nakhon Ratchasima",
    "นครศรีธรรมราช": "Nakhon Si Thammarat", "นครสวรรค์": "Nakhon Sawan", "นนทบุรี": "Nonthaburi", "นราธิวาส": "Narathiwat", "น่าน": "Nan",
    "บึงกาฬ": "Bueng Kan", "บุรีรัมย์": "Buriram", "ปทุมธานี": "Pathum Thani", "ประจวบคีรีขันธ์": "Prachuap Khiri Khan",
    "ปราจีนบุรี": "Prachinburi", "ปัตตานี": "Pattani", "พระนครศรีอยุธยา": "Phra Nakhon Si Ayutthaya", "พะเยา": "Phayao", "พังงา": "Phang Nga",
    "พัทลุง": "Phatthalung", "พิจิตร": "Phichit", "พิษณุโลก": "Phitsanulok", "เพชรบุรี": "Phetchaburi", "เพชรบูรณ์": "Phetchabun",
    "แพร่": "Phrae", "ภูเก็ต": "Phuket", "มหาสารคาม": "Maha Sarakham", "มุกดาหาร": "Mukdahan", "แม่ฮ่องสอน": "Mae Hong Son",
    "ยโสธร": "Yasothon", "ยะลา": "Yala", "ร้อยเอ็ด": "Roi Et", "ระนอง": "Ranong", "ระยอง": "Rayong", "ราชบุรี": "Ratchaburi",
    "ลพบุรี": "Lopburi", "ลำปาง": "Lampang", "ลำพูน": "Lamphun", "เลย": "Loei", "ศรีสะเกษ": "Sisaket", "สกลนคร": "Sakon Nakhon",
    "สงขลา": "Songkhla", "สตูล": "Satun", "สมุทรปราการ": "Samut Prakan", "สมุทรสงคราม": "Samut Songkhram", "สมุทรสาคร": "Samut Sakhon",
    "สระแก้ว": "Sa Kaeo", "สระบุรี": "Saraburi", "สิงห์บุรี": "Sing Buri", "สุโขทัย": "Sukhothai", "สุพรรณบุรี": "Suphanburi",
    "สุราษฎร์ธานี": "Surat Thani", "สุรินทร์": "Surin", "หนองคาย": "Nong Khai", "หนองบัวลำภู": "Nong Bua Lamphu", "อ่างทอง": "Ang Thong",
    "อำนาจเจริญ": "Amnat Charoen", "อุดรธานี": "Udon Thani", "อุตรดิตถ์": "Uttaradit", "อุทัยธานี": "Uthai Thani", "อุบลราชธานี": "Ubon Ratchathani",
}


def province(th_name: str, lang: str) -> str:
    return th_name if lang == "th" else PROVINCES_EN.get(th_name, th_name)


def label(value: str, table: dict, lang: str) -> str:
    """English label -> Thai from a table when lang is th."""
    return table.get(value, value) if lang == "th" else value

FOREST_TYPES_TH = {"Dry dipterocarp": "ป่าเต็งรัง", "Mixed deciduous": "ป่าเบญจพรรณ", "Pine": "ป่าสน", "Dry evergreen": "ป่าดิบแล้ง",
                   "Moist evergreen": "ป่าดิบชื้น", "Peat swamp": "ป่าพรุ", "Degraded forest": "ป่าเสื่อมโทรม",
                   "Private land": "พื้นที่เอกชน", "Other land": "พื้นที่อื่นๆ"}
