"""Build bilingual (TH/EN) knowledge-base documents from the Infomation/ CSV files.

The Thai text in the source CSV files was lost on export (every Thai character became "?").
The Thai names below are translations used until the original Thai text is available again.

Usage, from the repo root: python3 agents/product-information/knowledge/info_kb/build_info_kb.py
"""
import csv
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[4]
SRC = ROOT / "Infomation"
OUT = pathlib.Path(__file__).resolve().parent

PAGE_TH = {
    "Privilege Menu": "เมนูสิทธิพิเศษ (Privileges) ดูสิทธิพิเศษและเช็คพอยท์",
    "Food Page": "หมวดอาหาร",
    "Drink Dessert Page": "หมวดเครื่องดื่มและของหวาน",
    "AIS Package Page": "หมวดแพ็กเกจ AIS",
    "Shopping Page": "หมวดช้อปปิ้ง",
    "Entertainment Page": "หมวดบันเทิง",
    "Travel Transport Page": "หมวดท่องเที่ยวและการเดินทาง",
    "Health Wellness Page": "หมวดสุขภาพ",
    "Premium Delivery Page": "แลกของพรีเมียม (จัดส่งถึงบ้าน)",
    "Electric Appliances Page": "แลกเครื่องใช้ไฟฟ้า",
    "Shopping Page (Mobile&Device Discounts)": "ส่วนลดมือถือและอุปกรณ์",
    "LINE Sticker Page": "แลกสติกเกอร์ LINE (LINE Sticker)",
    "Food Page (Food Delivery - All)": "ส่วนลดฟู้ดเดลิเวอรี่ (Food Delivery) ทั้งหมด",
    "Food Page (Food Delivery - LINEMAN)": "ส่วนลดฟู้ดเดลิเวอรี่ LINE MAN (ไลน์แมน)",
    "Food Page (Food Delivery - Grab)": "ส่วนลดฟู้ดเดลิเวอรี่ Grab (แกร็บ)",
    "Lucky Draw Page": "ชิงโชค (Lucky Draw)",
    "Transfer In/Out Page": "โอนพอยท์เข้าหรือออกกับพาร์ทเนอร์",
    "Transfer within BA Page": "โอนพอยท์ระหว่างเบอร์ในบัญชีเดียวกัน (Billing Account)",
    "Loyalty History Page": "ประวัติพอยท์ ประวัติการแลกและการโอนพอยท์",
}
GROUP = {
    "Transfer In": ("โอนพอยท์จากพาร์ทเนอร์เข้า AIS Points", "Transfer partner points in to AIS Points"),
    "Transfer Out": ("โอน AIS Points ออกไปยังพาร์ทเนอร์", "Transfer AIS Points out to a partner"),
    "Link Partner": ("เชื่อมบัญชีพาร์ทเนอร์กับ AIS Points", "Link a partner account to AIS Points"),
}
REMARK_TH = {
    "Incase customer want to know where they can check redeem history": "ใช้เมื่อลูกค้าต้องการดูประวัติการแลกพอยท์",
    "For checking points balance on myAIS": "ใช้เช็คพอยท์คงเหลือบน myAIS",
    "Incase customer want to know where they can check earn history": "ใช้เมื่อลูกค้าต้องการดูประวัติการได้รับพอยท์",
    "*Depend on iKM Data": "ขึ้นอยู่กับข้อมูลใน iKM",
}
PARTNER_TH = {
    "pttbluecard": "พีทีที บลูการ์ด (PTT Blue Card)",
    "krungsricreditcard": "บัตรเครดิตกรุงศรี (Krungsri credit card)",
    "krungsrifirstchoice": "กรุงศรี เฟิร์สช้อยส์ (Krungsri First Choice)",
    "uob": "ยูโอบี (UOB)",
    "kbank": "ธนาคารกสิกรไทย (KBank)",
    "bangchak": "บางจาก (Bangchak)",
    "ptmax": "พีที แมกซ์การ์ด (PT Max Card)",
    "pointx": "พอยท์เอ็กซ์ (PointX)",
    "muangthaismileclub": "เมืองไทย สไมล์ คลับ (Muang Thai Smile Club)",
    "thailandpost": "ไปรษณีย์ไทย (Thailand Post)",
    "oceanlife": "โอเชี่ยนไลฟ์ ไทยสมุทร (Ocean Life)",
    "jmart": "เจมาร์ท (Jmart)",
    "BBL": "ธนาคารกรุงเทพ (BBL)",
    "SCG": "เอสซีจี (SCG)",
    "BigC": "บิ๊กซี (Big C)",
    "Watsons": "วัตสัน (Watsons)",
    "GSB": "ธนาคารออมสิน (GSB)",
    "Homepro": "โฮมโปร (HomePro)",
    "The Mall": "เดอะมอลล์ (The Mall, M Card)",
}
USE_CASE_EN = {
    "101": "AIS Points business conditions",
    "104": "Telecom products",
    "1": "Free and discount privilege campaigns",
    "6": "LINE Stickers",
    "7": "Food Delivery",
    "9": "Other points campaigns",
    "201": "Redeem point not success",
    "205": "Code problem",
    "206": "Can not receive code",
    "209": "Premium delivery problem",
}
CATEGORY_TH = {
    "Food": "อาหาร",
    "Drink Dessert": "เครื่องดื่มและของหวาน",
    "AIS Package": "แพ็กเกจ AIS",
    "Shopping": "ช้อปปิ้ง",
    "Entertainment": "บันเทิง",
    "Travel Transport": "ท่องเที่ยวและการเดินทาง",
    "Health Wellness": "สุขภาพ",
}
USE_CASE_TH = {
    "101": "เงื่อนไขและสิทธิ์ของสมาชิก AIS Points",
    "102": "สมัครสมาชิก AIS Points",
    "103": "เช็คพอยท์คงเหลือ",
    "104": "สินค้าและบริการ Telecom",
    "1": "สิทธิพิเศษฟรีและส่วนลด",
    "2": "แลกของพรีเมียม (จัดส่ง)",
    "3": "แลกเครื่องใช้ไฟฟ้า",
    "4": "ส่วนลดมือถือและอุปกรณ์",
    "5": "บันเทิง (แพ็กเกจบันเทิง)",
    "6": "แลกสติกเกอร์ LINE",
    "7": "ส่วนลดฟู้ดเดลิเวอรี่",
    "8": "ชิงโชค",
    "9": "แคมเปญพอยท์อื่นๆ",
    "10": "โอนพอยท์",
    "201": "แลกพอยท์แล้วไม่ได้รับสิทธิ์ แพ็กเกจหรือโปรโมชั่น",
    "202": "เช็คพอยท์ไม่ได้ (เช่น ผ่าน *550*2#)",
    "203": "แลกพอยท์ไม่ได้",
    "204": "ไม่ได้รับพอยท์",
    "205": "หาโค้ดไม่เจอหลังแลกแล้วปิดแอป",
    "206": "ไม่ได้รับโค้ด หรือร้านค้าไม่รับสิทธิ์",
    "207": "ร้องเรียนเรื่อง AIS Points",
    "208": "ปัญหาอื่นๆ เกี่ยวกับการแลกพอยท์",
    "209": "ปัญหาการจัดส่งของพรีเมียม",
}


def one_line(text):
    return re.sub(r"\s+", " ", text).strip()


def build_deeplinks():
    rows = list(csv.reader(open(SRC / "Points & Privilege Information(myAIS Deeplink).csv", encoding="utf-8-sig")))
    out = [
        "# myAIS Deeplink สำหรับ AIS Points และสิทธิพิเศษ / myAIS Deeplinks for AIS Points and Privileges",
        "",
        "แต่ละหน้ามีลิงก์ 2 แบบ: STG (ทดสอบ) และ PRD (ใช้งานจริง)",
        "Each page has two links: STG (staging) and PRD (production).",
    ]
    group = None
    seen = set()
    for r in rows[1:]:
        r = r + [""] * 6
        uc, page, remark, stg, prd = r[0].strip(), one_line(r[1]), one_line(r[5]), r[3].strip(), r[4].strip()
        if uc.startswith(">"):
            group = uc[1:].strip()
            continue
        if uc != "201":
            group = None
        if not (page or stg or remark) or (page, remark, stg) in seen:
            continue
        seen.add((page, remark, stg))
        if group:
            th_group, en_group = GROUP[group]
            title = f"{en_group}: {page} / {th_group}: {PARTNER_TH[page]}"
        elif page:
            title = f"{page} / {PAGE_TH[page]}"
        else:
            title = "Other points campaigns / แคมเปญพอยท์อื่นๆ"
        out += ["", f"## {title}"]
        if remark:
            out.append(f"- หมายเหตุ / Remark: {REMARK_TH.get(remark, remark)} / {remark}")
        if stg:
            out.append(f"- myAIS Deeplink (STG): {stg}")
        if prd:
            out.append(f"- myAIS Deeplink (PRD): {prd}")
    (OUT / "myAIS_Deeplink.md").write_text("\n".join(out) + "\n", encoding="utf-8")


def build_categories():
    rows = list(csv.DictReader(open(SRC / "Points & Privilege Information(Campaign Category).csv", encoding="utf-8-sig")))
    out = [
        "# หมวดหมู่แคมเปญ AIS Points / AIS Points Campaign Categories",
        "",
        "หมวดหมู่สิทธิพิเศษที่แลกด้วย AIS Points บน myAIS (ลิงก์ของแต่ละหมวดอยู่ในเอกสาร myAIS Deeplink)",
        "Privilege categories redeemable with AIS Points on myAIS (each category's link is in the myAIS Deeplink document).",
        "",
    ]
    for r in rows:
        en = r["category"].strip()
        out.append(f"- {CATEGORY_TH[en]} / {en} (category id {r['category_id'].strip()})")
    (OUT / "Campaign_Category.md").write_text("\n".join(out) + "\n", encoding="utf-8")


def build_use_cases():
    raw = open(SRC / "Points & Privilege Information(Data Test).csv", encoding="cp1252", errors="replace").read()
    rows = list(csv.reader(raw.splitlines(True)))
    out = [
        "# หัวข้อที่ลูกค้าสอบถามเกี่ยวกับ AIS Points / AIS Points Customer Topics",
        "",
        "รายการหัวข้อข้อมูล (Info) และปัญหา (Problem) ที่ลูกค้ามักถาม",
        "Information (Info) and problem (Problem) topics that customers ask about.",
    ]
    for r in rows[1:]:
        if not r[0].strip():
            continue
        uc, kind, text = r[1].strip(), r[2].strip(), one_line(r[3].strip('"'))
        name = USE_CASE_EN.get(uc) or one_line(re.sub(r"\?+", " ", text.split("Description:")[0]))
        desc = one_line(text.split("Description:")[1]) if "Description:" in text else ""
        th_kind = "ข้อมูล" if kind == "Info" else "ปัญหา"
        out += ["", f"## {USE_CASE_TH[uc]} / {name}", f"- ประเภท / Type: {th_kind} / {kind}"]
        if desc:
            out.append(f"- คำอธิบาย / Description: {USE_CASE_TH[uc]} / {desc}")
    (OUT / "Customer_Topics.md").write_text("\n".join(out) + "\n", encoding="utf-8")


# Thai titles and headlines are our translations; the Thai in the Data Test export was lost (all "?").
LUCKY_DRAW_TH = {
    "*550*24*1#": ("ลุ้นทองคำแท่ง 0.25 บาท หรือ OPPO Reno 16F 5G",
                   "ใช้ 10 พอยท์ ลุ้น 1 สิทธิ์ รับทองคำแท่งหนัก 0.25 บาท หรือ OPPO Reno 16F 5G 8/128GB รวม 30 รางวัล มูลค่า 505,790 บาท (ราคาทอง ณ 18 สิงหาคม 2026)"),
    "LKD106": ("ลุ้นรถยนต์ BYD Dolphin",
               "ใช้ 10 พอยท์ ลุ้น 1 สิทธิ์ รับรถยนต์ New BYD Dolphin Standard Range มูลค่า 509,900 บาท"),
    "*550*24*2#": ("12 Week 12 Wow ลุ้นทองคำแท่ง",
                   "ใช้ 1 พอยท์ ลุ้น 1 สิทธิ์ รับทองคำแท่งหนัก 1 บาท หรือ 0.25 บาท รวม 80 รางวัล มูลค่า 2,024,000 บาท (ราคาทอง ณ 20 กุมภาพันธ์ 2026)"),
    "LKD102": ("ลุ้นรถยนต์ BYD Sealion7 และรางวัลอื่นๆ",
               "ใช้ 1 พอยท์ ลุ้น 1 สิทธิ์ รับรถยนต์ BYD Sealion7, รถจักรยานยนต์ New Honda Wave 110i, ทองคำแท่ง 1 สลึง หรือบัตรสิทธิพิเศษสถานี PTT มูลค่า 1,000 บาท รวม 501 รางวัล มูลค่ารวม 2,805,825 บาท"),
    "LKD101": ("ลุ้นบัตรกำนัลซื้อ iPhone 17 Pro",
               "ใช้ 10 พอยท์ ลุ้น 1 สิทธิ์ รับบัตรกำนัลมูลค่า 43,900 บาท สำหรับซื้อ iPhone 17 Pro 256GB ที่ AIS Shop เท่านั้น มูลค่ารวม 439,000 บาท"),
}
LUCKY_DRAW_EN = {
    "*550*24*1#": "Gold bar 0.25 baht-weight or OPPO Reno 16F 5G",
    "LKD106": "BYD Dolphin car",
    "*550*24*2#": "12 Week 12 Wow gold bars",
    "LKD102": "BYD Sealion7 and other prizes",
    "LKD101": "iPhone 17 Pro voucher",
}


def html_to_lines(html):
    text = re.sub(r"</p>|<br\s*/?>", "\n", html)
    text = re.sub(r"<[^>]+>", "", text).replace("&nbsp;", " ")
    return [one_line(t) for t in text.splitlines() if one_line(t) and set(one_line(t)) - set("? ")]


def build_lucky_draw():
    raw = open(SRC / "Points & Privilege Information(Data Test).csv", encoding="cp1252", errors="replace").read()
    row = next(r for r in csv.reader(raw.splitlines(True)) if len(r) > 6 and r[1].strip() in ("8", "008"))
    body = row[6].strip('"').replace('""', '"')
    data = json.loads(body[body.index("{"):body.index("* Get Campaign Data not found")].strip(), strict=False)
    out = [
        "# ชิงโชคด้วย AIS Points / Lucky Draw with AIS Points",
        "",
        "แคมเปญชิงโชค (Lucky Draw) ที่ใช้ AIS Points ลุ้นรางวัล ร่วมสนุกได้ทางแอป myAIS หน้า ชิงโชค (Lucky Draw Page)",
        "Lucky draw campaigns where customers use AIS Points for a chance to win prizes. Join on the myAIS app, Lucky Draw Page.",
        f"มีทั้งหมด {len(data['privilegeInfoArr'])} แคมเปญ / {len(data['privilegeInfoArr'])} campaigns in total.",
    ]
    for p in data["privilegeInfoArr"]:
        key = p["ussdNo"].strip()
        th_title, th_head = LUCKY_DRAW_TH[key]
        start, end = p["activateDate"][:10], p["deactivateDate"][:10]
        out += [
            "",
            f"## ชิงโชค: {th_title} / Lucky Draw: {LUCKY_DRAW_EN[key]}",
            f"- รายละเอียด / Details: {th_head} / {one_line(p['headLineEN'])}",
            f"- ใช้พอยท์ต่อสิทธิ์ / Points per chance: {p['points']}",
            f"- ระยะเวลาแคมเปญ / Campaign period: {start} ถึง / to {end}",
            f"- ร่วมสนุกได้ที่ / Where to join: แอป myAIS / {one_line(p['locationEN'])}"
            + (f", หรือกด / or dial {key}" if key.startswith("*") else ""),
            "- เงื่อนไข (ภาษาอังกฤษ) / Terms and conditions:",
        ]
        out += [f"  - {line}" for line in html_to_lines(p["conditionEN"])]
    (OUT / "Lucky_Draw.md").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build_deeplinks()
    build_categories()
    build_use_cases()
    build_lucky_draw()
