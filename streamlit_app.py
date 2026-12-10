import streamlit as st
import pandas as pd
from fpdf import FPDF
import re, math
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
    # Huber: Vol = pi * (d/2)^2 * L, d in metres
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
    st.session_state.maintenance_logs = [
        {"Date": "2026-08-01", "Machine": "Band Saw 1", "What Was Done": "Changed blade", "Description": "Blade dull, changed to new blade", "Cost R": 850, "Logged By": "Maintenance Manager", "Status After": "Good - Working 100%"},
    ]
if "schedule" not in st.session_state:
    st.session_state.schedule = [
        {"Date": str(date.today()), "Worker": "Sipho", "Shift": "Morning 06:00-14:00", "Machine": "Band Saw 1", "Task": "Cut 38x114", "Target Vol m3": 6.24, "Description": "Cut Pine logs for Mkhuhlu - 400 planks = 6.24 m3"},
    ]
if "data_logs" not in st.session_state:
    st.session_state.data_logs = [
        {"Date": "2026-08-05", "Product": "38x114x3.6m", "Counted Pieces": 1200, "Volume m3": 18.71, "Sold Pieces": 50, "Sold Vol m3": 0.78, "Description": "Back Yard near Kiln 1 - Dry Planks - Dry and Ready", "Collected By": "Log Yard Collector", "Where": "Back Yard", "What": "Dry Planks", "How Is It": "Dry and Ready"},
    ]
# === SALES LOGS - FIXED! NOW SALES SAVE! ===
if "sales_logs" not in st.session_state:
    st.session_state.sales_logs = [
        {"Date": "2026-08-05", "Customer": "Mkhuhlu Hardware", "Product": "38x114x3.6m", "Pieces": 200, "Volume m3": 3.12, "Price/piece R": 85, "Total R": 17000, "Payment": "Credit - Owes", "Sold By": "Mill Manager"},
        {"Date": "2026-08-05", "Customer": "Sabie Builders", "Product": "38x114x3.6m", "Pieces": 50, "Volume m3": 0.78, "Price/piece R": 90, "Total R": 4500, "Payment": "Cash", "Sold By": "Mill Manager"},
        {"Date": "2026-08-06", "Customer": "Walk-in", "Product": "50x76x3.6m", "Pieces": 10, "Volume m3": 0.14, "Price/piece R": 95, "Total R": 950, "Payment": "Cash", "Sold By": "Mill Manager"},
    ]
# === NEW SEPARATE COLLECTIONS ===
if "log_intake_logs" not in st.session_state:
    st.session_state.log_intake_logs = [
        {"Date": "2026-08-06", "Supplier": "Sabie Timber", "Species": "Pine", "No. Logs": 25, "Length m": 6.0, "Avg Diameter cm": 32, "Vol per Log m3": 0.4825, "Total Vol m3": 12.06, "Description": "Truck arrived, measured 25 logs, avg 32cm x 6m", "Collected By": "Log Yard Collector"},
    ]
if "recovery_logs" not in st.session_state:
    st.session_state.recovery_logs = [
        {"Date": "2026-08-06", "Shift": "Morning", "Machine": "Band Saw 1", "Logs In Vol m3": 13.30, "Planks Out Pieces": 520, "Planks Out Vol m3": 8.11, "Recovery %": 61.0, "Waste m3": 5.19, "Description": "Good recovery, logs were straight", "Collected By": "Wetmill Manager"},
    ]
if "fingerjoint_logs" not in st.session_state:
    st.session_state.fingerjoint_logs = [
        {"Date": "2026-08-06", "Product": "38x114x3.6m", "Shorts In Pieces": 120, "Shorts Vol m3": 0.62, "Joined Out Pieces": 80, "Joined Out Vol m3": 1.25, "Description": "Joined shorts into 3.6m lengths", "Collected By": "Drymill Manager"},
    ]
if "planer_logs" not in st.session_state:
    st.session_state.planer_logs = [
        {"Date": "2026-08-06", "Product": "38x114x3.6m", "Rough In Pieces": 300, "Rough Vol m3": 4.68, "Planed Out Pieces": 290, "Planed Out Vol m3": 4.52, "Rejected": 10, "Description": "Planed dry 38x114, 10 rejected - cracked", "Collected By": "Drymill Manager"},
    ]
if "stack_logs" not in st.session_state:
    st.session_state.stack_logs = [
        {"Date": "2026-08-06", "Product": "38x114x3.6m", "Location": "Back Yard - Near Kiln", "No. Stacks": 3, "Pieces per Stack": 400, "Total Pieces": 1200, "Total Vol m3": 18.71, "Description": "3 stacks, counted with forklift", "Collected By": "Log Yard Collector"},
    ]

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
        if not txt:
            continue
        pdf.set_x(10)
        pdf.multi_cell(w=190, h=7, text=txt, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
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
if can_see(["ALL","DRYMILL","ASSISTANT"]):
    tabs.append("🔥 Drymill - Volume")
if can_see(["ALL","DRYMILL","ASSISTANT","DATA"]):
    tabs.append("📦 Stock - In Volumes (m3)")
if can_see(["ALL"]):
    tabs.append("💰 Sales - In Volumes (m3)")
if can_see(["ALL","ASSISTANT","FOREMAN","MAINTENANCE"]):
    tabs.append("🔧 Maintenance")
if can_see(["ALL","FOREMAN"]):
    tabs.append("👷 Foreman - Today")
if can_see(["ALL","FOREMAN","ASSISTANT"]):
    tabs.append("🏭 Production - Volume")
if can_see(["ALL","DATA"]):
    tabs.append("📝 Log Yard - All Collections")

selected = st.tabs(tabs)
idx = 0

if "👑 Admin - Logins" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("👑 Admin - All Login Details - FOR LIVE")
        st.warning("DO NOT share this page with workers. Only Mill Manager sees this.")
        st.dataframe(pd.DataFrame([
            {"Role": "Mill Manager", "Username": "millmanager", "Password": "Mill@2026!"},
            {"Role": "Wetmill Manager", "Username": "wetmill", "Password": "wet123"},
            {"Role": "Drymill Manager", "Username": "drymill", "Password": "dry123"},
            {"Role": "Assistant Manager", "Username": "assistant", "Password": "assist123"},
            {"Role": "Foreman", "Username": "foreman", "Password": "fore123"},
            {"Role": "Maintenance Manager", "Username": "maintenance", "Password": "maint123"},
            {"Role": "Log Yard Collector", "Username": "yard", "Password": "yard123"},
            {"Role": "Log Yard Collector (backup)", "Username": "data", "Password": "data123"},
        ]), use_container_width=True)
        rows_admin = ["Mill Manager - millmanager - Mill@2026!", "Wetmill - wetmill - wet123", "Drymill - drymill - dry123", "Assistant - assistant - assist123", "Foreman - foreman - fore123", "Maintenance - maintenance - maint123", "Log Yard - yard - yard123", "Log Yard backup - data - data123"]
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
        st.dataframe(pd.DataFrame([
            {"Log Batch":"SAB-001","Supplier":"Sabie Timber","Logs":25,"Volume m3":8.75,"Species":"Pine"},
            {"Log Batch":"GRS-002","Supplier":"Graskop Logs","Logs":20,"Volume m3":7.00,"Species":"Pine"},
        ]), use_container_width=True)
        rows = ["Logs In Today: 45 Logs = 15.75 m3", "Logs Cut: 38 Logs = 13.30 m3", "Green Planks 38x114: 520 pieces = 8.11 m3", "Recovery: 61 percent"]
        st.download_button("📄 Download Wetmill Volume Report PDF", data=make_pdf("Wetmill Volume Report", rows), file_name="wetmill_report.pdf", mime="application/pdf", key="pdf_wetmill")

if "🔥 Drymill - Volume" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🔥 Drymill - Kiln To Dry Stock - IN VOLUMES (m3)")
        m1,m2,m3 = st.columns(3)
        m1.metric("Kiln 1", "65C - 38x114", "12.50 m3 - 2 days left")
        m2.metric("Kiln 2", "Empty", "0 m3 - Ready to load")
        m3.metric("Planed Today", "300 pieces", "4.68 m3")
        st.dataframe(pd.DataFrame([
            {"Kiln":"Kiln 1","Product":"38x114","Temp":"65C","Pieces":800,"Volume m3":12.48,"Days Left":2},
            {"Kiln":"Kiln 2","Product":"-","Temp":"-","Pieces":0,"Volume m3":0.0,"Days Left":0},
        ]), use_container_width=True)
        rows = ["Kiln 1: 65C - 38x114 - 800 pieces = 12.48 m3 - 2 days left", "Kiln 2: Empty - 0 m3", "Planed Today: 300 pieces = 4.68 m3"]
        st.download_button("📄 Download Drymill Volume Report PDF", data=make_pdf("Drymill Volume Report", rows), file_name="drymill_report.pdf", mime="application/pdf", key="pdf_drymill")

if "📦 Stock - In Volumes (m3)" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("📦 Stock - We Count In CUBES (m3)!")
        df = pd.DataFrame(products_with_vol())
        total_vol = round(df["Volume m3"].sum(),2)
        total_pieces = int(df["Pieces"].sum())
        st.metric("TOTAL STOCK IN YARD", f"{total_vol} m3", f"{total_pieces} pieces in total")
        st.dataframe(df, use_container_width=True)
        if dept in ["ALL","DRYMILL","ASSISTANT"]:
            st.markdown("### ➕ ADD NEW PRODUCT - Fill All Boxes Below")
            with st.form("add_prod"):
                c1,c2,c3,c4 = st.columns(4)
                with c1:
                    L("🪵 SIZE - What Size? e.g 38x114x3.6m")
                    name = st.text_input("", label_visibility="collapsed", key="add_name", placeholder="38x114x3.6m")
                with c2:
                    L("🌲 TIMBER - Pine / Gum?")
                    timber = st.selectbox("", ["Pine","Gum","Eucalyptus"], label_visibility="collapsed", key="add_timber")
                with c3:
                    L("🔢 STOCK - How Many Pieces?")
                    stock = st.number_input("", min_value=0, value=0, label_visibility="collapsed", key="add_stock")
                with c4:
                    L("💰 PRICE - Price Per Piece R?")
                    price = st.number_input("", min_value=0, value=85, label_visibility="collapsed", key="add_price")
                if st.form_submit_button("✅ ADD PRODUCT"):
                    if name:
                        st.session_state.products.append({"Product":name,"Timber":timber,"Stock (pieces)":stock,"Price per piece R":price,"Status":"In Stock" if stock>0 else "Out"})
                        st.success(f"Added {name} - {vol_total(name, stock):.2f} m3!")
                        st.rerun()
                    else:
                        st.error("Write SIZE on top box!")
        rows = [f"{p['Product']} - Pieces: {p['Pieces']} - Volume: {p['Volume m3']} m3 - Price R{p['Price/piece R']}/piece = R{p['Price/m3 R']}/m3 - {p['Status']}" for p in products_with_vol()]
        st.download_button("📄 Download Stock Volume Report PDF", data=make_pdf("Stock Volume Report", rows), file_name="stock_report.pdf", mime="application/pdf", key="pdf_stock_products")

# ===== SALES - FIXED! NOW RECORDS! =====
if "💰 Sales - In Volumes (m3)" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("💰 Sales - Sell In CUBES (m3) - NOW RECORDS EVERY SALE!")
        df_sales = pd.DataFrame(st.session_state.sales_logs)
        total_sales_r = df_sales["Total R"].sum() if len(df_sales)>0 else 0
        total_sales_vol = round(df_sales["Volume m3"].sum(),2) if len(df_sales)>0 else 0
        owing = df_sales[df_sales["Payment"].str.contains("Credit|Owes", na=False)]["Total R"].sum() if len(df_sales)>0 else 0
        m1,m2,m3 = st.columns(3)
        m1.metric("Total Sales Recorded", f"R{total_sales_r}", f"{total_sales_vol} m3 sold")
        m2.metric("Owing Total", f"R{owing}", "Credit / Owes")
        m3.metric("No. Sales Recorded", f"{len(df_sales)} sales", "All saved!")
        st.markdown("### 📊 ALL SALES - OLD + NEW - This Was Missing Before, Now It Records!")
        st.dataframe(df_sales, use_container_width=True)
        st.markdown("### ➕ RECORD A SALE - Fill All Boxes Below - IT WILL SAVE!")
        with st.form("sale"):
            c1,c2,c3 = st.columns(3)
            with c1:
                L("👤 CUSTOMER - Who Bought?")
                cust = st.selectbox("", ["Mkhuhlu Hardware","Sabie Builders","Walk-in","Bushbuckridge Builder"], label_visibility="collapsed", key="sale_cust")
            with c2:
                L("🪵 PRODUCT - What Did They Buy?")
                prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="sale_prod")
            with c3:
                L("🔢 QTY - How Many Pieces?")
                qty = st.number_input("", min_value=1, value=10, label_visibility="collapsed", key="sale_qty")
            L("💰 PAYMENT - Cash or Credit?")
            pay = st.selectbox("", ["Cash","Credit - Owes"], label_visibility="collapsed", key="sale_pay")
            L("📅 DATE - When Was Sale?")
            sale_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="sale_date")
            # Auto price from product
            unit_price = next((p["Price per piece R"] for p in st.session_state.products if p["Product"]==prod), 85)
            L("💰 PRICE PER PIECE R - Change If Different Price For This Customer")
            unit_price_input = st.number_input("", min_value=0, value=int(unit_price), label_visibility="collapsed", key="sale_unit_price")
            sale_vol = vol_total(prod, qty)
            sale_total = qty * unit_price_input
            st.success(f"📦 YOU ARE SELLING: {qty} pieces = {sale_vol:.2f} m3 of {prod} to {cust} for R{sale_total} - {pay} on {sale_date} - Price R{unit_price_input}/piece = R{round(unit_price_input/vol_per_piece(prod),0)}/m3")
            if st.form_submit_button("✅ RECORD SALE - SAVE IT!"):
                # 1. Save sale - THIS WAS MISSING BEFORE!
                st.session_state.sales_logs.append({"Date": str(sale_date), "Customer": cust, "Product": prod, "Pieces": qty, "Volume m3": sale_vol, "Price/piece R": unit_price_input, "Total R": sale_total, "Payment": pay, "Sold By": role})
                # 2. Subtract stock
                for p in st.session_state.products:
                    if p["Product"]==prod:
                        p["Stock (pieces)"]-=qty
                st.success(f"✅ SALE SAVED! {qty} pieces = {sale_vol:.2f} m3 sold to {cust} for R{sale_total} - Check table above, it is there now!")
                st.balloons()
                st.rerun()
        st.markdown("### 🖨️ Download ALL Sales - OLD + NEW")
        rows_sales = [f"Date: {x['Date']} | Customer: {x['Customer']} | Product: {x['Product']} | Pieces: {x['Pieces']} | Volume: {x['Volume m3']} m3 | Price: R{x['Price/piece R']}/piece | Total: R{x['Total R']} | Payment: {x['Payment']} | Sold By: {x.get('Sold By','')}" for x in st.session_state.sales_logs]
        st.download_button("📄 Download ALL Sales PDF - OLD + NEW", data=make_pdf("Sales Report - ALL DATA", rows_sales), file_name="sales_ALL.pdf", mime="application/pdf", key="pdf_sales_all")
        st.download_button("📥 Download ALL Sales As CSV - For Excel", data=pd.DataFrame(st.session_state.sales_logs).to_csv(index=False).encode('utf-8'), file_name="sales_all.csv", mime="text/csv", key="csv_sales")

if "🔧 Maintenance" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🔧 Maintenance - What Broke, When, What You Did!")
        m1,m2,m3 = st.columns(3)
        m1.metric("Machines Good", "4 / 6")
        m2.metric("Due Soon", "1 - Band Saw 2")
        m3.metric("Broken", "1 - Planer - Losing 4.68 m3/day!")
        st.dataframe(pd.DataFrame(st.session_state.machines), use_container_width=True)
        st.markdown("### ➕ LOG MAINTENANCE - Fill All Boxes Below")
        with st.form("maint"):
            c1,c2 = st.columns(2)
            with c1:
                L("📅 DATE - When Did It Happen?")
                maint_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="maint_date")
            with c2:
                L("🔧 MACHINE - Which Machine Broke?")
                mach = st.selectbox("", [m["Machine"] for m in st.session_state.machines], label_visibility="collapsed", key="maint_mach")
            c3,c4 = st.columns(2)
            with c3:
                L("🛠️ WHAT WAS DONE?")
                what = st.text_input("", label_visibility="collapsed", key="maint_what", placeholder="Changed blade")
            with c4:
                L("💰 COST R - How Much?")
                cost = st.number_input("", min_value=0, value=850, label_visibility="collapsed", key="maint_cost")
            L("🗣️ DESCRIPTION - Tell The Boss What Happened! *")
            desc_maint = st.text_area("", label_visibility="collapsed", key="maint_desc", placeholder="e.g Blade was dull, hit a nail, changed blade...")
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
        st.markdown("### 📊 ALL Maintenance History - OLD + NEW")
        st.dataframe(pd.DataFrame(st.session_state.maintenance_logs), use_container_width=True)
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
                L("📅 DATE - Date of Work")
                sched_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="sched_date")
            with c2:
                L("👷 WORKER NAME - e.g Sipho")
                w = st.text_input("", label_visibility="collapsed", key="sched_worker", placeholder="Sipho")
            c3,c4 = st.columns(2)
            with c3:
                L("⏰ SHIFT")
                s = st.selectbox("", ["Morning 06:00-14:00","Afternoon 14:00-22:00","Night 22:00-06:00"], label_visibility="collapsed", key="sched_shift")
            with c4:
                L("🔧 MACHINE")
                m = st.selectbox("", ["Band Saw 1","Band Saw 2","Edger","Planer","Kiln 1","Forklift","Wetmill","Drymill"], label_visibility="collapsed", key="sched_mach")
            L("🛠️ TASK - What Must He Do?")
            t = st.text_input("", label_visibility="collapsed", key="sched_task", placeholder="Cut 38x114")
            c5,c6 = st.columns(2)
            with c5:
                L("🔢 TARGET - How Many Pieces?")
                target_pieces = st.number_input("", min_value=0, value=400, label_visibility="collapsed", key="sched_pieces")
            with c6:
                L("🪵 WHICH SIZE FOR VOLUME?")
                target_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="sched_prod")
            target_vol = vol_total(target_prod, target_pieces)
            st.info(f"Target Volume = {target_pieces} pieces x {target_prod} = {target_vol:.2f} m3")
            L("🗣️ DESCRIPTION")
            desc = st.text_area("", label_visibility="collapsed", key="sched_desc", placeholder="Cut Pine logs for Mkhuhlu order...")
            if st.form_submit_button("✅ SCHEDULE WORKER"):
                if w and t and desc:
                    st.session_state.schedule.append({"Date": str(sched_date), "Worker":w,"Shift":s,"Machine":m,"Task":t,"Target Vol m3":target_vol,"Description":desc})
                    st.success(f"{w} scheduled - Target {target_vol:.2f} m3!")
                    st.rerun()
                else:
                    st.error("Fill Worker, Task and Description!")
        rows_sched = [f"Date: {x.get('Date','')} | Worker: {x['Worker']} | Shift: {x['Shift']} | Machine: {x['Machine']} | Task: {x['Task']} | Target Vol: {x.get('Target Vol m3',0)} m3 | Description: {x['Description']}" for x in st.session_state.schedule]
        st.download_button("📄 Download Production Schedule PDF - OLD + NEW", data=make_pdf("Production Schedule - Volume - ALL", rows_sched), file_name="production_schedule.pdf", mime="application/pdf", key="pdf_schedule_production")

# ===== LOG YARD - ALL COLLECTIONS - KEEP YARD COUNTS + ADD NEW ONES =====
if "📝 Log Yard - All Collections" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🪵 Log Yard - ALL Data Collection - One Place For Every Department!")
        st.write("Yard Counts STAY here! PLUS new collections for other departments - Log Intake, Recovery, Fingerjoint, Planer, Stacks!")
        sub = st.tabs(["📝 1. Yard Counts - KEEP AS IS", "🪵 2. Log Intake - Length + Diameter", "♻️ 3. Volume Recovery", "🤞 4. Fingerjoint", "✨ 5. Planer", "📦 6. Stacks"])

        # --- 1. YARD COUNTS - SAME AS YOUR SCREENSHOT - KEPT! ---
        with sub[0]:
            st.markdown("### ➕ COUNT THE YARD - Fill All Boxes Below - IN VOLUMES + DATE")
            with st.form("collect_form"):
                c1,c2 = st.columns(2)
                with c1:
                    L("📅 DATE - When Did You Count?")
                    yard_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="yard_date")
                with c2:
                    L("🪵 WHAT TIMBER YOU COUNTED? - Which Size?")
                    prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="yard_prod")
                c3,c4 = st.columns(2)
                with c3:
                    L("📦 WHAT IS IT? - Logs or Planks?")
                    what = st.selectbox("", ["🪵 Logs - Still Round", "🌿 Green Planks - Fresh Cut, Still Wet", "☀️ Dry Planks - Ready To Sell", "✨ Planed Planks - Smooth & Ready", "🪓 Offcuts / Shorts"], label_visibility="collapsed", key="yard_what")
                with c4:
                    L("📍 WHERE IN THE YARD YOU COUNTED?")
                    where = st.selectbox("", ["Back Yard - Near Kiln", "Front Yard - Near Gate", "Kiln Side", "Wetmill Side - Fresh Cut", "Drymill Side", "Under Roof / Shed", "Open Yard - No Roof", "Next To Forklift / Loading Bay"], label_visibility="collapsed", key="yard_where")
                L("👀 HOW IS THE TIMBER LOOKING?")
                how = st.selectbox("", ["✅ Dry & Ready - Can Sell Now", "💧 Still Wet - Needs Kiln / Sun", "⚠️ Some Damaged / Cracked", "🔥 In Kiln - Still Drying", "👌 Good & Clean - No Problem", "😟 Mixed - Some Good, Some Bad"], label_visibility="collapsed", key="yard_how")
                c5,c6 = st.columns(2)
                with c5:
                    L("🔢 HOW MANY PIECES YOU COUNTED IN THE YARD?")
                    counted = st.number_input("", min_value=0, value=0, label_visibility="collapsed", key="yard_counted")
                with c6:
                    L("🚚 HOW MANY PIECES LEFT THE YARD TODAY? (Sold / Loaded)")
                    sales_today = st.number_input("", min_value=0, value=0, label_visibility="collapsed", key="yard_sold")
                counted_vol = vol_total(prod, counted)
                sold_vol = vol_total(prod, sales_today)
                st.success(f"📦 VOLUME: You counted {counted} pieces = {counted_vol:.2f} m3 | Sold {sales_today} pieces = {sold_vol:.2f} m3 of {prod} on {yard_date}")
                L("🗣️ TELL THE BOSS WHAT YOU SAW - In Your Own Words")
                desc2 = st.text_area("", label_visibility="collapsed", key="yard_desc", placeholder="e.g Back yard near Kiln 1, counted 3 stacks = 18.71 m3 of 38x114, 20 planks still wet, 5 cracked...")
                if st.form_submit_button("✅ YES, SAVE IT - I COUNTED IT!"):
                    if desc2:
                        full_desc = f"{where} - {what} - {how} - {desc2}"
                        for p in st.session_state.products:
                            if p["Product"]==prod:
                                p["Stock (pieces)"]=counted
                        st.session_state.data_logs.append({"Date": str(yard_date), "Product":prod,"Counted Pieces":counted,"Volume m3":counted_vol,"Sold Pieces":sales_today,"Sold Vol m3":sold_vol,"Description":full_desc,"Collected By":role,"Where":where,"What":what,"How Is It":how})
                        st.success(f"Sharp! Saved! {counted} pieces = {counted_vol:.2f} m3 counted at {where} on {yard_date}")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("Eish! Tell the boss what you saw!")
            st.markdown("### 📊 All Yard Counts - In Volumes (m3) + Date - OLD + NEW")
            st.dataframe(pd.DataFrame(st.session_state.data_logs), use_container_width=True)
            rows_data = [f"Date: {x.get('Date','')} | Product: {x['Product']} | Counted: {x['Counted Pieces']} pieces = {x['Volume m3']} m3 | Sold: {x['Sold Pieces']} pieces = {x['Sold Vol m3']} m3 | Where: {x.get('Where','')} | What: {x.get('What','')} | How: {x.get('How Is It','')} | Saw: {x['Description']} | Counted By: {x.get('Collected By','')}" for x in st.session_state.data_logs]
            st.download_button("📄 Download ALL Yard Counts PDF", data=make_pdf("Log Yard Counts - ALL", rows_data), file_name="log_yard_counts_ALL.pdf", mime="application/pdf", key="pdf_yard_counts")
            st.download_button("📥 Download Yard Counts CSV", data=pd.DataFrame(st.session_state.data_logs).to_csv(index=False).encode('utf-8'), file_name="log_yard_counts.csv", mime="text/csv", key="csv_yard_counts")

        # --- 2. LOG INTAKE - LENGTH + DIAMETER ---
        with sub[1]:
            st.markdown("### 🪵 LOG INTAKE - Measure Logs With Length + Diameter - NEW!")
            st.info("This is for when truck arrives! Measure LENGTH (m) + DIAMETER (cm) - App calculates VOLUME in m3 for you! Formula: Vol = 3.14 x (Diameter/2)^2 x Length")
            with st.form("log_intake_form"):
                c1,c2 = st.columns(2)
                with c1:
                    L("📅 DATE - When Did Truck Arrive?")
                    li_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="li_date")
                with c2:
                    L("🚚 SUPPLIER - Who Brought Logs?")
                    li_supplier = st.selectbox("", ["Sabie Timber","Graskop Logs","Mkhuhlu Logs","Bushbuckridge Logs","Other"], label_visibility="collapsed", key="li_supplier")
                c3,c4 = st.columns(2)
                with c3:
                    L("🌲 SPECIES - Pine / Gum?")
                    li_species = st.selectbox("", ["Pine","Gum","Eucalyptus"], label_visibility="collapsed", key="li_species")
                with c4:
                    L("🔢 HOW MANY LOGS ON THIS TRUCK / BATCH?")
                    li_nologs = st.number_input("", min_value=1, value=25, label_visibility="collapsed", key="li_nologs")
                c5,c6 = st.columns(2)
                with c5:
                    L("📏 LENGTH - How Long Is Each Log? (metres) e.g 6.0")
                    li_length = st.number_input("", min_value=0.0, value=6.0, step=0.1, label_visibility="collapsed", key="li_length")
                with c6:
                    L("⭕ DIAMETER - How Thick? Avg Diameter (cm) e.g 32")
                    li_diam = st.number_input("", min_value=0.0, value=32.0, step=1.0, label_visibility="collapsed", key="li_diam")
                vol_one = log_vol_m3(li_diam, li_length)
                vol_total_logs = round(vol_one * li_nologs, 2)
                st.success(f"📦 VOLUME: 1 log = {vol_one} m3 (Diameter {li_diam}cm x Length {li_length}m) | {li_nologs} logs = {vol_total_logs} m3 TOTAL!")
                L("🗣️ DESCRIPTION - Tell Boss About These Logs")
                li_desc = st.text_area("", label_visibility="collapsed", key="li_desc", placeholder="e.g Truck arrived 08:00, logs straight, 2 logs cracked, measured with tape...")
                if st.form_submit_button("✅ SAVE LOG INTAKE - LENGTH + DIAMETER!"):
                    if li_desc:
                        st.session_state.log_intake_logs.append({"Date": str(li_date), "Supplier": li_supplier, "Species": li_species, "No. Logs": li_nologs, "Length m": li_length, "Avg Diameter cm": li_diam, "Vol per Log m3": vol_one, "Total Vol m3": vol_total_logs, "Description": li_desc, "Collected By": role})
                        st.success(f"Saved! {li_nologs} logs = {vol_total_logs} m3 from {li_supplier}!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("Write description!")
            st.markdown("### 📊 ALL Log Intake - OLD + NEW - With Length + Diameter + Volume")
            st.dataframe(pd.DataFrame(st.session_state.log_intake_logs), use_container_width=True)
            st.metric("TOTAL LOGS RECEIVED (All Time)", f"{sum(x['Total Vol m3'] for x in st.session_state.log_intake_logs):.2f} m3", f"{sum(x['No. Logs'] for x in st.session_state.log_intake_logs)} logs")
            rows_li = [f"Date: {x['Date']} | Supplier: {x['Supplier']} | Species: {x['Species']} | Logs: {x['No. Logs']} | Length: {x['Length m']}m | Diameter: {x['Avg Diameter cm']}cm | Vol/Log: {x['Vol per Log m3']} m3 | Total Vol: {x['Total Vol m3']} m3 | Desc: {x['Description']} | By: {x.get('Collected By','')}" for x in st.session_state.log_intake_logs]
            st.download_button("📄 Download ALL Log Intake PDF", data=make_pdf("Log Intake - Length + Diameter - ALL", rows_li), file_name="log_intake_ALL.pdf", mime="application/pdf", key="pdf_log_intake")

        # --- 3. VOLUME RECOVERY ---
        with sub[2]:
            st.markdown("### ♻️ VOLUME RECOVERY - Logs In vs Planks Out - How Good Is The Saw?")
            st.info("Recovery = Planks Out / Logs In x 100. Good mill = 55-65%. If low, logs are crooked or blade dull!")
            with st.form("recovery_form"):
                c1,c2 = st.columns(2)
                with c1:
                    L("📅 DATE")
                    rec_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="rec_date")
                with c2:
                    L("⏰ SHIFT - Morning / Afternoon?")
                    rec_shift = st.selectbox("", ["Morning 06:00-14:00","Afternoon 14:00-22:00","Night 22:00-06:00"], label_visibility="collapsed", key="rec_shift")
                c3,c4 = st.columns(2)
                with c3:
                    L("🔧 MACHINE - Which Saw Cut?")
                    rec_mach = st.selectbox("", ["Band Saw 1","Band Saw 2","Edger"], label_visibility="collapsed", key="rec_mach")
                with c4:
                    L("🪵 LOGS IN - Volume In (m3) - From Log Intake")
                    rec_in = st.number_input("", min_value=0.0, value=13.30, step=0.1, label_visibility="collapsed", key="rec_in")
                c5,c6 = st.columns(2)
                with c5:
                    L("📦 PLANKS OUT - How Many Pieces Cut?")
                    rec_pieces = st.number_input("", min_value=0, value=520, label_visibility="collapsed", key="rec_pieces")
                with c6:
                    L("🪵 WHICH SIZE DID YOU CUT?")
                    rec_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="rec_prod")
                rec_out_vol = vol_total(rec_prod, rec_pieces)
                rec_pct = round((rec_out_vol / rec_in * 100), 1) if rec_in>0 else 0
                rec_waste = round(rec_in - rec_out_vol, 2)
                st.success(f"♻️ RECOVERY: In {rec_in} m3 -> Out {rec_out_vol} m3 ({rec_pieces} pieces) = {rec_pct}% Recovery | Waste {rec_waste} m3 (sawdust + slabs)")
                L("🗣️ DESCRIPTION - Why Recovery High / Low?")
                rec_desc = st.text_area("", label_visibility="collapsed", key="rec_desc", placeholder="e.g Logs were straight, blade sharp, good recovery. OR Logs crooked, many slabs...")
                if st.form_submit_button("✅ SAVE RECOVERY!"):
                    if rec_desc:
                        st.session_state.recovery_logs.append({"Date": str(rec_date), "Shift": rec_shift, "Machine": rec_mach, "Logs In Vol m3": rec_in, "Planks Out Pieces": rec_pieces, "Planks Out Vol m3": rec_out_vol, "Recovery %": rec_pct, "Waste m3": rec_waste, "Description": rec_desc, "Collected By": role})
                        st.success(f"Saved! Recovery {rec_pct}% - {rec_out_vol} m3 out of {rec_in} m3!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("Write description!")
            st.markdown("### 📊 ALL Recovery Records - OLD + NEW")
            st.dataframe(pd.DataFrame(st.session_state.recovery_logs), use_container_width=True)
            rows_rec = [f"Date: {x['Date']} | Shift: {x['Shift']} | Machine: {x['Machine']} | Logs In: {x['Logs In Vol m3']} m3 | Planks Out: {x['Planks Out Pieces']} pieces = {x['Planks Out Vol m3']} m3 | Recovery: {x['Recovery %']}% | Waste: {x['Waste m3']} m3 | Desc: {x['Description']} | By: {x.get('Collected By','')}" for x in st.session_state.recovery_logs]
            st.download_button("📄 Download ALL Recovery PDF", data=make_pdf("Volume Recovery - ALL", rows_rec), file_name="recovery_ALL.pdf", mime="application/pdf", key="pdf_recovery")

        # --- 4. FINGERJOINT ---
        with sub[3]:
            st.markdown("### 🤞 FINGERJOINT - Turn Shorts Into Long Planks!")
            st.info("Fingerjoint = Take SHORT offcuts that nobody buys, join them, make LONG planks you CAN sell! No waste!")
            with st.form("fj_form"):
                c1,c2 = st.columns(2)
                with c1:
                    L("📅 DATE")
                    fj_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="fj_date")
                with c2:
                    L("🪵 PRODUCT - What Did You Join Into?")
                    fj_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="fj_prod")
                c3,c4 = st.columns(2)
                with c3:
                    L("🪓 SHORTS IN - How Many Short Pieces Went In?")
                    fj_in_pieces = st.number_input("", min_value=0, value=120, label_visibility="collapsed", key="fj_in")
                with c4:
                    L("🤞 JOINED OUT - How Many Long Pieces Came Out?")
                    fj_out_pieces = st.number_input("", min_value=0, value=80, label_visibility="collapsed", key="fj_out")
                # Shorts are half length approx - use half volume for in
                fj_in_vol = round(vol_total(fj_prod, fj_in_pieces) * 0.5, 2)
                fj_out_vol = vol_total(fj_prod, fj_out_pieces)
                st.success(f"🤞 FINGERJOINT: In {fj_in_pieces} shorts = {fj_in_vol} m3 -> Out {fj_out_pieces} long planks = {fj_out_vol} m3")
                L("🗣️ DESCRIPTION")
                fj_desc = st.text_area("", label_visibility="collapsed", key="fj_desc", placeholder="e.g Joined shorts into 3.6m, glue good, 2 joints failed...")
                if st.form_submit_button("✅ SAVE FINGERJOINT!"):
                    if fj_desc:
                        st.session_state.fingerjoint_logs.append({"Date": str(fj_date), "Product": fj_prod, "Shorts In Pieces": fj_in_pieces, "Shorts Vol m3": fj_in_vol, "Joined Out Pieces": fj_out_pieces, "Joined Out Vol m3": fj_out_vol, "Description": fj_desc, "Collected By": role})
                        st.success(f"Saved! {fj_out_pieces} fingerjoint planks = {fj_out_vol} m3!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("Write description!")
            st.markdown("### 📊 ALL Fingerjoint Records")
            st.dataframe(pd.DataFrame(st.session_state.fingerjoint_logs), use_container_width=True)
            rows_fj = [f"Date: {x['Date']} | Product: {x['Product']} | Shorts In: {x['Shorts In Pieces']} pieces = {x['Shorts Vol m3']} m3 | Joined Out: {x['Joined Out Pieces']} pieces = {x['Joined Out Vol m3']} m3 | Desc: {x['Description']} | By: {x.get('Collected By','')}" for x in st.session_state.fingerjoint_logs]
            st.download_button("📄 Download ALL Fingerjoint PDF", data=make_pdf("Fingerjoint - ALL", rows_fj), file_name="fingerjoint_ALL.pdf", mime="application/pdf", key="pdf_fj")

        # --- 5. PLANER ---
        with sub[4]:
            st.markdown("### ✨ PLANER - Rough To Smooth - How Many Planed Today?")
            with st.form("planer_form"):
                c1,c2 = st.columns(2)
                with c1:
                    L("📅 DATE")
                    pl_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="pl_date")
                with c2:
                    L("🪵 PRODUCT - What Did You Plane?")
                    pl_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="pl_prod")
                c3,c4 = st.columns(2)
                with c3:
                    L("🌿 ROUGH IN - How Many Rough Pieces Went In?")
                    pl_in = st.number_input("", min_value=0, value=300, label_visibility="collapsed", key="pl_in")
                with c4:
                    L("✨ PLANED OUT - How Many Smooth Pieces Came Out?")
                    pl_out = st.number_input("", min_value=0, value=290, label_visibility="collapsed", key="pl_out")
                L("❌ REJECTED - How Many Rejected / Cracked?")
                pl_rej = st.number_input("", min_value=0, value=10, label_visibility="collapsed", key="pl_rej")
                pl_in_vol = vol_total(pl_prod, pl_in)
                pl_out_vol = vol_total(pl_prod, pl_out)
                st.success(f"✨ PLANER: In {pl_in} pieces = {pl_in_vol} m3 -> Out {pl_out} pieces = {pl_out_vol} m3 | Rejected {pl_rej}")
                L("🗣️ DESCRIPTION")
                pl_desc = st.text_area("", label_visibility="collapsed", key="pl_desc", placeholder="e.g Planed dry 38x114, 10 cracked, blade good...")
                if st.form_submit_button("✅ SAVE PLANER!"):
                    if pl_desc:
                        st.session_state.planer_logs.append({"Date": str(pl_date), "Product": pl_prod, "Rough In Pieces": pl_in, "Rough Vol m3": pl_in_vol, "Planed Out Pieces": pl_out, "Planed Out Vol m3": pl_out_vol, "Rejected": pl_rej, "Description": pl_desc, "Collected By": role})
                        st.success(f"Saved! Planed {pl_out} pieces = {pl_out_vol} m3!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("Write description!")
            st.markdown("### 📊 ALL Planer Records")
            st.dataframe(pd.DataFrame(st.session_state.planer_logs), use_container_width=True)
            rows_pl = [f"Date: {x['Date']} | Product: {x['Product']} | Rough In: {x['Rough In Pieces']} pieces = {x['Rough Vol m3']} m3 | Planed Out: {x['Planed Out Pieces']} pieces = {x['Planed Out Vol m3']} m3 | Rejected: {x['Rejected']} | Desc: {x['Description']} | By: {x.get('Collected By','')}" for x in st.session_state.planer_logs]
            st.download_button("📄 Download ALL Planer PDF", data=make_pdf("Planer - ALL", rows_pl), file_name="planer_ALL.pdf", mime="application/pdf", key="pdf_planer")

        # --- 6. STACKS ---
        with sub[5]:
            st.markdown("### 📦 STACKS - Count By Stack, Not By Piece - Faster!")
            st.info("Stacks = Big piles! Don't count 1200 pieces one by one! Count 3 stacks x 400 = 1200! Much faster for yard man!")
            with st.form("stack_form"):
                c1,c2 = st.columns(2)
                with c1:
                    L("📅 DATE")
                    st_date = st.date_input("", value=date.today(), label_visibility="collapsed", key="st_date")
                with c2:
                    L("🪵 PRODUCT - What Is In The Stack?")
                    st_prod = st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="st_prod")
                c3,c4 = st.columns(2)
                with c3:
                    L("📍 LOCATION - Where Is The Stack?")
                    st_loc = st.selectbox("", ["Back Yard - Near Kiln", "Front Yard - Near Gate", "Kiln Side", "Wetmill Side", "Drymill Side", "Under Roof / Shed", "Open Yard"], label_visibility="collapsed", key="st_loc")
                with c4:
                    L("📦 HOW MANY STACKS?")
                    st_nostacks = st.number_input("", min_value=1, value=3, label_visibility="collapsed", key="st_nostacks")
                L("🔢 PIECES PER STACK - How Many In 1 Stack?")
                st_per = st.number_input("", min_value=1, value=400, label_visibility="collapsed", key="st_per")
                st_total_pieces = st_nostacks * st_per
                st_total_vol = vol_total(st_prod, st_total_pieces)
                st.success(f"📦 STACKS: {st_nostacks} stacks x {st_per} pieces = {st_total_pieces} pieces = {st_total_vol:.2f} m3 of {st_prod} at {st_loc}")
                L("🗣️ DESCRIPTION")
                st_desc = st.text_area("", label_visibility="collapsed", key="st_desc", placeholder="e.g 3 stacks, counted with forklift, stacks neat, covered...")
                if st.form_submit_button("✅ SAVE STACKS!"):
                    if st_desc:
                        st.session_state.stack_logs.append({"Date": str(st_date), "Product": st_prod, "Location": st_loc, "No. Stacks": st_nostacks, "Pieces per Stack": st_per, "Total Pieces": st_total_pieces, "Total Vol m3": st_total_vol, "Description": st_desc, "Collected By": role})
                        st.success(f"Saved! {st_nostacks} stacks = {st_total_pieces} pieces = {st_total_vol:.2f} m3!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("Write description!")
            st.markdown("### 📊 ALL Stack Records")
            st.dataframe(pd.DataFrame(st.session_state.stack_logs), use_container_width=True)
            rows_st = [f"Date: {x['Date']} | Product: {x['Product']} | Location: {x['Location']} | Stacks: {x['No. Stacks']} x {x['Pieces per Stack']} = {x['Total Pieces']} pieces = {x['Total Vol m3']} m3 | Desc: {x['Description']} | By: {x.get('Collected By','')}" for x in st.session_state.stack_logs]
            st.download_button("📄 Download ALL Stacks PDF", data=make_pdf("Stacks - ALL", rows_st), file_name="stacks_ALL.pdf", mime="application/pdf", key="pdf_stacks")

st.markdown("<p style='color:white;text-align:center'>MillPro SA © 2026 - From Log To Money - We Count In m3!</p>", unsafe_allow_html=True)
