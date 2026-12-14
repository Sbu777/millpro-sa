import streamlit as st
import pandas as pd
import re
import math
import hashlib
import io
import os
from fpdf import FPDF
from datetime import date, datetime, timedelta

st.set_page_config(
    page_title="MillPro SA",
    layout="wide"
)

GRADES = ["S7", "S5", "XXXXX"]
GRADE_DESC = {}
GRADE_DESC["S7"] = "S7 - Strong"
GRADE_DESC["S5"] = "S5 - Standard"
GRADE_DESC["XXXXX"] = "XXXXX - Utility"
VAT_RATE = 0.15
MILL_NAME = "MillPro SA - Bushbuckridge"
MILL_ADDRESS = "Main Road, Mkhondo, 0853"
MILL_PHONE = "082 000 0000"
MILL_EMAIL = "Sbuagri777@gmail.com"
MILL_VAT_NO = "VAT No: 4000000000"
BANK_DETAILS = "Capitec | MillPro SA | 1234567890"

def get_secret(k, d=""):
    try:
        return st.secrets.get(k, d)
    except:
        return d

def hash_pass(p):
    s = str(p).encode()
    return hashlib.sha256(s).hexdigest()

DEFAULT = {}
DEFAULT["millmanager"] = "Mill@2026!"
DEFAULT["wetmill"] = "wet123"
DEFAULT["drymill"] = "dry123"
DEFAULT["assistant"] = "assist123"
DEFAULT["foreman"] = "fore123"
DEFAULT["maintenance"] = "maint123"
DEFAULT["yard"] = "yard123"
DEFAULT["sales"] = "sales123"

SMAP = {}
SMAP["millmanager"] = "ADMIN_PASS"
SMAP["wetmill"] = "WETMILL_PASS"
SMAP["drymill"] = "DRYMILL_PASS"
SMAP["assistant"] = "ASSISTANT_PASS"
SMAP["foreman"] = "FOREMAN_PASS"
SMAP["maintenance"] = "MAINTENANCE_PASS"
SMAP["yard"] = "YARD_PASS"
SMAP["sales"] = "SALES_PASS"

USERS = {}
USERS["millmanager"] = ("Mill Manager", "ALL")
USERS["wetmill"] = ("Wetmill Manager", "WETMILL")
USERS["drymill"] = ("Drymill Manager", "DRYMILL")
USERS["assistant"] = ("Assistant", "ASSISTANT")
USERS["foreman"] = ("Foreman", "FOREMAN")
USERS["maintenance"] = ("Maintenance", "MAINTENANCE")
USERS["yard"] = ("Log Yard", "DATA")
USERS["sales"] = ("Sales Manager", "SALES")

def check_login(u, p):
    if u not in USERS:
        return False
    want = DEFAULT.get(u, "")
    got = get_secret(SMAP.get(u, ""), want)
    return hash_pass(p) == hash_pass(got)

st.markdown(
    "<style>.stApp{background-color:#3E2723;}"
    "h1,h2,h3{color:#FFD54F !important;}"
    "label{color:#FFD54F !important;font-weight:bold !important;}"
    "div[data-testid='stMetric']{background-color:#FFF8E1;"
    "border-radius:10px;padding:10px;}"
    ".stButton>button{background-color:#8D6E63;"
    "color:white;border-radius:10px;font-weight:bold;}"
    "input,select,textarea{color:black !important;"
    "background-color:white !important;}</style>",
    unsafe_allow_html=True
)

def L(x):
    st.markdown(
        "<p style='color:#FFD54F;"
        "font-weight:bold;font-size:18px;'>"
        + x + "</p>",
        unsafe_allow_html=True
    )

def vpp(pn):
    try:
        s = pn.replace("m", "").replace(" ", "")
        a = s.split("x")
        t = float(a[0]) / 1000
        w = float(a[1]) / 1000
        l = float(a[2])
        return t * w * l
    except:
        return 0.0156

def vtot(pn, q):
    return round(vpp(pn) * q, 2)

def calc_vat(total):
    sub = round(total / 1.15, 2)
    vat = round(total - sub, 2)
    return sub, vat

def clean(t):
    s = str(t)
    s = s.replace("°", " deg ")
    s = s.replace("✅", "[OK]")
    s = s.replace("⚠️", "[!]")
    s = s.replace("❌", "[OUT]")
    s = s.replace("³", "3")
    s = re.sub(
        r'[^a-zA-Z0-9 \.,:;\/\-\_\(\)\[\]R@%]',
        ' ',
        s
    )
    return re.sub(r'\s+', ' ', s).strip()

def pdf(title, rows):
    p = FPDF()
    p.set_auto_page_break(auto=True, margin=15)
    p.add_page()
    p.set_font("Arial", "B", 16)
    p.cell(0, 10, clean("MillPro SA - " + title),
           new_x="LMARGIN", new_y="NEXT")
    p.set_font("Arial", "", 10)
    for r in rows:
        p.multi_cell(w=190, h=7, text=clean(r),
                     new_x="LMARGIN", new_y="NEXT")
    return bytes(p.output())

def beautiful_pdf(doc_type, inv):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import mm
        from reportlab.platypus import SimpleDocTemplate
        from reportlab.platypus import Paragraph
        from reportlab.platypus import Spacer
        from reportlab.platypus import Table
        from reportlab.platypus import TableStyle
        from reportlab.platypus import Image
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_LEFT
        from reportlab.lib.enums import TA_RIGHT
        from reportlab.lib.enums import TA_CENTER
    except:
        return None
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        topMargin=12 * mm,
        bottomMargin=12 * mm,
        leftMargin=14 * mm,
        rightMargin=14 * mm
    )
    styles = getSampleStyleSheet()
    tstyle = ParagraphStyle(
        'T', parent=styles['Title'],
        fontSize=22,
        textColor=colors.HexColor('#3E2723'),
        alignment=TA_LEFT
    )
    small = ParagraphStyle(
        'S', parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#5D4037'),
        leading=12
    )
    small_r = ParagraphStyle(
        'SR', parent=small, alignment=TA_RIGHT
    )
    cell = ParagraphStyle(
        'C', parent=styles['Normal'],
        fontSize=10, leading=13
    )
    cell_r = ParagraphStyle(
        'CR', parent=cell, alignment=TA_RIGHT
    )
    cell_c = ParagraphStyle(
        'CC', parent=cell, alignment=TA_CENTER
    )
    cell_h = ParagraphStyle(
        'CH', parent=cell, alignment=TA_CENTER,
        textColor=colors.white,
        fontName='Helvetica-Bold'
    )
    tot_s = ParagraphStyle(
        'TS', parent=styles['Normal'],
        fontSize=14,
        textColor=colors.HexColor('#3E2723'),
        alignment=TA_RIGHT,
        fontName='Helvetica-Bold'
    )
    story = []
    if os.path.exists("millpro_logo.png"):
        try:
            logo = Image(
                "millpro_logo.png",
                width=55 * mm,
                height=22 * mm
            )
            left = logo
        except:
            left = Paragraph(
                "🪵 <b>MillPro SA</b>", tstyle
            )
    else:
        left = Paragraph("🪵 <b>MillPro SA</b>", tstyle)
    rt = "<b>" + MILL_NAME + "</b><br/>"
    rt += MILL_ADDRESS + "<br/>"
    rt += "Tel: " + MILL_PHONE + " | " + MILL_EMAIL
    rt += "<br/>" + MILL_VAT_NO
    ht = Table(
        [[left, Paragraph(rt, small_r)]],
        colWidths=[65 * mm, 115 * mm]
    )
    ht.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
    ]))
    story.append(ht)
    story.append(Table(
        [['']],
        colWidths=[180 * mm],
        style=TableStyle([
            ('LINEBELOW', (0, 0), (-1, -1),
             2.5, colors.HexColor('#FFD54F'))
        ])
    ))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        doc_type,
        ParagraphStyle(
            'Inv', parent=tstyle,
            fontSize=20,
            textColor=colors.HexColor('#FF8F00')
        )
    ))
    story.append(Spacer(1, 2 * mm))
    doc_no = inv.get('Invoice No', '')
    if not doc_no:
        doc_no = inv.get('Quote No', '')
    if not doc_no:
        doc_no = inv.get('Despatch No', 'N/A')
    cust = inv.get('Customer', '')
    dt = inv.get('Date', '')
    extra = ""
    if 'Valid Until' in inv:
        extra = "Valid: " + str(inv['Valid Until'])
    if 'Truck Reg' in inv:
        extra = "Truck: " + str(inv.get('Truck Reg', ''))
        extra += " | Driver: " + str(inv.get('Driver', ''))
    if 'Payment' in inv:
        extra += " | Pay: " + str(inv['Payment'])
    g = inv.get('Grade', 'S5')
    gtxt = GRADE_DESC.get(g, '')
    info = []
    r1 = []
    r1.append(Paragraph(
        "<b>Doc No:</b> " + str(doc_no), small
    ))
    r1.append(Paragraph(
        "<b>Date:</b> " + str(dt), small_r
    ))
    info.append(r1)
    r2 = []
    r2.append(Paragraph(
        "<b>Customer:</b> " + str(cust), small
    ))
    r2.append(Paragraph(extra, small_r))
    info.append(r2)
    r3 = []
    r3.append(Paragraph(
        "<b>Status:</b> " + str(inv.get('Status', '')),
        small
    ))
    r3.append(Paragraph(
        "<b>Grade:</b> " + g + " - " + gtxt, small_r
    ))
    info.append(r3)
    it = Table(info, colWidths=[90 * mm, 90 * mm])
    it.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1),
         colors.HexColor('#FFF8E1')),
        ('BOX', (0, 0), (-1, -1),
         0.5, colors.HexColor('#8D6E63')),
        ('INNERGRID', (0, 0), (-1, -1),
         0.25, colors.HexColor('#D7CCC8')),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(it)
    story.append(Spacer(1, 4 * mm))
    prod = inv.get('Product', '38x114x3.6m')
    qty = inv.get('Pieces', 0)
    m3 = inv.get('Volume m3', vtot(prod, qty))
    price = inv.get('Price/piece R', 0)
    total = inv.get('Total R', 0)
    head = []
    head.append(Paragraph("<b>Product</b>", cell_h))
    head.append(Paragraph("<b>Grade</b>", cell_h))
    head.append(Paragraph("<b>Qty</b>", cell_h))
    head.append(Paragraph("<b>m3</b>", cell_h))
    head.append(Paragraph("<b>Price</b>", cell_h))
    head.append(Paragraph("<b>Total</b>", cell_h))
    row = []
    row.append(Paragraph(str(prod), cell))
    row.append(Paragraph(str(g), cell_c))
    row.append(Paragraph(str(qty), cell_c))
    row.append(Paragraph(f"{m3:.2f} m3", cell_c))
    row.append(Paragraph(f"R {float(price):,.2f}", cell_r))
    row.append(Paragraph(f"R {float(total):,.2f}", cell_r))
    t = Table(
        [head, row],
        colWidths=[38 * mm, 22 * mm, 25 * mm,
                   30 * mm, 30 * mm, 35 * mm]
    )
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0),
         colors.HexColor('#3E2723')),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('BOX', (0, 0), (-1, -1),
         0.8, colors.HexColor('#3E2723')),
        ('INNERGRID', (0, 0), (-1, -1),
         0.4, colors.HexColor('#D7CCC8')),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t)
    story.append(Spacer(1, 4 * mm))
    if doc_type in ["TAX INVOICE", "QUOTATION"]:
        sub = inv.get('Subtotal', 0)
        vat = inv.get('VAT', 0)
        if sub == 0:
            sub, vat = calc_vat(float(total))
        tot = []
        a1 = []
        a1.append(Paragraph("Subtotal (Excl VAT)", cell_r))
        a1.append(Paragraph(f"R {sub:,.2f}", cell_r))
        tot.append(a1)
        a2 = []
        a2.append(Paragraph("VAT (15%)", cell_r))
        a2.append(Paragraph(f"R {vat:,.2f}", cell_r))
        tot.append(a2)
        a3 = []
        a3.append(Paragraph(
            "<b>TOTAL DUE (Incl VAT)</b>", tot_s
        ))
        a3.append(Paragraph(
            f"<b>R {float(total):,.2f}</b>", tot_s
        ))
        tot.append(a3)
        tt = Table(tot, colWidths=[120 * mm, 60 * mm])
        tt.setStyle(TableStyle([
            ('LINEABOVE', (0, 2), (-1, 2),
             1.5, colors.HexColor('#3E2723')),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('BACKGROUND', (0, 2), (-1, 2),
             colors.HexColor('#FFF8E1')),
        ]))
        story.append(tt)
    else:
        story.append(Paragraph(
            f"<b>TOTAL:</b> R {float(total):,.2f}"
            f" | Volume: {m3:.2f} m3",
            tot_s
        ))
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(
        "<b>Bank:</b> " + BANK_DETAILS, small
    ))
    story.append(Paragraph(
        f"<b>Volume:</b> {m3:.2f} m3 | "
        "S7 Strong | S5 Standard | "
        "XXXXX Utility",
        small
    ))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "Thank you! - MillPro SA - From Log To Money",
        ParagraphStyle(
            'Th', parent=small, alignment=TA_CENTER,
            textColor=colors.HexColor('#FF8F00'),
            fontSize=11
        )
    ))
    doc.build(story)
    buf.seek(0)
    return buf.getvalue()

def inv_pdf(inv):
    b = beautiful_pdf("TAX INVOICE", inv)
    if b:
        return b
    p = FPDF()
    p.add_page()
    p.set_font("Arial", "B", 20)
    p.cell(0, 12, "MillPro SA - INVOICE",
           new_x="LMARGIN", new_y="NEXT")
    p.set_font("Arial", "", 11)
    txt = "Invoice: " + str(inv['Invoice No'])
    txt += " Customer: " + str(inv['Customer'])
    p.cell(0, 8, clean(txt),
           new_x="LMARGIN", new_y="NEXT")
    txt2 = "Product: " + str(inv['Product'])
    txt2 += " Grade: " + str(inv.get('Grade', 'S5'))
    txt2 += " Pieces: " + str(inv['Pieces'])
    txt2 += " Total: R" + str(inv['Total R'])
    p.cell(0, 8, clean(txt2),
           new_x="LMARGIN", new_y="NEXT")
    return bytes(p.output())

def quote_pdf(q):
    b = beautiful_pdf("QUOTATION", q)
    if b:
        return b
    p = FPDF()
    p.add_page()
    p.set_font("Arial", "B", 20)
    p.cell(0, 12, "MillPro SA - QUOTATION",
           new_x="LMARGIN", new_y="NEXT")
    return bytes(p.output())

def desp_pdf(d):
    b = beautiful_pdf("DESPATCH NOTE", d)
    if b:
        return b
    p = FPDF()
    p.add_page()
    p.set_font("Arial", "B", 20)
    p.cell(0, 12, "MillPro SA - DESPATCH",
           new_x="LMARGIN", new_y="NEXT")
    return bytes(p.output())

if "user" not in st.session_state:
    st.session_state.user = None
if "attempts" not in st.session_state:
    st.session_state.attempts = 0

if not st.session_state.user:
    st.markdown(
        "<h1 style='text-align:center'>"
        "🪵 MillPro SA</h1>",
        unsafe_allow_html=True
    )
    st.markdown(
        "<p style='text-align:center;color:white'>"
        "From Log To Money</p>",
        unsafe_allow_html=True
    )
    _, c, _ = st.columns([1, 2, 1])
    with c:
        L("👤 USERNAME")
        u = st.text_input(
            "", label_visibility="collapsed",
            key="login_u"
        )
        L("🔒 PASSWORD")
        pw = st.text_input(
            "", type="password",
            label_visibility="collapsed",
            key="login_p"
        )
        if st.session_state.attempts >= 5:
            st.error("Too many tries.")
        elif st.button("LOGIN", use_container_width=True):
            if check_login(u, pw):
                st.session_state.user = u
                st.session_state.attempts = 0
                st.rerun()
            else:
                st.session_state.attempts += 1
                st.error("Wrong login!")
    st.stop()

user = st.session_state.user
role, dept = USERS[user]
c1, c2 = st.columns([4, 1])
with c1:
    st.markdown(f"### 🪵 MillPro SA | {role} - {user}")
with c2:
    if st.button("Logout"):
        st.session_state.user = None
        st.rerun()

def mk_prod(prod, grade, stock, price):
    d = {}
    d["Product"] = prod
    d["Grade"] = grade
    d["Timber"] = "Pine"
    d["Stock (pieces)"] = stock
    d["Price per piece R"] = price
    d["Status"] = "In Stock"
    return d

if "customers" not in st.session_state:
    st.session_state.customers = [
        "Mkhuhlu Hardware",
        "Sabie Builders",
        "Walk-in",
        "Bushbuckridge Builder",
        "Graskop Builders",
        "Nelspruit Timber World",
        "Mkhondo Builders",
    ]

if "products" not in st.session_state:
    plist = []
    plist.append(mk_prod("38x114x3.6m", "S7", 400, 95))
    plist.append(mk_prod("38x114x3.6m", "S5", 840, 85))
    plist.append(mk_prod("38x114x3.6m", "XXXXX", 300, 45))
    plist.append(mk_prod("38x114x6.0m", "S7", 150, 165))
    plist.append(mk_prod("38x114x6.0m", "S5", 170, 145))
    plist.append(mk_prod("38x114x6.0m", "XXXXX", 100, 80))
    plist.append(mk_prod("50x76x3.6m", "S7", 300, 75))
    plist.append(mk_prod("50x76x3.6m", "S5", 560, 65))
    plist.append(mk_prod("50x76x3.6m", "XXXXX", 200, 35))
    plist.append(mk_prod("50x152x6.0m", "S7", 50, 210))
    plist.append(mk_prod("50x152x6.0m", "S5", 45, 185))
    plist.append(mk_prod("50x152x6.0m", "XXXXX", 60, 105))
    plist.append(mk_prod("76x76x3.0m", "S5", 210, 120))
    plist.append(mk_prod("76x76x3.0m", "XXXXX", 80, 60))
    plist.append(mk_prod("38x152x3.6m", "S7", 200, 110))
    plist.append(mk_prod("38x152x3.6m", "S5", 280, 95))
    plist.append(mk_prod("38x152x3.6m", "XXXXX", 150, 55))
    plist.append(mk_prod("25x100x3.6m", "S5", 640, 48))
    plist.append(mk_prod("100x100x3.0m", "S5", 60, 155))
    st.session_state.products = plist

if "machines" not in st.session_state:
    mlist = []
    m1 = {}
    m1["Machine"] = "Band Saw 1"
    m1["Code"] = "BS-01"
    m1["Status"] = "Good"
    m1["Last Service"] = "2026-08-01"
    m1["Next Due"] = "2026-09-01"
    m1["Cost"] = 850
    mlist.append(m1)
    m2 = {}
    m2["Machine"] = "Band Saw 2"
    m2["Code"] = "BS-02"
    m2["Status"] = "Blade Dull"
    m2["Last Service"] = "2026-07-20"
    m2["Next Due"] = "2026-08-10"
    m2["Cost"] = 850
    mlist.append(m2)
    m3 = {}
    m3["Machine"] = "Edger"
    m3["Code"] = "EDG-01"
    m3["Status"] = "Good"
    m3["Last Service"] = "2026-08-03"
    m3["Next Due"] = "2026-09-03"
    m3["Cost"] = 400
    mlist.append(m3)
    m4 = {}
    m4["Machine"] = "Planer"
    m4["Code"] = "PLN-01"
    m4["Status"] = "Broken"
    m4["Last Service"] = "2026-07-15"
    m4["Next Due"] = "2026-08-01"
    m4["Cost"] = 2400
    mlist.append(m4)
    m5 = {}
    m5["Machine"] = "Kiln 1"
    m5["Code"] = "KLN-01"
    m5["Status"] = "Drying"
    m5["Last Service"] = "2026-07-25"
    m5["Next Due"] = "2026-08-25"
    m5["Cost"] = 0
    mlist.append(m5)
    m6 = {}
    m6["Machine"] = "Kiln 2"
    m6["Code"] = "KLN-02"
    m6["Status"] = "Drying"
    m6["Last Service"] = "2026-07-25"
    m6["Next Due"] = "2026-08-25"
    m6["Cost"] = 0
    mlist.append(m6)
    m7 = {}
    m7["Machine"] = "Forklift"
    m7["Code"] = "FLT-01"
    m7["Status"] = "Good"
    m7["Last Service"] = "2026-07-28"
    m7["Next Due"] = "2026-08-28"
    m7["Cost"] = 1200
    mlist.append(m7)
    st.session_state.machines = mlist

if "kiln_logs" not in st.session_state:
    st.session_state.kiln_logs = []
if "kiln_rec" not in st.session_state:
    st.session_state.kiln_rec = []
if "jobcards" not in st.session_state:
    st.session_state.jobcards = []
if "maint_logs" not in st.session_state:
    st.session_state.maint_logs = []
if "schedule" not in st.session_state:
    st.session_state.schedule = []
if "yard_logs" not in st.session_state:
    st.session_state.yard_logs = []
if "fj_logs" not in st.session_state:
    st.session_state.fj_logs = []
if "planer_logs" not in st.session_state:
    st.session_state.planer_logs = []
if "stack_logs" not in st.session_state:
    st.session_state.stack_logs = []
if "sawdust" not in st.session_state:
    st.session_state.sawdust = []

if "sales_logs" not in st.session_state:
    s = {}
    s["Date"] = "2026-08-05"
    s["Customer"] = "Mkhuhlu Hardware"
    s["Product"] = "38x114x3.6m"
    s["Grade"] = "S5"
    s["Pieces"] = 200
    s["Volume m3"] = 3.12
    s["Price/piece R"] = 85
    s["Subtotal"] = 14782.61
    s["VAT"] = 2217.39
    s["Total R"] = 17000
    s["Payment"] = "Credit - Owes"
    s["Sold By"] = "Sales Manager"
    st.session_state.sales_logs = [s]

if "invoices" not in st.session_state:
    iv = {}
    iv["Invoice No"] = "INV-001"
    iv["Date"] = "2026-08-05"
    iv["Customer"] = "Mkhuhlu Hardware"
    iv["Product"] = "38x114x3.6m"
    iv["Grade"] = "S5"
    iv["Pieces"] = 200
    iv["Volume m3"] = 3.12
    iv["Price/piece R"] = 85
    iv["Subtotal"] = 14782.61
    iv["VAT"] = 2217.39
    iv["Total R"] = 17000
    iv["Payment"] = "Credit - Owes"
    iv["Status"] = "Unpaid - Owes"
    iv["Created By"] = "Sales Manager"
    st.session_state.invoices = [iv]

if "quotes" not in st.session_state:
    q = {}
    q["Quote No"] = "QT-001"
    q["Date"] = "2026-08-06"
    q["Customer"] = "Graskop Builders"
    q["Product"] = "38x114x3.6m"
    q["Grade"] = "S5"
    q["Pieces"] = 100
    q["Volume m3"] = 1.56
    q["Price/piece R"] = 88
    q["Subtotal"] = 7652.17
    q["VAT"] = 1147.83
    q["Total R"] = 8800
    q["Valid Until"] = "2026-08-20"
    q["Status"] = "Sent - Waiting"
    q["Notes"] = "Delivery"
    q["Created By"] = "Sales Manager"
    st.session_state.quotes = [q]

if "orders" not in st.session_state:
    o = {}
    o["id"] = 1
    o["Date"] = "2026-08-08"
    o["Customer"] = "Mkhuhlu Hardware"
    o["Product"] = "38x114x3.6m"
    o["Grade"] = "S5"
    o["Pieces"] = 400
    o["Volume m3"] = 6.24
    o["Due Date"] = str(date.today())
    o["Priority"] = "URGENT"
    o["Status"] = "Waiting - Not Cut Yet"
    o["Created By"] = "Sales Manager"
    st.session_state.orders = [o]

if "log_intake" not in st.session_state:
    lg = {}
    lg["Date"] = "2026-08-06"
    lg["Supplier"] = "Sabie Timber"
    lg["Species"] = "Pine"
    lg["No. Logs"] = 25
    lg["Length m"] = 6.0
    lg["Avg Diameter cm"] = 32
    lg["Vol per Log m3"] = 0.4825
    lg["Total Vol m3"] = 12.06
    lg["Description"] = "Truck arrived"
    lg["Collected By"] = "Log Yard"
    st.session_state.log_intake = [lg]

if "wetmill_logs" not in st.session_state:
    w = {}
    w["Date"] = "2026-08-06"
    w["Supplier"] = "Sabie Timber"
    w["Species"] = "Pine"
    w["Logs Cut"] = 20
    w["Log Vol m3"] = 9.65
    w["Machine"] = "BS-01"
    w["Product"] = "38x114x3.6m"
    w["Grade"] = "S5"
    w["Green Pieces Out"] = 420
    w["Green Vol m3"] = 6.55
    w["Recovery %"] = 67.9
    w["To Kiln"] = "Yes - Kiln 1"
    w["Description"] = "Cut 20 logs"
    w["Cut By"] = "Wetmill Manager"
    st.session_state.wetmill_logs = [w]

if "despatch_logs" not in st.session_state:
    d = {}
    d["Despatch No"] = "DSP-001"
    d["Date"] = "2026-08-07"
    d["Customer"] = "Mkhuhlu Hardware"
    d["Order No"] = "Order #1"
    d["Product"] = "38x114x3.6m"
    d["Grade"] = "S5"
    d["Pieces"] = 200
    d["Volume m3"] = 3.12
    d["Total R"] = 17000
    d["Truck Reg"] = "JXY 123 MP"
    d["Driver"] = "Thabo Mokoena"
    d["Driver Phone"] = "082 123 4567"
    d["Loaded By"] = "Foreman"
    d["Status"] = "Delivered - Signed"
    d["Notes"] = "Signed"
    d["Created By"] = "Sales Manager"
    st.session_state.despatch_logs = [d]

if "inv_c" not in st.session_state:
    st.session_state.inv_c = 3
if "qt_c" not in st.session_state:
    st.session_state.qt_c = 3
if "jc_c" not in st.session_state:
    st.session_state.jc_c = 3
if "kiln_c" not in st.session_state:
    st.session_state.kiln_c = 4
if "rec_c" not in st.session_state:
    st.session_state.rec_c = 2
if "ord_c" not in st.session_state:
    st.session_state.ord_c = 4
if "dsp_c" not in st.session_state:
    st.session_state.dsp_c = 3

def can(a):
    return dept == "ALL" or dept in a

def prod_vol():
    out = []
    for p in st.session_state.products:
        vp = vpp(p["Product"])
        d = {}
        d["Product"] = p["Product"]
        d["Grade"] = p.get("Grade", "S5")
        d["Timber"] = p["Timber"]
        d["Pieces"] = p["Stock (pieces)"]
        d["Volume m3"] = round(p["Stock (pieces)"] * vp, 2)
        d["Price/piece R"] = p["Price per piece R"]
        d["Price/m3 R"] = round(p["Price per piece R"] / vp, 0)
        d["Status"] = p["Status"]
        out.append(d)
    return out

def mach_opts():
    out = []
    for m in st.session_state.machines:
        out.append(m["Code"] + " - " + m["Machine"])
    return out

def kiln_opts():
    out = []
    for m in st.session_state.machines:
        if "Kiln" in m["Machine"]:
            out.append(m["Code"] + " - " + m["Machine"])
    if not out:
        out = ["KLN-01 - Kiln 1", "KLN-02 - Kiln 2"]
    out.append("TYPE NEW KILN...")
    return out

def size_input(label, key, default="38x114x3.6m"):
    L(label)
    ex = sorted(list(set(
        p["Product"] for p in st.session_state.products
    )))
    ch = st.selectbox(
        "", ex + ["TYPE NEW SIZE..."],
        label_visibility="collapsed",
        key=key + "_ch"
    )
    if ch == "TYPE NEW SIZE...":
        v = st.text_input(
            "", value=default,
            label_visibility="collapsed",
            key=key + "_new"
        )
        return v.strip() or default
    return ch

def grade_input(key):
    L("🏷️ GRADE - S7 / S5 / XXXXX")
    return st.selectbox(
        "", GRADES,
        label_visibility="collapsed",
        key=key
    )

def price_of(pn, grade="S5"):
    for p in st.session_state.products:
        if p["Product"] == pn:
            if p.get("Grade") == grade:
                return p["Price per piece R"]
    for p in st.session_state.products:
        if p["Product"] == pn:
            return p["Price per piece R"]
    return 85

def stock_of(pn, grade="S5"):
    for p in st.session_state.products:
        if p["Product"] == pn:
            if p.get("Grade") == grade:
                return p["Stock (pieces)"]
    tot = 0
    for p in st.session_state.products:
        if p["Product"] == pn:
            tot += p["Stock (pieces)"]
    return tot

def kiln_in_of(pn):
    tot = 0
    for k in st.session_state.kiln_logs:
        if k["Product"] == pn:
            if "In Kiln" in k["Status"]:
                tot += k["Pieces In"]
            if "Drying" in k["Status"]:
                tot += k["Pieces In"]
    return tot

def edit_del(lst, prefix, fields):
    if not lst:
        st.info("No records yet.")
        return
    L("✏️ EDIT / DELETE")
    ix = st.number_input(
        "", min_value=0,
        max_value=len(lst) - 1, value=0,
        label_visibility="collapsed",
        key=prefix + "_ix"
    )
    cur = lst[ix]
    st.info("Row " + str(ix) + ": " + str(cur)[:200])
    vals = {}
    cols = st.columns(2)
    for i, item in enumerate(fields):
        lab, f, typ = item
        with cols[i % 2]:
            L(lab + " - Was: " + str(cur.get(f, '')))
            if typ == "number":
                try:
                    dv = float(cur.get(f, 0))
                except:
                    dv = 0
                vals[f] = st.number_input(
                    "", value=dv,
                    label_visibility="collapsed",
                    key=prefix + "_" + f + "_" + str(ix)
                )
            else:
                vals[f] = st.text_input(
                    "", value=str(cur.get(f, '')),
                    label_visibility="collapsed",
                    key=prefix + "_" + f + "_" + str(ix)
                )
    a, b = st.columns(2)
    with a:
        if st.button("✅ SAVE EDIT", key=prefix + "_save"):
            for f, v in vals.items():
                lst[ix][f] = v
            st.success("Edited!")
            st.rerun()
    with b:
        if st.button("🗑️ DELETE", key=prefix + "_del"):
            lst.pop(ix)
            st.success("Deleted!")
            st.rerun()

tabs = []
if can(["ALL"]):
    tabs.append("👑 Admin")
if can(["ALL", "SALES", "FOREMAN", "ASSISTANT"]):
    tabs.append("🧠 Smart Scheduler")
if can(["ALL", "WETMILL", "ASSISTANT", "FOREMAN"]):
    tabs.append("🪵 Wetmill - LIVE")
if can(["ALL", "DRYMILL", "ASSISTANT", "FOREMAN"]):
    tabs.append("🔥 Drymill")
if can(["ALL", "DRYMILL", "ASSISTANT", "DATA"]):
    tabs.append("📦 Stock")
if can(["ALL", "SALES"]):
    tabs.append("💰 Sales")
if can(["ALL", "SALES"]):
    tabs.append("🧾 Invoices")
if can(["ALL", "SALES"]):
    tabs.append("📋 Quotations")
if can(["ALL", "SALES"]):
    tabs.append("👥 Customers")
if can(["ALL", "SALES", "FOREMAN"]):
    tabs.append("🚚 Despatch")
if can(["ALL", "ASSISTANT", "FOREMAN"]):
    tabs.append("🔧 Maintenance")
if can(["ALL", "FOREMAN"]):
    tabs.append("🛠️ Jobcards")
if can(["ALL", "FOREMAN"]):
    tabs.append("👷 Foreman - Today")
if can(["ALL", "FOREMAN"]):
    tabs.append("🏭 Production")
if can(["ALL", "DATA"]):
    tabs.append("🪵 Log Yard")

sel = st.tabs(tabs)
ix = 0

if "👑 Admin" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("👑 Admin")
        st.warning("VAT 15% - Prices Incl VAT")
        st.warning("Grades: S7 / S5 / XXXXX")
        st.info(
            "Flow: Log Yard -> Wetmill -> Kiln "
            "-> Stock (By Grade) -> Despatch"
        )

if "🧠 Smart Scheduler" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("🧠 SMART SCHEDULER")
        demand = {}
        for o in st.session_state.orders:
            if "Waiting" in o["Status"]:
                k = o["Product"]
                demand[k] = demand.get(k, 0) + o["Pieces"]
        for q in st.session_state.quotes:
            if "Waiting" in q["Status"]:
                k = q["Product"]
                demand[k] = demand.get(k, 0) + q["Pieces"]
        if demand:
            rows = []
            for prod, dem in demand.items():
                stk = 0
                for p in st.session_state.products:
                    if p["Product"] == prod:
                        stk += p["Stock (pieces)"]
                kiln = kiln_in_of(prod)
                supply = stk + kiln
                short = max(0, dem - supply)
                d2 = {}
                d2["Size"] = prod
                d2["Demand"] = dem
                d2["Stock"] = stk
                d2["In Kiln"] = kiln
                d2["Supply"] = supply
                d2["SHORTAGE"] = short
                d2["Action"] = "🔴 CUT NOW!" if short > 0 else "🟢 OK"
                rows.append(d2)
            st.dataframe(pd.DataFrame(rows), use_container_width=True)
        else:
            st.success("No demand - All done!")
        st.markdown("### 📋 ALL ORDERS")
        st.dataframe(
            pd.DataFrame(st.session_state.orders),
            use_container_width=True
        )
        st.markdown("### ➕ ADD ORDER")
        with st.form("order_f"):
            L("👤 CUSTOMER")
            ocust = st.text_input(
                "", placeholder="Type customer...",
                label_visibility="collapsed", key="o_cust"
            )
            oprod = size_input(
                "🪵 SIZE WANTED", "o_prod", "38x114x3.6m"
            )
            ograde = grade_input("o_grade")
            L("🔢 PIECES")
            opieces = st.number_input(
                "", min_value=1, value=200,
                label_visibility="collapsed", key="o_pieces"
            )
            L("📅 DUE DATE")
            odue = st.date_input(
                "", value=date.today() + timedelta(days=3),
                label_visibility="collapsed", key="o_due"
            )
            if st.form_submit_button("✅ ADD ORDER!"):
                if ocust:
                    nid = st.session_state.ord_c
                    st.session_state.ord_c += 1
                    nd = {}
                    nd["id"] = nid
                    nd["Date"] = str(date.today())
                    nd["Customer"] = ocust
                    nd["Product"] = oprod
                    nd["Grade"] = ograde
                    nd["Pieces"] = opieces
                    nd["Volume m3"] = vtot(oprod, opieces)
                    nd["Due Date"] = str(odue)
                    nd["Priority"] = "URGENT"
                    nd["Status"] = "Waiting - Not Cut Yet"
                    nd["Created By"] = role
                    st.session_state.orders.append(nd)
                    if ocust not in st.session_state.customers:
                        st.session_state.customers.append(ocust)
                    st.success("Order Added!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("Type customer!")
        edit_del(
            st.session_state.orders, "ord",
            [("Pieces", "Pieces", "number"),
             ("Status", "Status", "text")]
        )

if "🪵 Wetmill - LIVE" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("🪵 Wetmill - LIVE")
        st.dataframe(
            pd.DataFrame(st.session_state.log_intake),
            use_container_width=True
        )
        st.dataframe(
            pd.DataFrame(st.session_state.wetmill_logs),
            use_container_width=True
        )
        with st.form("wet_f"):
            L("🚚 SUPPLIER")
            wsup = st.text_input(
                "", label_visibility="collapsed",
                key="w_sup", placeholder="Supplier"
            )
            wprod = size_input(
                "🪵 SIZE CUT", "w_prod", "38x114x3.6m"
            )
            wgrade = grade_input("w_grade")
            L("🪚 LOGS CUT")
            wlogs = st.number_input(
                "", min_value=1, value=20,
                label_visibility="collapsed", key="w_logs"
            )
            L("🌿 GREEN PIECES OUT")
            wpieces = st.number_input(
                "", min_value=0, value=420,
                label_visibility="collapsed", key="w_pieces"
            )
            L("🗣️ DESCRIPTION")
            wdesc = st.text_area(
                "", label_visibility="collapsed",
                key="w_desc"
            )
            if st.form_submit_button("✅ SAVE CUTTING!"):
                if wdesc:
                    nd = {}
                    nd["Date"] = str(date.today())
                    nd["Supplier"] = wsup
                    nd["Species"] = "Pine"
                    nd["Logs Cut"] = wlogs
                    nd["Log Vol m3"] = round(wlogs * 0.5, 2)
                    nd["Machine"] = "BS-01"
                    nd["Product"] = wprod
                    nd["Grade"] = wgrade
                    nd["Green Pieces Out"] = wpieces
                    nd["Green Vol m3"] = vtot(wprod, wpieces)
                    nd["Recovery %"] = 60
                    nd["To Kiln"] = "Yes"
                    nd["Description"] = wdesc
                    nd["Cut By"] = role
                    st.session_state.wetmill_logs.append(nd)
                    st.success("Saved!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("Write description!")

if "🔥 Drymill" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("🔥 Drymill - Kiln")
        st.dataframe(
            pd.DataFrame(st.session_state.kiln_logs),
            use_container_width=True
        )
        with st.form("kiln_form"):
            kp = size_input(
                "🪵 SIZE IN KILN", "k_prod", "38x114x3.6m"
            )
            kgrade = grade_input("k_grade")
            L("🔢 PIECES IN")
            kpi = st.number_input(
                "", min_value=0, value=800,
                label_visibility="collapsed", key="k_pi"
            )
            L("🔢 PIECES OUT")
            kpo = st.number_input(
                "", min_value=0, value=790,
                label_visibility="collapsed", key="k_po"
            )
            L("🗣️ DESCRIPTION")
            kdesc = st.text_area(
                "", label_visibility="collapsed",
                key="k_desc"
            )
            if st.form_submit_button("✅ SAVE KILN!"):
                if kdesc:
                    nid = st.session_state.kiln_c
                    st.session_state.kiln_c += 1
                    nd = {}
                    nd["id"] = nid
                    nd["Date In"] = str(date.today())
                    nd["Kiln"] = "KLN-01"
                    nd["Product"] = kp
                    nd["Grade"] = kgrade
                    nd["Pieces In"] = kpi
                    nd["Vol In"] = vtot(kp, kpi)
                    nd["Temp"] = "65C"
                    nd["Days"] = 5
                    nd["Date Out"] = str(date.today())
                    nd["Pieces Out"] = kpo
                    nd["Vol Out"] = vtot(kp, kpo)
                    nd["Moisture"] = "12%"
                    nd["Status"] = "Done"
                    nd["Description"] = kdesc
                    nd["Created By"] = role
                    st.session_state.kiln_logs.append(nd)
                    st.success("Saved!")
                    st.rerun()
        st.markdown("### ♻️ Recovery")
        st.dataframe(
            pd.DataFrame(st.session_state.kiln_rec),
            use_container_width=True
        )

if "📦 Stock" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("📦 Stock - By Grade")
        df = pd.DataFrame(prod_vol())
        st.metric(
            "TOTAL STOCK",
            f"{round(df['Volume m3'].sum(), 2)} m3",
            f"{int(df['Pieces'].sum())} pieces"
        )
        gf = st.selectbox(
            "Filter by Grade", ["All Grades"] + GRADES
        )
        if gf == "All Grades":
            dff = df
        else:
            dff = df[df["Grade"] == gf]
        st.dataframe(dff, use_container_width=True)
        c1, c2, c3 = st.columns(3)
        for i, g in enumerate(GRADES):
            tot = 0
            for p in st.session_state.products:
                if p.get("Grade") == g:
                    tot += p["Stock (pieces)"]
            [c1, c2, c3][i].metric(
                "Total " + g, f"{tot} pieces"
            )
        st.markdown("### ➕ ADD PRODUCT - WITH GRADE")
        with st.form("add_prod"):
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                L("🪵 SIZE")
                nm = st.text_input(
                    "", label_visibility="collapsed",
                    key="add_nm"
                )
            with c2:
                L("🏷️ GRADE")
                ng = st.selectbox(
                    "", GRADES,
                    label_visibility="collapsed",
                    key="add_grade"
                )
            with c3:
                L("🔢 STOCK")
                sk = st.number_input(
                    "", min_value=0, value=0,
                    label_visibility="collapsed",
                    key="add_sk"
                )
            with c4:
                L("💰 PRICE Incl VAT")
                pr = st.number_input(
                    "", min_value=0, value=85,
                    label_visibility="collapsed",
                    key="add_pr"
                )
            if st.form_submit_button("✅ ADD PRODUCT!"):
                if nm:
                    exists = False
                    for p in st.session_state.products:
                        if p["Product"] == nm:
                            if p.get("Grade") == ng:
                                exists = True
                    if exists:
                        st.error("Already exists!")
                    else:
                        nd = mk_prod(nm, ng, sk, pr)
                        st.session_state.products.append(nd)
                        st.success("Added!")
                        st.rerun()
                else:
                    st.error("Write SIZE!")
        if st.session_state.products:
            L("✏️ EDIT / DELETE Product")
            pidx = st.number_input(
                "", min_value=0,
                max_value=len(st.session_state.products) - 1,
                value=0, label_visibility="collapsed",
                key="prod_ix"
            )
            curp = st.session_state.products[pidx]
            st.info(
                "Editing: " + curp["Product"]
                + " Grade " + curp.get("Grade", "S5")
            )
            a, b, c, d = st.columns(4)
            with a:
                L("🪵 Size")
                fpn = st.text_input(
                    "", value=curp["Product"],
                    label_visibility="collapsed", key="fpn"
                )
            with b:
                L("🏷️ Grade")
                fgr = st.selectbox(
                    "", GRADES,
                    index=GRADES.index(curp.get("Grade", "S5")),
                    label_visibility="collapsed", key="fgr"
                )
            with c:
                L("🔢 Stock")
                fps = st.number_input(
                    "", min_value=0,
                    value=int(curp["Stock (pieces)"]),
                    label_visibility="collapsed", key="fps"
                )
            with d:
                L("💰 Price")
                fpp = st.number_input(
                    "", min_value=0,
                    value=int(curp["Price per piece R"]),
                    label_visibility="collapsed", key="fpp"
                )
            x, y = st.columns(2)
            with x:
                if st.button("✅ SAVE EDIT", key="save_prod"):
                    curp["Product"] = fpn
                    curp["Grade"] = fgr
                    curp["Stock (pieces)"] = fps
                    curp["Price per piece R"] = fpp
                    curp["Status"] = "In Stock" if fps > 0 else "Out"
                    st.success("Edited!")
                    st.rerun()
            with y:
                if st.button("🗑️ DELETE", key="del_prod"):
                    st.session_state.products.pop(pidx)
                    st.success("Deleted!")
                    st.rerun()

if "💰 Sales" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("💰 Sales - GRADE + VAT")
        dfs = pd.DataFrame(st.session_state.sales_logs)
        st.dataframe(dfs, use_container_width=True)
        with st.form("sale_f"):
            L("👤 CUSTOMER")
            cust = st.selectbox(
                "", st.session_state.customers,
                label_visibility="collapsed",
                key="sale_cust"
            )
            prod = size_input(
                "🪵 SIZE SOLD", "sale_prod", "38x114x3.6m"
            )
            sgrade = grade_input("sale_grade")
            L("🔢 QTY")
            qty = st.number_input(
                "", min_value=1, value=10,
                label_visibility="collapsed",
                key="sale_qty"
            )
            L("💰 PRICE Incl VAT")
            up = st.number_input(
                "", min_value=0,
                value=int(price_of(prod, sgrade)),
                label_visibility="collapsed",
                key="sale_up"
            )
            L("💰 PAYMENT")
            pay = st.selectbox(
                "", ["Cash", "Credit - Owes"],
                label_visibility="collapsed",
                key="sale_pay"
            )
            svol = vtot(prod, qty)
            stot = qty * up
            sub_v, vat_v = calc_vat(stot)
            st.success(
                f"{qty} x {prod} Grade {sgrade} = {svol:.2f} m3"
                f" | Sub R{sub_v:,.2f} + VAT R{vat_v:,.2f}"
                f" = TOTAL R{stot:,}"
            )
            if st.form_submit_button("✅ SALE + INVOICE!"):
                ino = f"INV-{st.session_state.inv_c:03d}"
                st.session_state.inv_c += 1
                new_sale = {}
                new_sale["Date"] = str(date.today())
                new_sale["Customer"] = cust
                new_sale["Product"] = prod
                new_sale["Grade"] = sgrade
                new_sale["Pieces"] = qty
                new_sale["Volume m3"] = svol
                new_sale["Price/piece R"] = up
                new_sale["Subtotal"] = sub_v
                new_sale["VAT"] = vat_v
                new_sale["Total R"] = stot
                new_sale["Payment"] = pay
                new_sale["Sold By"] = role
                st.session_state.sales_logs.append(new_sale)
                new_inv = {}
                new_inv["Invoice No"] = ino
                new_inv["Date"] = str(date.today())
                new_inv["Customer"] = cust
                new_inv["Product"] = prod
                new_inv["Grade"] = sgrade
                new_inv["Pieces"] = qty
                new_inv["Volume m3"] = svol
                new_inv["Price/piece R"] = up
                new_inv["Subtotal"] = sub_v
                new_inv["VAT"] = vat_v
                new_inv["Total R"] = stot
                new_inv["Payment"] = pay
                if pay == "Cash":
                    new_inv["Status"] = "Paid"
                else:
                    new_inv["Status"] = "Unpaid - Owes"
                new_inv["Created By"] = role
                st.session_state.invoices.append(new_inv)
                for p in st.session_state.products:
                    if p["Product"] == prod:
                        if p.get("Grade") == sgrade:
                            p["Stock (pieces)"] -= qty
                st.success("SALE + " + ino + " SAVED!")
                st.balloons()
                st.rerun()

if "🧾 Invoices" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("🧾 Invoices - GRADE + VAT + PDF")
        dfi = pd.DataFrame(st.session_state.invoices)
        st.dataframe(dfi, use_container_width=True)
        st.markdown("### ➕ CREATE INVOICE")
        with st.form("inv_f"):
            L("👤 CUSTOMER")
            icust = st.text_input(
                "", placeholder="Type customer...",
                label_visibility="collapsed", key="inv_cust"
            )
            iprod = size_input(
                "🪵 SIZE", "inv_prod", "38x114x3.6m"
            )
            igrade = grade_input("inv_grade")
            L("🔢 QTY")
            iqty = st.number_input(
                "", min_value=1, value=50,
                label_visibility="collapsed", key="inv_qty"
            )
            L("💰 PRICE Incl VAT")
            iup = st.number_input(
                "", min_value=0,
                value=int(price_of(iprod, igrade)),
                label_visibility="collapsed", key="inv_up"
            )
            L("💰 PAYMENT")
            ipay = st.selectbox(
                "", ["Cash", "Credit - Owes"],
                label_visibility="collapsed", key="inv_pay"
            )
            ivol = vtot(iprod, iqty)
            itot = iqty * iup
            isub, ivat = calc_vat(itot)
            ino_prev = f"INV-{st.session_state.inv_c:03d}"
            st.success(
                f"{ino_prev}: {iqty} x {iprod} Grade {igrade}"
                f" = {ivol:.2f} m3 | Sub R{isub:,.2f}"
                f" + VAT R{ivat:,.2f} = TOTAL R{itot:,}"
            )
            if st.form_submit_button("✅ CREATE INVOICE!"):
                if icust:
                    nd = {}
                    nd["Invoice No"] = ino_prev
                    nd["Date"] = str(date.today())
                    nd["Customer"] = icust
                    nd["Product"] = iprod
                    nd["Grade"] = igrade
                    nd["Pieces"] = iqty
                    nd["Volume m3"] = ivol
                    nd["Price/piece R"] = iup
                    nd["Subtotal"] = isub
                    nd["VAT"] = ivat
                    nd["Total R"] = itot
                    nd["Payment"] = ipay
                    if ipay == "Cash":
                        nd["Status"] = "Paid"
                    else:
                        nd["Status"] = "Unpaid - Owes"
                    nd["Created By"] = role
                    st.session_state.invoices.append(nd)
                    st.session_state.inv_c += 1
                    st.success("Invoice created!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("Type customer!")
        if st.session_state.invoices:
            L("Which Invoice To Print?")
            iix = st.number_input(
                "", min_value=0,
                max_value=len(st.session_state.invoices) - 1,
                value=0, label_visibility="collapsed",
                key="inv_print_ix"
            )
            curi = st.session_state.invoices[iix]
            st.info(
                str(curi['Invoice No']) + " - "
                + str(curi['Customer']) + " - "
                + str(curi['Product']) + " Grade "
                + str(curi.get('Grade', 'S5'))
                + " - R" + str(curi['Total R'])
            )
            st.download_button(
                "📄 Download BEAUTIFUL PDF",
                data=inv_pdf(curi),
                file_name=str(curi['Invoice No']) + ".pdf",
                mime="application/pdf",
                key=f"pdf_inv_{iix}"
            )

if "📋 Quotations" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("📋 Quotations - GRADE + VAT")
        st.dataframe(
            pd.DataFrame(st.session_state.quotes),
            use_container_width=True
        )
        with st.form("qt_f"):
            L("👤 CUSTOMER")
            qcust = st.text_input(
                "", placeholder="Type customer...",
                label_visibility="collapsed", key="q_cust"
            )
            qprod = size_input(
                "🪵 SIZE", "q_prod", "38x114x3.6m"
            )
            qgrade = grade_input("q_grade")
            L("🔢 QTY")
            qqty = st.number_input(
                "", min_value=1, value=100,
                label_visibility="collapsed", key="q_qty"
            )
            L("💰 PRICE Incl VAT")
            qup = st.number_input(
                "", min_value=0,
                value=int(price_of(qprod, qgrade)),
                label_visibility="collapsed", key="q_up"
            )
            L("📅 VALID UNTIL")
            qvalid = st.date_input(
                "", value=date.today(),
                label_visibility="collapsed", key="q_valid"
            )
            qvol = vtot(qprod, qqty)
            qtot = qqty * qup
            qsub, qvat = calc_vat(qtot)
            qno = f"QT-{st.session_state.qt_c:03d}"
            st.success(
                f"{qno}: {qqty} x {qprod} Grade {qgrade}"
                f" = {qvol:.2f} m3 | TOTAL R{qtot:,}"
            )
            if st.form_submit_button("✅ CREATE QUOTE!"):
                if qcust:
                    nd = {}
                    nd["Quote No"] = qno
                    nd["Date"] = str(date.today())
                    nd["Customer"] = qcust
                    nd["Product"] = qprod
                    nd["Grade"] = qgrade
                    nd["Pieces"] = qqty
                    nd["Volume m3"] = qvol
                    nd["Price/piece R"] = qup
                    nd["Subtotal"] = qsub
                    nd["VAT"] = qvat
                    nd["Total R"] = qtot
                    nd["Valid Until"] = str(qvalid)
                    nd["Status"] = "Sent - Waiting"
                    nd["Notes"] = ""
                    nd["Created By"] = role
                    st.session_state.quotes.append(nd)
                    st.session_state.qt_c += 1
                    st.success("Quote created!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("Type customer!")
        if st.session_state.quotes:
            L("Which Quote?")
            qix = st.number_input(
                "", min_value=0,
                max_value=len(st.session_state.quotes) - 1,
                value=0, label_visibility="collapsed",
                key="q_conv_ix"
            )
            curq = st.session_state.quotes[qix]
            a, b = st.columns(2)
            with a:
                st.download_button(
                    "📄 Download Quote PDF",
                    data=quote_pdf(curq),
                    file_name=str(curq['Quote No']) + ".pdf",
                    mime="application/pdf",
                    key=f"pdf_qt_{qix}"
                )
            with b:
                if st.button(
                    "✅ CONVERT TO INVOICE!",
                    key="conv_q"
                ):
                    ino = f"INV-{st.session_state.inv_c:03d}"
                    st.session_state.inv_c += 1
                    nd = {}
                    nd["Invoice No"] = ino
                    nd["Date"] = str(date.today())
                    nd["Customer"] = curq["Customer"]
                    nd["Product"] = curq["Product"]
                    nd["Grade"] = curq.get("Grade", "S5")
                    nd["Pieces"] = curq["Pieces"]
                    nd["Volume m3"] = curq["Volume m3"]
                    nd["Price/piece R"] = curq["Price/piece R"]
                    nd["Subtotal"] = curq.get("Subtotal", 0)
                    nd["VAT"] = curq.get("VAT", 0)
                    nd["Total R"] = curq["Total R"]
                    nd["Payment"] = "Credit - Owes"
                    nd["Status"] = "Unpaid - Owes"
                    nd["Created By"] = role
                    st.session_state.invoices.append(nd)
                    st.session_state.quotes[qix]["Status"] = "Accepted - " + ino
                    st.success("Converted to " + ino + "!")
                    st.balloons()
                    st.rerun()

if "👥 Customers" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("👥 Customers")
        clist = []
        for c in st.session_state.customers:
            dd = {}
            dd["Customer"] = c
            clist.append(dd)
        st.dataframe(pd.DataFrame(clist), use_container_width=True)
        L("👤 NEW CUSTOMER")
        nc2 = st.text_input(
            "", label_visibility="collapsed",
            key="nc2", placeholder="Type customer..."
        )
        if st.button("➕ ADD CUSTOMER", key="add_cust2"):
            if nc2:
                if nc2 not in st.session_state.customers:
                    st.session_state.customers.append(nc2)
                    st.success("Added " + nc2 + "!")
                    st.rerun()
                else:
                    st.warning("Already exists!")

if "🚚 Despatch" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("🚚 Despatch - Trucks Out")
        st.dataframe(
            pd.DataFrame(st.session_state.despatch_logs),
            use_container_width=True
        )
        with st.form("dsp_f"):
            L("👤 CUSTOMER")
            dcust = st.selectbox(
                "", st.session_state.customers,
                label_visibility="collapsed", key="dsp_cust"
            )
            dprod = size_input(
                "🪵 SIZE", "dsp_prod", "38x114x3.6m"
            )
            dgrade = grade_input("dsp_grade")
            L("🔢 PIECES")
            dpieces = st.number_input(
                "", min_value=1, value=200,
                label_visibility="collapsed",
                key="dsp_pieces"
            )
            L("🚚 TRUCK REG")
            dtruck = st.text_input(
                "", placeholder="e.g JXY 123 MP",
                label_visibility="collapsed", key="dsp_truck"
            )
            L("👨 DRIVER")
            ddriver = st.text_input(
                "", placeholder="Driver name",
                label_visibility="collapsed", key="dsp_driver"
            )
            if st.form_submit_button("✅ CREATE DESPATCH!"):
                if dtruck and ddriver:
                    dno = f"DSP-{st.session_state.dsp_c:03d}"
                    st.session_state.dsp_c += 1
                    nd = {}
                    nd["Despatch No"] = dno
                    nd["Date"] = str(date.today())
                    nd["Customer"] = dcust
                    nd["Order No"] = "-"
                    nd["Product"] = dprod
                    nd["Grade"] = dgrade
                    nd["Pieces"] = dpieces
                    nd["Volume m3"] = vtot(dprod, dpieces)
                    nd["Total R"] = dpieces * price_of(dprod, dgrade)
                    nd["Truck Reg"] = dtruck
                    nd["Driver"] = ddriver
                    nd["Driver Phone"] = ""
                    nd["Loaded By"] = role
                    nd["Status"] = "On Truck"
                    nd["Notes"] = ""
                    nd["Created By"] = role
                    st.session_state.despatch_logs.append(nd)
                    st.success("Despatch " + dno + " created!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("Fill Truck + Driver!")
        if st.session_state.despatch_logs:
            L("Which Despatch To Print?")
            dix = st.number_input(
                "", min_value=0,
                max_value=len(st.session_state.despatch_logs) - 1,
                value=0, label_visibility="collapsed",
                key="dsp_ix"
            )
            curd = st.session_state.despatch_logs[dix]
            st.download_button(
                "📄 Download Despatch PDF",
                data=desp_pdf(curd),
                file_name=str(curd['Despatch No']) + ".pdf",
                mime="application/pdf",
                key=f"pdf_dsp_{dix}"
            )

if "🔧 Maintenance" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("🔧 Maintenance")
        st.dataframe(
            pd.DataFrame(st.session_state.machines),
            use_container_width=True
        )
        st.dataframe(
            pd.DataFrame(st.session_state.maint_logs),
            use_container_width=True
        )
        with st.form("maint_f"):
            L("🔧 MACHINE")
            mm = st.selectbox(
                "", mach_opts(),
                label_visibility="collapsed", key="maint_mach"
            )
            L("🗣️ WHAT WAS DONE?")
            mw = st.text_input(
                "", label_visibility="collapsed",
                key="maint_what"
            )
            L("💰 COST R")
            mc = st.number_input(
                "", min_value=0, value=850,
                label_visibility="collapsed", key="maint_cost"
            )
            if st.form_submit_button("✅ SAVE!"):
                if mw:
                    nd = {}
                    nd["Date"] = str(date.today())
                    nd["Machine"] = mm
                    nd["What Was Done"] = mw
                    nd["Description"] = mw
                    nd["Cost R"] = mc
                    nd["Logged By"] = role
                    nd["Status After"] = "Good"
                    st.session_state.maint_logs.append(nd)
                    st.success("Saved!")
                    st.rerun()

if "🛠️ Jobcards" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("🛠️ Jobcards")
        st.dataframe(
            pd.DataFrame(st.session_state.jobcards),
            use_container_width=True
        )
        with st.form("jc_f"):
            L("🔧 MACHINE")
            jm = st.selectbox(
                "", mach_opts(),
                label_visibility="collapsed", key="jc_mach"
            )
            L("📌 TITLE")
            jt = st.text_input(
                "", label_visibility="collapsed",
                key="jc_title"
            )
            if st.form_submit_button("✅ CREATE!"):
                if jt:
                    nid = st.session_state.jc_c
                    st.session_state.jc_c += 1
                    nd = {}
                    nd["id"] = nid
                    nd["Date"] = str(date.today())
                    nd["Requested By"] = role
                    nd["Machine"] = jm
                    nd["Priority"] = "High"
                    nd["Title"] = jt
                    nd["Description"] = jt
                    nd["Status"] = "OPEN"
                    nd["Assigned To"] = "Maintenance"
                    nd["Done Date"] = ""
                    st.session_state.jobcards.append(nd)
                    st.success("Created!")
                    st.rerun()

if "👷 Foreman - Today" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("👷 Foreman - Today")
        st.dataframe(
            pd.DataFrame(st.session_state.schedule),
            use_container_width=True
        )
        if st.button("✅ Report Day Done"):
            st.success("Day reported!")

if "🏭 Production" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("🏭 Production - Schedule")
        st.dataframe(
            pd.DataFrame(st.session_state.schedule),
            use_container_width=True
        )
        with st.form("sched_f"):
            L("👷 WORKER")
            sw = st.text_input(
                "", value="Sipho",
                label_visibility="collapsed",
                key="sched_worker"
            )
            L("🔧 MACHINE")
            sm = st.selectbox(
                "", mach_opts(),
                label_visibility="collapsed",
                key="sched_mach"
            )
            L("📋 TASK")
            stask = st.text_input(
                "", label_visibility="collapsed",
                key="sched_task"
            )
            if st.form_submit_button("✅ ADD!"):
                if stask:
                    nd = {}
                    nd["Date"] = str(date.today())
                    nd["Worker"] = sw
                    nd["Shift"] = "Morning"
                    nd["Machine"] = sm
                    nd["Task"] = stask
                    nd["Target Vol m3"] = 6.24
                    nd["Description"] = stask
                    st.session_state.schedule.append(nd)
                    st.success("Scheduled!")
                    st.rerun()

if "🪵 Log Yard" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("🪵 Log Yard")
        st.dataframe(
            pd.DataFrame(st.session_state.log_intake),
            use_container_width=True
        )
        with st.form("log_f"):
            L("🚚 SUPPLIER")
            lsup = st.text_input(
                "", label_visibility="collapsed",
                key="log_sup"
            )
            L("🪵 NO. LOGS")
            lno = st.number_input(
                "", min_value=1, value=25,
                label_visibility="collapsed",
                key="log_no"
            )
            L("📏 LENGTH m")
            llen = st.number_input(
                "", min_value=1.0, value=6.0,
                step=0.1, label_visibility="collapsed",
                key="log_len"
            )
            L("📐 DIAMETER cm")
            ldia = st.number_input(
                "", min_value=10, value=32,
                label_visibility="collapsed",
                key="log_dia"
            )
            vol1 = round(
                math.pi * ((ldia / 100 / 2) ** 2) * llen,
                4
            )
            totv = round(vol1 * lno, 2)
            st.success(
                f"1 log = {vol1:.4f} m3 | "
                f"{lno} logs = {totv:.2f} m3"
            )
            L("🗣️ DESCRIPTION")
            ldesc = st.text_area(
                "", label_visibility="collapsed",
                key="log_desc"
            )
            if st.form_submit_button("✅ SAVE LOGS!"):
                if lsup and ldesc:
                    nd = {}
                    nd["Date"] = str(date.today())
                    nd["Supplier"] = lsup
                    nd["Species"] = "Pine"
                    nd["No. Logs"] = lno
                    nd["Length m"] = llen
                    nd["Avg Diameter cm"] = ldia
                    nd["Vol per Log m3"] = vol1
                    nd["Total Vol m3"] = totv
                    nd["Description"] = ldesc
                    nd["Collected By"] = role
                    st.session_state.log_intake.append(nd)
                    st.success("Saved! Wetmill sees LIVE!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("Fill Supplier + Desc!")

st.markdown(
    "<p style='color:white;text-align:center'>"
    "MillPro SA © 2026 - Grades S7 / S5 / XXXXX - VAT 15%"
    "</p>",
    unsafe_allow_html=True
)
