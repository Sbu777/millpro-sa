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

# --- VOLUME MATH - MILL LANGUAGE ---
# Volume per plank = thickness(mm) x width(mm) x length(m) / 1,000,000 = m3
def vol_per_piece(product_name):
    try:
        # e.g 38x114x3.6m -> 38,114,3.6
        s = product_name.replace("m","").replace(" ","")
        parts = s.split("x")
        t = float(parts[0]); w = float(parts[1]); l = float(parts[2])
        return (t/1000)*(w/1000)*l
    except:
        return 0.0156

def vol_total(product_name, qty):
    return round(vol_per_piece(product_name) * qty, 2)

def fmt_vol(v):
    return f"{v:.2f} m3"

if "user" not in st.session_state:
    st.session_state.user = None

if not st.session_state.user:
    st.markdown("<h1 style='text-align:center'>🪵 MillPro SA</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:white'>From Log To Money - Know Your Mill In CUBES (m3)</p>", unsafe_allow_html=True)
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
if "schedule" not in st.session_state:
    st.session_state.schedule = [
        {"Worker": "Sipho", "Shift": "Morning 06:00-14:00", "Machine": "Band Saw 1", "Task": "Cut 38x114", "Target Vol m3": 6.24, "Description": "Cut Pine logs for Mkhuhlu Hardware order - 400 planks = 6.24 m3"},
        {"Worker": "Thabo", "Shift": "Morning 06:00-14:00", "Machine": "Band Saw 2", "Task": "Cut 50x76", "Target Vol m3": 4.10, "Description": "Cut Gum logs for Sabie Builders - 300 planks = 4.10 m3"},
    ]
if "data_logs" not in st.session_state:
    st.session_state.data_logs = [
        {"Product": "38x114x3.6m", "Counted Pieces": 1200, "Volume m3": 18.71, "Sold Pieces": 50, "Sold Vol m3": 0.78, "Description": "Back Yard near Kiln 1 - Dry Planks - Dry and Ready, 20 still wet", "Collected By": "Log Yard Collector", "Where": "Back Yard", "What": "Dry Planks", "How Is It": "Dry and Ready"},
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
    tabs.append("🏭 Production & Scheduling - Volume")
if can_see(["ALL","DATA"]):
    tabs.append("📝 Log Yard - Volume")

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
            {"Role": "Drymill Manager", "Username": "drymill", "Password": "dry123", "Sees": "Drymill + Products"},
            {"Role": "Assistant Manager", "Username": "assistant", "Password": "assist123", "Sees": "Wetmill, Drymill, Products, Maintenance, Production"},
            {"Role": "Foreman", "Username": "foreman", "Password": "fore123", "Sees": "Wetmill, Maintenance, Foreman Today, Production"},
            {"Role": "Maintenance Manager", "Username": "maintenance", "Password": "maint123", "Sees": "Maintenance only"},
            {"Role": "Log Yard Collector", "Username": "yard", "Password": "yard123", "Sees": "Products + Log Yard"},
            {"Role": "Log Yard Collector (backup)", "Username": "data", "Password": "data123", "Sees": "Products + Log Yard"},
        ]), use_container_width=True)
        rows_admin = ["Mill Manager - millmanager - Mill@2026!", "Wetmill - wetmill - wet123", "Drymill - drymill - dry123", "Assistant - assistant - assist123", "Foreman - foreman - fore123", "Maintenance - maintenance - maint123", "Log Yard - yard - yard123", "Log Yard backup - data - data123"]
        st.download_button("📄 Download Login Details PDF", data=make_pdf("MillPro SA - Login Details - ADMIN ONLY", rows_admin), file_name="MillPro_Logins_ADMIN.pdf", mime="application/pdf", key="pdf_admin_logins")

if "🪵 Wetmill - Volume" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🪵 Wetmill - Logs To Green Planks - IN VOLUMES (m3)")
        st.info("Mill language: We don't count logs only, we count CUBES! 1 log ~ 0.35 m3")
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Logs In Today", "45 Logs", "15.75 m3")
        m2.metric("Logs Cut", "38 Logs", "13.30 m3")
        m3.metric("Green Planks 38x114", "520 pieces", "8.11 m3")
        m4.metric("Recovery", "61% - Good!", "8.11 / 13.30 m3")
        st.dataframe(pd.DataFrame([
            {"Log Batch":"SAB-001","Supplier":"Sabie Timber","Logs":25,"Volume m3":8.75,"Species":"Pine"},
            {"Log Batch":"GRS-002","Supplier":"Graskop Logs","Logs":20,"Volume m3":7.00,"Species":"Pine"},
        ]), use_container_width=True)
        st.write("**Wetmill Volume Today: 13.30 m3 cut -> 8.11 m3 green planks**")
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
        st.caption("Volume = Pieces x (Thickness x Width x Length). Example: 38x114x3.6m = 0.0156 m3 per plank.")
        if dept in ["ALL","DRYMILL","ASSISTANT"]:
            with st.form("add_prod"):
                c1,c2,c3,c4 = st.columns(4)
                name = c1.text_input("Size e.g 38x114x3.6m")
                timber = c2.selectbox("Timber", ["Pine","Gum","Eucalyptus"])
                stock = c3.number_input("Stock - Pieces", min_value=0, value=0)
                price = c4.number_input("Price per piece R", min_value=0, value=85)
                if stock>0 and name:
                    st.info(f"That is {vol_total(name, stock):.2f} m3 - Price per m3 = R{round(price/vol_per_piece(name),0) if vol_per_piece(name) else 0}")
                if st.form_submit_button("Add Product"):
                    if name:
                        st.session_state.products.append({"Product":name,"Timber":timber,"Stock (pieces)":stock,"Price per piece R":price,"Status":"In Stock" if stock>0 else "Out"})
                        st.success(f"Added {name} - {vol_total(name, stock):.2f} m3!")
                        st.rerun()
        rows = [f"{p['Product']} - Pieces: {p['Pieces']} - Volume: {p['Volume m3']} m3 - Price R{p['Price/piece R']}/piece = R{p['Price/m3 R']}/m3 - {p['Status']}" for p in products_with_vol()]
        st.download_button("📄 Download Stock Volume Report PDF", data=make_pdf("Stock Volume Report", rows), file_name="stock_report.pdf", mime="application/pdf", key="pdf_stock_products")

if "💰 Sales - In Volumes (m3)" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("💰 Sales - Sell In CUBES (m3) - Same Product, Different Customers!")
        m1,m2,m3 = st.columns(3)
        m1.metric("Sales Today", "R22,450", "4.12 m3 sold")
        m2.metric("Owing Total", "R17,000", "3.12 m3 on credit")
        m3.metric("Best Seller", "38x114", "18.71 m3 in stock")
        st.dataframe(pd.DataFrame([
            {"Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Pieces":200,"Volume m3":3.12,"Price/piece":85,"Price/m3":5448,"Total R":17000,"Payment":"Credit - Owes"},
            {"Customer":"Sabie Builders","Product":"38x114x3.6m","Pieces":50,"Volume m3":0.78,"Price/piece":90,"Price/m3":5769,"Total R":4500,"Payment":"Cash"},
            {"Customer":"Walk-in","Product":"50x76x3.6m","Pieces":10,"Volume m3":0.14,"Price/piece":95,"Price/m3":6934,"Total R":950,"Payment":"Cash"},
        ]), use_container_width=True)
        with st.form("sale"):
            c1,c2,c3 = st.columns(3)
            cust = c1.selectbox("Customer", ["Mkhuhlu Hardware","Sabie Builders","Walk-in","Bushbuckridge Builder"])
            prod = c2.selectbox("Product", [p["Product"] for p in st.session_state.products])
            qty = c3.number_input("Qty - Pieces", min_value=1, value=10)
            pay = st.selectbox("Payment", ["Cash","Credit"])
            st.info(f"You are selling {qty} pieces = {vol_total(prod, qty):.2f} m3 of {prod} - Price per m3 = R{round(next(p['Price per piece R'] for p in st.session_state.products if p['Product']==prod)/vol_per_piece(prod),0)}")
            if st.form_submit_button("Record Sale - In Volumes"):
                for p in st.session_state.products:
                    if p["Product"]==prod:
                        p["Stock (pieces)"]-=qty
                st.success(f"Sold {qty} pieces = {vol_total(prod, qty):.2f} m3 of {prod} to {cust} - {pay}!")
                st.rerun()
        rows = ["Mkhuhlu Hardware - 38x114x3.6m - 200 pieces = 3.12 m3 - R17000 - Owes", "Sabie Builders - 38x114x3.6m - 50 pieces = 0.78 m3 - R4500 - Cash", "Walk-in - 50x76x3.6m - 10 pieces = 0.14 m3 - R950 - Cash"]
        st.download_button("📄 Download Sales Volume Report PDF", data=make_pdf("Sales Volume Report", rows), file_name="sales_report.pdf", mime="application/pdf", key="pdf_sales")

if "🔧 Maintenance" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Maintenance Dashboard")
        m1,m2,m3 = st.columns(3)
        m1.metric("Machines Good", "4 / 6")
        m2.metric("Due Soon", "1 - Band Saw 2")
        m3.metric("Broken", "1 - Planer - Losing 4.68 m3/day!")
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
        st.subheader("👷 Foreman - Today's Work - IN VOLUMES!")
        m1,m2,m3 = st.columns(3)
        m1.metric("Target Today", "6.24 m3", "400 planks 38x114")
        m2.metric("Done So Far", "4.37 m3", "280 planks - 70%")
        m3.metric("Workers", "12 Present / 2 Absent", "Missing 1.50 m3 labour")
        st.write("**Workers:** 12 present, 2 absent")
        st.write("**Machines:** Band Saw 1 Working, Band Saw 2 Blade Dull, Planer Broken - Losing volume!")
        if st.button("✅ Report Day Done"):
            st.success("Day reported to Mill Manager - 4.37 m3 done today!")

if "🏭 Production & Scheduling - Volume" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🏭 Production - Schedule Workers - TARGET IN VOLUMES (m3)")
        st.write("Foreman: Give each worker a VOLUME target, not just pieces! E.g Sipho must cut 6.24 m3 today!")
        m1,m2,m3 = st.columns(3)
        m1.metric("Production Today", "4.37 m3 / 6.24 m3", "280 / 400 planks")
        m2.metric("Workers Scheduled", f"{len(st.session_state.schedule)} workers")
        m3.metric("Total Target Volume", f"{round(sum(x.get('Target Vol m3',0) for x in st.session_state.schedule),2)} m3")
        st.markdown("### 📋 Today's Worker Schedule - With Volumes")
        st.dataframe(pd.DataFrame(st.session_state.schedule), use_container_width=True)
        st.markdown("### ➕ Schedule Worker - Give Him A Volume Target!")
        with st.form("sched_form"):
            c1,c2 = st.columns(2)
            w = c1.text_input("Worker Name * e.g Sipho")
            s = c2.selectbox("Shift *", ["Morning 06:00-14:00","Afternoon 14:00-22:00","Night 22:00-06:00"])
            c3,c4 = st.columns(2)
            m = c3.selectbox("Machine *", ["Band Saw 1","Band Saw 2","Edger","Planer","Kiln 1","Forklift","Wetmill","Drymill"])
            t = c4.text_input("Task * e.g Cut 38x114")
            c5,c6 = st.columns(2)
            target_pieces = c5.number_input("Target - How Many Pieces?", min_value=0, value=400)
            target_prod = c6.selectbox("Which Size For Volume?", [p["Product"] for p in st.session_state.products])
            target_vol = vol_total(target_prod, target_pieces)
            st.info(f"Target Volume = {target_pieces} pieces x {target_prod} = {target_vol:.2f} m3")
            desc = st.text_area("Description * e.g Cut Pine logs for Mkhuhlu order, must finish 6.24 m3 before lunch", placeholder="Write full description here...")
            if st.form_submit_button("✅ Schedule Worker - With Volume"):
                if w and t and desc:
                    st.session_state.schedule.append({"Worker":w,"Shift":s,"Machine":m,"Task":t,"Target Vol m3":target_vol,"Description":desc})
                    st.success(f"{w} scheduled on {m} - {t} - Target {target_vol:.2f} m3!")
                    st.rerun()
                else:
                    st.error("Please fill Worker, Task and Description!")
        st.markdown("### 🖨️ Print / Download Schedule")
        rows_sched = [f"Worker: {x['Worker']} | Shift: {x['Shift']} | Machine: {x['Machine']} | Task: {x['Task']} | Target Vol: {x.get('Target Vol m3',0)} m3 | Description: {x['Description']}" for x in st.session_state.schedule]
        st.download_button("📄 Download / Print Production Schedule PDF", data=make_pdf("Production Schedule - Volume", rows_sched), file_name="production_schedule.pdf", mime="application/pdf", key="pdf_schedule_production")

if "📝 Log Yard - Volume" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🪵 Log Yard - Count In CUBES (m3)!")
        st.write("Sharp sharp! Yard man, we count in CUBES here! Tell the boss how many m3 you saw, not just pieces!")

        st.markdown("### ➕ Count The Yard - New Entry - IN VOLUMES")
        with st.form("collect_form"):
            c1,c2 = st.columns(2)
            prod = c1.selectbox("🪵 What timber you counted?", [p["Product"] for p in st.session_state.products])
            what = c2.selectbox("📦 What is it? Logs or Planks?", ["🪵 Logs - Still Round", "🌿 Green Planks - Fresh Cut, Still Wet", "☀️ Dry Planks - Ready To Sell", "✨ Planed Planks - Smooth & Ready", "🪓 Offcuts / Shorts"])
            c3,c4 = st.columns(2)
            where = c3.selectbox("📍 Where in the yard you counted?", ["Back Yard - Near Kiln", "Front Yard - Near Gate", "Kiln Side", "Wetmill Side - Fresh Cut", "Drymill Side", "Under Roof / Shed", "Open Yard - No Roof", "Next To Forklift / Loading Bay"])
            how = c4.selectbox("👀 How is the timber looking?", ["✅ Dry & Ready - Can Sell Now", "💧 Still Wet - Needs Kiln / Sun", "⚠️ Some Damaged / Cracked", "🔥 In Kiln - Still Drying", "👌 Good & Clean - No Problem", "😟 Mixed - Some Good, Some Bad"])
            c5,c6 = st.columns(2)
            counted = c5.number_input("🔢 How many PIECES you counted?", min_value=0, value=0)
            sales_today = c6.number_input("🚚 How many PIECES left the yard today? (Sold / Loaded)", min_value=0, value=0)
            counted_vol = vol_total(prod, counted)
            sold_vol = vol_total(prod, sales_today)
            st.success(f"📦 VOLUME: You counted {counted} pieces = {counted_vol:.2f} m3 | Sold {sales_today} pieces = {sold_vol:.2f} m3 of {prod}")
            desc2 = st.text_area("🗣️ Tell The Boss What You Saw - In Your Own Words", placeholder="e.g Back yard near Kiln 1, counted 3 stacks = 18.71 m3 of 38x114, 20 planks still wet, 5 cracked...")
            if st.form_submit_button("✅ YES, SAVE IT - I COUNTED IT!"):
                if desc2:
                    full_desc = f"{where} - {what} - {how} - {desc2}"
                    for p in st.session_state.products:
                        if p["Product"]==prod:
                            p["Stock (pieces)"]=counted
                    st.session_state.data_logs.append({"Product":prod,"Counted Pieces":counted,"Volume m3":counted_vol,"Sold Pieces":sales_today,"Sold Vol m3":sold_vol,"Description":full_desc,"Collected By":role,"Where":where,"What":what,"How Is It":how})
                    st.success(f"Sharp! Saved! {counted} pieces = {counted_vol:.2f} m3 counted at {where}")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("Eish! Tell the boss what you saw - write something!")
        st.markdown("### 📊 All Yard Counts - In Volumes (m3)")
        st.dataframe(pd.DataFrame(st.session_state.data_logs), use_container_width=True)
        st.markdown("### 📦 What Is Left In The Yard Now? - In Volumes")
        st.dataframe(pd.DataFrame(products_with_vol()), use_container_width=True)
        st.markdown("### 🖨️ Print Yard Volume Report For The Boss")
        rows_data = [f"Product: {x['Product']} | Counted: {x['Counted Pieces']} pieces = {x['Volume m3']} m3 | Sold: {x['Sold Pieces']} pieces = {x['Sold Vol m3']} m3 | Where: {x.get('Where','')} | What: {x.get('What','')} | How: {x.get('How Is It','')} | Saw: {x['Description']} | Counted By: {x.get('Collected By','Log Yard Collector')}" for x in st.session_state.data_logs]
        st.download_button("📄 Download / Print Log Yard Volume Report PDF", data=make_pdf("Log Yard Volume Report", rows_data), file_name="log_yard_report.pdf", mime="application/pdf", key="pdf_yard_collection")

st.markdown("<p style='color:white;text-align:center'>MillPro SA © 2026 - From Log To Money - We Count In m3!</p>", unsafe_allow_html=True)
