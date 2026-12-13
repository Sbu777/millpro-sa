import streamlit as st
import pandas as pd
import io
from datetime import datetime, date
from supabase import create_client

# Put these in Streamlit Secrets - NEVER in code!
SUPABASE_URL = st.secrets.get("SUPABASE_URL", "")
SUPABASE_KEY = st.secrets.get("SUPABASE_KEY", "")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def load_products():
    res = supabase.table("products").select("*").execute()
    return res.data

def save_product(p):
    supabase.table("products").insert(p).execute()

st.set_page_config(page_title="MillPro SA - From Log To Money", layout="wide")

# --- BROWN WOOD THEME ---
st.markdown("""
<style>
.stApp { background-color: #3E2723; }
h1,h2,h3 { color: #FFD54F !important; }
div[data-testid="stMetric"] { background-color: #FFF8E1; border-radius: 10px; padding: 10px; }
div[data-testid="stExpander"] { background-color: #FFF8E1; border-radius: 10px; }
.stButton>button { background-color: #8D6E63; color: white; border-radius: 10px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- GRADES ---
GRADES = ["S7", "S5", "XXXXX"]
GRADE_DESC = {"S7": "S7 - Structural Strong", "S5": "S5 - Structural Standard", "XXXXX": "XXXXX - Utility / Non-Structural"}

# --- VAT ---
VAT_RATE = 0.15

# --- COMPANY DETAILS FOR INVOICE / PDF ---
MILL_NAME = "MillPro SA - Bushbuckridge Timber"
MILL_ADDRESS = "Main Road, Mkhondo, Mpumalanga, 0853"
MILL_PHONE = "082 000 0000"
MILL_EMAIL = "Sbuagri777@gmail.com"
MILL_VAT_NO = "VAT No: 4000000000"
BANK_DETAILS = "Bank: Capitec | Acc Name: MillPro SA | Acc No: 1234567890 | Branch: 470010"

# --- USERS ---
USERS = {
    "millmanager": {"pass": "Mill@2026!", "role": "Mill Manager", "dept": "ALL"},
    "wetmill": {"pass": "wet123", "role": "Wetmill Manager", "dept": "WETMILL"},
    "drymill": {"pass": "dry123", "role": "Drymill Manager", "dept": "DRYMILL"},
    "assistant": {"pass": "assist123", "role": "Assistant Manager", "dept": "ASSISTANT"},
    "foreman": {"pass": "fore123", "role": "Foreman", "dept": "FOREMAN"},
}

if "user" not in st.session_state:
    st.session_state.user = None

if not st.session_state.user:
    st.markdown("<h1 style='text-align:center'>🪵 MillPro SA</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:white'>From Log To Money - Know Your Mill</p>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.button("LOGIN", use_container_width=True):
            if u in USERS and USERS[u]["pass"] == p:
                st.session_state.user = u
                st.rerun()
            else:
                st.error("Wrong username or password!")
        st.info("Test: millmanager / Mill@2026! | wetmill / wet123 | drymill / dry123 | assistant / assist123 | foreman / fore123")
    st.stop()

user = st.session_state.user
role = USERS[user]["role"]
dept = USERS[user]["dept"]

c1, c2 = st.columns([4,1])
with c1:
    st.markdown(f"### 🪵 MillPro SA | {role} - {user}")
with c2:
    if st.button("Logout"):
        st.session_state.user = None
        st.rerun()

# --- DATA ---
if "products" not in st.session_state:
    st.session_state.products = [
        {"Product": "38x114x3.6m", "Grade": "S7", "Timber": "Pine", "Stock": 400, "Price": 95, "Status": "✅ In Stock"},
        {"Product": "38x114x3.6m", "Grade": "S5", "Timber": "Pine", "Stock": 800, "Price": 85, "Status": "✅ In Stock"},
        {"Product": "38x114x3.6m", "Grade": "XXXXX", "Timber": "Pine", "Stock": 300, "Price": 45, "Status": "✅ In Stock"},
        {"Product": "50x76x3.6m", "Grade": "S7", "Timber": "Pine", "Stock": 300, "Price": 75, "Status": "✅ In Stock"},
        {"Product": "50x76x3.6m", "Grade": "S5", "Timber": "Pine", "Stock": 500, "Price": 65, "Status": "✅ In Stock"},
        {"Product": "50x76x3.6m", "Grade": "XXXXX", "Timber": "Pine", "Stock": 200, "Price": 35, "Status": "✅ In Stock"},
        {"Product": "76x76x3.0m", "Grade": "S5", "Timber": "Gum", "Stock": 150, "Price": 120, "Status": "⚠️ Low"},
        {"Product": "76x76x3.0m", "Grade": "XXXXX", "Timber": "Gum", "Stock": 80, "Price": 60, "Status": "⚠️ Low"},
    ]
if "machines" not in st.session_state:
    st.session_state.machines = [
        {"Machine": "Band Saw 1", "Status": "🟢 Good", "Last Service": "5 days ago", "Next Due": "25 days", "Cost": 850},
        {"Machine": "Band Saw 2", "Status": "🟡 Blade Dull", "Last Service": "12 days ago", "Next Due": "2 days", "Cost": 850},
        {"Machine": "Edger", "Status": "🟢 Good", "Last Service": "3 days ago", "Next Due": "27 days", "Cost": 400},
        {"Machine": "Planer", "Status": "🔴 Broken", "Last Service": "20 days ago", "Next Due": "OVERDUE", "Cost": 2400},
        {"Machine": "Kiln 1", "Status": "🟢 Drying", "Last Service": "10 days ago", "Next Due": "20 days", "Cost": 0},
        {"Machine": "Forklift", "Status": "🟢 Good", "Last Service": "7 days ago", "Next Due": "23 days", "Cost": 1200},
    ]
if "sales" not in st.session_state:
    st.session_state.sales = [
        {"Invoice": "INV-001", "Customer": "Mkhuhlu Hardware", "Product": "38x114x3.6m", "Grade": "S5", "Qty": 200, "Price": 85, "Subtotal": 14782.61, "VAT": 2217.39, "Total": 17000, "Payment": "Credit - Owes", "Date": "2026-12-12"},
        {"Invoice": "INV-002", "Customer": "Sabie Builders", "Product": "38x114x3.6m", "Grade": "S7", "Qty": 50, "Price": 95, "Subtotal": 4130.43, "VAT": 619.57, "Total": 4750, "Payment": "Cash", "Date": "2026-12-12"},
    ]
if "last_invoice" not in st.session_state:
    st.session_state.last_invoice = None

def get_status(stock):
    return "✅ In Stock" if stock > 50 else ("⚠️ Low" if stock > 0 else "❌ Out")

def can_see(allowed):
    return dept == "ALL" or dept in allowed

def calc_vat(total_incl):
    # Prices in MillPro are VAT INCLUSIVE - breakdown for invoice
    subtotal = round(total_incl / (1 + VAT_RATE), 2)
    vat = round(total_incl - subtotal, 2)
    return subtotal, vat

# --- PDF INVOICE GENERATOR - BEAUTIFUL + LOGO + VAT ---
def make_invoice_pdf(inv):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import mm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
    except:
        return None

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=15*mm, bottomMargin=15*mm, leftMargin=15*mm, rightMargin=15*mm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title2', parent=styles['Title'], fontSize=22, textColor=colors.HexColor('#3E2723'), alignment=TA_LEFT, spaceAfter=2)
    small = ParagraphStyle('Small', parent=styles['Normal'], fontSize=9, textColor=colors.HexColor('#5D4037'), leading=12)
    small_r = ParagraphStyle('SmallR', parent=small, alignment=TA_RIGHT)
    h_style = ParagraphStyle('H', parent=styles['Heading2'], fontSize=13, textColor=colors.HexColor('#FF8F00'), spaceBefore=8, spaceAfter=6)
    cell = ParagraphStyle('Cell', parent=styles['Normal'], fontSize=10, leading=13)
    cell_r = ParagraphStyle('CellR', parent=cell, alignment=TA_RIGHT)
    cell_c = ParagraphStyle('CellC', parent=cell, alignment=TA_CENTER)
    total_style = ParagraphStyle('Total', parent=styles['Normal'], fontSize=14, textColor=colors.HexColor('#3E2723'), alignment=TA_RIGHT)

    story = []
    # HEADER WITH LOGO
    header_data = []
    try:
        logo = Image("millpro_logo.png", width=55*mm, height=22*mm)
        logo.hAlign = 'LEFT'
        left = logo
    except:
        left = Paragraph("🪵 <b>MillPro SA</b>", title_style)
    right_text = f"<b>{MILL_NAME}</b><br/>{MILL_ADDRESS}<br/>Tel: {MILL_PHONE} | {MILL_EMAIL}<br/>{MILL_VAT_NO}"
    header_data.append([left, Paragraph(right_text, small_r)])
    ht = Table(header_data, colWidths=[65*mm, 115*mm])
    ht.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'MIDDLE'), ('BOTTOMPADDING', (0,0), (-1,-1), 6)]))
    story.append(ht)
    story.append(Table([['']], colWidths=[180*mm], style=TableStyle([('LINEBELOW', (0,0), (-1,-1), 2, colors.HexColor('#FFD54F'))])))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph("TAX INVOICE", ParagraphStyle('Inv', parent=title_style, fontSize=20, textColor=colors.HexColor('#FF8F00'))))
    story.append(Spacer(1, 2*mm))

    info = [
        [Paragraph(f"<b>Invoice No:</b> {inv['Invoice']}", small), Paragraph(f"<b>Date:</b> {inv['Date']}", small_r)],
        [Paragraph(f"<b>Customer:</b> {inv['Customer']}", small), Paragraph(f"<b>Payment:</b> {inv['Payment']}", small_r)],
        [Paragraph(f"<b>Sold By:</b> MillPro SA - {user}", small), Paragraph(f"<b>Grade System:</b> S7 / S5 / XXXXX", small_r)],
    ]
    it = Table(info, colWidths=[90*mm, 90*mm])
    it.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#FFF8E1')), ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#8D6E63')), ('INNERGRID', (0,0), (-1,-1), 0.25, colors.HexColor('#D7CCC8')), ('TOPPADDING', (0,0), (-1,-1), 5), ('BOTTOMPADDING', (0,0), (-1,-1), 5), ('LEFTPADDING', (0,0), (-1,-1), 8)]))
    story.append(it)
    story.append(Paragraph("Items", h_style))

    data = [[Paragraph("<b>Product</b>", cell_c), Paragraph("<b>Grade</b>", cell_c), Paragraph("<b>Qty</b>", cell_c), Paragraph("<b>Price Each (Incl VAT)</b>", cell_c), Paragraph("<b>Total (Incl VAT)</b>", cell_c)]]
    data.append([Paragraph(inv['Product'], cell), Paragraph(inv['Grade'], cell_c), Paragraph(str(inv['Qty']), cell_c), Paragraph(f"R {inv['Price']:,.2f}", cell_r), Paragraph(f"R {inv['Total']:,.2f}", cell_r)])
    t = Table(data, colWidths=[50*mm, 25*mm, 20*mm, 42*mm, 43*mm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#3E2723')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('BACKGROUND', (0,1), (-1,-1), colors.white),
        ('BOX', (0,0), (-1,-1), 0.8, colors.HexColor('#3E2723')),
        ('INNERGRID', (0,0), (-1,-1), 0.4, colors.HexColor('#D7CCC8')),
        ('TOPPADDING', (0,0), (-1,-1), 7), ('BOTTOMPADDING', (0,0), (-1,-1), 7),
        ('LEFTPADDING', (0,0), (-1,-1), 6), ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 4*mm))

    # VAT BREAKDOWN
    sub = inv.get('Subtotal', calc_vat(inv['Total'])[0])
    vat = inv.get('VAT', calc_vat(inv['Total'])[1])
    totals = [
        [Paragraph("Subtotal (Excl VAT)", cell_r), Paragraph(f"R {sub:,.2f}", cell_r)],
        [Paragraph("VAT (15%)", cell_r), Paragraph(f"R {vat:,.2f}", cell_r)],
        [Paragraph("<b>TOTAL DUE (Incl VAT)</b>", total_style), Paragraph(f"<b>R {inv['Total']:,.2f}</b>", total_style)],
    ]
    tt = Table(totals, colWidths=[120*mm, 60*mm])
    tt.setStyle(TableStyle([('LINEABOVE', (0,2), (-1,2), 1.5, colors.HexColor('#3E2723')), ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 4), ('BACKGROUND', (0,2), (-1,2), colors.HexColor('#FFF8E1'))]))
    story.append(tt)
    story.append(Spacer(1, 6*mm))
    story.append(Paragraph(f"<b>Bank Details:</b> {BANK_DETAILS}", small))
    story.append(Paragraph("<b>Grade Note:</b> S7 = Strong Structural | S5 = Standard Structural | XXXXX = Utility / Non-Structural - Not for building!", small))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph("Thank you for your business! - MillPro SA - From Log To Money 🪵", ParagraphStyle('Thanks', parent=small, alignment=TA_CENTER, textColor=colors.HexColor('#FF8F00'), fontSize=11)))
    story.append(Paragraph("MillPro SA © 2026 | This invoice was generated automatically by MillPro SA", ParagraphStyle('Foot', parent=small, alignment=TA_CENTER, fontSize=8)))
    doc.build(story)
    buf.seek(0)
    return buf.getvalue()

# --- TABS ---
tabs = []
if can_see(["ALL","WETMILL","ASSISTANT","FOREMAN"]):
    tabs.append("🪵 Wetmill")
if can_see(["ALL","DRYMILL","ASSISTANT"]):
    tabs.append("🔥 Drymill")
if can_see(["ALL","DRYMILL","ASSISTANT"]):
    tabs.append("📦 Products & Stock")
if can_see(["ALL"]):
    tabs.append("💰 Sales & Customers")
if can_see(["ALL","ASSISTANT","FOREMAN"]):
    tabs.append("🔧 Maintenance")
if can_see(["ALL","FOREMAN"]):
    tabs.append("👷 Foreman - Today")

selected = st.tabs(tabs)
idx = 0

# WETMILL
if "🪵 Wetmill" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Wetmill - Logs To Green Planks")
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Logs In Today", "45 Logs")
        m2.metric("Logs Cut", "38 Logs")
        m3.metric("Green Planks 38x114", "520")
        m4.metric("Workers Present", "8 / 10")
        st.write("**Today's Cutting Target:** Cut 100x 38x114 from Pine logs")
        st.dataframe(pd.DataFrame([{"Log Batch":"SAB-001","Supplier":"Sabie Timber","Logs":25,"Species":"Pine"},{"Log Batch":"GRS-002","Supplier":"Graskop Logs","Logs":20,"Species":"Pine"}]), use_container_width=True)

# DRYMILL
if "🔥 Drymill" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Drymill - Kiln To Dry Stock")
        m1,m2,m3 = st.columns(3)
        m1.metric("Kiln 1", "65°C - 38x114 - 2 days left")
        m2.metric("Kiln 2", "Empty - Ready to load")
        m3.metric("Planed Today", "300 planks")
        st.dataframe(pd.DataFrame([{"Kiln":"Kiln 1","Product":"38x114","Temp":"65°C","Days Left":2},{"Kiln":"Kiln 2","Product":"-","Temp":"-","Days Left":0}]), use_container_width=True)

# PRODUCTS - WITH GRADE
if "📦 Products & Stock" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Products - Stock By Size + GRADE (S7 / S5 / XXXXX)")
        gf = st.selectbox("Filter by Grade", ["All Grades"] + GRADES)
        df = pd.DataFrame(st.session_state.products)
        if gf != "All Grades":
            df = df[df["Grade"] == gf]
        st.dataframe(df, use_container_width=True)
        c1,c2,c3 = st.columns(3)
        for i,g in enumerate(GRADES):
            tot = sum(p["Stock"] for p in st.session_state.products if p["Grade"]==g)
            [c1,c2,c3][i].metric(f"Total {g} Stock", f"{tot} planks")

        st.markdown("### ➕ Add Extra Product - WITH GRADE")
        with st.form("add_prod"):
            c1,c2,c3,c4,c5 = st.columns(5)
            name = c1.text_input("Size e.g 38x114x3.6m")
            grade = c2.selectbox("Grade", GRADES, help="S7 Strong, S5 Standard, XXXXX Utility")
            timber = c3.selectbox("Timber", ["Pine","Gum","Eucalyptus"])
            stock = c4.number_input("Stock", min_value=0, value=0)
            price = c5.number_input("Price R (Incl VAT)", min_value=0, value=85)
            if st.form_submit_button("Add Product"):
                if name:
                    exists = any(p["Product"]==name and p["Grade"]==grade for p in st.session_state.products)
                    if exists:
                        st.error(f"Already exists: {name} - {grade}! Edit it below instead.")
                    else:
                        st.session_state.products.append({"Product":name,"Grade":grade,"Timber":timber,"Stock":stock,"Price":price,"Status":get_status(stock)})
                        st.success(f"Added {name} - Grade {grade}!")
                        st.rerun()

        st.markdown("### ✏️ Edit Product Price / Stock / Grade")
        prod_labels = [f"{p['Product']} | Grade {p['Grade']} | R{p['Price']} Incl VAT | Stock {p['Stock']}" for p in st.session_state.products]
        sel_label = st.selectbox("Choose Product to Edit", prod_labels)
        sel_idx = prod_labels.index(sel_label)
        p_obj = st.session_state.products[sel_idx]
        nc1,nc2,nc3 = st.columns(3)
        new_price = nc1.number_input("New Price R (Incl VAT)", value=p_obj["Price"])
        new_stock = nc2.number_input("New Stock", value=p_obj["Stock"])
        new_grade = nc3.selectbox("Grade", GRADES, index=GRADES.index(p_obj["Grade"]))
        if st.button("Save Edit"):
            p_obj["Price"]=new_price; p_obj["Stock"]=new_stock; p_obj["Grade"]=new_grade
            p_obj["Status"]=get_status(new_stock)
            st.success(f"Updated {p_obj['Product']} - Grade {new_grade}!")
            st.rerun()

# SALES - WITH GRADE + VAT + IMMEDIATE INVOICE + PDF
if "💰 Sales & Customers" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Sales - Sell By Size + GRADE - Immediate Invoice + VAT!")
        m1,m2,m3 = st.columns(3)
        m1.metric("Sales Total (Incl VAT)", f"R{sum(s['Total'] for s in st.session_state.sales):,}")
        owing = sum(s["Total"] for s in st.session_state.sales if "Owes" in s["Payment"])
        m2.metric("Owing Total", f"R{owing:,}")
        m3.metric("Best Seller", "38x114 S5")
        st.dataframe(pd.DataFrame(st.session_state.sales), use_container_width=True)

        st.markdown("### 🛒 New Sale - MUST PICK GRADE!")
        with st.form("sale"):
            c1,c2,c3,c4 = st.columns(4)
            cust = c1.selectbox("Customer", ["Mkhuhlu Hardware","Sabie Builders","Walk-in","Bushbuckridge Builder"])
            sizes = sorted(list(set(p["Product"] for p in st.session_state.products)))
            prod = c2.selectbox("Product Size", sizes)
            grade = c3.selectbox("Grade *", GRADES, help="S7 Strong / S5 Standard / XXXXX Utility")
            qty = c4.number_input("Qty", min_value=1, value=10)
            match = [p for p in st.session_state.products if p["Product"]==prod and p["Grade"]==grade]
            if match:
                unit_price = match[0]["Price"]
                avail = match[0]["Stock"]
                total_incl = unit_price * qty
                sub_v, vat_v = calc_vat(total_incl)
                st.info(f"Price for {prod} Grade {grade}: R{unit_price} Incl VAT each | Available: {avail} planks | Subtotal Excl VAT: R{sub_v:,.2f} + VAT 15%: R{vat_v:,.2f} = TOTAL: R{total_incl:,}")
            else:
                unit_price = 0
                st.warning(f"No stock record for {prod} Grade {grade} - Add it in Products first!")
            pay = st.selectbox("Payment", ["Cash","Credit - Owes"])
            if st.form_submit_button("💰 SELL & GENERATE INVOICE"):
                if not match:
                    st.error("Cannot sell - No product for that Grade! Add it first.")
                elif match[0]["Stock"] < qty:
                    st.error(f"Not enough stock! Only {match[0]['Stock']} left for {prod} Grade {grade}")
                else:
                    match[0]["Stock"] -= qty
                    match[0]["Status"] = get_status(match[0]["Stock"])
                    inv_no = f"INV-{len(st.session_state.sales)+1:03d}"
                    total = unit_price * qty
                    sub_v, vat_v = calc_vat(total)
                    new_inv = {"Invoice": inv_no, "Customer": cust, "Product": prod, "Grade": grade, "Qty": qty, "Price": unit_price, "Subtotal": sub_v, "VAT": vat_v, "Total": total, "Payment": pay, "Date": str(date.today())}
                    st.session_state.sales.append(new_inv)
                    st.session_state.last_invoice = new_inv
                    st.success(f"Sold {qty}x {prod} Grade {grade} to {cust} - TOTAL Incl VAT R{total:,} - Invoice {inv_no}!")
                    st.rerun()

        if st.session_state.last_invoice:
            inv = st.session_state.last_invoice
            st.markdown("---")
            st.markdown(f"### 🧾 IMMEDIATE INVOICE - {inv['Invoice']}")
            st.markdown(f"**Customer:** {inv['Customer']} | **Product:** {inv['Product']} | **Grade:** {inv['Grade']} ({GRADE_DESC.get(inv['Grade'],'')}) | **Qty:** {inv['Qty']} | **Price Incl VAT:** R{inv['Price']}")
            st.markdown(f"**Subtotal Excl VAT:** R{inv['Subtotal']:,.2f} | **VAT 15%:** R{inv['VAT']:,.2f} | **TOTAL DUE Incl VAT:** R{inv['Total']:,.2f} | **Payment:** {inv['Payment']} | **Date:** {inv['Date']}")
            pdf_bytes = make_invoice_pdf(inv)
            if pdf_bytes:
                st.download_button(f"📄 Download PDF Invoice {inv['Invoice']} - With Logo + VAT", data=pdf_bytes, file_name=f"{inv['Invoice']}_{inv['Customer']}.pdf", mime="application/pdf", use_container_width=True)
            else:
                st.warning("Install reportlab to enable PDF: pip install reportlab")
            if st.button("Clear Invoice View"):
                st.session_state.last_invoice = None
                st.rerun()

        st.markdown("### 📄 Re-print Old Invoice")
        if st.session_state.sales:
            inv_labels = [f"{s['Invoice']} - {s['Customer']} - {s['Product']} {s['Grade']} - R{s['Total']} Incl VAT" for s in st.session_state.sales]
            sel_inv_label = st.selectbox("Choose Invoice to Re-print", inv_labels)
            sel_inv = st.session_state.sales[inv_labels.index(sel_inv_label)]
            pdf2 = make_invoice_pdf(sel_inv)
            if pdf2:
                st.download_button(f"📄 Download {sel_inv['Invoice']} PDF", data=pdf2, file_name=f"{sel_inv['Invoice']}.pdf", mime="application/pdf")

# MAINTENANCE
if "🔧 Maintenance" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Maintenance Dashboard")
        m1,m2,m3 = st.columns(3)
        m1.metric("Machines Good", "4 / 6")
        m2.metric("Due Soon", "1 - Band Saw 2")
        m3.metric("Broken", "1 - Planer")
        st.dataframe(pd.DataFrame(st.session_state.machines), use_container_width=True)
        st.markdown("### ➕ Log Maintenance")
        with st.form("maint"):
            c1,c2,c3 = st.columns(3)
            mach = c1.selectbox("Machine", [m["Machine"] for m in st.session_state.machines])
            what = c2.text_input("What was done? e.g Changed blade")
            cost = c3.number_input("Cost R", min_value=0, value=850)
            if st.form_submit_button("Save Maintenance"):
                st.success(f"Logged: {mach} - {what} - R{cost}")
                st.rerun()

# FOREMAN
if "👷 Foreman - Today" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Foreman - Today's Work")
        m1,m2,m3 = st.columns(3)
        m1.metric("Target Today", "400 planks 38x114")
        m2.metric("Done So Far", "280 planks")
        m3.metric("Workers", "12 Present / 2 Absent")
        st.write("**Workers:** 12 present, 2 absent - Sipho, Thabo absent")
        st.write("**Machines:** Band Saw 1 Working, Band Saw 2 Blade Dull, Planer Broken - Call Mechanic")
        if st.button("✅ Report Day Done"):
            st.success("Day reported to Mill Manager!")

st.markdown("<p style='color:white;text-align:center'>MillPro SA © 2026 - From Log To Money</p>", unsafe_allow_html=True)
