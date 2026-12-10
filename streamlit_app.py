import streamlit as st
import pandas as pd
from fpdf import FPDF
import re

st.set_page_config(page_title="MillPro SA - From Log To Money", layout="wide")

st.markdown("""
<style>
.stApp { background-color: #3E2723; }
h1,h2,h3 { color: #FFD54F !important; }
div[data-testid="stMetric"] { background-color: #FFF8E1; border-radius: 10px; padding: 10px; }
.stButton>button { background-color: #8D6E63; color: white; border-radius: 10px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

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
        # LOGIN DETAILS ARE NOW HIDDEN ON LOGIN PAGE FOR LIVE - ONLY ADMIN SEES THEM INSIDE
        st.warning("Ask your Mill Manager for your username and password.")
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

if "products" not in st.session_state:
    st.session_state.products = [
        {"Product": "38x114x3.6m", "Timber": "Pine", "Stock": 1200, "Price": 85, "Status": "In Stock"},
        {"Product": "50x76x3.6m", "Timber": "Pine", "Stock": 800, "Price": 65, "Status": "In Stock"},
        {"Product": "76x76x3.0m", "Timber": "Gum", "Stock": 150, "Price": 120, "Status": "Low"},
        {"Product": "38x114x6.0m", "Timber": "Pine", "Stock": 0, "Price": 145, "Status": "Out"},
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
if "schedule" not in st.session_state:
    st.session_state.schedule = [
        {"Worker": "Sipho", "Shift": "Morning 06:00-14:00", "Machine": "Band Saw 1", "Task": "Cut 38x114", "Description": "Cut Pine logs for Mkhuhlu Hardware order"},
        {"Worker": "Thabo", "Shift": "Morning 06:00-14:00", "Machine": "Band Saw 2", "Task": "Cut 50x76", "Description": "Cut Gum logs for Sabie Builders"},
        {"Worker": "Jabu", "Shift": "Morning 06:00-14:00", "Machine": "Edger", "Task": "Edge planks", "Description": "Edge all green planks from yesterday"},
        {"Worker": "Musa", "Shift": "Afternoon 14:00-22:00", "Machine": "Planer", "Task": "Plane 38x114", "Description": "Plane dry 38x114 for walk-in customers"},
    ]
if "data_logs" not in st.session_state:
    st.session_state.data_logs = [
        {"Product": "38x114x3.6m", "Counted Stock": 1200, "Sales Today": 50, "Description": "Counted at back yard, Kiln 1 still wet", "Collected By": "Log Yard Collector"},
    ]

def can_see(allowed):
    return dept == "ALL" or dept in allowed

def clean_text(t):
    s = str(t)
    s = s.replace("°", " deg ").replace("✅", "[OK]").replace("⚠️", "[!]").replace("❌", "[OUT]").replace("🟢", "[OK]").replace("🟡", "[!]").replace("🔴", "[BROKEN]")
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

tabs = []
if can_see(["ALL"]):
    tabs.append("👑 Admin - Logins")
if can_see(["ALL","WETMILL","ASSISTANT","FOREMAN"]):
    tabs.append("🪵 Wetmill")
if can_see(["ALL","DRYMILL","ASSISTANT"]):
    tabs.append("🔥 Drymill")
if can_see(["ALL","DRYMILL","ASSISTANT","DATA"]):
    tabs.append("📦 Products & Stock")
if can_see(["ALL"]):
    tabs.append("💰 Sales & Customers")
if can_see(["ALL","ASSISTANT","FOREMAN","MAINTENANCE"]):
    tabs.append("🔧 Maintenance")
if can_see(["ALL","FOREMAN"]):
    tabs.append("👷 Foreman - Today")
if can_see(["ALL","FOREMAN","ASSISTANT"]):
    tabs.append("🏭 Production & Scheduling")
if can_see(["ALL","DATA"]):
    tabs.append("📝 Log Yard Collection")

selected = st.tabs(tabs)
idx = 0

# === ADMIN - LOGINS - MILL MANAGER ONLY ===
if "👑 Admin - Logins" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("👑 Admin - All Login Details - FOR LIVE")
        st.warning("DO NOT share this page with workers. Only Mill Manager sees this. Give each worker ONLY his own login.")
        st.markdown("### 🔑 LIVE LOGIN DETAILS - Give to your team")
        st.dataframe(pd.DataFrame([
            {"Role": "Mill Manager", "Username": "millmanager", "Password": "Mill@2026!", "Sees": "EVERYTHING - All tabs + Admin"},
            {"Role": "Wetmill Manager", "Username": "wetmill", "Password": "wet123", "Sees": "Wetmill + Production"},
            {"Role": "Drymill Manager", "Username": "drymill", "Password": "dry123", "Sees": "Drymill + Products"},
            {"Role": "Assistant Manager", "Username": "assistant", "Password": "assist123", "Sees": "Wetmill, Drymill, Products, Maintenance, Production"},
            {"Role": "Foreman", "Username": "foreman", "Password": "fore123", "Sees": "Wetmill, Maintenance, Foreman Today, Production"},
            {"Role": "Maintenance Manager", "Username": "maintenance", "Password": "maint123", "Sees": "Maintenance only"},
            {"Role": "Log Yard Collector", "Username": "yard", "Password": "yard123", "Sees": "Products + Log Yard Collection"},
            {"Role": "Log Yard Collector (backup)", "Username": "data", "Password": "data123", "Sees": "Products + Log Yard Collection"},
        ]), use_container_width=True)
        st.markdown("### 📋 Copy & Send To Workers - WhatsApp Message")
        st.code("""MillPro SA - YOUR LOGIN - Do not share!
Mill Manager: millmanager / Mill@2026!
Wetmill: wetmill / wet123
Drymill: drymill / dry123
Assistant: assistant / assist123
Foreman: foreman / fore123
Maintenance: maintenance / maint123
Log Yard Collector: yard / yard123
""", language="text")
        rows_admin = ["Mill Manager - millmanager - Mill@2026! - Sees Everything", "Wetmill Manager - wetmill - wet123", "Drymill Manager - drymill - dry123", "Assistant Manager - assistant - assist123", "Foreman - foreman - fore123", "Maintenance Manager - maintenance - maint123", "Log Yard Collector - yard - yard123", "Log Yard Collector backup - data - data123"]
        st.download_button("📄 Download Login Details PDF", data=make_pdf("MillPro SA - Login Details - ADMIN ONLY", rows_admin), file_name="MillPro_Logins_ADMIN.pdf", mime="application/pdf", key="pdf_admin_logins")

if "🪵 Wetmill" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Wetmill - Logs To Green Planks")
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Logs In Today", "45 Logs")
        m2.metric("Logs Cut", "38 Logs")
        m3.metric("Green Planks 38x114", "520")
        m4.metric("Workers Present", "8 / 10")
        st.dataframe(pd.DataFrame([{"Log Batch":"SAB-001","Supplier":"Sabie Timber","Logs":25,"Species":"Pine"},{"Log Batch":"GRS-002","Supplier":"Graskop Logs","Logs":20,"Species":"Pine"}]), use_container_width=True)
        rows = ["Logs In Today: 45", "Logs Cut: 38", "Green Planks 38x114: 520", "Workers Present: 8/10"]
        st.download_button("📄 Download Wetmill Report PDF", data=make_pdf("Wetmill Report", rows), file_name="wetmill_report.pdf", mime="application/pdf", key="pdf_wetmill")

if "🔥 Drymill" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Drymill - Kiln To Dry Stock")
        m1,m2,m3 = st.columns(3)
        m1.metric("Kiln 1", "65C - 38x114 - 2 days left")
        m2.metric("Kiln 2", "Empty - Ready to load")
        m3.metric("Planed Today", "300 planks")
        st.dataframe(pd.DataFrame([{"Kiln":"Kiln 1","Product":"38x114","Temp":"65C","Days Left":2},{"Kiln":"Kiln 2","Product":"-","Temp":"-","Days Left":0}]), use_container_width=True)
        rows = ["Kiln 1: 65C - 38x114 - 2 days left", "Kiln 2: Empty", "Planed Today: 300 planks"]
        st.download_button("📄 Download Drymill Report PDF", data=make_pdf("Drymill Report", rows), file_name="drymill_report.pdf", mime="application/pdf", key="pdf_drymill")

if "📦 Products & Stock" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Products - Stock By Size")
        st.dataframe(pd.DataFrame(st.session_state.products), use_container_width=True)
        if dept in ["ALL","DRYMILL","ASSISTANT"]:
            with st.form("add_prod"):
                c1,c2,c3,c4 = st.columns(4)
                name = c1.text_input("Size e.g 38x114x3.6m")
                timber = c2.selectbox("Timber", ["Pine","Gum","Eucalyptus"])
                stock = c3.number_input("Stock", min_value=0, value=0)
                price = c4.number_input("Price R", min_value=0, value=85)
                if st.form_submit_button("Add Product"):
                    if name:
                        st.session_state.products.append({"Product":name,"Timber":timber,"Stock":stock,"Price":price,"Status":"In Stock" if stock>0 else "Out"})
                        st.success(f"Added {name}!")
                        st.rerun()
        rows = [f"{p['Product']} - Stock: {p['Stock']} - Price R{p['Price']} - {p['Status']}" for p in st.session_state.products]
        st.download_button("📄 Download Stock Report PDF", data=make_pdf("Stock Report", rows), file_name="stock_report.pdf", mime="application/pdf", key="pdf_stock_products")

if "💰 Sales & Customers" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Sales - Sell Same Product To Different Customers")
        m1,m2,m3 = st.columns(3)
        m1.metric("Sales Today", "R22,450")
        m2.metric("Owing Total", "R17,000")
        m3.metric("Best Seller", "38x114")
        st.dataframe(pd.DataFrame([
            {"Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Qty":200,"Price":85,"Total":17000,"Payment":"Credit - Owes"},
            {"Customer":"Sabie Builders","Product":"38x114x3.6m","Qty":50,"Price":90,"Total":4500,"Payment":"Cash"},
            {"Customer":"Walk-in","Product":"50x76x3.6m","Qty":10,"Price":95,"Total":950,"Payment":"Cash"},
        ]), use_container_width=True)
        with st.form("sale"):
            c1,c2,c3 = st.columns(3)
            cust = c1.selectbox("Customer", ["Mkhuhlu Hardware","Sabie Builders","Walk-in","Bushbuckridge Builder"])
            prod = c2.selectbox("Product", [p["Product"] for p in st.session_state.products])
            qty = c3.number_input("Qty", min_value=1, value=10)
            pay = st.selectbox("Payment", ["Cash","Credit"])
            if st.form_submit_button("Record Sale"):
                for p in st.session_state.products:
                    if p["Product"]==prod:
                        p["Stock"]-=qty
                st.success(f"Sold {qty}x {prod} to {cust} - {pay}!")
                st.rerun()
        rows = ["Mkhuhlu Hardware - 38x114x3.6m - 200 - R17000 - Owes", "Sabie Builders - 38x114x3.6m - 50 - R4500 - Cash", "Walk-in - 50x76x3.6m - 10 - R950 - Cash"]
        st.download_button("📄 Download Sales Report PDF", data=make_pdf("Sales Report", rows), file_name="sales_report.pdf", mime="application/pdf", key="pdf_sales")

if "🔧 Maintenance" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Maintenance Dashboard")
        m1,m2,m3 = st.columns(3)
        m1.metric("Machines Good", "4 / 6")
        m2.metric("Due Soon", "1 - Band Saw 2")
        m3.metric("Broken", "1 - Planer")
        st.dataframe(pd.DataFrame(st.session_state.machines), use_container_width=True)
        with st.form("maint"):
            c1,c2,c3 = st.columns(3)
            mach = c1.selectbox("Machine", [m["Machine"] for m in st.session_state.machines])
            what = c2.text_input("What was done? e.g Changed blade")
            cost = c3.number_input("Cost R", min_value=0, value=850)
            if st.form_submit_button("Save Maintenance"):
                st.success(f"Logged: {mach} - {what} - R{cost}")
                st.rerun()
        rows = [f"{m['Machine']} - {m['Status']} - Next Due: {m['Next Due']} - Cost R{m['Cost']}" for m in st.session_state.machines]
        st.download_button("📄 Download Maintenance Report PDF", data=make_pdf("Maintenance Report", rows), file_name="maintenance_report.pdf", mime="application/pdf", key="pdf_maint")

if "👷 Foreman - Today" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Foreman - Today's Work")
        m1,m2,m3 = st.columns(3)
        m1.metric("Target Today", "400 planks 38x114")
        m2.metric("Done So Far", "280 planks")
        m3.metric("Workers", "12 Present / 2 Absent")
        st.write("**Workers:** 12 present, 2 absent")
        st.write("**Machines:** Band Saw 1 Working, Band Saw 2 Blade Dull, Planer Broken - Call Mechanic")
        if st.button("✅ Report Day Done"):
            st.success("Day reported to Mill Manager!")

if "🏭 Production & Scheduling" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🏭 Production - Schedule Workers")
        st.write("This is PRODUCTION. Here the Foreman schedules WHO works WHERE, on WHICH machine, and WHAT they must do.")
        m1,m2,m3 = st.columns(3)
        m1.metric("Production Today", "280 / 400 planks")
        m2.metric("Workers Scheduled", f"{len(st.session_state.schedule)} workers")
        m3.metric("Machines In Use", "4 / 6")
        st.markdown("### 📋 Today's Worker Schedule")
        st.dataframe(pd.DataFrame(st.session_state.schedule), use_container_width=True)
        st.markdown("### ➕ Schedule Worker - Assign Worker To Production")
        with st.form("sched_form"):
            c1,c2 = st.columns(2)
            w = c1.text_input("Worker Name * e.g Sipho")
            s = c2.selectbox("Shift *", ["Morning 06:00-14:00","Afternoon 14:00-22:00","Night 22:00-06:00"])
            c3,c4 = st.columns(2)
            m = c3.selectbox("Machine *", ["Band Saw 1","Band Saw 2","Edger","Planer","Kiln 1","Forklift","Wetmill","Drymill"])
            t = c4.text_input("Task * e.g Cut 38x114")
            desc = st.text_area("Description * e.g Cut Pine logs for Mkhuhlu Hardware order, must finish 200 planks before lunch", placeholder="Write full description here...")
            if st.form_submit_button("✅ Schedule Worker"):
                if w and t and desc:
                    st.session_state.schedule.append({"Worker":w,"Shift":s,"Machine":m,"Task":t,"Description":desc})
                    st.success(f"{w} scheduled on {m} - {t}!")
                    st.rerun()
                else:
                    st.error("Please fill Worker, Task and Description!")
        st.markdown("### 🖨️ Print / Download Schedule")
        rows_sched = [f"Worker: {x['Worker']} | Shift: {x['Shift']} | Machine: {x['Machine']} | Task: {x['Task']} | Description: {x['Description']}" for x in st.session_state.schedule]
        st.download_button("📄 Download / Print Production Schedule PDF", data=make_pdf("Production Schedule - Worker Scheduling", rows_sched), file_name="production_schedule.pdf", mime="application/pdf", key="pdf_schedule_production")

if "📝 Log Yard Collection" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("📝 Log Yard Collection - Stock & Sales Capture")
        st.write("You are the LOG YARD COLLECTOR. You walk in the yard, count logs, count planks, count sales.")
        st.markdown("### ➕ Collect Yard Data - New Entry")
        with st.form("collect_form"):
            c1,c2,c3 = st.columns(3)
            prod = c1.selectbox("Product Counted *", [p["Product"] for p in st.session_state.products])
            counted = c2.number_input("Counted Stock *", min_value=0, value=0)
            sales_today = c3.number_input("Sales Today Qty *", min_value=0, value=0)
            desc2 = st.text_area("Description * e.g Counted at back yard near Kiln 1, 20 planks were wet, 5 damaged", placeholder="Where did you count? What did you see? Any problem?")
            if st.form_submit_button("💾 Save Yard Data"):
                if desc2:
                    for p in st.session_state.products:
                        if p["Product"]==prod:
                            p["Stock"]=counted
                    st.session_state.data_logs.append({"Product":prod,"Counted Stock":counted,"Sales Today":sales_today,"Description":desc2,"Collected By":role})
                    st.success(f"Saved! {prod} stock updated to {counted}, sales {sales_today}")
                    st.rerun()
                else:
                    st.error("Please write Description!")
        st.markdown("### 📊 All Log Yard Logs - Who Collected What")
        st.dataframe(pd.DataFrame(st.session_state.data_logs), use_container_width=True)
        st.markdown("### 📦 Current Stock After Counting")
        st.dataframe(pd.DataFrame(st.session_state.products), use_container_width=True)
        st.markdown("### 🖨️ Print / Download Yard Report")
        rows_data = [f"Product: {x['Product']} | Counted Stock: {x['Counted Stock']} | Sales Today: {x['Sales Today']} | Description: {x['Description']} | Collected By: {x.get('Collected By','Log Yard Collector')}" for x in st.session_state.data_logs]
        st.download_button("📄 Download / Print Log Yard Report PDF", data=make_pdf("Log Yard Collection Report", rows_data), file_name="log_yard_report.pdf", mime="application/pdf", key="pdf_yard_collection")

st.markdown("<p style='color:white;text-align:center'>MillPro SA © 2026 - From Log To Money</p>", unsafe_allow_html=True)
