import streamlit as st
import pandas as pd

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

# --- USERS + DEPARTMENTS + SECURITY ---
USERS = {
    "millmanager": {"pass": "Mill@2026!", "role": "Mill Manager", "dept": "ALL"},
    "wetmill": {"pass": "wet123", "role": "Wetmill Manager", "dept": "WETMILL"},
    "drymill": {"pass": "dry123", "role": "Drymill Manager", "dept": "DRYMILL"},
    "assistant": {"pass": "assist123", "role": "Assistant Manager", "dept": "ASSISTANT"},
    "foreman": {"pass": "fore123", "role": "Foreman", "dept": "FOREMAN"},
}

if "user" not in st.session_state:
    st.session_state.user = None

# --- LOGIN PAGE ---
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

# --- TOP BAR ---
c1, c2 = st.columns([4,1])
with c1:
    st.markdown(f"### 🪵 MillPro SA | {role} - {user}")
with c2:
    if st.button("Logout"):
        st.session_state.user = None
        st.rerun()

# --- DATA IN SESSION ---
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

def can_see(allowed):
    return dept == "ALL" or dept in allowed

# --- TABS BY DEPARTMENT ---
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

# PRODUCTS
if "📦 Products & Stock" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Products - Stock By Size (38x114 etc)")
        st.dataframe(pd.DataFrame(st.session_state.products), use_container_width=True)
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
                # reduce stock
                for p in st.session_state.products:
                    if p["Product"]==prod:
                        p["Stock"]-=qty
                st.success(f"Sold {qty}x {prod} to {cust} - {pay}!")
                st.rerun()

# MAINTENANCE
if "🔧 Maintenance" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("Maintenance Dashboard")
        m1,m2,m3 = st.columns(3)
        m1.metric("Machines Good", "4 / 6")
        m2.metric("Due Soon", "1 - Band Saw 2")
        m3.metric("Broken", "1 - Planer")
        m4 = st.columns(1)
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
