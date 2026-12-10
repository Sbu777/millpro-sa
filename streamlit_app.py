import streamlit as st
import pandas as pd
from fpdf import FPDF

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

# --- USERS + DEPARTMENTS ---
USERS = {
    "millmanager": {"pass": "Mill@2026!", "role": "Mill Manager", "dept": "ALL"},
    "wetmill": {"pass": "wet123", "role": "Wetmill Manager", "dept": "WETMILL"},
    "drymill": {"pass": "dry123", "role": "Drymill Manager", "dept": "DRYMILL"},
    "assistant": {"pass": "assist123", "role": "Assistant Manager", "dept": "ASSISTANT"},
    "foreman": {"pass": "fore123", "role": "Foreman", "dept": "FOREMAN"},
    "maintenance": {"pass": "maint123", "role": "Maintenance Manager", "dept": "MAINTENANCE"},
    "data": {"pass": "data123", "role": "Data Collector", "dept": "DATA"},
}

if "user" not in st.session_state:
    st.session_state.user = None

# --- LOGIN ---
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
        st.info("Test: millmanager / Mill@2026! | wetmill / wet123 | drymill / dry123 | assistant / assist123 | foreman / fore123 | maintenance / maint123 | data / data123")
    st.stop()

user = st.session_state.user
role = USERS[user]["role"]
dept = USERS[user]["dept"]

# --- TOP BAR ---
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
        {"Product": "38x114x3.6m", "Timber": "Pine", "Stock": 1200, "Price": 85, "Status": "✅ In Stock"},
        {"Product": "50x76x3.6m", "Timber": "Pine", "Stock": 800, "Price": 65, "Status": "✅ In Stock"},
        {"Product": "76x76x3.0m", "Timber": "Gum", "Stock": 150, "Price": 120, "Status": "⚠️ Low"},
        {"Product": "38x114x6.0m", "Timber": "Pine", "Stock": 0, "Price": 145, "Status": "❌ Out"},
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
if "schedule" not in st.session_state:
    st.session_state.schedule = [
        {"Worker": "Sipho", "Shift": "Morning 06:00-14:00", "Machine": "Band Saw 1", "Task": "Cut 38x114"},
        {"Worker": "Thabo", "Shift": "Morning 06:00-14:00", "Machine": "Band Saw 2", "Task": "Cut 50x76"},
        {"Worker": "Jabu", "Shift": "Morning 06:00-14:00", "Machine": "Edger", "Task": "Edge planks"},
        {"Worker": "Musa", "Shift": "Afternoon 14:00-22:00", "Machine": "Planer", "Task": "Plane 38x114"},
    ]

def can_see(allowed):
    return dept == "ALL" or dept in allowed

def clean_text(t):
    # Remove emojis - PDF hates them!
    return str(t).encode('latin-1', 'ignore').decode('latin-1').replace('✅','[OK]').replace('⚠️','[!]').replace('❌','[OUT]').replace('🟢','[OK]').replace('🟡','[!]').replace('🔴','[BROKEN]')

def make_pdf(title, rows):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, clean_text(f"MillPro SA - {title}"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, clean_text(f"Generated for: {role} - {user}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "", new_x="LMARGIN", new_y="NEXT")
    for r in rows:
        pdf.cell(0, 8, clean_text(r), new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())

# --- TABS BY DEPARTMENT ---
tabs = []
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
    tabs.append("📅 Production Schedule")
if can_see(["ALL","DATA"]):
    tabs.append("📝 Data Collection")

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
        rows = ["Logs In Today: 45", "Logs Cut: 38", "Green Planks 38x114: 520", "Workers Present: 8/10"]
        st.download_button("📄 Download Wetmill Report PDF", data=make_pdf("Wetmill Report", rows), file_name="wetmill_report.pdf", mime="application/pdf")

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
        rows = ["Kiln 1: 65C - 38x114 - 2 days left", "Kiln 2: Empty", "Planed Today: 300 planks"]
        st.download_button("📄 Download Drymill Report PDF", data=make_pdf("Drymill Report", rows), file_name="drymill_report.pdf", mime="application/pdf")

# PRODUCTS
if "📦 Products & Stock" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Products - Stock By Size (38x114 etc)")
        st.dataframe(pd.DataFrame(st.session_state.products), use_container_width=True)
        if dept in ["ALL","DRYMILL","ASSISTANT"]:
            st.markdown("### ➕ Add Extra Product")
            with st.form("add_prod"):
                c1,c2,c3,c4 = st.columns(4)
                name = c1.text_input("Size e.g 38x114x3.6m")
                timber = c2.selectbox("Timber", ["Pine","Gum","Eucalyptus"])
                stock = c3.number_input("Stock", min_value=0, value=0)
                price = c4.number_input("Price R", min_value=0, value=85)
                if st.form_submit_button("Add Product"):
                    if name:
                        st.session_state.products.append({"Product":name,"Timber":timber,"Stock":stock,"Price":price,"Status":"✅ In Stock" if stock>0 else "❌ Out"})
                        st.success(f"Added {name}!")
                        st.rerun()
            st.markdown("### ✏️ Edit Product Price / Stock")
            prod_names = [p["Product"] for p in st.session_state.products]
            sel = st.selectbox("Choose Product to Edit", prod_names)
            p_obj = [p for p in st.session_state.products if p["Product"]==sel][0]
            nc1,nc2 = st.columns(2)
            new_price = nc1.number_input("New Price R", value=p_obj["Price"])
            new_stock = nc2.number_input("New Stock", value=p_obj["Stock"])
            if st.button("Save Edit"):
                p_obj["Price"]=new_price; p_obj["Stock"]=new_stock
                p_obj["Status"]="✅ In Stock" if new_stock>50 else ("⚠️ Low" if new_stock>0 else "❌ Out")
                st.success(f"Updated {sel}!")
                st.rerun()
        rows = [f"{p['Product']} - Stock: {p['Stock']} - Price R{p['Price']} - {p['Status']}" for p in st.session_state.products]
        st.download_button("📄 Download Stock Report PDF", data=make_pdf("Stock Report", rows), file_name="stock_report.pdf", mime="application/pdf")

# SALES - MILL MANAGER ONLY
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
        st.markdown("### 🛒 New Sale")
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
        st.download_button("📄 Download Sales Report PDF", data=make_pdf("Sales Report", rows), file_name="sales_report.pdf", mime="application/pdf")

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
        rows = [f"{m['Machine']} - {m['Status']} - Next Due: {m['Next Due']} - Cost R{m['Cost']}" for m in st.session_state.machines]
        st.download_button("📄 Download Maintenance Report PDF", data=make_pdf("Maintenance Report", rows), file_name="maintenance_report.pdf", mime="application/pdf")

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

# PRODUCTION SCHEDULE
if "📅 Production Schedule" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("📅 Production Schedule - Who Works Where Today")
        st.dataframe(pd.DataFrame(st.session_state.schedule), use_container_width=True)
        st.markdown("### ➕ Assign Worker")
        with st.form("sched"):
            c1,c2,c3,c4 = st.columns(4)
            w = c1.text_input("Worker Name")
            s = c2.selectbox("Shift", ["Morning 06:00-14:00","Afternoon 14:00-22:00","Night 22:00-06:00"])
            m = c3.selectbox("Machine", ["Band Saw 1","Band Saw 2","Edger","Planer","Kiln 1","Forklift"])
            t = c4.text_input("Task e.g Cut 38x114")
            if st.form_submit_button("Assign"):
                if w and t:
                    st.session_state.schedule.append({"Worker":w,"Shift":s,"Machine":m,"Task":t})
                    st.success(f"{w} assigned to {m}!")
                    st.rerun()
        rows = [f"{x['Worker']} - {x['Shift']} - {x['Machine']} - {x['Task']}" for x in st.session_state.schedule]
        st.download_button("📄 Download Schedule PDF", data=make_pdf("Production Schedule", rows), file_name="schedule.pdf", mime="application/pdf")

# DATA COLLECTION
if "📝 Data Collection" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("📝 Data Collection - Stock & Sales Capture")
        st.write("For the worker who walks around counting stock and sales.")
        with st.form("collect"):
            c1,c2,c3 = st.columns(3)
            prod = c1.selectbox("Product Counted", [p["Product"] for p in st.session_state.products])
            counted = c2.number_input("Counted Stock", min_value=0, value=0)
            sales_today = c3.number_input("Sales Today Qty", min_value=0, value=0)
            note = st.text_input("Note e.g Kiln 1 still wet")
            if st.form_submit_button("Save Data"):
                for p in st.session_state.products:
                    if p["Product"]==prod:
                        p["Stock"]=counted
                st.success(f"Saved! {prod} stock updated to {counted}, sales {sales_today}, note: {note}")
                st.rerun()
        st.dataframe(pd.DataFrame(st.session_state.products), use_container_width=True)
        rows = [f"{p['Product']} - Stock: {p['Stock']} - Price R{p['Price']}" for p in st.session_state.products]
        st.download_button("📄 Download Stock Report PDF", data=make_pdf("Stock Report - Data Collection", rows), file_name="stock_report.pdf", mime="application/pdf")

st.markdown("<p style='color:white;text-align:center'>MillPro SA © 2026 - From Log To Money</p>", unsafe_allow_html=True)
