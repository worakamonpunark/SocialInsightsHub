"""The stories of Social Insights Hub: what each one says, in English and Thai, and where its charts and numbers come from.

To add a story (for example NYC subway delays): add a dict to STORIES, its numbers to facts.py, its charts to a module like
wildfire.py (registered in CHART_MODULES of app.py), and a cover to static/covers/. status "soon" shows it as coming soon.

Text is a pair ("English", "ไทย"); {placeholders} are filled from facts.py, so every number follows the data.
Blocks:
  ("kpis", function)                         headline numbers, function(lang) -> [(value, label)]
  ("p", text)  ("h2", text)  ("note", text)
  ("chart", "module/name", params)           an interactive chart
  ("select", label, chart ids, param, [(value, text)], default)   ("chips", chart ids, param, [(value, text)], default)
  ("table", function)                        function(lang) -> dict(cols, rows)
  ("method", [text, ...])                    the "How we did it" box at the end
"""
from __future__ import annotations

import ageing
import subway
import wildfire
import youtube
from i18n import REGIONS
from navigation_links import V1_AGEING, V1_FIRE
from pages_tables import backtest_table, forecast_table

REGION_OPTS = [(r, (r, REGIONS[r])) for r in ["Whole Kingdom", "Bangkok", "Central (excl. Bangkok)", "North", "Northeast", "South"]]
YEAR_OPTS = [("all", ("All years", "ทุกปี")), ("2021", ("FY2021", "ปีงบ 2564")), ("2022", ("FY2022", "ปีงบ 2565")), ("2023", ("FY2023", "ปีงบ 2566"))]

PLACES = {"thailand": ("Thailand", "ประเทศไทย"), "nyc": ("New York City", "นิวยอร์ก"), "digital-life": ("Digital Life", "ชีวิตดิจิทัล")}
THEMES = {"society": ("Society", "สังคม"), "environment": ("Environment", "สิ่งแวดล้อม"), "transport": ("Transport", "การเดินทาง"),
          "safety": ("Safety", "ความปลอดภัย"), "forecast": ("Forecast", "การพยากรณ์"),
          "social-media": ("Social media", "โซเชียลมีเดีย")}

YT_TEAM = dict(name="TrendLens", members="Worakamon (Roni) Punark, Shizi Wang, Aleksandra Evdokimova, Yiting (Candy) Lu",
               role=("My part: collecting the trending data, the sentiment analysis, and the dashboard", "ส่วนของฉัน: ดึงข้อมูลวิดีโอติดเทรนด์ วิเคราะห์ sentiment และทำแดชบอร์ด"),
               site="https://worakamonpunark.github.io/TrendLens/", repo="https://github.com/worakamonpunark/TrendLens")
YT_SOURCE = ("Trending and non-trending YouTube videos in the US, Canada, the UK and Australia, November 2026 (TrendLens)",
             "วิดีโอ YouTube ที่ติดเทรนด์และไม่ติดเทรนด์ในสหรัฐฯ แคนาดา สหราชอาณาจักร และออสเตรเลีย พฤศจิกายน 2569 (TrendLens)")
YT_METHOD = [
    ("Data: YouTube Data API v3. TrendLens collected the daily \"most popular\" list (top 200) in 24 countries; matched non-trending videos were collected for the US, Canada, the UK and Australia, so the comment analysis covers those four countries.",
     "ข้อมูล: YouTube Data API v3 TrendLens เก็บรายการ \"ยอดนิยม\" รายวัน (200 อันดับแรก) ใน 24 ประเทศ และเก็บวิดีโอที่ไม่ติดเทรนด์มาจับคู่สำหรับสหรัฐฯ แคนาดา สหราชอาณาจักร และออสเตรเลีย การวิเคราะห์คอมเมนต์จึงครอบคลุม 4 ประเทศนี้"),
    ("Three models scored the same comments: VADER, XLM-RoBERTa and Gemini. Against {labels} comments I labelled by hand, they were right {acc_vader}%, {acc_xlmr}% and {acc_gem}% of the time. XLM-RoBERTa compares groups; Gemini gives overall shares.",
     "สามโมเดลอ่านคอมเมนต์ชุดเดียวกัน: VADER, XLM-RoBERTa และ Gemini เมื่อเทียบกับ {labels} คอมเมนต์ที่ฉันติดป้ายเอง ทั้งสามถูก {acc_vader}%, {acc_xlmr}% และ {acc_gem}% ตามลำดับ ใช้ XLM-RoBERTa เปรียบเทียบกลุ่ม และ Gemini ดูสัดส่วนภาพรวม"),
    ("About two weeks of data, in the GTA 6 launch window: associations, not causes. Groups with fewer than 30 videos are left out of comparisons. Raw comments stay in the TrendLens repository.",
     "ข้อมูลราวสองสัปดาห์ในช่วงเปิดตัว GTA 6 ผลที่ได้คือความสัมพันธ์ ไม่ใช่เหตุและผล กลุ่มที่มีไม่ถึง 30 คลิปไม่นำมาเปรียบเทียบ คอมเมนต์ดิบอยู่ใน repository ของ TrendLens"),
]

STORIES = [
    dict(key="ageing-alone", status="ready", place="thailand", themes=["society"], cover="ageing-alone.svg", featured=True,
         date=("December 2026", "ธันวาคม 2569"), v1=V1_AGEING, code="Elderly Care Project",
         source=("National Statistical Office (NSO), surveys of older persons 2002-2024", "สำนักงานสถิติแห่งชาติ การสำรวจประชากรผู้สูงอายุ ปี 2545-2567"),
         title=("More Thais than ever are growing old alone", "คนไทยแก่ลำพังมากขึ้นกว่าที่เคย"),
         dek=("Thailand's 60+ population has more than doubled in two decades. One in eight now lives alone, and the share is rising fastest in Bangkok.",
              "ผู้สูงอายุไทยเพิ่มขึ้นกว่าเท่าตัวในสองทศวรรษ วันนี้ทุก 8 คนมี 1 คนที่อยู่คนเดียว และกรุงเทพฯ เพิ่มเร็วที่สุด"),
         blocks=[
             ("kpis", ageing.kpis),
             ("p", ("In {y0}, Thailand had {pop0} million people aged 60 or over. By {y1} it had {pop1} million, {growth}% more. "
                    "Every region is ageing, and the Northeast alone is home to {ne_share}% of the country's older people.",
                    "ในปี {y0} ไทยมีผู้สูงอายุ 60 ปีขึ้นไป {pop0} ล้านคน พอถึงปี {y1} เพิ่มเป็น {pop1} ล้านคน หรือเพิ่มขึ้น {growth}% "
                    "ทุกภาคกำลังแก่ลง และภาคตะวันออกเฉียงเหนือภาคเดียวมีผู้สูงอายุถึง {ne_share}% ของทั้งประเทศ")),
             ("chart", "ageing/growth", {}),
             ("h2", ("Alone, and more so in the city", "อยู่คนเดียว และในเมืองยิ่งมาก")),
             ("p", ("The share of older people who live alone rose from {alone0}% in {ya0} to {alone1}% in {y1}, about one in {one_in}. "
                    "That is {alone_n1} million people, up from {alone_n0} million. Bangkok went from the lowest share of any region ({bkk0}% in {yb0}) "
                    "to the highest ({bkk1}%), and the number of Bangkok elders living alone grew {bkk_x} times.",
                    "สัดส่วนผู้สูงอายุที่อยู่คนเดียวเพิ่มจาก {alone0}% ในปี {ya0} เป็น {alone1}% ในปี {y1} หรือราว 1 ใน {one_in} คน "
                    "คิดเป็น {alone_n1} ล้านคน จากเดิม {alone_n0} ล้านคน กรุงเทพฯ เปลี่ยนจากภาคที่สัดส่วนต่ำที่สุด ({bkk0}% ในปี {yb0}) "
                    "เป็นสูงที่สุด ({bkk1}%) และจำนวนผู้สูงอายุในกรุงเทพฯ ที่อยู่คนเดียวเพิ่มขึ้น {bkk_x} เท่า")),
             ("chart", "ageing/living_alone", {}),
             ("h2", ("Fewer children at home", "ลูกอยู่ด้วยน้อยลง")),
             ("p", ("Among older people who do not live alone, the household is changing too. Living with a spouse only rose from {spouse0}% in {yw0} to {spouse1}%, "
                    "while living with children but no spouse fell from {kids0}% to {kids1}%. Pick a region to see where the shift is strongest.",
                    "ในกลุ่มผู้สูงอายุที่ไม่ได้อยู่คนเดียว รูปแบบครัวเรือนก็เปลี่ยนไปเช่นกัน การอยู่กับคู่สมรสเพียงลำพังเพิ่มจาก {spouse0}% ในปี {yw0} เป็น {spouse1}% "
                    "ส่วนการอยู่กับลูกโดยไม่มีคู่สมรสลดลงจาก {kids0}% เหลือ {kids1}% เลือกภาคเพื่อดูว่าที่ไหนเปลี่ยนมากที่สุด")),
             ("select", ("Region", "ภูมิภาค"), "living_with", "region", REGION_OPTS, "Whole Kingdom"),
             ("chart", "ageing/living_with", {}),
             ("h2", ("Who will need care", "ใครจะต้องการการดูแล")),
             ("p", ("In {yd}, about {care_n},000 older Thais were homebound or bedridden, {bed_n},000 of them bedridden. {care80}% were 80 or older: "
                    "the need for daily care is {rate80}% among people over 80, against {rate60}% in their sixties. As the oldest group grows, "
                    "and more of them live alone, the question of who looks after them gets harder.",
                    "ในปี {yd} มีผู้สูงอายุไทยที่ติดบ้านหรือติดเตียงราว {care_n},000 คน ในจำนวนนี้ติดเตียง {bed_n},000 คน และ {care80}% มีอายุ 80 ปีขึ้นไป "
                    "ภาวะพึ่งพิงในกลุ่มอายุ 80 ปีขึ้นไปสูงถึง {rate80}% เทียบกับ {rate60}% ในกลุ่ม 60-69 ปี เมื่อกลุ่มที่อายุมากที่สุดเพิ่มขึ้น "
                    "และอยู่คนเดียวมากขึ้น คำถามว่าใครจะดูแลพวกเขาก็ยิ่งยากขึ้น")),
             ("chart", "ageing/care_share", {}),
             ("chart", "ageing/care_by_age", {}),
             ("method", [
                 ("Data: NSO surveys of older persons, 2002 to 2024, via data.go.th. Survey estimates (weighted counts), not a census.",
                  "ข้อมูล: การสำรวจประชากรผู้สูงอายุของ สสช. ปี 2545-2567 จาก data.go.th เป็นค่าประมาณจากการสำรวจ ไม่ใช่สำมะโน"),
                 ("Age bands differ between surveys and are harmonised to 60-69, 70-79 and 80+. Regional living-alone figures start in 2014. \"Central\" excludes Bangkok.",
                  "กลุ่มอายุต่างกันในแต่ละปีสำรวจ จึงปรับเป็น 60-69, 70-79 และ 80 ปีขึ้นไป ข้อมูลการอยู่คนเดียวรายภาคเริ่มปี 2557 ภาคกลางไม่รวมกรุงเทพฯ"),
                 ("The number of homebound and bedridden people, and of people aged 80+, is lower in 2024 than in 2021. This may reflect the survey rather than a real decline, so the story compares shares, not counts.",
                  "จำนวนผู้ติดบ้านติดเตียงและผู้มีอายุ 80 ปีขึ้นไปปี 2567 ต่ำกว่าปี 2564 ซึ่งอาจเกิดจากวิธีสำรวจ จึงเทียบเป็นสัดส่วนแทนจำนวน"),
                 ("Descriptive only: the data show what changed, not why.", "เป็นการบรรยายข้อมูลเท่านั้น บอกว่าอะไรเปลี่ยน แต่ไม่ได้บอกสาเหตุ"),
             ]),
         ]),
    dict(key="ageing-forecast", status="ready", place="thailand", themes=["society", "forecast"], cover="ageing-forecast.svg",
         date=("December 2026", "ธันวาคม 2569"), v1=None, code="Elderly Care Project",
         source=("National Statistical Office (NSO), surveys of older persons 2002-2024", "สำนักงานสถิติแห่งชาติ การสำรวจประชากรผู้สูงอายุ ปี 2545-2567"),
         title=("How many older Thais by 2040? Four models disagree", "ปี 2583 ไทยจะมีผู้สูงอายุกี่คน? สี่โมเดลตอบไม่ตรงกัน"),
         dek=("The best-tested model says about 17 million. Simple trend lines say up to 29 million. The gap is the real story.",
              "โมเดลที่ผ่านการทดสอบดีที่สุดบอกราว 17 ล้านคน แต่เส้นแนวโน้มอย่างง่ายบอกสูงถึง 29 ล้านคน ช่องว่างนี้คือประเด็นสำคัญ"),
         blocks=[
             ("p", ("Thailand has only {n} national surveys of its older population, from {y0} to {y1}. That is too little data for heavy machine learning, "
                    "so this story compares four small models that can be explained in a sentence each, and tests them honestly before trusting any of them.",
                    "ไทยมีการสำรวจผู้สูงอายุระดับประเทศเพียง {n} ครั้ง ตั้งแต่ปี {y0} ถึง {y1} ข้อมูลน้อยเกินไปสำหรับ machine learning ที่ซับซ้อน "
                    "เรื่องนี้จึงเทียบโมเดลเล็กๆ 4 แบบที่อธิบายได้ในประโยคเดียว และทดสอบอย่างตรงไปตรงมาก่อนจะเชื่อโมเดลใด")),
             ("h2", ("The test", "การทดสอบ")),
             ("p", ("Each model was trained on the surveys from {train0} to {train1} only, then asked to predict {tests}, which it had never seen. "
                    "{best} came closest, off by {mape}% on average. The straight line ({worst}) was the furthest off, at {worst_mape}%.",
                    "ทุกโมเดลฝึกด้วยข้อมูลปี {train0} ถึง {train1} เท่านั้น แล้วให้ทำนายปี {tests} ซึ่งไม่เคยเห็น "
                    "{best} ทำนายใกล้ที่สุด คลาดเคลื่อนเฉลี่ย {mape}% ส่วนเส้นตรง ({worst}) คลาดเคลื่อนมากที่สุดที่ {worst_mape}%")),
             ("chart", "ageing/backtest", {}),
             ("table", backtest_table),
             ("h2", ("The forecast", "ค่าพยากรณ์")),
             ("p", ("Trained on all {n} surveys, {best} projects about {proj} million people aged 60+ by {horizon}, with an 80% range of {lo} to {hi} million. "
                    "The other models give {omin} to {omax} million; the log-linear model, which assumes the same percentage growth every year, reaches {loglin} million. "
                    "A gap of {gap} million between models is a reminder that a forecast is a set of assumptions, not a fact.",
                    "เมื่อฝึกด้วยข้อมูลทั้ง {n} ปี {best} คาดว่าปี {horizon} จะมีผู้สูงอายุราว {proj} ล้านคน ช่วงความเชื่อมั่น 80% อยู่ที่ {lo} ถึง {hi} ล้านคน "
                    "โมเดลอื่นให้ {omin} ถึง {omax} ล้านคน โดย log-linear ซึ่งสมมติว่าเพิ่มเป็นสัดส่วนเท่าเดิมทุกปีพุ่งไปถึง {loglin} ล้านคน "
                    "ช่องว่าง {gap} ล้านคนระหว่างโมเดลเตือนว่าการพยากรณ์คือชุดของสมมติฐาน ไม่ใช่ข้อเท็จจริง")),
             ("chart", "ageing/forecast", {}),
             ("table", forecast_table),
             ("h2", ("What would make it better", "จะทำให้แม่นขึ้นได้อย่างไร")),
             ("p", ("Trend models only extend the past. The people who will be 60 in 2040 are already alive today, so a cohort-component model, which ages today's "
                    "population forward year by year and subtracts deaths, should do better. It is the next step, along with a comparison against the official NESDC projections.",
                    "โมเดลแนวโน้มแค่ต่อเส้นจากอดีต แต่คนที่จะอายุ 60 ปีในปี 2583 เกิดมาแล้วทั้งหมด โมเดล cohort-component ซึ่งเลื่อนอายุประชากรวันนี้ไปทีละปีและหักการเสียชีวิต "
                    "จึงน่าจะแม่นกว่า นี่คือขั้นต่อไป พร้อมเทียบกับประมาณการอย่างเป็นทางการของ สศช.")),
             ("method", [
                 ("Models: linear and log-linear trends, Holt's exponential smoothing with a damped trend, and ARIMA(1,1,0) with drift, in Python (statsmodels).",
                  "โมเดล: แนวโน้มเส้นตรงและ log-linear, Holt exponential smoothing แบบ damped trend และ ARIMA(1,1,0) with drift ด้วย Python (statsmodels)"),
                 ("Backtest: trained on the first five surveys, scored on the last two with MAPE. Years between surveys are filled by log interpolation for Holt and ARIMA.",
                  "Backtest: ฝึกด้วย 5 ปีสำรวจแรก วัดผลกับ 2 ปีสุดท้ายด้วย MAPE ปีที่ไม่มีการสำรวจเติมด้วย log interpolation สำหรับ Holt และ ARIMA"),
                 ("Only seven data points: treat every number here as a rough range.", "มีข้อมูลเพียง 7 จุด ควรมองทุกตัวเลขเป็นช่วงคร่าวๆ"),
             ]),
         ]),
    dict(key="forest-fires", status="ready", place="thailand", themes=["environment"], cover="forest-fires.svg",
         date=("December 2026", "ธันวาคม 2569"), v1=V1_FIRE, code="Forest Fire Analysis Project",
         source=("Forest Fire Control Division, Department of National Parks, fiscal years 2021-2023", "ส่วนควบคุมไฟป่า กรมอุทยานแห่งชาติ สัตว์ป่า และพันธุ์พืช ปีงบประมาณ 2564-2566"),
         title=("Nine in ten forest fires burn between February and April", "ไฟป่า 9 ใน 10 ครั้งเกิดระหว่างกุมภาพันธ์ถึงเมษายน"),
         dek=("Three years of fire reports from Thailand's protected forests show a short, sharp season, a few northern provinces, and fires started by people.",
              "รายงานไฟป่าสามปีจากพื้นที่ป่าอนุรักษ์ของไทยชี้ว่าฤดูไฟป่าสั้นแต่รุนแรง กระจุกในไม่กี่จังหวัดภาคเหนือ และเกิดจากคน"),
         blocks=[
             ("kpis", wildfire.kpis),
             ("p", ("Fire crews in Thailand's protected forests reported {n} fires over three fiscal years, burning about {area},000 rai (about {ha},000 hectares) in {provinces} provinces. "
                    "The worst year was {worst}: {worst_n} fires and {worst_area},000 rai, {ratio} times the area of {low}.",
                    "เจ้าหน้าที่ดับไฟป่าในพื้นที่ป่าอนุรักษ์รายงานไฟป่า {n} ครั้งในสามปีงบประมาณ พื้นที่เสียหายราว {area},000 ไร่ ใน {provinces} จังหวัด "
                    "ปีที่รุนแรงที่สุดคือ{worst}: {worst_n} ครั้ง พื้นที่เสียหาย {worst_area},000 ไร่ มากกว่า{low} {ratio} เท่า")),
             ("chart", "wildfire/by_year", {}),
             ("h2", ("A short, sharp season", "ฤดูที่สั้นแต่รุนแรง")),
             ("p", ("{peak}% of all fires happen between February and April, the end of the dry season. March alone accounts for {march} fires.",
                    "{peak}% ของไฟป่าทั้งหมดเกิดระหว่างกุมภาพันธ์ถึงเมษายน ซึ่งเป็นช่วงปลายฤดูแล้ง เฉพาะเดือนมีนาคมมี {march} ครั้ง")),
             ("chart", "wildfire/months", {}),
             ("h2", ("Concentrated in the north", "กระจุกในภาคเหนือ")),
             ("p", ("{top} alone reported {top_n} fires, {top_share}% of the total, and the top five provinces together account for {top5}%. "
                    "Switch to area burned, or pick a year, to see how the ranking moves.",
                    "{top}จังหวัดเดียวมีไฟป่า {top_n} ครั้ง หรือ {top_share}% ของทั้งหมด และ 5 จังหวัดแรกรวมกันคิดเป็น {top5}% "
                    "ลองเปลี่ยนเป็นพื้นที่เสียหาย หรือเลือกปี เพื่อดูว่าอันดับเปลี่ยนไปอย่างไร")),
             ("select", ("Measure", "วัดจาก"), "provinces", "metric", [("fires", ("Number of fires", "จำนวนครั้ง")), ("area", ("Area burned", "พื้นที่เสียหาย"))], "fires"),
             ("chips", "provinces", "year", YEAR_OPTS, "all"),
             ("chart", "wildfire/provinces", {}),
             ("h2", ("Started by people", "เกิดจากคน")),
             ("p", ("{gather}% of fires started while people were gathering forest products, {hunting}% from hunting and {fields}% from burning fields. "
                    "{unknown}% have no known cause. Two forest types, {f1} and {f2}, make up {f12}% of the area burned.",
                    "{gather}% ของไฟป่าเกิดขณะคนเข้าไปเก็บหาของป่า {hunting}% เกิดจากการล่าสัตว์ และ {fields}% จากการเผาไร่ "
                    "อีก {unknown}% ไม่ทราบสาเหตุ ป่าสองชนิดคือ{f1}และ{f2}คิดเป็น {f12}% ของพื้นที่เสียหาย")),
             ("chips", "causes forest_types", "year", YEAR_OPTS, "all"),
             ("chart", "wildfire/causes", {}),
             ("chart", "wildfire/forest_types", {}),
             ("h2", ("Put out within hours", "ดับได้ภายในไม่กี่ชั่วโมง")),
             ("p", ("Once crews reach a fire, half are out within {median_h} hours and {within5}% within five.",
                    "เมื่อเจ้าหน้าที่เข้าถึงพื้นที่ ครึ่งหนึ่งของไฟป่าดับได้ภายใน {median_h} ชั่วโมง และ {within5}% ภายใน 5 ชั่วโมง")),
             ("chart", "wildfire/response_hist", {}),
             ("method", [
                 ("Data: fire reports from forest fire control stations in protected forests, fiscal years 2021 to 2023 (October to September), via data.go.th.",
                  "ข้อมูล: รายงานการดับไฟป่าของสถานีควบคุมไฟป่าในพื้นที่ป่าอนุรักษ์ ปีงบประมาณ 2564-2566 (ต.ค.-ก.ย.) จาก data.go.th"),
                 ("The cleaned file has 13,695 of the original 13,911 rows: 16 blank rows and 12 duplicates were removed, along with about 190 fires that have no response time. Totals are therefore about 1.6% low.",
                  "ไฟล์ที่ clean แล้วมี 13,695 จาก 13,911 แถว: ตัดแถวว่าง 16 แถว แถวซ้ำ 12 แถว และไฟป่าราว 190 ครั้งที่ไม่มีบันทึกเวลา ยอดรวมจึงต่ำกว่าจริงราว 1.6%"),
                 ("Response times are medians: one record of 383,270 minutes is almost certainly an entry error.", "เวลาดับไฟใช้ค่ามัธยฐาน เพราะมีบันทึก 383,270 นาทีซึ่งน่าจะกรอกผิด"),
             ]),
         ]),
    dict(key="nyc-subway", status="ready", place="nyc", themes=["transport"], cover="nyc-subway.svg",
         date=("December 2026", "ธันวาคม 2569"), v1=None, explore="https://public.tableau.com/app/profile/veronicapunark/viz/NYCSubwayDelays/NYCSubwayDelays", code="NYC Subway Project", portal="data.ny.gov",
         source=("MTA Subway Trains Delayed and Delay-Causing Incidents (from 2020), MTA Pulse Survey (from 2025)",
                 "MTA Subway Trains Delayed และ Delay-Causing Incidents (ตั้งแต่ปี 2563), MTA Pulse Survey (ตั้งแต่ปี 2568)"),
         title=("What is making New York's subway late?", "อะไรทำให้รถไฟใต้ดินนิวยอร์กล่าช้า?"),
         dek=("Riders want one thing above all: a subway that runs on time. MTA data shows delays have barely improved, and more of them now trace back to the system's own tracks, signals and trains.",
              "สิ่งที่ผู้โดยสารอยากได้มากที่สุดคือรถไฟที่ตรงเวลา ข้อมูลของ MTA ชี้ว่าความล่าช้าแทบไม่ลดลง และมีสัดส่วนที่มาจากราง ระบบสัญญาณ และขบวนรถของระบบเองมากขึ้น"),
         blocks=[
             ("kpis", subway.kpis),
             ("p", ("When I moved to New York, the subway was my biggest culture shock. I am not the only one who finds it frustrating: "
                    "in the MTA's own monthly rider survey, {want}% of subway riders on average say service needs to be more reliable, "
                    "the most common answer in every one of {n_survey} surveys, ranging from {want_lo}% to {want_hi}%. About {wait}% are unhappy with how long they wait.",
                    "ตอนย้ายมานิวยอร์ก รถไฟใต้ดินคือ culture shock ที่ใหญ่ที่สุดของฉัน และไม่ได้มีแค่ฉันที่รู้สึกแบบนี้ "
                    "ในแบบสำรวจผู้โดยสารรายเดือนของ MTA เอง ผู้โดยสารเฉลี่ย {want}% บอกว่ารถไฟต้องตรงเวลากว่านี้ "
                    "เป็นคำตอบที่ถูกเลือกมากที่สุดในทั้ง {n_survey} ครั้ง อยู่ระหว่าง {want_lo}% ถึง {want_hi}% และราว {wait}% ไม่พอใจกับเวลาที่ต้องรอ")),
             ("chart", "subway/riders_want", {}),
             ("h2", ("Delays have barely improved", "ความล่าช้าแทบไม่ลดลง")),
             ("p", ("From {period} {last}, about {total1},000 trains were delayed, {total_cmp} the same months of {base} ({total0},000). "
                    "What changed is the reason recorded for each delay. Delays traced to infrastructure and equipment, such as signals, track, power and train cars, "
                    "rose {inf_chg}% to {inf1},000 and are now the largest category, {inf_share1}% of all delays against {inf_share0}% in {base}. "
                    "Switch between weekdays and weekends to see whether the pattern holds.",
                    "ช่วง{period} {last} มีรถไฟล่าช้าราว {total1},000 ขบวน {total_cmp} "
                    "สิ่งที่เปลี่ยนคือสาเหตุที่ถูกบันทึก ความล่าช้าจากโครงสร้างพื้นฐานและอุปกรณ์ เช่น ระบบสัญญาณ ราง ไฟฟ้า และขบวนรถ "
                    "เพิ่มขึ้น {inf_chg}% เป็น {inf1},000 ขบวน และกลายเป็นสาเหตุอันดับหนึ่ง คิดเป็น {inf_share1}% ของความล่าช้าทั้งหมด จาก {inf_share0}% ในปี {base} "
                    "ลองเลือกวันธรรมดาหรือวันหยุดเพื่อดูว่าเป็นแบบเดียวกันไหม")),
             ("chips", "causes_trend", "day", [("all", ("All days", "ทุกวัน")), ("Weekday", ("Weekdays", "วันธรรมดา")), ("Weekend", ("Weekends", "วันหยุด"))], "all"),
             ("chart", "subway/causes_trend", {}),
             ("note", ("Part of this shift is bookkeeping. Since mid-2023 the MTA has linked more \"operating conditions\" delays (ones not tied to a specific event) to the incident that caused them, "
                       "and that category fell by more than half over the same period. So the rise in infrastructure delays is partly a better record of causes, not only more breakdowns.",
                       "การเปลี่ยนแปลงนี้ส่วนหนึ่งมาจากวิธีบันทึก ตั้งแต่กลางปี 2566 MTA โยงความล่าช้าประเภท \"สภาพการเดินรถ\" (ที่ไม่ได้ผูกกับเหตุใดเหตุหนึ่ง) เข้ากับเหตุต้นทางมากขึ้น "
                       "และประเภทนี้ลดลงกว่าครึ่งในช่วงเดียวกัน ความล่าช้าจากโครงสร้างพื้นฐานที่เพิ่มขึ้นจึงสะท้อนการบันทึกสาเหตุที่ดีขึ้นด้วย ไม่ใช่แค่อุปกรณ์เสียบ่อยขึ้น")),
             ("h2", ("One breakdown, more late trains", "เสียครั้งเดียว รถไฟล่าช้าหลายขบวน")),
             ("p", ("Each infrastructure incident is now linked to {per1} delayed trains on average, against {per0} in {base}. "
                    "A signal or track problem on a busy line backs up every train behind it, so where a failure happens matters as much as how often. Pick another cause to compare.",
                    "ตอนนี้ปัญหาโครงสร้างพื้นฐาน 1 ครั้งผูกกับรถไฟที่ล่าช้าเฉลี่ย {per1} ขบวน จาก {per0} ขบวนในปี {base} "
                    "ระบบสัญญาณหรือรางที่เสียบนสายที่คนใช้เยอะทำให้ทุกขบวนที่ตามมาล่าช้าไปด้วย ตำแหน่งที่เสียจึงสำคัญพอๆ กับความถี่ ลองเลือกสาเหตุอื่นเพื่อเปรียบเทียบ")),
             ("select", ("Cause", "สาเหตุ"), "per_incident line_change", "cause", subway.CAUSE_OPTS, subway.INFRA),
             ("chart", "subway/per_incident", {}),
             ("h2", ("Some lines carry more of the rise", "บางสายรับภาระมากกว่าสายอื่น")),
             ("p", ("Infrastructure delays went up on {worse} of {lines} lines, but not evenly. Three lines, {top3}, account for {top3_share}% of the increase. "
                    "On the {t1} line alone, trains delayed by infrastructure problems rose from {t1_0} to {t1_1} over the same months. "
                    "If delays cluster on a few lines, ranking lines by risk each month would show repair crews where to go first.",
                    "ความล่าช้าจากโครงสร้างพื้นฐานเพิ่มขึ้นใน {worse} จาก {lines} สาย แต่ไม่เท่ากัน สามสายคือ {top3} คิดเป็น {top3_share}% ของที่เพิ่มขึ้นทั้งหมด "
                    "เฉพาะสาย {t1} รถไฟที่ล่าช้าเพราะปัญหาโครงสร้างพื้นฐานเพิ่มจาก {t1_0} เป็น {t1_1} ขบวนในช่วงเดือนเดียวกัน "
                    "ถ้าความล่าช้ากระจุกอยู่ไม่กี่สาย การจัดอันดับความเสี่ยงของแต่ละสายทุกเดือนจะช่วยบอกทีมซ่อมว่าควรไปที่ไหนก่อน")),
             ("chart", "subway/line_change", {}),
             ("h2", ("Check your line", "ดูสายที่คุณนั่ง")),
             ("p", ("Pick the line you ride to see what has delayed it each month since 2020.",
                    "เลือกสายที่คุณนั่งประจำ เพื่อดูว่าอะไรทำให้ล่าช้าในแต่ละเดือนตั้งแต่ปี 2563")),
             ("select", ("Line", "สาย"), "line_detail", "line", subway.line_options(), "N"),
             ("chart", "subway/line_detail", {}),
             ("method", [
                 ("Data: MTA Subway Trains Delayed and MTA Subway Delay-Causing Incidents (monthly, by line, day type and cause, from 2020), joined on month, line, day type and cause; "
                  "MTA Pulse Survey (monthly rider survey, from 2025). All from data.ny.gov.",
                  "ข้อมูล: MTA Subway Trains Delayed และ MTA Subway Delay-Causing Incidents (รายเดือน แยกตามสาย ประเภทวัน และสาเหตุ ตั้งแต่ปี 2563) เชื่อมกันด้วยเดือน สาย ประเภทวัน และสาเหตุ "
                  "และ MTA Pulse Survey (แบบสำรวจผู้โดยสารรายเดือน ตั้งแต่ปี 2568) ทั้งหมดจาก data.ny.gov"),
                 ("Years are compared over the same months (January to the last month both delay tables cover). 2022 is the baseline because 2020 and 2021 were shaped by COVID.",
                  "เปรียบเทียบแต่ละปีด้วยเดือนเดียวกัน (มกราคมถึงเดือนล่าสุดที่ข้อมูลทั้งสองชุดมี) ใช้ปี 2565 เป็นฐาน เพราะปี 2563-2564 ได้รับผลจากโควิด"),
                 ("Each delayed train is assigned to one incident, chosen by a dispatcher, and the MTA changed how it attributes delays in mid-2023. Treat shifts between causes with care.",
                  "รถไฟที่ล่าช้าแต่ละขบวนถูกผูกกับเหตุเดียวตามดุลยพินิจของเจ้าหน้าที่ควบคุม และ MTA ปรับวิธีจัดสาเหตุเมื่อกลางปี 2566 จึงควรตีความการเปลี่ยนแปลงระหว่างสาเหตุอย่างระมัดระวัง"),
                 ("The data are by line, not by station or piece of equipment, and the rider survey covers the whole system, not single lines.",
                  "ข้อมูลเป็นรายสาย ไม่ใช่รายสถานีหรือรายอุปกรณ์ และแบบสำรวจผู้โดยสารเป็นภาพรวมทั้งระบบ ไม่ได้แยกตามสาย"),
             ]),
         ]),
    dict(key="youtube-watching", status="ready", place="digital-life", themes=["social-media"], cover="youtube-watching.svg",
         part=(1, 4), date=("December 2026", "ธันวาคม 2569"), v1=None, code="YouTube Sentiment Project", portal="YouTube Data API v3",
         team=YT_TEAM, source=YT_SOURCE,
         title=("Two weeks on YouTube: GTA 6, Avengers and K-pop took over the trending list", "สองสัปดาห์บน YouTube: GTA 6, Avengers และ K-pop ยึดหน้าติดเทรนด์"),
         dek=("From November 12 to 27, 2026, one game launch swallowed the trending list, one trailer had everyone reacting, and K-pop fans streamed their idols to the top. Here is what people watched, and what they said about it.",
              "ช่วง 12-27 พฤศจิกายน 2569 การเปิดตัวเกมเดียวกลืนหน้าติดเทรนด์ ตัวอย่างหนังเรื่องเดียวทำให้ทุกคนรีแอค และแฟน K-pop สตรีมศิลปินขึ้นอันดับ นี่คือสิ่งที่คนดู และสิ่งที่พวกเขาพูดถึง"),
         blocks=[
             ("kpis", youtube.kpis_watching),
             ("p", ("TrendLens, a team project, followed YouTube's trending list in {countries} countries for {days} days, from {d0} to {d1}. "
                    "This series looks at the US, Canada, the UK and Australia, where {w_total} videos trended. {w_gaming_share}% of them were Gaming. "
                    "This first part is about what people were watching; the next three look at how they felt about it.",
                    "TrendLens เป็นโปรเจคทีมที่ติดตามรายการวิดีโอติดเทรนด์ของ YouTube ใน {countries} ประเทศ เป็นเวลา {days} วัน ตั้งแต่ {d0} ถึง {d1} "
                    "ซีรีส์นี้ดูที่สหรัฐฯ แคนาดา สหราชอาณาจักร และออสเตรเลีย ซึ่งมีคลิปติดเทรนด์ {w_total} คลิป {w_gaming_share}% เป็นหมวดเกม "
                    "ตอนแรกนี้เล่าว่าคนดูอะไรกัน ส่วนอีกสามตอนดูว่าพวกเขารู้สึกอย่างไรกับสิ่งที่ดู")),
             ("h2", ("What was rising", "อะไรกำลังมา")),
             ("p", ("Compare the words in trending titles in the first week and the second, and two stories jump out. GTA went from {w_gta0}% of titles to {w_gta1}%. "
                    "Doomsday rose from {w_dd0}% to {w_dd1}%, carried by the new Avengers trailer. And \"reaction\" grew from {w_react}% to {w_react1}%: people were not only watching, they were watching other people watch.",
                    "เมื่อเทียบคำในชื่อคลิปติดเทรนด์สัปดาห์แรกกับสัปดาห์ที่สอง มีสองเรื่องที่เด่นชัด GTA เพิ่มจาก {w_gta0}% ของชื่อคลิปเป็น {w_gta1}% "
                    "Doomsday เพิ่มจาก {w_dd0}% เป็น {w_dd1}% จากตัวอย่างใหม่ของ Avengers และคำว่า \"reaction\" เพิ่มจาก {w_react}% เป็น {w_react1}% คนไม่ได้แค่ดู แต่ดูคนอื่นดูด้วย")),
             ("chart", "youtube/rising", {}),
             ("chart", "youtube/daily_keywords", {}),
             ("h2", ("Gaming: the GTA 6 launch", "เกม: การเปิดตัว GTA 6")),
             ("p", ("Gaming made up {w_gaming} of the trending videos, and GTA 6 alone accounted for {w_gta} of them, more than Roblox ({w_roblox}) and Minecraft ({w_mc}) combined. "
                    "It spilled into other categories too, with {w_gta_ent} more GTA 6 videos in Entertainment. The biggest draws were marathon streams and big-budget challenges. "
                    "Pick a category to see what else was trending.",
                    "หมวดเกมมีคลิปติดเทรนด์ {w_gaming} คลิป และ GTA 6 เรื่องเดียวมี {w_gta} คลิป มากกว่า Roblox ({w_roblox}) และ Minecraft ({w_mc}) รวมกัน "
                    "ยังล้นไปหมวดอื่นด้วย มีคลิป GTA 6 ในหมวดบันเทิงอีก {w_gta_ent} คลิป ที่ดึงคนดูมากที่สุดคือสตรีมมาราธอนและชาเลนจ์ทุนสูง "
                    "เลือกหมวดเพื่อดูว่ามีอะไรติดเทรนด์อีก")),
             ("select", ("Category", "หมวด"), "topics", "category", youtube.TOPIC_CATS, "Gaming"),
             ("chart", "youtube/topics", {}),
             ("clips", youtube.clips("Gaming")),
             ("h2", ("Entertainment: Avengers: Doomsday", "บันเทิง: Avengers: Doomsday")),
             ("p", ("In Entertainment, one film dominated: {w_dd_ent} trending videos were about Avengers: Doomsday, {w_dd_all} across all categories once fan trailers and reactions are counted. "
                    "Entertainment videos also drew the most views on average, about {w_ent_views} million each. Alongside Marvel, Indian film and series trailers trended strongly.",
                    "ในหมวดบันเทิง หนังเรื่องเดียวครองพื้นที่: คลิปติดเทรนด์ {w_dd_ent} คลิปเป็นเรื่อง Avengers: Doomsday และ {w_dd_all} คลิปเมื่อรวมทุกหมวด ทั้งตัวอย่างที่แฟนทำและคลิปรีแอค "
                    "คลิปหมวดบันเทิงยังมียอดวิวเฉลี่ยสูงที่สุด ราว {w_ent_views} ล้านวิวต่อคลิป นอกจาก Marvel แล้ว ตัวอย่างหนังและซีรีส์อินเดียก็ติดเทรนด์เยอะ")),
             ("clips", youtube.clips("Entertainment")),
             ("h2", ("Music: K-pop and Punjabi hits", "เพลง: K-pop และเพลงฮิตปัญจาบ")),
             ("p", ("Music had {w_music} trending videos and the most engaged audience: an average engagement rate of {w_eng_music}%, against {w_eng_gaming}% for Gaming. "
                    "K-pop comebacks, Punjabi and Hindi hits and early Christmas songs filled the list, pushed up by fans streaming together.",
                    "หมวดเพลงมีคลิปติดเทรนด์ {w_music} คลิป และมีคนดูที่มีส่วนร่วมมากที่สุด อัตรา engagement เฉลี่ย {w_eng_music}% เทียบกับ {w_eng_gaming}% ของหมวดเกม "
                    "การคัมแบ็กของ K-pop เพลงฮิตปัญจาบและฮินดี และเพลงคริสต์มาสที่มาเร็ว เต็มรายการ โดยมีแฟนๆ ช่วยกันสตรีมดันขึ้น")),
             ("clips", youtube.clips("Music")),
             ("p", ("Three very different crowds, then: gamers watching a launch together, film fans dissecting a trailer, and music fans streaming for their idols. "
                    "Do they talk about what they watch in the same way? Part 2 compares the mood of their comments.",
                    "สามกลุ่มคนดูที่ต่างกันมาก เกมเมอร์ที่ดูการเปิดตัวด้วยกัน แฟนหนังที่แกะตัวอย่างทีละเฟรม และแฟนเพลงที่สตรีมให้ศิลปิน "
                    "พวกเขาพูดถึงสิ่งที่ดูแบบเดียวกันไหม? ตอนที่ 2 เทียบอารมณ์ของคอมเมนต์")),
             ("method", [
                 ("Data: YouTube Data API v3, the daily \"most popular\" list in the US, Canada, the UK and Australia, {d0} to {d1}. A video counts once, however many days it trended.",
                  "ข้อมูล: YouTube Data API v3 รายการ \"ยอดนิยม\" รายวันในสหรัฐฯ แคนาดา สหราชอาณาจักร และออสเตรเลีย ตั้งแต่ {d0} ถึง {d1} คลิปหนึ่งนับครั้งเดียว ไม่ว่าจะติดเทรนด์กี่วัน"),
                 ("Topics are labels Gemini gave each video from its title, channel and category: a good guess, not a fact. Rising words compare the first and second eight days of titles.",
                  "หัวข้อเป็นป้ายที่ Gemini ติดให้แต่ละคลิปจากชื่อคลิป ช่อง และหมวด เป็นการเดาที่ดี ไม่ใช่ข้อเท็จจริง คำที่มาแรงเทียบชื่อคลิปช่วง 8 วันแรกกับ 8 วันหลัง"),
                 ("Clip notes are my short summary of Gemini's reading of each video's 50 most-liked comments. Quotes are real comments, checked by code to appear in the data, and shortened where long.",
                  "คำอธิบายคลิปเป็นสิ่งที่ฉันสรุปจากการที่ Gemini อ่าน 50 คอมเมนต์ที่มีคนกดไลก์มากที่สุดของแต่ละคลิป คำพูดที่ยกมาเป็นคอมเมนต์จริงที่โค้ดเช็กแล้วว่ามีอยู่ในข้อมูล และตัดให้สั้นลงถ้ายาว"),
                 ("This is the GTA 6 launch window: what trended here is not what trends every month.", "ช่วงนี้คือช่วงเปิดตัว GTA 6 สิ่งที่ติดเทรนด์ในช่วงนี้ไม่ใช่สิ่งที่ติดเทรนด์ทุกเดือน"),
             ]),
             ("next", "youtube-categories"),
         ]),
    dict(key="youtube-categories", status="ready", place="digital-life", themes=["social-media"], cover="youtube-categories.svg",
         part=(2, 4), date=("December 2026", "ธันวาคม 2569"), v1=None, code="YouTube Sentiment Project", portal="YouTube Data API v3",
         team=YT_TEAM, source=YT_SOURCE,
         title=("Music gets love, Gaming gets hype: what YouTube comments say about each category", "เพลงได้ความรัก เกมได้ความตื่นเต้น: คอมเมนต์ YouTube บอกอะไรในแต่ละหมวด"),
         dek=("Music fans arrive ready to love. Everywhere else, about four in ten comments read as negative, and in Gaming much of that \"negativity\" is really excitement.",
              "แฟนเพลงพร้อมจะรักตั้งแต่แรก ส่วนหมวดอื่นคอมเมนต์ราว 4 ใน 10 อ่านแล้วเป็นเชิงลบ และในหมวดเกม \"ความเป็นลบ\" ส่วนใหญ่คือความตื่นเต้น"),
         blocks=[
             ("kpis", youtube.kpis_categories),
             ("p", ("TrendLens, a team project, followed YouTube's trending list in {countries} countries for {days} days, from {d0} to {d1}. "
                    "My part of the analysis was the comments. For {videos} videos from the US, Canada, the UK and Australia, {trend} that trended and {ctrl} that did not, "
                    "I scored about {per} random comments each, {comments} in all, with three AI models.",
                    "TrendLens เป็นโปรเจคทีมที่ติดตามรายการวิดีโอติดเทรนด์ของ YouTube ใน {countries} ประเทศ เป็นเวลา {days} วัน ตั้งแต่ {d0} ถึง {d1} "
                    "ส่วนที่ฉันรับผิดชอบคือคอมเมนต์ จากวิดีโอ {videos} คลิปในสหรัฐฯ แคนาดา สหราชอาณาจักร และออสเตรเลีย แบ่งเป็นติดเทรนด์ {trend} คลิป และไม่ติดเทรนด์ {ctrl} คลิป "
                    "ฉันสุ่มคอมเมนต์คลิปละราว {per} ข้อความ รวม {comments} ข้อความ ให้ AI 3 โมเดลอ่าน")),
             ("h2", ("The mood follows the category", "อารมณ์ของคอมเมนต์ขึ้นกับหมวด")),
             ("p", ("Music is the warmest corner of YouTube: only {music_neg}% of comments on music videos read as negative, and {music_pos}% as positive. "
                    "Every other category is much colder and close together, between {rest_lo}% and {rest_hi}% negative, with {coldest} the most negative. Switch between trending and non-trending videos: Music stays far ahead.",
                    "หมวดเพลงคือมุมที่อบอุ่นที่สุดของ YouTube คอมเมนต์ในมิวสิกวิดีโอเป็นเชิงลบเพียง {music_neg}% และเชิงบวกถึง {music_pos}% "
                    "หมวดอื่นทั้งหมดเย็นชากว่ามากและใกล้เคียงกัน เป็นเชิงลบระหว่าง {rest_lo}% ถึง {rest_hi}% โดยหมวด{coldest}เชิงลบมากที่สุด ลองสลับดูวิดีโอติดเทรนด์กับไม่ติดเทรนด์ หมวดเพลงก็ยังนำห่าง")),
             ("chips", "mood", "group", youtube.GROUP_OPTS, "both"),
             ("chart", "youtube/mood", {}),
             ("note", ("These shares come from XLM-RoBERTa, which leans negative, so use them to compare categories. For overall levels, Gemini, the most accurate of the three models, "
                       "puts YouTube comments at about {gem_pos}% positive, {gem_neu}% neutral and {gem_neg}% negative.",
                       "สัดส่วนนี้วัดด้วย XLM-RoBERTa ซึ่งมีแนวโน้มอ่านเป็นลบมากเกินไป จึงควรใช้เปรียบเทียบระหว่างหมวด ถ้าดูภาพรวม Gemini ซึ่งแม่นที่สุดในสามโมเดล "
                       "ประเมินว่าคอมเมนต์บน YouTube เป็นเชิงบวกราว {gem_pos}% กลางๆ {gem_neu}% และเชิงลบ {gem_neg}%")),
             ("h2", ("Gaming's \"negative\" comments are mostly hype", "คอมเมนต์ \"เชิงลบ\" ของหมวดเกมส่วนใหญ่คือความตื่นเต้น")),
             ("p", ("GTA 6 launched during the data window, and {gta_n} of the {trend} trending videos I scored were about it. Their comments score as more negative, "
                    "{gta_neg}% against {other_neg}% for other videos. But read them and most are excitement and gaming slang, not unhappy viewers.",
                    "GTA 6 เปิดตัวในช่วงที่เก็บข้อมูล และวิดีโอติดเทรนด์ {gta_n} จาก {trend} คลิปที่ฉันวิเคราะห์เป็นเรื่อง GTA 6 คอมเมนต์ของคลิปเหล่านี้ได้คะแนนเชิงลบมากกว่า "
                    "{gta_neg}% เทียบกับ {other_neg}% ของคลิปอื่น แต่พออ่านจริง ส่วนใหญ่คือความตื่นเต้นและคำแสลงของเกมเมอร์ ไม่ใช่คนดูที่ไม่พอใจ")),
             ("p", ("So what does a well-received Gaming video look like? Comparing the most and least positive quarter of {g_n} Gaming videos, the warmest have more straight gameplay ({gp_top}% against {gp_bot}%), "
                    "far less news and commentary ({nc_top}% against {nc_bot}%) and a higher engagement rate ({eng_top}% against {eng_bot}%), even with fewer views.",
                    "แล้ววิดีโอเกมที่คนชอบหน้าตาเป็นอย่างไร? เมื่อเทียบกลุ่มที่บวกที่สุดกับบวกน้อยที่สุดอย่างละหนึ่งในสี่จากวิดีโอเกม {g_n} คลิป กลุ่มที่อบอุ่นที่สุดเป็นเกมเพลย์ล้วนมากกว่า ({gp_top}% เทียบกับ {gp_bot}%) "
                    "เป็นข่าวหรือคอมเมนต์น้อยกว่ามาก ({nc_top}% เทียบกับ {nc_bot}%) และมีอัตรา engagement สูงกว่า ({eng_top}% เทียบกับ {eng_bot}%) แม้ยอดวิวจะน้อยกว่า")),
             ("chart", "youtube/gaming_best", {}),
             ("h2", ("Opinion runs cold", "คอนเทนต์แสดงความเห็นได้คอมเมนต์เย็นชา")),
             ("p", ("The same pattern shows across categories. Music videos drew the warmest comments ({mv}) and news or commentary the coldest ({news}), with trailers and gameplay close to neutral.",
                    "รูปแบบเดียวกันเห็นได้ในทุกหมวด มิวสิกวิดีโอได้คอมเมนต์อบอุ่นที่สุด ({mv}) ส่วนข่าวและคอมเมนต์เย็นชาที่สุด ({news}) ตัวอย่างหนังและเกมเพลย์อยู่ใกล้กลางๆ")),
             ("chart", "youtube/by_kind", {}),
             ("p", ("Your category sets the starting point: a music video begins with a friendly crowd, a gaming or entertainment video with a tougher one. "
                    "What viewers love and dislike in each, and what creators and brands can do about it, is the subject of part 4.",
                    "หมวดของคุณกำหนดจุดเริ่มต้น มิวสิกวิดีโอเริ่มต้นกับคนดูที่เป็นมิตร ส่วนวิดีโอเกมหรือบันเทิงเริ่มต้นกับคนดูที่โหดกว่า "
                    "คนดูในแต่ละหมวดชอบและไม่ชอบอะไร และครีเอเตอร์กับแบรนด์ควรทำอะไร อยู่ในตอนที่ 4")),
             ("method", YT_METHOD),
             ("next", "youtube-trending"),
         ]),
    dict(key="youtube-trending", status="ready", place="digital-life", themes=["social-media"], cover="youtube-trending.svg",
         part=(3, 4), date=("December 2026", "ธันวาคม 2569"), v1=None, code="YouTube Sentiment Project", portal="YouTube Data API v3",
         team=YT_TEAM, source=YT_SOURCE,
         title=("Does trending make YouTube comments meaner?", "ติดเทรนด์แล้วคอมเมนต์ YouTube แย่ลงไหม?"),
         dek=("No. Compared with similar videos that did not trend, trending videos drew slightly warmer comments, and the videos that climbed highest drew the fewest negative ones.",
              "ไม่ เมื่อเทียบกับวิดีโอที่คล้ายกันแต่ไม่ติดเทรนด์ วิดีโอติดเทรนด์ได้คอมเมนต์อบอุ่นกว่าเล็กน้อย และวิดีโอที่ขึ้นอันดับสูงสุดมีคอมเมนต์เชิงลบน้อยที่สุด"),
         blocks=[
             ("kpis", youtube.kpis_trending),
             ("p", ("A common worry is that the videos YouTube pushes hardest attract the angriest comments: more eyes, more trolls. "
                    "To test it, the TrendLens team collected a matched non-trending video for each trending one in the US, Canada, the UK and Australia: same category, a similar upload date and a similar channel size. "
                    "I then compared the comments on {trend} trending and {ctrl} non-trending videos.",
                    "หลายคนกังวลว่าวิดีโอที่ YouTube ดันมากที่สุดจะดึงคอมเมนต์ที่โกรธที่สุด คนดูเยอะขึ้น คนป่วนก็เยอะขึ้น "
                    "เพื่อทดสอบเรื่องนี้ ทีม TrendLens เก็บวิดีโอที่ไม่ติดเทรนด์มาจับคู่กับคลิปติดเทรนด์แต่ละคลิปในสหรัฐฯ แคนาดา สหราชอาณาจักร และออสเตรเลีย: หมวดเดียวกัน วันอัปโหลดใกล้กัน และขนาดช่องใกล้กัน "
                    "จากนั้นฉันเทียบคอมเมนต์ของวิดีโอติดเทรนด์ {trend} คลิปกับไม่ติดเทรนด์ {ctrl} คลิป")),
             ("h2", ("The opposite of the worry", "ตรงข้ามกับที่กังวล")),
             ("p", ("Paired with a similar video that did not trend, the trending video drew warmer comments in {pair_share}% of {pairs} pairs. "
                    "The gap is clear in {clear_list}, and not clear in Music, where comments are warm either way.",
                    "เมื่อจับคู่กับวิดีโอที่คล้ายกันแต่ไม่ติดเทรนด์ วิดีโอติดเทรนด์ได้คอมเมนต์ที่อบอุ่นกว่าใน {pair_share}% ของ {pairs} คู่ "
                    "เห็นความต่างชัดในหมวด{clear_list} แต่ไม่ชัดในหมวดเพลง ซึ่งคอมเมนต์อบอุ่นอยู่แล้วไม่ว่าจะติดเทรนด์หรือไม่")),
             ("chart", "youtube/trending_gap", {}),
             ("h2", ("Short videos gain the most", "วิดีโอสั้นได้ประโยชน์มากที่สุด")),
             ("p", ("The lift is not the same for every length. Trending videos of 1 to 5 minutes scored {short_gap} above similar non-trending ones, the only clear gap. "
                    "For longer videos the difference is small and uncertain, partly because few long videos are in the non-trending group.",
                    "ส่วนต่างนี้ไม่เท่ากันในทุกความยาว วิดีโอติดเทรนด์ยาว 1-5 นาทีได้คะแนนสูงกว่าคลิปที่ไม่ติดเทรนด์ {short_gap} ซึ่งเป็นช่องว่างเดียวที่ชัดเจน "
                    "สำหรับวิดีโอที่ยาวกว่านั้น ความต่างน้อยและไม่แน่นอน ส่วนหนึ่งเพราะกลุ่มที่ไม่ติดเทรนด์มีวิดีโอยาวไม่มาก")),
             ("chart", "youtube/by_length", {}),
             ("h2", ("Higher on the list, warmer in the comments", "อันดับยิ่งสูง คอมเมนต์ยิ่งอบอุ่น")),
             ("p", ("Among trending videos, those that reached the top 10 had {top10}% negative comments, against {low}% for videos that never rose above 51st. "
                    "Views alone say nothing about mood (correlation {views_r}), while engagement goes with warmer comments ({eng_r}). "
                    "For creators and brands, that points to likes and replies, not view counts, as the better sign that an audience is happy.",
                    "ในกลุ่มวิดีโอติดเทรนด์ คลิปที่เคยติด 10 อันดับแรกมีคอมเมนต์เชิงลบ {top10}% เทียบกับ {low}% ของคลิปที่ไม่เคยขึ้นเกินอันดับ 51 "
                    "ยอดวิวอย่างเดียวไม่ได้บอกอารมณ์ของคนดู (สหสัมพันธ์ {views_r}) แต่ engagement ไปด้วยกันกับคอมเมนต์ที่อบอุ่นกว่า ({eng_r}) "
                    "สำหรับครีเอเตอร์และแบรนด์ ยอดไลก์และการตอบกลับจึงเป็นสัญญาณที่ดีกว่ายอดวิวว่าคนดูพอใจ")),
             ("chart", "youtube/rank", {}),
             ("note", ("One caution: this answer depends on the AI model. XLM-RoBERTa sees a clear gap; VADER and Gemini see almost none (part 4 explains how I checked the models). "
                       "So the safest reading is: trending comments are not more negative, and may be slightly more positive.",
                       "ข้อควรระวัง: คำตอบนี้ขึ้นกับโมเดล AI ที่ใช้ XLM-RoBERTa เห็นความต่างชัด แต่ VADER และ Gemini แทบไม่เห็นเลย (ตอนที่ 4 อธิบายว่าฉันเช็กโมเดลอย่างไร) "
                       "ข้อสรุปที่ปลอดภัยที่สุดคือ คอมเมนต์ของวิดีโอติดเทรนด์ไม่ได้แย่กว่า และอาจดีกว่าเล็กน้อย")),
             ("method", YT_METHOD + [
                 ("Matched pairs: each trending video is compared only with its own controls, so category, timing and channel size cannot explain the gap. Rank and correlation figures use trending videos only.",
                  "การจับคู่: วิดีโอติดเทรนด์แต่ละคลิปเทียบกับคลิปคู่ของตัวเองเท่านั้น หมวด ช่วงเวลา และขนาดช่องจึงอธิบายความต่างไม่ได้ ตัวเลขอันดับและสหสัมพันธ์ใช้เฉพาะวิดีโอติดเทรนด์")]),
             ("p", ("Trending, then, is not something to fear. The bigger question is what makes viewers happy in the first place, and that is where the last part of this series goes: what viewers think, and what creators and brands can do.",
                    "การติดเทรนด์จึงไม่ใช่เรื่องน่ากลัว คำถามที่ใหญ่กว่าคืออะไรทำให้คนดูพอใจตั้งแต่แรก ซึ่งเป็นเรื่องของตอนสุดท้าย: คนดูคิดอะไร และครีเอเตอร์กับแบรนด์ควรทำอะไร")),
             ("next", "youtube-viewers"),
         ]),
    dict(key="youtube-viewers", status="ready", place="digital-life", themes=["social-media"], cover="youtube-viewers.svg",
         part=(4, 4), date=("December 2026", "ธันวาคม 2569"), v1=None, code="YouTube Sentiment Project", portal="YouTube Data API v3",
         team=YT_TEAM, source=YT_SOURCE,
         title=("What YouTube viewers really think, and what creators and brands can do", "คนดู YouTube คิดอะไรอยู่ และครีเอเตอร์กับแบรนด์ควรทำอะไร"),
         dek=("Viewers reward authenticity, craft and long, uncut content. They push back on clickbait, scripted ads and spoilers. Here is what the comments say, category by category.",
              "คนดูให้รางวัลกับความจริงใจ ความประณีต และคอนเทนต์ยาวที่ไม่ตัด แต่ไม่ปลื้มกับ clickbait โฆษณาที่มีสคริปต์ และการสปอยล์ นี่คือสิ่งที่คอมเมนต์บอก แยกตามหมวด"),
         blocks=[
             ("kpis", youtube.kpis_viewers),
             ("p", ("Comment sections have a bad reputation, but most YouTube comments are not hostile. When Gemini read a random sample, about {gem_pos}% were positive, {gem_neu}% neutral and {gem_neg}% negative. "
                    "The useful question is not whether people complain, but what they praise and what they push back on. "
                    "For the three biggest categories, I asked Gemini to read the 50 most-liked comments on 15 videos in each and say what viewers love, what they dislike, and what that means for creators and brands.",
                    "คอมเมนต์ใน YouTube มีชื่อเสียงไม่ค่อยดี แต่คอมเมนต์ส่วนใหญ่ไม่ได้ร้าย เมื่อให้ Gemini อ่านตัวอย่างสุ่ม พบว่าเป็นเชิงบวกราว {gem_pos}% กลางๆ {gem_neu}% และเชิงลบ {gem_neg}% "
                    "คำถามที่มีประโยชน์จึงไม่ใช่ว่าคนบ่นไหม แต่คือคนชมอะไรและไม่ปลื้มอะไร "
                    "ในสามหมวดที่ใหญ่ที่สุด ฉันให้ Gemini อ่าน 50 คอมเมนต์ที่มีคนกดไลก์มากที่สุดของ 15 คลิปในแต่ละหมวด แล้วสรุปว่าคนดูชอบอะไร ไม่ชอบอะไร และครีเอเตอร์กับแบรนด์ควรทำอะไร")),
             ("h2", ("What viewers love, and what turns them off", "คนดูชอบอะไร และอะไรทำให้ไม่ปลื้ม")),
             ("p", ("Across all three, the same thread runs through: viewers want to feel the creator is genuine, they notice craft, and they resent being misled. "
                    "Treat the notes below as ideas from the data, not tested advice.",
                    "ทั้งสามหมวดมีเส้นเรื่องเดียวกัน: คนดูอยากรู้สึกว่าครีเอเตอร์จริงใจ พวกเขาสังเกตเห็นความประณีต และไม่ชอบถูกหลอก "
                    "ให้มองข้อสรุปด้านล่างเป็นไอเดียจากข้อมูล ไม่ใช่คำแนะนำที่ผ่านการทดสอบแล้ว")),
             ("tips", youtube.tips),
             ("h2", ("Four lessons backed by the numbers", "บทเรียน 4 ข้อที่มีตัวเลขรองรับ")),
             ("lessons", youtube.lessons),
             ("chart", "youtube/comment_length", {}),
             ("h2", ("Don't panic at a negative score", "อย่าเพิ่งตกใจกับคะแนนติดลบ")),
             ("p", ("Sentiment tools can mislead. I took the 10 popular videos XLM-RoBERTa scored most negative, {hype_gta} of them about GTA 6, and asked Gemini to read their most-liked comments. "
                    "It found {hype_pos} positive, {hype_mixed} mixed and {hype_neg} negative. To a model, \"this is insane\" or \"I'm dead\" sounds like a complaint; to a gamer it is praise. "
                    "Before reacting to a score, read a sample of the comments yourself.",
                    "เครื่องมือวัด sentiment ทำให้เข้าใจผิดได้ ฉันเลือกคลิปยอดนิยม 10 คลิปที่ XLM-RoBERTa ให้คะแนนลบที่สุด ซึ่ง {hype_gta} คลิปเป็นเรื่อง GTA 6 แล้วให้ Gemini อ่านคอมเมนต์ที่มีคนกดไลก์มากที่สุด "
                    "ผลคือบวก {hype_pos} คลิป ปนกัน {hype_mixed} คลิป และลบ {hype_neg} คลิป สำหรับโมเดล \"this is insane\" หรือ \"I'm dead\" ฟังเหมือนคำบ่น แต่สำหรับเกมเมอร์คือคำชม "
                    "ก่อนจะตอบสนองต่อคะแนน ควรสุ่มอ่านคอมเมนต์เองก่อน")),
             ("chart", "youtube/hype_check", {}),
             ("h2", ("How I checked the AI", "ฉันเช็ก AI อย่างไร")),
             ("p", ("Three models read the same comments: VADER (word lists), XLM-RoBERTa (a multilingual model) and Gemini (a large language model). "
                    "Against {labels} comments I labelled by hand, Gemini was right {acc_gem}% of the time, XLM-RoBERTa {acc_xlmr}% and VADER {acc_vader}%. "
                    "On the same sample they called {neg_vader}% to {neg_xlmr}% of comments negative, which is why this series uses XLM-RoBERTa only to compare groups and Gemini for overall shares.",
                    "สามโมเดลอ่านคอมเมนต์ชุดเดียวกัน: VADER (รายการคำ), XLM-RoBERTa (โมเดลหลายภาษา) และ Gemini (โมเดลภาษาขนาดใหญ่) "
                    "เมื่อเทียบกับ {labels} คอมเมนต์ที่ฉันติดป้ายเอง Gemini ถูก {acc_gem}% XLM-RoBERTa {acc_xlmr}% และ VADER {acc_vader}% "
                    "กับตัวอย่างชุดเดียวกัน สามโมเดลบอกว่าเป็นลบตั้งแต่ {neg_vader}% ถึง {neg_xlmr}% เรื่องในชุดนี้จึงใช้ XLM-RoBERTa แค่เปรียบเทียบกลุ่ม และใช้ Gemini ดูสัดส่วนภาพรวม")),
             ("chart", "youtube/accuracy", {}),
             ("method", YT_METHOD + [
                 ("Viewer notes and creator and brand ideas: Gemini API (gemini-3.1-flash-lite) reading the 50 most-liked comments of 15 videos per category, summarised by me. It is the popular opinion in a sample, not every comment.",
                  "บันทึกเรื่องคนดูและไอเดียสำหรับครีเอเตอร์และแบรนด์: Gemini API (gemini-3.1-flash-lite) อ่าน 50 คอมเมนต์ที่มีคนกดไลก์มากที่สุดของ 15 คลิปต่อหมวด แล้วฉันสรุป เป็นความเห็นยอดนิยมในตัวอย่าง ไม่ใช่ทุกคอมเมนต์"),
                 ("Hand labels: {labels} random comments labelled before looking at any model's answer. A small sample: treat accuracy figures as approximate.",
                  "ป้ายที่ติดเอง: คอมเมนต์ {labels} ข้อความที่สุ่มเลือก ติดป้ายก่อนดูคำตอบของโมเดลใดๆ เป็นตัวอย่างขนาดเล็ก ควรมองตัวเลขความแม่นยำเป็นค่าประมาณ")]),
             ("next", "youtube-watching"),
         ]),
    dict(key="nyc-safety", status="soon", place="nyc", themes=["safety"], cover="nyc-safety.svg",
         title=("Is New York getting safer, block by block?", "นิวยอร์กปลอดภัยขึ้นจริงไหม ดูทีละย่าน"),
         dek=("NYPD open data on reported incidents, by neighborhood and year.", "ข้อมูลเปิดของ NYPD แยกตามย่านและปี"), blocks=[]),
]
BY_KEY = {s["key"]: s for s in STORIES}
