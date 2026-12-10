import streamlit as st
import pandas as pd
from fpdf import FPDF
import re, math, random
from datetime import date

st.set_page_config(page_title="MillPro SA - From Log To Money", layout="wide")

st.markdown("""
<style>
.stApp { background-color: #3E2723; }
h1,h2,h3 { color: #FFD54F !important; }
label { color: #FFD54F !important; font-weight: bold !important; font-size: 18px !important; opacity: 1 !important; }
div[data-testid="stWidgetLabel"] p { color: #FFD54F !important; font-weight: bold !important; font-size: 18px !important; }
div[data-testid="stMetric"] { background-color: #FFF8E1; border-radius: 10px; padding: 10px; }
.stButton>button { background-color: #8D6E63; color: white; border-radius: 10px; font-weight: bold; }
input, select, textarea { color: black !important; background-color: white !important; }
</style>
""", unsafe_allow_html=True)

def L(txt):
    st.markdown(f"<p style='color:#FFD54F; font-weight:bold; font-size:18px; margin-bottom:2px; margin-top:10px;'>{txt}</p>", unsafe_allow_html=True)

USERS = {
    "millmanager": {"pass": "Mill@2026!", "role": "Mill Manager", "dept": "ALL"},
    "wetmill": {"pass": "wet123", "role": "Wetmill Manager", "dept": "WETMILL"},
    "drymill": {"pass": "dry123", "role": "Drymill Manager", "dept": "DRYMILL"},
    "assistant": {"pass": "assist123", "role": "Assistant Manager", "dept": "ASSISTANT"},
    "foreman": {"pass": "fore123", "role": "Foreman", "dept": "FOREMAN"},
    "maintenance": {"pass": "maint123", "role": "Maintenance Manager", "dept": "MAINTENANCE"},
    "yard": {"pass": "yard123", "role": "Log Yard Collector", "dept": "DATA"},
    "data": {"pass": "data123", "role": "Log Yard Collector", "dept": "DATA"},
    "sales": {"pass": "sales123", "role": "Sales Manager", "dept": "SALES"},
    "salemanager": {"pass": "sales123", "role": "Sales Manager", "dept": "SALES"},
}

def vol_per_piece(product_name):
    try:
        s = product_name.replace("m","").replace(" ","")
        parts = s.split("x")
        t = float(parts[0]); w = float(parts[1]); l = float(parts[2])
        return (t/1000)*(w/1000)*l
    except:
        return 0.0156
def vol_total(product_name, qty):
    return round(vol_per_piece(product_name) * qty, 2)
def log_vol_m3(diameter_cm, length_m):
    d_m = diameter_cm / 100
    return round(math.pi * (d_m/2)**2 * length_m, 4)

if "user" not in st.session_state:
    st.session_state.user = None
if not st.session_state.user:
    st.markdown("<h1 style='text-align:center'>🪵 MillPro SA</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:white'>From Log To Money - We Count In CUBES (m3)</p>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        L("👤 USERNAME")
        u = st.text_input("", label_visibility="collapsed", key="login_u")
        L("🔒 PASSWORD")
        p = st.text_input("", type="password", label_visibility="collapsed", key="login_p")
        if st.button("LOGIN", use_container_width=True):
            if u in USERS and USERS[u]["pass"] == p:
                st.session_state.user = u
                st.rerun()
            else:
                st.error("Wrong username or password!")
        st.warning("Ask your Mill Manager for your username and password.")
    st.stop()

user = st.session_state.user
role = USERS[user]["role"]
dept = USERS[user]["dept"]
c1, c2 = st.columns([4,1])
with c1:
    st.markdown(f"### 🪵 MillPro SA | {role} - {user} | 📦 We Count In VOLUMES (m3)")
with c2:
    if st.button("Logout"):
        st.session_state.user = None
        st.rerun()

if "customers" not in st.session_state:
    st.session_state.customers = ["Mkhuhlu Hardware","Sabie Builders","Walk-in","Bushbuckridge Builder"]
if "products" not in st.session_state:
    st.session_state.products = [
        {"Product": "38x114x3.6m", "Timber": "Pine", "Stock (pieces)": 1200, "Price per piece R": 85, "Status": "In Stock"},
        {"Product": "50x76x3.6m", "Timber": "Pine", "Stock (pieces)": 800, "Price per piece R": 65, "Status": "In Stock"},
        {"Product": "76x76x3.0m", "Timber": "Gum", "Stock (pieces)": 150, "Price per piece R": 120, "Status": "Low"},
        {"Product": "38x114x6.0m", "Timber": "Pine", "Stock (pieces)": 0, "Price per piece R": 145, "Status": "Out"},
    ]
if "machines" not in st.session_state:
    st.session_state.machines = [
        {"Machine": "Band Saw 1", "Status": "Good", "Last Service": "5 days ago", "Next Due": "25 days", "Cost": 850},
        {"Machine": "Band Saw 2", "Status": "Blade Dull", "Last Service": "12 days ago", "Next Due": "2 days", "Cost": 850},
        {"Machine": "Edger", "Status": "Good", "Last Service": "3 days ago", "Next Due": "27 days", "Cost": 400},
        {"Machine": "Planer", "Status": "Broken", "Last Service": "20 days ago", "Next Due": "OVERDUE", "Cost": 2400},
        {"Machine": "Kiln 1", "Status": "Drying", "Last Service": "10 days ago", "Next Due": "20 days", "Cost": 0},
        {"Machine": "Forklift", "Status": "Good", "Last Service": "7 days ago", "Next Due": "23 days", "Cost": 1200},
    ]
if "maintenance_logs" not in st.session_state:
    st.session_state.maintenance_logs = [{"Date": "2026-08-01", "Machine": "Band Saw 1", "What Was Done": "Changed blade", "Description": "Blade dull, changed to new blade", "Cost R": 850, "Logged By": "Maintenance Manager", "Status After": "Good - Working 100%"}]
if "schedule" not in st.session_state:
    st.session_state.schedule = [{"Date": str(date.today()), "Worker": "Sipho", "Shift": "Morning 06:00-14:00", "Machine": "Band Saw 1", "Task": "Cut 38x114", "Target Vol m3": 6.24, "Description": "Cut Pine logs for Mkhuhlu - 400 planks = 6.24 m3"}]
if "data_logs" not in st.session_state:
    st.session_state.data_logs = [{"Date": "2026-08-05", "Product": "38x114x3.6m", "Counted Pieces": 1200, "Volume m3": 18.71, "Sold Pieces": 50, "Sold Vol m3": 0.78, "Description": "Back Yard near Kiln 1 - Dry Planks - Dry and Ready", "Collected By": "Log Yard Collector", "Where": "Back Yard", "What": "Dry Planks", "How Is It": "Dry and Ready"}]
if "sales_logs" not in st.session_state:
    st.session_state.sales_logs = [
        {"Date": "2026-08-05", "Customer": "Mkhuhlu Hardware", "Product": "38x114x3.6m", "Pieces": 200, "Volume m3": 3.12, "Price/piece R": 85, "Total R": 17000, "Payment": "Credit - Owes", "Sold By": "Sales Manager"},
        {"Date": "2026-08-05", "Customer": "Sabie Builders", "Product": "38x114x3.6m", "Pieces": 50, "Volume m3": 0.78, "Price/piece R": 90, "Total R": 4500, "Payment": "Cash", "Sold By": "Sales Manager"},
    ]
if "log_intake_logs" not in st.session_state:
    st.session_state.log_intake_logs = [{"Date": "2026-08-06", "Supplier": "Sabie Timber", "Species": "Pine", "No. Logs": 25, "Length m": 6.0, "Avg Diameter cm": 32, "Vol per Log m3": 0.4825, "Total Vol m3": 12.06, "Description": "Truck arrived, measured 25 logs", "Collected By": "Log Yard Collector"}]
if "recovery_logs" not in st.session_state:
    st.session_state.recovery_logs = [{"Date": "2026-08-06", "Shift": "Morning", "Machine": "Band Saw 1", "Logs In Vol m3": 13.30, "Planks Out Pieces": 520, "Planks Out Vol m3": 8.11, "Recovery %": 61.0, "Waste m3": 5.19, "Description": "Good recovery", "Collected By": "Wetmill Manager"}]
if "fingerjoint_logs" not in st.session_state:
    st.session_state.fingerjoint_logs = [{"Date": "2026-08-06", "Product": "38x114x3.6m", "Shorts In Pieces": 120, "Shorts Vol m3": 0.62, "Joined Out Pieces": 80, "Joined Out Vol m3": 1.25, "Description": "Joined shorts into 3.6m", "Collected By": "Drymill Manager"}]
if "planer_logs" not in st.session_state:
    st.session_state.planer_logs = [{"Date": "2026-08-06", "Product": "38x114x3.6m", "Rough In Pieces": 300, "Rough Vol m3": 4.68, "Planed Out Pieces": 290, "Planed Out Vol m3": 4.52, "Rejected": 10, "Description": "Planed dry 38x114", "Collected By": "Drymill Manager"}]
if "stack_logs" not in st.session_state:
    st.session_state.stack_logs = [{"Date": "2026-08-06", "Product": "38x114x3.6m", "Location": "Back Yard - Near Kiln", "No. Stacks": 3, "Pieces per Stack": 400, "Total Pieces": 1200, "Total Vol m3": 18.71, "Description": "3 stacks", "Collected By": "Log Yard Collector"}]
if "sawdust_logs" not in st.session_state:
    st.session_state.sawdust_logs = [{"Date": "2026-08-06", "Source": "Band Saw 1", "Amount Kg": 500, "Amount Tons": 0.5, "Sold / Used For": "Sold to farmer", "Price R": 250, "Description": "Sawdust collected, sold to farmer", "Collected By": "Foreman"}]
# === NEW: INVOICES + QUOTATIONS ===
if "invoices" not in st.session_state:
    st.session_state.invoices = [
        {"Invoice No": "INV-001", "Date": "2026-08-05", "Customer": "Mkhuhlu Hardware", "Product": "38x114x3.6m", "Pieces": 200, "Volume m3": 3.12, "Price/piece R": 85, "Total R": 17000, "Payment": "Credit - Owes", "Status": "Unpaid - Owes", "Created By": "Sales Manager"},
        {"Invoice No": "INV-002", "Date": "2026-08-05", "Customer": "Sabie Builders", "Product": "38x114x3.6m", "Pieces": 50, "Volume m3": 0.78, "Price/piece R": 90, "Total R": 4500, "Payment": "Cash", "Status": "Paid", "Created By": "Sales Manager"},
    ]
if "quotes" not in st.session_state:
    st.session_state.quotes = [
        {"Quote No": "QT-001", "Date": "2026-08-06", "Customer": "Graskop Builders", "Product": "38x114x3.6m", "Pieces": 100, "Volume m3": 1.56, "Price/piece R": 88, "Total R": 8800, "Valid Until": "2026-08-20", "Status": "Sent - Waiting", "Notes": "Customer wants delivery to Graskop, price includes delivery", "Created By": "Sales Manager"},
    ]
if "invoice_counter" not in st.session_state:
    st.session_state.invoice_counter = 3
if "quote_counter" not in st.session_state:
    st.session_state.quote_counter = 2

def can_see(allowed):
    return dept == "ALL" or dept in allowed
def clean_text(t):
    s = str(t)
    s = s.replace("°", " deg ").replace("✅", "[OK]").replace("⚠️", "[!]").replace("❌", "[OUT]").replace("🟢", "[OK]").replace("🟡", "[!]").replace("🔴", "[BROKEN]").replace("³", "3")
    s = re.sub(r'[^a-zA-Z0-9 \.,:;\/\-\_\(\)\[\]R@%]', ' ', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()
def make_pdf(title, rows):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, clean_text(f"MillPro SA - {title}"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, clean_text(f"Generated for: {role} - {user}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 10)
    for r in rows:
        txt = clean_text(r)
        if not txt: continue
        pdf.set_x(10)
        pdf.multi_cell(w=190, h=7, text=txt, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
    return bytes(pdf.output())
def make_invoice_pdf(inv):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", "B", 20)
    pdf.cell(0, 12, "MillPro SA - INVOICE", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, "From Log To Money - Mkhondo, Mpumalanga", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, clean_text(f"Invoice No: {inv['Invoice No']}   Date: {inv['Date']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, clean_text(f"Customer: {inv['Customer']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, clean_text(f"Status: {inv['Status']}   Payment: {inv['Payment']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, clean_text(f"Product: {inv['Product']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, clean_text(f"Pieces: {inv['Pieces']} pieces = {inv['Volume m3']} m3"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, clean_text(f"Price: R{inv['Price/piece R']} per piece"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, clean_text(f"TOTAL TO PAY: R{inv['Total R']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, "Thank you for your business! Please pay on time.", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "MillPro SA - From Log To Money", new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
def make_quote_pdf(q):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", "B", 20)
    pdf.cell(0, 12, "MillPro SA - QUOTATION", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, "From Log To Money - Mkhondo, Mpumalanga", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, clean_text(f"Quote No: {q['Quote No']}   Date: {q['Date']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, clean_text(f"Customer: {q['Customer']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, clean_text(f"Valid Until: {q['Valid Until']}   Status: {q['Status']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, clean_text(f"Product: {q['Product']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, clean_text(f"Pieces: {q['Pieces']} pieces = {q['Volume m3']} m3"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, clean_text(f"Price: R{q['Price/piece R']} per piece"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, clean_text(f"QUOTED TOTAL: R{q['Total R']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 10)
    pdf.multi_cell(w=190, h=7, text=clean_text(f"Notes: {q.get('Notes','')}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "This is a quotation, not an invoice. Price valid until date above.", new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
def products_with_vol():
    out = []
    for p in st.session_state.products:
        pieces = p["Stock (pieces)"]
        vpp = vol_per_piece(p["Product"])
        total_vol = round(pieces * vpp, 2)
        price_per_m3 = round(p["Price per piece R"] / vpp, 0) if vpp else 0
        out.append({"Product": p["Product"], "Timber": p["Timber"], "Pieces": pieces, "Volume m3": total_vol, "Vol per piece m3": round(vpp,4), "Price/piece R": p["Price per piece R"], "Price/m3 R": price_per_m3, "Status": p["Status"]})
    return out

tabs = []
if can_see(["ALL"]):
    tabs.append("👑 Admin - Logins")
if can_see(["ALL","WETMILL","ASSISTANT","FOREMAN"]):
    tabs.append("🪵 Wetmill - Volume")
if can_see(["ALL","DRYMILL","ASSISTANT","FOREMAN"]):
    tabs.append("🔥 Drymill + Foreman - All Collections")
if can_see(["ALL","DRYMILL","ASSISTANT","DATA","FOREMAN"]):
    tabs.append("📦 Stock - In Volumes (m3)")
if can_see(["ALL","SALES"]):
    tabs.append("💰 Sales - In Volumes (m3)")
if can_see(["ALL","SALES"]):
    tabs.append("🧾 Invoices")
if can_see(["ALL","SALES"]):
    tabs.append("📋 Quotations")
if can_see(["ALL","SALES"]):
    tabs.append("👥 Customers - Sales Manager")
if can_see(["ALL","ASSISTANT","FOREMAN","MAINTENANCE"]):
    tabs.append("🔧 Maintenance")
if can_see(["ALL","FOREMAN"]):
    tabs.append("👷 Foreman - Today")
if can_see(["ALL","FOREMAN","ASSISTANT"]):
    tabs.append("🏭 Production - Volume")
if can_see(["ALL","DATA"]):
    tabs.append("🪵 Log Yard - Diameter + Length ONLY")

selected = st.tabs(tabs)
idx = 0

if "👑 Admin - Logins" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("👑 Admin - All Login Details - FOR LIVE")
        st.warning("DO NOT share this page with workers. Only Mill Manager sees this.")
        st.dataframe(pd.DataFrame([
            {"Role": "Mill Manager", "Username": "millmanager", "Password": "Mill@2026!", "Sees": "EVERYTHING"},
            {"Role": "Wetmill Manager", "Username": "wetmill", "Password": "wet123", "Sees": "Wetmill + Production"},
            {"Role": "Drymill Manager", "Username": "drymill", "Password": "dry123", "Sees": "Drymill + Foreman Collections + Stock"},
            {"Role": "Assistant Manager", "Username": "assistant", "Password": "assist123", "Sees": "Wetmill, Drymill, Products, Maintenance, Production"},
            {"Role": "Foreman", "Username": "foreman", "Password": "fore123", "Sees": "Wetmill, Drymill Collections, Maintenance, Foreman, Production"},
            {"Role": "Maintenance Manager", "Username": "maintenance", "Password": "maint123", "Sees": "Maintenance only"},
            {"Role": "Log Yard Collector", "Username": "yard", "Password": "yard123", "Sees": "ONLY Diameter + Length Dashboard"},
            {"Role": "Log Yard Collector (backup)", "Username": "data", "Password": "data123", "Sees": "ONLY Diameter + Length Dashboard"},
            {"Role": "Sales Manager", "Username": "sales", "Password": "sales123", "Sees": "Sales Dashboard + Invoices + Quotations + Customers + Stock"},
            {"Role": "Sales Manager (backup)", "Username": "salemanager", "Password": "sales123", "Sees": "Sales Dashboard + Invoices + Quotations + Customers + Stock"},
        ]), use_container_width=True)
        st.markdown("### 📋 Copy & Send To Workers - WhatsApp Message")
        st.code("""MillPro SA - YOUR LOGIN - Do not share!
Mill Manager: millmanager / Mill@2026!
Wetmill: wetmill / wet123
Drymill: drymill / dry123
Assistant: assistant / assist123
Foreman: foreman / fore123
Maintenance: maintenance / maint123
Log Yard: yard / yard123 - ONLY Diameter + Length
Sales Manager: sales / sales123 - Sales + Invoices + Quotations
""", language="text")
        rows_admin = ["Mill Manager - millmanager - Mill@2026!", "Wetmill - wetmill - wet123", "Drymill - drymill - dry123", "Assistant - assistant - assist123", "Foreman - foreman - fore123", "Maintenance - maintenance - maint123", "Log Yard - yard - yard123 - ONLY Diameter+Length", "Sales Manager - sales - sales123 - Sales + Invoices + Quotations", "Sales Manager backup - salemanager - sales123"]
        st.download_button("📄 Download Login Details PDF", data=make_pdf("MillPro SA - Login Details - ADMIN ONLY", rows_admin), file_name="MillPro_Logins_ADMIN.pdf", mime="application/pdf", key="pdf_admin_logins")

if "🪵 Wetmill - Volume" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🪵 Wetmill - Logs To Green Planks - IN VOLUMES (m3)")
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Logs In Today", "45 Logs", "15.75 m3")
        m2.metric("Logs Cut", "38 Logs", "13.30 m3")
        m3.metric("Green Planks 38x114", "520 pieces", "8.11 m3")
        m4.metric("Recovery", "61% - Good!", "8.11 / 13.30 m3")
        st.dataframe(pd.DataFrame([{"Log Batch":"SAB-001","Supplier":"Sabie Timber","Logs":25,"Volume m3":8.75,"Species":"Pine"},{"Log Batch":"GRS-002","Supplier":"Graskop Logs","Logs":20,"Volume m3":7.00,"Species":"Pine"}]), use_container_width=True)
        rows = ["Logs In Today: 45 Logs = 15.75 m3", "Logs Cut: 38 Logs = 13.30 m3", "Green Planks 38x114: 520 pieces = 8.11 m3", "Recovery: 61 percent"]
        st.download_button("📄 Download Wetmill Volume Report PDF", data=make_pdf("Wetmill Volume Report", rows), file_name="wetmill_report.pdf", mime="application/pdf", key="pdf_wetmill")

if "🔥 Drymill + Foreman - All Collections" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🔥 Drymill + Foreman - ALL Collections")
        st.write("All data collection is HERE - Yard Counts, Recovery, Fingerjoint, Planer, Stacks, Sawdust!")
        sub = st.tabs(["🔥 Kiln + Drymill", "📝 Yard Counts", "♻️ Volume Recovery", "🤞 Fingerjoint", "✨ Planer", "📦 Stacks", "🟤 Sawdust - Tons / Kg"])
        with sub[0]:
            m1,m2,m3 = st.columns(3)
            m1.metric("Kiln 1", "65C - 38x114", "12.50 m3 - 2 days left")
            m2.metric("Kiln 2", "Empty", "0 m3 - Ready to load")
            m3.metric("Planed Today", "300 pieces", "4.68 m3")
            st.dataframe(pd.DataFrame([{"Kiln":"Kiln 1","Product":"38x114","Temp":"65C","Pieces":800,"Volume m3":12.48,"Days Left":2},{"Kiln":"Kiln 2","Product":"-","Temp":"-","Pieces":0,"Volume m3":0.0,"Days Left":0}]), use_container_width=True)
            rows = ["Kiln 1: 65C - 38x114 - 800 pieces = 12.48 m3 - 2 days left", "Kiln 2: Empty - 0 m3", "Planed Today: 300 pieces = 4.68 m3"]
            st.download_button("📄 Download Drymill Volume Report PDF", data=make_pdf("Drymill Volume Report", rows), file_name="drymill_report.pdf", mime="application/pdf", key="pdf_drymill")
        with sub[1]:
            st.markdown("### 📝 Yard Counts - Foreman / Drymill")
            with st.form("collect_form_dry"):
                c1,c2 = st.columns(2)
                with c1:
                    L("📅 DATE")
                    yard_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="yard_date_dry")
                with c2:
                    L("🪵 WHAT TIMBER YOU COUNTED?")
                    prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="yard_prod_dry")
                c3,c4 = st.columns(2)
                with c3:
                    L("📦 WHAT IS IT?")
                    what = st.selectbox("", ["🪵 Logs - Still Round", "🌿 Green Planks - Fresh Cut, Still Wet", "☀️ Dry Planks - Ready To Sell", "✨ Planed Planks - Smooth & Ready", "🪓 Offcuts / Shorts"], label_visibility="collapsed", key="yard_what_dry")
                with c4:
                    L("📍 WHERE IN THE YARD YOU COUNTED?")
                    where = st.selectbox("", ["Back Yard - Near Kiln", "Front Yard - Near Gate", "Kiln Side", "Wetmill Side - Fresh Cut", "Drymill Side", "Under Roof / Shed", "Open Yard - No Roof", "Next To Forklift / Loading Bay"], label_visibility="collapsed", key="yard_where_dry")
                L("👀 HOW IS THE TIMBER LOOKING?")
                how = st.selectbox("", ["✅ Dry & Ready - Can Sell Now", "💧 Still Wet - Needs Kiln / Sun", "⚠️ Some Damaged / Cracked", "🔥 In Kiln - Still Drying", "👌 Good & Clean - No Problem", "😟 Mixed - Some Good, Some Bad"], label_visibility="collapsed", key="yard_how_dry")
                c5,c6 = st.columns(2)
                with c5:
                    L("🔢 HOW MANY PIECES YOU COUNTED?")
                    counted = st.number_input("", min_value=0, value=0, label_visibility="collapsed", key="yard_counted_dry")
                with c6:
                    L("🚚 HOW MANY PIECES LEFT THE YARD TODAY?")
                    sales_today = st.number_input("", min_value=0, value=0, label_visibility="collapsed", key="yard_sold_dry")
                counted_vol = vol_total(prod, counted)
                sold_vol = vol_total(prod, sales_today)
                st.success(f"📦 VOLUME: {counted} pieces = {counted_vol:.2f} m3 | Sold {sales_today} pieces = {sold_vol:.2f} m3")
                L("🗣️ TELL THE BOSS WHAT YOU SAW")
                desc2 = st.text_area("", label_visibility="collapsed", key="yard_desc_dry", placeholder="e.g Back yard near Kiln 1, 3 stacks = 18.71 m3...")
                if st.form_submit_button("✅ YES, SAVE IT - I COUNTED IT!"):
                    if desc2:
                        full_desc = f"{where} - {what} - {how} - {desc2}"
                        for p in st.session_state.products:
                            if p["Product"]==prod:
                                p["Stock (pieces)"]=counted
                        st.session_state.data_logs.append({"Date": str(yard_date), "Product":prod,"Counted Pieces":counted,"Volume m3":counted_vol,"Sold Pieces":sales_today,"Sold Vol m3":sold_vol,"Description":full_desc,"Collected By":role,"Where":where,"What":what,"How Is It":how})
                        st.success(f"Saved! {counted} pieces = {counted_vol:.2f} m3!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("Write what you saw!")
            st.dataframe(pd.DataFrame(st.session_state.data_logs), use_container_width=True)
            if len(st.session_state.data_logs)>0:
                st.markdown("#### ✏️ FIX MISTAKE - Edit Yard Count")
                L("Which Row To Fix? (0 = First)")
                edit_idx = st.number_input("", min_value=0, max_value=len(st.session_state.data_logs)-1, value=0, label_visibility="collapsed", key="edit_yard_idx")
                cur = st.session_state.data_logs[edit_idx]
                st.info(f"Editing: {cur['Date']} - {cur['Product']} - {cur['Counted Pieces']} pieces = {cur['Volume m3']} m3")
                cE1,cE2 = st.columns(2)
                with cE1:
                    L("🔢 CORRECT Counted Pieces")
                    new_count = st.number_input("", min_value=0, value=int(cur["Counted Pieces"]), label_visibility="collapsed", key="edit_yard_count")
                with cE2:
                    L("🗣️ CORRECT Description")
                    new_desc = st.text_input("", value=cur["Description"], label_visibility="collapsed", key="edit_yard_desc")
                if st.button("✅ SAVE FIX - Yard Count", key="save_fix_yard"):
                    st.session_state.data_logs[edit_idx]["Counted Pieces"] = new_count
                    st.session_state.data_logs[edit_idx]["Volume m3"] = vol_total(cur["Product"], new_count)
                    st.session_state.data_logs[edit_idx]["Description"] = new_desc
                    st.success("Fixed!")
                    st.rerun()
            rows_data = [f"Date: {x.get('Date','')} | Product: {x['Product']} | Counted: {x['Counted Pieces']} pieces = {x['Volume m3']} m3 | Sold: {x['Sold Pieces']} pieces = {x['Sold Vol m3']} m3 | Where: {x.get('Where','')} | What: {x.get('What','')} | How: {x.get('How Is It','')} | Saw: {x['Description']} | By: {x.get('Collected By','')}" for x in st.session_state.data_logs]
            st.download_button("📄 Download ALL Yard Counts PDF", data=make_pdf("Log Yard Counts - ALL", rows_data), file_name="log_yard_counts_ALL.pdf", mime="application/pdf", key="pdf_yard_counts_dry")
        with sub[2]:
            st.markdown("### ♻️ Volume Recovery")
            with st.form("recovery_form"):
                c1,c2 = st.columns(2)
                with c1:
                    L("📅 DATE")
                    rec_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="rec_date")
                with c2:
                    L("⏰ SHIFT")
                    rec_shift = st.selectbox("", ["Morning 06:00-14:00","Afternoon 14:00-22:00","Night 22:00-06:00"], label_visibility="collapsed", key="rec_shift")
                c3,c4 = st.columns(2)
                with c3:
                    L("🔧 MACHINE")
                    rec_mach = st.selectbox("", ["Band Saw 1","Band Saw 2","Edger"], label_visibility="collapsed", key="rec_mach")
                with c4:
                    L("🪵 LOGS IN - Volume In (m3)")
                    rec_in = st.number_input("", min_value=0.0, value=13.30, step=0.1, label_visibility="collapsed", key="rec_in")
                c5,c6 = st.columns(2)
                with c5:
                    L("📦 PLANKS OUT - How Many Pieces?")
                    rec_pieces = st.number_input("", min_value=0, value=520, label_visibility="collapsed", key="rec_pieces")
                with c6:
                    L("🪵 WHICH SIZE?")
                    rec_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="rec_prod")
                rec_out_vol = vol_total(rec_prod, rec_pieces)
                rec_pct = round((rec_out_vol / rec_in * 100), 1) if rec_in>0 else 0
                rec_waste = round(rec_in - rec_out_vol, 2)
                st.success(f"♻️ RECOVERY: In {rec_in} m3 -> Out {rec_out_vol} m3 = {rec_pct}% | Waste {rec_waste} m3")
                L("🗣️ DESCRIPTION")
                rec_desc = st.text_area("", label_visibility="collapsed", key="rec_desc", placeholder="e.g Logs straight, blade sharp...")
                if st.form_submit_button("✅ SAVE RECOVERY!"):
                    if rec_desc:
                        st.session_state.recovery_logs.append({"Date": str(rec_date), "Shift": rec_shift, "Machine": rec_mach, "Logs In Vol m3": rec_in, "Planks Out Pieces": rec_pieces, "Planks Out Vol m3": rec_out_vol, "Recovery %": rec_pct, "Waste m3": rec_waste, "Description": rec_desc, "Collected By": role})
                        st.success(f"Saved! Recovery {rec_pct}%!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.recovery_logs), use_container_width=True)
            rows_rec = [f"Date: {x['Date']} | Shift: {x['Shift']} | Machine: {x['Machine']} | Logs In: {x['Logs In Vol m3']} m3 | Planks Out: {x['Planks Out Pieces']} pieces = {x['Planks Out Vol m3']} m3 | Recovery: {x['Recovery %']}% | Waste: {x['Waste m3']} m3 | Desc: {x['Description']}" for x in st.session_state.recovery_logs]
            st.download_button("📄 Download ALL Recovery PDF", data=make_pdf("Volume Recovery - ALL", rows_rec), file_name="recovery_ALL.pdf", mime="application/pdf", key="pdf_recovery")
        with sub[3]:
            st.markdown("### 🤞 Fingerjoint")
            with st.form("fj_form"):
                c1,c2 = st.columns(2)
                with c1:
                    L("📅 DATE")
                    fj_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="fj_date")
                with c2:
                    L("🪵 PRODUCT")
                    fj_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="fj_prod")
                c3,c4 = st.columns(2)
                with c3:
                    L("🪓 SHORTS IN - How Many Short Pieces?")
                    fj_in_pieces = st.number_input("", min_value=0, value=120, label_visibility="collapsed", key="fj_in")
                with c4:
                    L("🤞 JOINED OUT - How Many Long Pieces?")
                    fj_out_pieces = st.number_input("", min_value=0, value=80, label_visibility="collapsed", key="fj_out")
                fj_in_vol = round(vol_total(fj_prod, fj_in_pieces) * 0.5, 2)
                fj_out_vol = vol_total(fj_prod, fj_out_pieces)
                st.success(f"🤞 In {fj_in_pieces} shorts = {fj_in_vol} m3 -> Out {fj_out_pieces} long = {fj_out_vol} m3")
                L("🗣️ DESCRIPTION")
                fj_desc = st.text_area("", label_visibility="collapsed", key="fj_desc", placeholder="e.g Joined shorts into 3.6m...")
                if st.form_submit_button("✅ SAVE FINGERJOINT!"):
                    if fj_desc:
                        st.session_state.fingerjoint_logs.append({"Date": str(fj_date), "Product": fj_prod, "Shorts In Pieces": fj_in_pieces, "Shorts Vol m3": fj_in_vol, "Joined Out Pieces": fj_out_pieces, "Joined Out Vol m3": fj_out_vol, "Description": fj_desc, "Collected By": role})
                        st.success("Saved!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.fingerjoint_logs), use_container_width=True)
            rows_fj = [f"Date: {x['Date']} | Product: {x['Product']} | Shorts In: {x['Shorts In Pieces']} = {x['Shorts Vol m3']} m3 | Joined Out: {x['Joined Out Pieces']} = {x['Joined Out Vol m3']} m3 | Desc: {x['Description']}" for x in st.session_state.fingerjoint_logs]
            st.download_button("📄 Download ALL Fingerjoint PDF", data=make_pdf("Fingerjoint - ALL", rows_fj), file_name="fingerjoint_ALL.pdf", mime="application/pdf", key="pdf_fj")
        with sub[4]:
            st.markdown("### ✨ Planer")
            with st.form("planer_form"):
                c1,c2 = st.columns(2)
                with c1:
                    L("📅 DATE")
                    pl_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="pl_date")
                with c2:
                    L("🪵 PRODUCT")
                    pl_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="pl_prod")
                c3,c4 = st.columns(2)
                with c3:
                    L("🌿 ROUGH IN - How Many Rough Pieces?")
                    pl_in = st.number_input("", min_value=0, value=300, label_visibility="collapsed", key="pl_in")
                with c4:
                    L("✨ PLANED OUT - How Many Smooth Pieces?")
                    pl_out = st.number_input("", min_value=0, value=290, label_visibility="collapsed", key="pl_out")
                L("❌ REJECTED - How Many Rejected?")
                pl_rej = st.number_input("", min_value=0, value=10, label_visibility="collapsed", key="pl_rej")
                pl_in_vol = vol_total(pl_prod, pl_in)
                pl_out_vol = vol_total(pl_prod, pl_out)
                st.success(f"✨ In {pl_in} = {pl_in_vol} m3 -> Out {pl_out} = {pl_out_vol} m3 | Rejected {pl_rej}")
                L("🗣️ DESCRIPTION")
                pl_desc = st.text_area("", label_visibility="collapsed", key="pl_desc", placeholder="e.g Planed dry 38x114...")
                if st.form_submit_button("✅ SAVE PLANER!"):
                    if pl_desc:
                        st.session_state.planer_logs.append({"Date": str(pl_date), "Product": pl_prod, "Rough In Pieces": pl_in, "Rough Vol m3": pl_in_vol, "Planed Out Pieces": pl_out, "Planed Out Vol m3": pl_out_vol, "Rejected": pl_rej, "Description": pl_desc, "Collected By": role})
                        st.success("Saved!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.planer_logs), use_container_width=True)
            rows_pl = [f"Date: {x['Date']} | Product: {x['Product']} | Rough In: {x['Rough In Pieces']} = {x['Rough Vol m3']} m3 | Planed Out: {x['Planed Out Pieces']} = {x['Planed Out Vol m3']} m3 | Rejected: {x['Rejected']} | Desc: {x['Description']}" for x in st.session_state.planer_logs]
            st.download_button("📄 Download ALL Planer PDF", data=make_pdf("Planer - ALL", rows_pl), file_name="planer_ALL.pdf", mime="application/pdf", key="pdf_planer")
        with sub[5]:
            st.markdown("### 📦 Stacks")
            with st.form("stack_form"):
                c1,c2 = st.columns(2)
                with c1:
                    L("📅 DATE")
                    st_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="st_date")
                with c2:
                    L("🪵 PRODUCT")
                    st_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="st_prod")
                c3,c4 = st.columns(2)
                with c3:
                    L("📍 LOCATION")
                    st_loc = st.selectbox("", ["Back Yard - Near Kiln", "Front Yard - Near Gate", "Kiln Side", "Wetmill Side", "Drymill Side", "Under Roof / Shed", "Open Yard"], label_visibility="collapsed", key="st_loc")
                with c4:
                    L("📦 HOW MANY STACKS?")
                    st_nostacks = st.number_input("", min_value=1, value=3, label_visibility="collapsed", key="st_nostacks")
                L("🔢 PIECES PER STACK")
                st_per = st.number_input("", min_value=1, value=400, label_visibility="collapsed", key="st_per")
                st_total_pieces = st_nostacks * st_per
                st_total_vol = vol_total(st_prod, st_total_pieces)
                st.success(f"📦 {st_nostacks} stacks x {st_per} = {st_total_pieces} pieces = {st_total_vol:.2f} m3")
                L("🗣️ DESCRIPTION")
                st_desc = st.text_area("", label_visibility="collapsed", key="st_desc", placeholder="e.g 3 stacks, counted with forklift...")
                if st.form_submit_button("✅ SAVE STACKS!"):
                    if st_desc:
                        st.session_state.stack_logs.append({"Date": str(st_date), "Product": st_prod, "Location": st_loc, "No. Stacks": st_nostacks, "Pieces per Stack": st_per, "Total Pieces": st_total_pieces, "Total Vol m3": st_total_vol, "Description": st_desc, "Collected By": role})
                        st.success("Saved!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.stack_logs), use_container_width=True)
            rows_st = [f"Date: {x['Date']} | Product: {x['Product']} | Location: {x['Location']} | Stacks: {x['No. Stacks']} x {x['Pieces per Stack']} = {x['Total Pieces']} pieces = {x['Total Vol m3']} m3 | Desc: {x['Description']}" for x in st.session_state.stack_logs]
            st.download_button("📄 Download ALL Stacks PDF", data=make_pdf("Stacks - ALL", rows_st), file_name="stacks_ALL.pdf", mime="application/pdf", key="pdf_stacks")
        with sub[6]:
            st.markdown("### 🟤 SAWDUST - Tons / Kg")
            st.info("Sawdust from Band Saw + Edger! 1000 Kg = 1 Ton. Sell to farmers!")
            with st.form("sawdust_form"):
                c1,c2 = st.columns(2)
                with c1:
                    L("📅 DATE")
                    sd_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="sd_date")
                with c2:
                    L("🔧 SOURCE")
                    sd_source = st.selectbox("", ["Band Saw 1","Band Saw 2","Edger","Planer","All Saws Together"], label_visibility="collapsed", key="sd_source")
                c3,c4 = st.columns(2)
                with c3:
                    L("⚖️ ENTER IN - Kg or Tons?")
                    sd_unit = st.selectbox("", ["Kilograms (Kg)", "Tons"], label_visibility="collapsed", key="sd_unit")
                with c4:
                    L("⚖️ HOW MUCH SAWDUST?")
                    sd_amount = st.number_input("", min_value=0.0, value=500.0, step=10.0, label_visibility="collapsed", key="sd_amount")
                if sd_unit == "Kilograms (Kg)":
                    sd_kg = sd_amount; sd_tons = round(sd_amount/1000, 3)
                else:
                    sd_tons = sd_amount; sd_kg = round(sd_amount*1000, 0)
                st.success(f"🟤 SAWDUST: {sd_kg:.0f} Kg = {sd_tons:.3f} Tons from {sd_source}")
                c5,c6 = st.columns(2)
                with c5:
                    L("🛒 SOLD / USED FOR?")
                    sd_used = st.selectbox("", ["Sold to farmer", "Sold to chicken house", "Used in kiln / boiler", "Kept in pile - Not sold yet", "Dumped"], label_visibility="collapsed", key="sd_used")
                with c6:
                    L("💰 PRICE R")
                    sd_price = st.number_input("", min_value=0, value=250, label_visibility="collapsed", key="sd_price")
                L("🗣️ DESCRIPTION")
                sd_desc = st.text_area("", label_visibility="collapsed", key="sd_desc", placeholder="e.g Sawdust from Band Saw 1, 10 bags...")
                if st.form_submit_button("✅ SAVE SAWDUST!"):
                    if sd_desc:
                        st.session_state.sawdust_logs.append({"Date": str(sd_date), "Source": sd_source, "Amount Kg": sd_kg, "Amount Tons": sd_tons, "Sold / Used For": sd_used, "Price R": sd_price, "Description": sd_desc, "Collected By": role})
                        st.success(f"Saved! {sd_kg:.0f} Kg = {sd_tons:.3f} Tons!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.sawdust_logs), use_container_width=True)
            total_kg = sum(x["Amount Kg"] for x in st.session_state.sawdust_logs)
            total_price = sum(x["Price R"] for x in st.session_state.sawdust_logs)
            m1,m2,m3 = st.columns(3)
            m1.metric("Total Sawdust", f"{total_kg:.0f} Kg", f"{total_kg/1000:.2f} Tons")
            m2.metric("Total Money From Sawdust", f"R{total_price}")
            m3.metric("Records", f"{len(st.session_state.sawdust_logs)} records")
            rows_sd = [f"Date: {x['Date']} | Source: {x['Source']} | Amount: {x['Amount Kg']} Kg = {x['Amount Tons']} Tons | Used For: {x['Sold / Used For']} | Price: R{x['Price R']} | Desc: {x['Description']} | By: {x.get('Collected By','')}" for x in st.session_state.sawdust_logs]
            st.download_button("📄 Download ALL Sawdust PDF", data=make_pdf("Sawdust - Tons Kg - ALL", rows_sd), file_name="sawdust_ALL.pdf", mime="application/pdf", key="pdf_sawdust")

if "📦 Stock - In Volumes (m3)" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("📦 Stock - We Count In CUBES (m3)!")
        df = pd.DataFrame(products_with_vol())
        total_vol = round(df["Volume m3"].sum(),2)
        total_pieces = int(df["Pieces"].sum())
        st.metric("TOTAL STOCK IN YARD", f"{total_vol} m3", f"{total_pieces} pieces in total")
        st.dataframe(df, use_container_width=True)
        if dept in ["ALL","DRYMILL","ASSISTANT","FOREMAN","SALES"]:
            st.markdown("### ➕ ADD NEW PRODUCT")
            with st.form("add_prod"):
                c1,c2,c3,c4 = st.columns(4)
                with c1:
                    L("🪵 SIZE - e.g 38x114x3.6m")
                    name = st.text_input("", label_visibility="collapsed", key="add_name", placeholder="38x114x3.6m")
                with c2:
                    L("🌲 TIMBER")
                    timber = st.selectbox("", ["Pine","Gum","Eucalyptus"], label_visibility="collapsed", key="add_timber")
                with c3:
                    L("🔢 STOCK - Pieces?")
                    stock = st.number_input("", min_value=0, value=0, label_visibility="collapsed", key="add_stock")
                with c4:
                    L("💰 PRICE - Per Piece R?")
                    price = st.number_input("", min_value=0, value=85, label_visibility="collapsed", key="add_price")
                if st.form_submit_button("✅ ADD PRODUCT"):
                    if name:
                        st.session_state.products.append({"Product":name,"Timber":timber,"Stock (pieces)":stock,"Price per piece R":price,"Status":"In Stock" if stock>0 else "Out"})
                        st.success(f"Added {name} - {vol_total(name, stock):.2f} m3!")
                        st.rerun()
                    else:
                        st.error("Write SIZE!")
            st.markdown("### ✏️ FIX MISTAKE - Edit Stock / Price")
            cE1,cE2,cE3 = st.columns(3)
            with cE1:
                L("🪵 WHICH PRODUCT TO FIX?")
                fix_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="fix_stock_prod")
            with cE2:
                cur_prod = next(p for p in st.session_state.products if p["Product"]==fix_prod)
                L(f"🔢 CORRECT STOCK - Was {cur_prod['Stock (pieces)']}")
                fix_stock = st.number_input("", min_value=0, value=int(cur_prod["Stock (pieces)"]), label_visibility="collapsed", key="fix_stock_val")
            with cE3:
                L(f"💰 CORRECT PRICE - Was R{cur_prod['Price per piece R']}")
                fix_price = st.number_input("", min_value=0, value=int(cur_prod["Price per piece R"]), label_visibility="collapsed", key="fix_stock_price")
            if st.button("✅ SAVE FIX - Stock / Price", key="save_fix_stock"):
                cur_prod["Stock (pieces)"] = fix_stock
                cur_prod["Price per piece R"] = fix_price
                cur_prod["Status"] = "In Stock" if fix_stock>0 else "Out"
                st.success(f"Fixed! {fix_prod} now {fix_stock} pieces = {vol_total(fix_prod, fix_stock):.2f} m3 at R{fix_price}!")
                st.rerun()
        rows = [f"{p['Product']} - Pieces: {p['Pieces']} - Volume: {p['Volume m3']} m3 - Price R{p['Price/piece R']}/piece = R{p['Price/m3 R']}/m3 - {p['Status']}" for p in products_with_vol()]
        st.download_button("📄 Download Stock Volume Report PDF", data=make_pdf("Stock Volume Report", rows), file_name="stock_report.pdf", mime="application/pdf", key="pdf_stock_products")

# ===== SALES MANAGER - HER OWN DASHBOARD =====
if "💰 Sales - In Volumes (m3)" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("💰 Sales Manager Dashboard - Her Own Dashboard!")
        st.write("Welcome Sales Manager! This is YOUR dashboard - Sales, Customers, Who Owes, Best Sellers - All in m3!")
        df_sales = pd.DataFrame(st.session_state.sales_logs)
        total_sales_r = df_sales["Total R"].sum() if len(df_sales)>0 else 0
        total_sales_vol = round(df_sales["Volume m3"].sum(),2) if len(df_sales)>0 else 0
        owing = df_sales[df_sales["Payment"].str.contains("Credit|Owes", na=False)]["Total R"].sum() if len(df_sales)>0 else 0
        cash_sales = df_sales[df_sales["Payment"]=="Cash"]["Total R"].sum() if len(df_sales)>0 else 0
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Total Sales Recorded", f"R{total_sales_r}", f"{total_sales_vol} m3 sold")
        m2.metric("Cash Received", f"R{cash_sales}", "Cash in hand")
        m3.metric("Owing - Must Collect!", f"R{owing}", "Credit / Owes - Follow up!")
        m4.metric("Customers On Board", f"{len(st.session_state.customers)} customers", "Unlimited!")
        # Sales by customer
        if len(df_sales)>0:
            st.markdown("### 🏆 Sales By Customer - Who Buys Most?")
            by_cust = df_sales.groupby("Customer").agg({"Total R": "sum", "Volume m3": "sum", "Pieces": "sum"}).reset_index().sort_values("Total R", ascending=False)
            st.dataframe(by_cust, use_container_width=True)
            st.markdown("### 📊 ALL SALES - OLD + NEW")
            st.dataframe(df_sales, use_container_width=True)
        st.markdown("### 👥 Quick Add Customer - No Limit!")
        cC1,cC2 = st.columns([3,1])
        with cC1:
            L("👤 NEW CUSTOMER NAME")
            new_cust = st.text_input("", label_visibility="collapsed", key="new_cust_name_sales", placeholder="Type new customer name...")
        with cC2:
            st.markdown("<p style='color:#3E2723;'>.</p>", unsafe_allow_html=True)
            if st.button("➕ ADD NEW CUSTOMER", key="add_cust_btn_sales"):
                if new_cust and new_cust not in st.session_state.customers:
                    st.session_state.customers.append(new_cust)
                    st.success(f"Added customer: {new_cust}!")
                    st.rerun()
                elif new_cust in st.session_state.customers:
                    st.warning("Customer already exists!")
                else:
                    st.error("Type customer name!")
        st.write("**All Customers:** " + ", ".join(st.session_state.customers))
        st.markdown("### ➕ RECORD A SALE - Any Customer! - Auto Creates Invoice Too!")
        with st.form("sale"):
            c1,c2,c3 = st.columns(3)
            with c1:
                L("👤 CUSTOMER")
                cust = st.selectbox("", st.session_state.customers, label_visibility="collapsed", key="sale_cust")
            with c2:
                L("🪵 PRODUCT")
                prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="sale_prod")
            with c3:
                L("🔢 QTY - Pieces?")
                qty = st.number_input("", min_value=1, value=10, label_visibility="collapsed", key="sale_qty")
            L("💰 PAYMENT - Cash or Credit?")
            pay = st.selectbox("", ["Cash","Credit - Owes"], label_visibility="collapsed", key="sale_pay")
            L("📅 DATE - When Was Sale?")
            sale_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="sale_date")
            unit_price = next((p["Price per piece R"] for p in st.session_state.products if p["Product"]==prod), 85)
            L("💰 PRICE PER PIECE R")
            unit_price_input = st.number_input("", min_value=0, value=int(unit_price), label_visibility="collapsed", key="sale_unit_price")
            L("🧾 MAKE INVOICE TOO? - Yes = Auto Create Invoice INV-xxx")
            make_inv = st.selectbox("", ["Yes - Make Invoice Too", "No - Just Record Sale"], label_visibility="collapsed", key="sale_make_inv")
            sale_vol = vol_total(prod, qty)
            sale_total = qty * unit_price_input
            st.success(f"📦 YOU ARE SELLING: {qty} pieces = {sale_vol:.2f} m3 of {prod} to {cust} for R{sale_total} - {pay} on {sale_date}")
            if st.form_submit_button("✅ RECORD SALE - SAVE IT!"):
                st.session_state.sales_logs.append({"Date": str(sale_date), "Customer": cust, "Product": prod, "Pieces": qty, "Volume m3": sale_vol, "Price/piece R": unit_price_input, "Total R": sale_total, "Payment": pay, "Sold By": role})
                for p in st.session_state.products:
                    if p["Product"]==prod:
                        p["Stock (pieces)"]-=qty
                if make_inv == "Yes - Make Invoice Too":
                    inv_no = f"INV-{st.session_state.invoice_counter:03d}"
                    st.session_state.invoice_counter += 1
                    status_inv = "Paid" if pay=="Cash" else "Unpaid - Owes"
                    st.session_state.invoices.append({"Invoice No": inv_no, "Date": str(sale_date), "Customer": cust, "Product": prod, "Pieces": qty, "Volume m3": sale_vol, "Price/piece R": unit_price_input, "Total R": sale_total, "Payment": pay, "Status": status_inv, "Created By": role})
                    st.success(f"✅ SALE + INVOICE SAVED! {inv_no} created for {cust} - R{sale_total}!")
                else:
                    st.success(f"✅ SALE SAVED! {qty} pieces = {sale_vol:.2f} m3 to {cust} for R{sale_total}!")
                st.balloons()
                st.rerun()
        if len(st.session_state.sales_logs)>0:
            st.markdown("### ✏️ FIX MISTAKE - Edit Sale")
            L("Which Sale To Fix? (0 = First Sale)")
            edit_sale_idx = st.number_input("", min_value=0, max_value=len(st.session_state.sales_logs)-1, value=0, label_visibility="collapsed", key="edit_sale_idx")
            cur_sale = st.session_state.sales_logs[edit_sale_idx]
            st.info(f"Editing: {cur_sale['Date']} - {cur_sale['Customer']} - {cur_sale['Product']} - {cur_sale['Pieces']} pieces - R{cur_sale['Total R']} - {cur_sale['Payment']}")
            cS1,cS2,cS3 = st.columns(3)
            with cS1:
                L("🔢 CORRECT Pieces")
                fix_sale_pieces = st.number_input("", min_value=1, value=int(cur_sale["Pieces"]), label_visibility="collapsed", key="fix_sale_pieces")
            with cS2:
                L("💰 CORRECT Total R")
                fix_sale_total = st.number_input("", min_value=0, value=int(cur_sale["Total R"]), label_visibility="collapsed", key="fix_sale_total")
            with cS3:
                L("💰 CORRECT Payment")
                fix_sale_pay = st.selectbox("", ["Cash","Credit - Owes"], label_visibility="collapsed", key="fix_sale_pay", index=0 if cur_sale["Payment"]=="Cash" else 1)
            if st.button("✅ SAVE FIX - Sale", key="save_fix_sale"):
                for p in st.session_state.products:
                    if p["Product"]==cur_sale["Product"]:
                        p["Stock (pieces)"] += cur_sale["Pieces"] - fix_sale_pieces
                st.session_state.sales_logs[edit_sale_idx]["Pieces"] = fix_sale_pieces
                st.session_state.sales_logs[edit_sale_idx]["Volume m3"] = vol_total(cur_sale["Product"], fix_sale_pieces)
                st.session_state.sales_logs[edit_sale_idx]["Total R"] = fix_sale_total
                st.session_state.sales_logs[edit_sale_idx]["Payment"] = fix_sale_pay
                st.success("Fixed! Sale updated + Stock fixed too!")
                st.rerun()
        rows_sales = [f"Date: {x['Date']} | Customer: {x['Customer']} | Product: {x['Product']} | Pieces: {x['Pieces']} | Volume: {x['Volume m3']} m3 | Price: R{x['Price/piece R']}/piece | Total: R{x['Total R']} | Payment: {x['Payment']} | Sold By: {x.get('Sold By','')}" for x in st.session_state.sales_logs]
        st.download_button("📄 Download ALL Sales PDF - OLD + NEW", data=make_pdf("Sales Report - ALL DATA", rows_sales), file_name="sales_ALL.pdf", mime="application/pdf", key="pdf_sales_all")
        st.download_button("📥 Download ALL Sales As CSV", data=pd.DataFrame(st.session_state.sales_logs).to_csv(index=False).encode('utf-8'), file_name="sales_all.csv", mime="text/csv", key="csv_sales")

# ===== INVOICES - SALES MANAGER =====
if "🧾 Invoices" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🧾 Invoices - Sales Manager - Make, Print, Track Who Owes!")
        df_inv = pd.DataFrame(st.session_state.invoices)
        total_inv = df_inv["Total R"].sum() if len(df_inv)>0 else 0
        unpaid = df_inv[df_inv["Status"].str.contains("Unpaid|Owes", na=False)]["Total R"].sum() if len(df_inv)>0 else 0
        paid = df_inv[df_inv["Status"]=="Paid"]["Total R"].sum() if len(df_inv)>0 else 0
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Total Invoices", f"R{total_inv}", f"{len(df_inv)} invoices")
        m2.metric("Paid", f"R{paid}", "Money in!")
        m3.metric("Unpaid - Must Collect!", f"R{unpaid}", "Follow up!")
        m4.metric("Next Invoice No", f"INV-{st.session_state.invoice_counter:03d}", "Auto!")
        st.markdown("### 📊 ALL Invoices - OLD + NEW")
        st.dataframe(df_inv, use_container_width=True)
        st.markdown("### ➕ CREATE NEW INVOICE - Fill All Boxes Below")
        with st.form("invoice_form"):
            c1,c2 = st.columns(2)
            with c1:
                L("📅 DATE - Invoice Date")
                inv_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="inv_date")
            with c2:
                L("👤 CUSTOMER - Who Must Pay?")
                inv_cust = st.selectbox("", st.session_state.customers, label_visibility="collapsed", key="inv_cust")
            c3,c4 = st.columns(2)
            with c3:
                L("🪵 PRODUCT - What Did They Buy?")
                inv_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="inv_prod")
            with c4:
                L("🔢 QTY - How Many Pieces?")
                inv_qty = st.number_input("", min_value=1, value=50, label_visibility="collapsed", key="inv_qty")
            L("💰 PRICE PER PIECE R")
            inv_unit = st.number_input("", min_value=0, value=int(next((p["Price per piece R"] for p in st.session_state.products if p["Product"]==inv_prod), 85)), label_visibility="collapsed", key="inv_unit")
            L("💰 PAYMENT - Cash or Credit?")
            inv_pay = st.selectbox("", ["Cash","Credit - Owes"], label_visibility="collapsed", key="inv_pay")
            inv_vol = vol_total(inv_prod, inv_qty)
            inv_total = inv_qty * inv_unit
            inv_no_preview = f"INV-{st.session_state.invoice_counter:03d}"
            st.success(f"🧾 INVOICE {inv_no_preview}: {inv_qty} pieces = {inv_vol:.2f} m3 of {inv_prod} to {inv_cust} for R{inv_total} - {inv_pay}")
            if st.form_submit_button("✅ CREATE INVOICE!"):
                status_inv = "Paid" if inv_pay=="Cash" else "Unpaid - Owes"
                new_inv = {"Invoice No": inv_no_preview, "Date": str(inv_date), "Customer": inv_cust, "Product": inv_prod, "Pieces": inv_qty, "Volume m3": inv_vol, "Price/piece R": inv_unit, "Total R": inv_total, "Payment": inv_pay, "Status": status_inv, "Created By": role}
                st.session_state.invoices.append(new_inv)
                st.session_state.invoice_counter += 1
                st.success(f"Invoice {inv_no_preview} created for {inv_cust} - R{inv_total}!")
                st.balloons()
                st.rerun()
        st.markdown("### 🖨️ Print / Download ONE Invoice + ✏️ Fix Mistake")
        if len(st.session_state.invoices)>0:
            L("Which Invoice To Print / Fix? (0 = First)")
            inv_idx = st.number_input("", min_value=0, max_value=len(st.session_state.invoices)-1, value=0, label_visibility="collapsed", key="inv_idx_print")
            cur_inv = st.session_state.invoices[inv_idx]
            st.info(f"Selected: {cur_inv['Invoice No']} - {cur_inv['Customer']} - {cur_inv['Product']} - {cur_inv['Pieces']} pieces = {cur_inv['Volume m3']} m3 - R{cur_inv['Total R']} - {cur_inv['Status']}")
            cP1,cP2,cP3 = st.columns(3)
            with cP1:
                st.download_button("📄 Download This Invoice PDF", data=make_invoice_pdf(cur_inv), file_name=f"{cur_inv['Invoice No']}.pdf", mime="application/pdf", key=f"pdf_one_inv_{inv_idx}")
            with cP2:
                L("✅ Mark As Paid / Unpaid?")
                new_status = st.selectbox("", ["Paid","Unpaid - Owes"], label_visibility="collapsed", key="inv_fix_status")
                if st.button("✅ SAVE FIX - Invoice Status", key="save_fix_inv_status"):
                    st.session_state.invoices[inv_idx]["Status"] = new_status
                    st.success(f"Invoice {cur_inv['Invoice No']} now {new_status}!")
                    st.rerun()
            with cP3:
                if st.button("🗑️ Delete This Invoice - Mistake", key="del_inv"):
                    st.session_state.invoices.pop(inv_idx)
                    st.success("Invoice deleted!")
                    st.rerun()
        st.markdown("### 🖨️ Download ALL Invoices")
        rows_inv = [f"Invoice: {x['Invoice No']} | Date: {x['Date']} | Customer: {x['Customer']} | Product: {x['Product']} | Pieces: {x['Pieces']} | Volume: {x['Volume m3']} m3 | Price: R{x['Price/piece R']} | Total: R{x['Total R']} | Payment: {x['Payment']} | Status: {x['Status']}" for x in st.session_state.invoices]
        st.download_button("📄 Download ALL Invoices PDF", data=make_pdf("Invoices - ALL", rows_inv), file_name="invoices_ALL.pdf", mime="application/pdf", key="pdf_inv_all")
        st.download_button("📥 Download Invoices CSV", data=pd.DataFrame(st.session_state.invoices).to_csv(index=False).encode('utf-8'), file_name="invoices_all.csv", mime="text/csv", key="csv_inv")

# ===== QUOTATIONS - SALES MANAGER =====
if "📋 Quotations" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("📋 Quotations - Sales Manager - Quote Customer, Then Convert To Sale!")
        st.write("Customer asks 'How much for 100 planks?' - You make QUOTE, send it, if they say YES - Convert to Invoice / Sale with one click!")
        df_q = pd.DataFrame(st.session_state.quotes)
        m1,m2,m3 = st.columns(3)
        m1.metric("Total Quotes", f"{len(df_q)} quotes", f"R{df_q['Total R'].sum() if len(df_q)>0 else 0} quoted")
        m2.metric("Waiting", f"{len(df_q[df_q['Status'].str.contains('Waiting|Sent', na=False)]) if len(df_q)>0 else 0} waiting", "Follow up!")
        m3.metric("Next Quote No", f"QT-{st.session_state.quote_counter:03d}", "Auto!")
        st.markdown("### 📊 ALL Quotations - OLD + NEW")
        st.dataframe(df_q, use_container_width=True)
        st.markdown("### ➕ CREATE NEW QUOTATION - Fill All Boxes Below")
        with st.form("quote_form"):
            c1,c2 = st.columns(2)
            with c1:
                L("📅 DATE - Quote Date")
                q_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="q_date")
            with c2:
                L("👤 CUSTOMER - Who Wants Quote?")
                q_cust = st.selectbox("", st.session_state.customers, label_visibility="collapsed", key="q_cust")
            c3,c4 = st.columns(2)
            with c3:
                L("🪵 PRODUCT - What Do They Want?")
                q_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="q_prod")
            with c4:
                L("🔢 QTY - How Many Pieces?")
                q_qty = st.number_input("", min_value=1, value=100, label_visibility="collapsed", key="q_qty")
            L("💰 PRICE PER PIECE R - Quote Price")
            q_unit = st.number_input("", min_value=0, value=int(next((p["Price per piece R"] for p in st.session_state.products if p["Product"]==q_prod), 85)), label_visibility="collapsed", key="q_unit")
            L("📅 VALID UNTIL - Price Valid Until When?")
            q_valid = st.date_input("", value=date.today(), label_visibility="collapsed", key="q_valid")
            L("🗣️ NOTES - Delivery? Discount? Anything?")
            q_notes = st.text_area("", label_visibility="collapsed", key="q_notes", placeholder="e.g Customer wants delivery to Graskop, price includes delivery, must pay 50% deposit...")
            q_vol = vol_total(q_prod, q_qty)
            q_total = q_qty * q_unit
            q_no_preview = f"QT-{st.session_state.quote_counter:03d}"
            st.success(f"📋 QUOTE {q_no_preview}: {q_qty} pieces = {q_vol:.2f} m3 of {q_prod} to {q_cust} for R{q_total} - Valid until {q_valid}")
            if st.form_submit_button("✅ CREATE QUOTATION!"):
                st.session_state.quotes.append({"Quote No": q_no_preview, "Date": str(q_date), "Customer": q_cust, "Product": q_prod, "Pieces": q_qty, "Volume m3": q_vol, "Price/piece R": q_unit, "Total R": q_total, "Valid Until": str(q_valid), "Status": "Sent - Waiting", "Notes": q_notes, "Created By": role})
                st.session_state.quote_counter += 1
                st.success(f"Quote {q_no_preview} created for {q_cust} - R{q_total}!")
                st.balloons()
                st.rerun()
        st.markdown("### 🔄 CONVERT QUOTE -> TO INVOICE / SALE - Customer Said YES!")
        if len(st.session_state.quotes)>0:
            L("Which Quote To Convert? (0 = First)")
            q_idx = st.number_input("", min_value=0, max_value=len(st.session_state.quotes)-1, value=0, label_visibility="collapsed", key="q_idx_convert")
            cur_q = st.session_state.quotes[q_idx]
            st.info(f"Selected: {cur_q['Quote No']} - {cur_q['Customer']} - {cur_q['Product']} - {cur_q['Pieces']} pieces = {cur_q['Volume m3']} m3 - R{cur_q['Total R']} - {cur_q['Status']} - Valid until {cur_q['Valid Until']}")
            cQ1,cQ2,cQ3 = st.columns(3)
            with cQ1:
                st.download_button("📄 Download This Quote PDF", data=make_quote_pdf(cur_q), file_name=f"{cur_q['Quote No']}.pdf", mime="application/pdf", key=f"pdf_one_quote_{q_idx}")
            with cQ2:
                if st.button("✅ CONVERT TO INVOICE + SALE - Customer Said YES!", key="convert_quote"):
                    inv_no = f"INV-{st.session_state.invoice_counter:03d}"
                    st.session_state.invoice_counter += 1
                    st.session_state.invoices.append({"Invoice No": inv_no, "Date": str(date.today()), "Customer": cur_q["Customer"], "Product": cur_q["Product"], "Pieces": cur_q["Pieces"], "Volume m3": cur_q["Volume m3"], "Price/piece R": cur_q["Price/piece R"], "Total R": cur_q["Total R"], "Payment": "Credit - Owes", "Status": "Unpaid - Owes", "Created By": role})
                    st.session_state.sales_logs.append({"Date": str(date.today()), "Customer": cur_q["Customer"], "Product": cur_q["Product"], "Pieces": cur_q["Pieces"], "Volume m3": cur_q["Volume m3"], "Price/piece R": cur_q["Price/piece R"], "Total R": cur_q["Total R"], "Payment": "Credit - Owes", "Sold By": role})
                    for p in st.session_state.products:
                        if p["Product"]==cur_q["Product"]:
                            p["Stock (pieces)"]-=cur_q["Pieces"]
                    st.session_state.quotes[q_idx]["Status"] = "Accepted - Converted to Invoice " + inv_no
                    st.success(f"Converted! Quote {cur_q['Quote No']} -> Invoice {inv_no} + Sale recorded! Stock reduced!")
                    st.balloons()
                    st.rerun()
            with cQ3:
                if st.button("❌ Mark As Rejected - Customer Said No", key="reject_quote"):
                    st.session_state.quotes[q_idx]["Status"] = "Rejected - Customer said No"
                    st.success("Quote marked as Rejected")
                    st.rerun()
        st.markdown("### 🖨️ Download ALL Quotations")
        rows_q = [f"Quote: {x['Quote No']} | Date: {x['Date']} | Customer: {x['Customer']} | Product: {x['Product']} | Pieces: {x['Pieces']} | Volume: {x['Volume m3']} m3 | Price: R{x['Price/piece R']} | Total: R{x['Total R']} | Valid Until: {x['Valid Until']} | Status: {x['Status']} | Notes: {x.get('Notes','')}" for x in st.session_state.quotes]
        st.download_button("📄 Download ALL Quotations PDF", data=make_pdf("Quotations - ALL", rows_q), file_name="quotations_ALL.pdf", mime="application/pdf", key="pdf_quotes_all")
        st.download_button("📥 Download Quotations CSV", data=pd.DataFrame(st.session_state.quotes).to_csv(index=False).encode('utf-8'), file_name="quotations_all.csv", mime="text/csv", key="csv_quotes")

if "👥 Customers - Sales Manager" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("👥 Customers - Sales Manager - Who Owes? Who Buys Most?")
        df_sales2 = pd.DataFrame(st.session_state.sales_logs)
        df_inv2 = pd.DataFrame(st.session_state.invoices)
        # Build customer summary
        cust_rows = []
        for cust in st.session_state.customers:
            sales_total = df_sales2[df_sales2["Customer"]==cust]["Total R"].sum() if len(df_sales2)>0 else 0
            sales_vol = round(df_sales2[df_sales2["Customer"]==cust]["Volume m3"].sum(),2) if len(df_sales2)>0 else 0
            owes = df_inv2[(df_inv2["Customer"]==cust) & (df_inv2["Status"].str.contains("Unpaid|Owes", na=False))]["Total R"].sum() if len(df_inv2)>0 else 0
            n_sales = len(df_sales2[df_sales2["Customer"]==cust]) if len(df_sales2)>0 else 0
            cust_rows.append({"Customer": cust, "No. Sales": n_sales, "Total Bought R": sales_total, "Total Volume m3": sales_vol, "Still Owes R": owes, "Status": "OWES - Follow Up!" if owes>0 else "Paid Up - Good Customer"})
        st.dataframe(pd.DataFrame(cust_rows), use_container_width=True)
        st.markdown("### ➕ ADD NEW CUSTOMER - No Limit!")
        cC1,cC2 = st.columns([3,1])
        with cC1:
            L("👤 NEW CUSTOMER NAME")
            new_cust2 = st.text_input("", label_visibility="collapsed", key="new_cust_name_custtab", placeholder="e.g New Builders from Nelspruit...")
        with cC2:
            st.markdown("<p style='color:#3E2723;'>.</p>", unsafe_allow_html=True)
            if st.button("➕ ADD NEW CUSTOMER", key="add_cust_btn_custtab"):
                if new_cust2 and new_cust2 not in st.session_state.customers:
                    st.session_state.customers.append(new_cust2)
                    st.success(f"Added: {new_cust2}!")
                    st.rerun()
                elif new_cust2 in st.session_state.customers:
                    st.warning("Already exists!")
                else:
                    st.error("Type name!")
        st.markdown("### ✏️ FIX MISTAKE - Rename Customer / Delete Customer")
        L("Which Customer To Fix?")
        fix_cust_old = st.selectbox("", st.session_state.customers, label_visibility="collapsed", key="fix_cust_old")
        L("✏️ CORRECT Name - Type Correct Name Here")
        fix_cust_new = st.text_input("", value=fix_cust_old, label_visibility="collapsed", key="fix_cust_new")
        cF1,cF2 = st.columns(2)
        with cF1:
            if st.button("✅ SAVE FIX - Rename Customer", key="save_fix_cust"):
                idx_c = st.session_state.customers.index(fix_cust_old)
                st.session_state.customers[idx_c] = fix_cust_new
                # Update in sales, invoices, quotes too
                for s in st.session_state.sales_logs:
                    if s["Customer"]==fix_cust_old: s["Customer"]=fix_cust_new
                for inv in st.session_state.invoices:
                    if inv["Customer"]==fix_cust_old: inv["Customer"]=fix_cust_new
                for q in st.session_state.quotes:
                    if q["Customer"]==fix_cust_old: q["Customer"]=fix_cust_new
                st.success(f"Renamed {fix_cust_old} -> {fix_cust_new} everywhere!")
                st.rerun()
        with cF2:
            if st.button("🗑️ Delete Customer", key="del_cust"):
                st.session_state.customers.remove(fix_cust_old)
                st.success(f"Deleted {fix_cust_old}")
                st.rerun()
        rows_cust = [f"Customer: {x['Customer']} | Sales: {x['No. Sales']} | Total Bought: R{x['Total Bought R']} | Volume: {x['Total Volume m3']} m3 | Owes: R{x['Still Owes R']} | Status: {x['Status']}" for x in cust_rows]
        st.download_button("📄 Download ALL Customers PDF", data=make_pdf("Customers - ALL", rows_cust), file_name="customers_ALL.pdf", mime="application/pdf", key="pdf_cust_all")

if "🔧 Maintenance" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🔧 Maintenance - What Broke, When, What You Did!")
        m1,m2,m3 = st.columns(3)
        m1.metric("Machines Good", "4 / 6")
        m2.metric("Due Soon", "1 - Band Saw 2")
        m3.metric("Broken", "1 - Planer - Losing 4.68 m3/day!")
        st.dataframe(pd.DataFrame(st.session_state.machines), use_container_width=True)
        st.markdown("### ➕ LOG MAINTENANCE")
        with st.form("maint"):
            c1,c2 = st.columns(2)
            with c1:
                L("📅 DATE")
                maint_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="maint_date")
            with c2:
                L("🔧 MACHINE")
                mach = st.selectbox("", [m["Machine"] for m in st.session_state.machines], label_visibility="collapsed", key="maint_mach")
            c3,c4 = st.columns(2)
            with c3:
                L("🛠️ WHAT WAS DONE?")
                what = st.text_input("", label_visibility="collapsed", key="maint_what", placeholder="Changed blade")
            with c4:
                L("💰 COST R")
                cost = st.number_input("", min_value=0, value=850, label_visibility="collapsed", key="maint_cost")
            L("🗣️ DESCRIPTION *")
            desc_maint = st.text_area("", label_visibility="collapsed", key="maint_desc", placeholder="e.g Blade dull, hit nail...")
            L("✅ AFTER FIX - How Is Machine Now?")
            status_after = st.selectbox("", ["Good - Working 100%", "Better - Working but watch it", "Still Broken - Needs parts / mechanic", "Due for Service Soon"], label_visibility="collapsed", key="maint_status")
            if st.form_submit_button("✅ SAVE MAINTENANCE"):
                if desc_maint and what:
                    st.session_state.maintenance_logs.append({"Date": str(maint_date), "Machine": mach, "What Was Done": what, "Description": desc_maint, "Cost R": cost, "Logged By": role, "Status After": status_after})
                    for mm in st.session_state.machines:
                        if mm["Machine"]==mach:
                            mm["Status"]=status_after
                            mm["Last Service"]=str(maint_date)
                    st.success(f"Saved! {maint_date} - {mach} - {what} - R{cost}")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("Write What Was Done + Description!")
        st.dataframe(pd.DataFrame(st.session_state.maintenance_logs), use_container_width=True)
        if len(st.session_state.maintenance_logs)>0:
            L("Which Maintenance To Fix? (0 = First)")
            edit_m_idx = st.number_input("", min_value=0, max_value=len(st.session_state.maintenance_logs)-1, value=0, label_visibility="collapsed", key="edit_maint_idx")
            cur_m = st.session_state.maintenance_logs[edit_m_idx]
            L(f"🗣️ CORRECT Description - Was: {cur_m['Description'][:60]}")
            fix_m_desc = st.text_input("", value=cur_m["Description"], label_visibility="collapsed", key="fix_maint_desc")
            L("💰 CORRECT Cost R")
            fix_m_cost = st.number_input("", min_value=0, value=int(cur_m["Cost R"]), label_visibility="collapsed", key="fix_maint_cost")
            if st.button("✅ SAVE FIX - Maintenance", key="save_fix_maint"):
                st.session_state.maintenance_logs[edit_m_idx]["Description"] = fix_m_desc
                st.session_state.maintenance_logs[edit_m_idx]["Cost R"] = fix_m_cost
                st.success("Fixed!")
                st.rerun()
        rows_maint = [f"Date: {x['Date']} | Machine: {x['Machine']} | What: {x['What Was Done']} | Description: {x['Description']} | Cost: R{x['Cost R']} | Status After: {x.get('Status After','')} | Logged By: {x.get('Logged By','')}" for x in st.session_state.maintenance_logs]
        st.download_button("📄 Download ALL Maintenance PDF - OLD + NEW", data=make_pdf("Maintenance History - ALL", rows_maint), file_name="maintenance_history_ALL.pdf", mime="application/pdf", key="pdf_maint_all")

if "👷 Foreman - Today" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("👷 Foreman - Today's Work - IN VOLUMES!")
        m1,m2,m3 = st.columns(3)
        m1.metric("Target Today", "6.24 m3", "400 planks 38x114")
        m2.metric("Done So Far", "4.37 m3", "280 planks - 70%")
        m3.metric("Workers", "12 Present / 2 Absent")
        if st.button("✅ Report Day Done"):
            st.success("Day reported - 4.37 m3 done today!")

if "🏭 Production - Volume" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🏭 Production - Schedule Workers - TARGET IN VOLUMES (m3)")
        m1,m2,m3 = st.columns(3)
        m1.metric("Production Today", "4.37 m3 / 6.24 m3", "280 / 400 planks")
        m2.metric("Workers Scheduled", f"{len(st.session_state.schedule)} workers")
        m3.metric("Total Target Volume", f"{round(sum(x.get('Target Vol m3',0) for x in st.session_state.schedule),2)} m3")
        st.dataframe(pd.DataFrame(st.session_state.schedule), use_container_width=True)
        st.markdown("### ➕ SCHEDULE WORKER")
        with st.form("sched_form"):
            c1,c2 = st.columns(2)
            with c1:
                L("📅 DATE")
                sched_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="sched_date")
            with c2:
                L("👷 WORKER NAME")
                w = st.text_input("", label_visibility="collapsed", key="sched_worker", placeholder="Sipho")
            c3,c4 = st.columns(2)
            with c3:
                L("⏰ SHIFT")
                s = st.selectbox("", ["Morning 06:00-14:00","Afternoon 14:00-22:00","Night 22:00-06:00"], label_visibility="collapsed", key="sched_shift")
            with c4:
                L("🔧 MACHINE")
                m = st.selectbox("", ["Band Saw 1","Band Saw 2","Edger","Planer","Kiln 1","Forklift","Wetmill","Drymill"], label_visibility="collapsed", key="sched_mach")
            L("🛠️ TASK")
            t = st.text_input("", label_visibility="collapsed", key="sched_task", placeholder="Cut 38x114")
            c5,c6 = st.columns(2)
            with c5:
                L("🔢 TARGET - Pieces?")
                target_pieces = st.number_input("", min_value=0, value=400, label_visibility="collapsed", key="sched_pieces")
            with c6:
                L("🪵 WHICH SIZE?")
                target_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="sched_prod")
            target_vol = vol_total(target_prod, target_pieces)
            st.info(f"Target Volume = {target_pieces} pieces x {target_prod} = {target_vol:.2f} m3")
            L("🗣️ DESCRIPTION")
            desc = st.text_area("", label_visibility="collapsed", key="sched_desc", placeholder="Cut Pine logs...")
            if st.form_submit_button("✅ SCHEDULE WORKER"):
                if w and t and desc:
                    st.session_state.schedule.append({"Date": str(sched_date), "Worker":w,"Shift":s,"Machine":m,"Task":t,"Target Vol m3":target_vol,"Description":desc})
                    st.success(f"{w} scheduled - Target {target_vol:.2f} m3!")
                    st.rerun()
                else:
                    st.error("Fill Worker, Task and Description!")
        rows_sched = [f"Date: {x.get('Date','')} | Worker: {x['Worker']} | Shift: {x['Shift']} | Machine: {x['Machine']} | Task: {x['Task']} | Target Vol: {x.get('Target Vol m3',0)} m3 | Description: {x['Description']}" for x in st.session_state.schedule]
        st.download_button("📄 Download Production Schedule PDF - OLD + NEW", data=make_pdf("Production Schedule - Volume - ALL", rows_sched), file_name="production_schedule.pdf", mime="application/pdf", key="pdf_schedule_production")

if "🪵 Log Yard - Diameter + Length ONLY" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🪵 Log Yard - DIAMETER + LENGTH ONLY - Your Job!")
        st.success("Sharp sharp Yard Man! Your job is ONLY this: Measure logs with LENGTH + DIAMETER!")
        st.markdown("### 🪵 LOG INTAKE - Measure Logs With Length + Diameter")
        st.info("Truck arrives -> Measure LENGTH (m) + DIAMETER (cm) -> App calculates VOLUME! Vol = 3.14 x (Diameter/2)^2 x Length")
        with st.form("log_intake_form_yard"):
            c1,c2 = st.columns(2)
            with c1:
                L("📅 DATE - When Did Truck Arrive?")
                li_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="li_date_yard")
            with c2:
                L("🚚 SUPPLIER - Who Brought Logs?")
                li_supplier = st.selectbox("", ["Sabie Timber","Graskop Logs","Mkhuhlu Logs","Bushbuckridge Logs","Other"], label_visibility="collapsed", key="li_supplier_yard")
            c3,c4 = st.columns(2)
            with c3:
                L("🌲 SPECIES - Pine / Gum?")
                li_species = st.selectbox("", ["Pine","Gum","Eucalyptus"], label_visibility="collapsed", key="li_species_yard")
            with c4:
                L("🔢 HOW MANY LOGS ON THIS TRUCK / BATCH?")
                li_nologs = st.number_input("", min_value=1, value=25, label_visibility="collapsed", key="li_nologs_yard")
            c5,c6 = st.columns(2)
            with c5:
                L("📏 LENGTH - How Long Is Each Log? (metres) e.g 6.0")
                li_length = st.number_input("", min_value=0.0, value=6.0, step=0.1, label_visibility="collapsed", key="li_length_yard")
            with c6:
                L("⭕ DIAMETER - How Thick? Avg Diameter (cm) e.g 32")
                li_diam = st.number_input("", min_value=0.0, value=32.0, step=1.0, label_visibility="collapsed", key="li_diam_yard")
            vol_one = log_vol_m3(li_diam, li_length)
            vol_total_logs = round(vol_one * li_nologs, 2)
            st.success(f"📦 VOLUME: 1 log = {vol_one} m3 (Diameter {li_diam}cm x Length {li_length}m) | {li_nologs} logs = {vol_total_logs} m3 TOTAL!")
            L("🗣️ DESCRIPTION - Tell Boss About These Logs")
            li_desc = st.text_area("", label_visibility="collapsed", key="li_desc_yard", placeholder="e.g Truck arrived 08:00, logs straight, 2 cracked...")
            if st.form_submit_button("✅ SAVE LOG INTAKE - LENGTH + DIAMETER!"):
                if li_desc:
                    st.session_state.log_intake_logs.append({"Date": str(li_date), "Supplier": li_supplier, "Species": li_species, "No. Logs": li_nologs, "Length m": li_length, "Avg Diameter cm": li_diam, "Vol per Log m3": vol_one, "Total Vol m3": vol_total_logs, "Description": li_desc, "Collected By": role})
                    st.success(f"Saved! {li_nologs} logs = {vol_total_logs} m3 from {li_supplier}!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("Write description!")
        st.markdown("### 📊 ALL Log Intake - OLD + NEW")
        st.dataframe(pd.DataFrame(st.session_state.log_intake_logs), use_container_width=True)
        st.metric("TOTAL LOGS RECEIVED (All Time)", f"{sum(x['Total Vol m3'] for x in st.session_state.log_intake_logs):.2f} m3", f"{sum(x['No. Logs'] for x in st.session_state.log_intake_logs)} logs")
        if len(st.session_state.log_intake_logs)>0:
            st.markdown("### ✏️ FIX MISTAKE - Edit Log Intake")
            L("Which Log Intake To Fix? (0 = First)")
            edit_li_idx = st.number_input("", min_value=0, max_value=len(st.session_state.log_intake_logs)-1, value=0, label_visibility="collapsed", key="edit_li_idx_yard")
            cur_li = st.session_state.log_intake_logs[edit_li_idx]
            st.info(f"Editing: {cur_li['Date']} - {cur_li['Supplier']} - {cur_li['No. Logs']} logs - Length {cur_li['Length m']}m - Diameter {cur_li['Avg Diameter cm']}cm = {cur_li['Total Vol m3']} m3")
            cLI1,cLI2,cLI3 = st.columns(3)
            with cLI1:
                L("📏 CORRECT Length (m)")
                fix_li_len = st.number_input("", min_value=0.0, value=float(cur_li["Length m"]), step=0.1, label_visibility="collapsed", key="fix_li_len_yard")
            with cLI2:
                L("⭕ CORRECT Diameter (cm)")
                fix_li_diam = st.number_input("", min_value=0.0, value=float(cur_li["Avg Diameter cm"]), step=1.0, label_visibility="collapsed", key="fix_li_diam_yard")
            with cLI3:
                L("🔢 CORRECT No. Logs")
                fix_li_n = st.number_input("", min_value=1, value=int(cur_li["No. Logs"]), label_visibility="collapsed", key="fix_li_n_yard")
            if st.button("✅ SAVE FIX - Log Intake", key="save_fix_li_yard"):
                new_vol_one = log_vol_m3(fix_li_diam, fix_li_len)
                new_vol_total = round(new_vol_one * fix_li_n, 2)
                st.session_state.log_intake_logs[edit_li_idx]["Length m"] = fix_li_len
                st.session_state.log_intake_logs[edit_li_idx]["Avg Diameter cm"] = fix_li_diam
                st.session_state.log_intake_logs[edit_li_idx]["No. Logs"] = fix_li_n
                st.session_state.log_intake_logs[edit_li_idx]["Vol per Log m3"] = new_vol_one
                st.session_state.log_intake_logs[edit_li_idx]["Total Vol m3"] = new_vol_total
                st.success(f"Fixed! Now {fix_li_n} logs x {new_vol_one} m3 = {new_vol_total} m3!")
                st.rerun()
        rows_li = [f"Date: {x['Date']} | Supplier: {x['Supplier']} | Species: {x['Species']} | Logs: {x['No. Logs']} | Length: {x['Length m']}m | Diameter: {x['Avg Diameter cm']}cm | Vol/Log: {x['Vol per Log m3']} m3 | Total Vol: {x['Total Vol m3']} m3 | Desc: {x['Description']} | By: {x.get('Collected By','')}" for x in st.session_state.log_intake_logs]
        st.download_button("📄 Download ALL Log Intake PDF - Diameter + Length", data=make_pdf("Log Intake - Length + Diameter - ALL", rows_li), file_name="log_intake_ALL.pdf", mime="application/pdf", key="pdf_log_intake_yard")
        st.download_button("📥 Download Log Intake CSV", data=pd.DataFrame(st.session_state.log_intake_logs).to_csv(index=False).encode('utf-8'), file_name="log_intake_all.csv", mime="text/csv", key="csv_log_intake_yard")

st.markdown("<p style='color:white;text-align:center'>MillPro SA © 2026 - From Log To Money - We Count In m3!</p>", unsafe_allow_html=True)
