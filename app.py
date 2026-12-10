# MillPro SA - FULL Streamlit Version
# Founder: Sbusiso Malambe - BSc Wood Science - eManzana
# Grades: XXXX < S5 < S7 < S10 < S12
# Run: pip install -r requirements.txt -> streamlit run streamlit_app.py

import streamlit as st
import pandas as pd
import math, datetime

st.set_page_config(page_title="MillPro SA - FULL", layout="wide")
st.title("🌲 MillPro SA - FULL CONGLOMERATE")
st.caption("Sbusiso Malambe | BSc Wood Science | eManzana | Grades XXXX < S5 < S7 < S10 < S12 | SANS 1783")

# Simple login for presentation - security to change later
if "logged" not in st.session_state: st.session_state.logged = False
if not st.session_state.logged:
    u = st.text_input("Username")
    p = st.text_input("Password", type="password")
    if st.button("Login"):
        if u=="sbusiso" and p=="millpro123":
            st.session_state.logged=True; st.rerun()
        else: st.error("Try sbusiso / millpro123")
    st.stop()

# Init data in session - for testing with real data
for k in ["logs","stock","sales","kiln","wetmill","stacking","recovery","drymill","despatch"]:
    if k not in st.session_state: st.session_state[k]=[]

menu = st.sidebar.selectbox("Choose Module", ["🏠 Command Centre","🪵 Logyard","🪚 Wetmill","📦 Stacking","🔥 Kiln","♻️ Recovery","✨ Drymill","📊 Stock XXXX/S5/S7/S10","💰 Sales","🚚 Despatch","💬 WhatsApp","📄 Report"])
st.sidebar.info("FULL Version - Done Once\nSecurity to be changed later\nPrivate GitHub")

GRADES = ["XXXX","S5","S7","S10","S12","Utility"]
SIZES = ["38x76","38x114","38x152","50x76","50x152"]

if menu=="🏠 Command Centre":
    st.header("🏭 Command Centre - Whole Mill")
    c1,c2,c3,c4 = st.columns(4)
    total_vol = sum([x["volume"] for x in st.session_state.logs]) if st.session_state.logs else 0
    total_stock = sum([x["qty"] for x in st.session_state.stock]) if st.session_state.stock else 0
    total_sales = sum([x["total"] for x in st.session_state.sales]) if st.session_state.sales else 0
    c1.metric("Logs", len(st.session_state.logs)); c2.metric("Volume m³", f"{total_vol:.2f}")
    c3.metric("Stock Boards", total_stock); c4.metric("Sales R", f"{total_sales:.0f}")
    st.subheader("Stock By Grade")
    if st.session_state.stock:
        df=pd.DataFrame(st.session_state.stock); st.dataframe(df.groupby("grade")["qty"].sum())
        st.info("XXXX = Pallets/Crates (Lowest) | S5 = Battens | S7 = Roof Trusses (MONEY) | S10 = Heavy Beams | S12 = Extra Heavy")
    else: st.warning("No stock yet - Go to Stock and add XXXX / S7")
    st.success("Flow: Logyard ➜ Wetmill ➜ Stacking ➜ Kiln ➜ Recovery ➜ Drymill ➜ Despatch ➜ Sales")

elif menu=="🪵 Logyard":
    st.header("🪵 Logyard")
    sp=st.selectbox("Species",["Pine","Kiaat","Meranti","Gum"])
    L=st.number_input("Length (m)",value=4.2); D=st.number_input("Diameter (cm)",value=28)
    sup=st.text_input("Truck / Supplier")
    if st.button("Add Log"):
        vol=round(math.pi*(D/200)**2*L,3)
        st.session_state.logs.append({"species":sp,"length":L,"diam":D,"volume":vol,"supplier":sup,"date":str(datetime.date.today())})
        st.success(f"Added: {sp} {L}m x {D}cm = {vol} m³ (Python: π×r²×L)")
    st.dataframe(pd.DataFrame(st.session_state.logs) if st.session_state.logs else pd.DataFrame())

elif menu=="🪚 Wetmill":
    st.header("🪚 Wetmill")
    boards=st.number_input("Boards Cut",value=312); rec=st.number_input("Recovery %",value=58)
    blade=st.selectbox("Blade",["Blade Good","Blade Dull - Change!","Blade Broken"])
    if st.button("Save Wetmill"):
        st.session_state.wetmill.append({"boards":boards,"recovery":rec,"blade":blade}); st.success("Saved!")
    st.dataframe(pd.DataFrame(st.session_state.wetmill) if st.session_state.wetmill else pd.DataFrame())

elif menu=="📦 Stacking":
    st.header("📦 Stacking")
    packs=st.number_input("Packs",value=18); boards=st.number_input("Boards Stacked",value=1850)
    sticker=st.selectbox("Sticker",["Sticker Spacing Correct ✅","Sticker WRONG ❌"])
    if st.button("Save Stacking"):
        st.session_state.stacking.append({"packs":packs,"boards":boards,"sticker":sticker}); st.success("Saved!")
    st.dataframe(pd.DataFrame(st.session_state.stacking) if st.session_state.stacking else pd.DataFrame())

elif menu=="🔥 Kiln":
    st.header("🔥 Kiln - Moisture Control")
    st.info("Rule: Pine/S7/S10 must be 10-12%. XXXX can be 14-16% for pallets. If 14%+, DO NOT take out!")
    kiln=st.selectbox("Kiln",["Kiln 1","Kiln 2","Kiln 3"]); temp=st.number_input("Temp °C",value=65); hum=st.number_input("Humidity %",value=45)
    moist=st.number_input("Moisture %",value=12); target=st.number_input("Target %",value=10); days=st.number_input("Days Left",value=3)
    if st.button("Add Kiln Reading"):
        st.session_state.kiln.append({"kiln":kiln,"temp":temp,"hum":hum,"moisture":moist,"target":target,"days":days})
        if moist<=target: st.success("✅ READY - Take Out!")
        else: st.warning(f"⏳ {days} days left - DO NOT TAKE OUT, will warp!")
    st.dataframe(pd.DataFrame(st.session_state.kiln) if st.session_state.kiln else pd.DataFrame())

elif menu=="♻️ Recovery":
    st.header("♻️ Recovery Mill")
    b=st.number_input("Boards Re-sawed",value=240); off=st.number_input("Offcuts Tons",value=1.2); rate=st.number_input("Recovery %",value=68); waste=st.number_input("Waste %",value=8)
    if st.button("Save Recovery"):
        st.session_state.recovery.append({"boards":b,"offcuts":off,"rate":rate,"waste":waste}); st.success("Saved!")
    st.dataframe(pd.DataFrame(st.session_state.recovery) if st.session_state.recovery else pd.DataFrame())

elif menu=="✨ Drymill":
    st.header("✨ Drymill - Planer & Grading")
    planed=st.number_input("Boards Planed",value=420); a=st.number_input("A Grade (S10)",value=180); b2=st.number_input("B Grade (S7)",value=210); c=st.number_input("C Grade (S5)",value=30); x=st.number_input("XXXX Grade (Pallets)",value=50)
    if st.button("Save Drymill"):
        st.session_state.drymill.append({"planed":planed,"A":a,"B":b2,"C":c,"XXXX":x}); st.success("Saved!")
    st.dataframe(pd.DataFrame(st.session_state.drymill) if st.session_state.drymill else pd.DataFrame())

elif menu=="📊 Stock XXXX/S5/S7/S10":
    st.header("📊 Stock - SA Grades")
    st.info("XXXX = Pallets/Crates - Cheapest R30-40 | S5 = Battens R55 | S7 = Roof Trusses R85 MONEY | S10 = Beams R120 | S12 = Extra Heavy")
    g=st.selectbox("Grade",GRADES); s=st.selectbox("Size",SIZES); q=st.number_input("Qty",value=100); p=st.number_input("Price R",value=85); wd=st.selectbox("Wet/Dry",["Wet / Green","Dry - Ready"])
    if st.button("Add To Stock"):
        st.session_state.stock.append({"grade":g,"size":s,"qty":q,"price":p,"wetdry":wd}); st.success(f"Added {q} x {g} {s}")
    if st.session_state.stock:
        df=pd.DataFrame(st.session_state.stock); df["total"]=df["qty"]*df["price"]; st.dataframe(df)
        s7=df[df["grade"]=="S7"]["qty"].sum(); xxxx=df[df["grade"]=="XXXX"]["qty"].sum()
        if s7<50: st.error(f"⚠️ LOW: S7 only {s7}")
        if xxxx<50: st.warning(f"⚠️ LOW: XXXX only {xxxx} - Pallet makers coming!")
    else: st.warning("No stock yet")

elif menu=="💰 Sales":
    st.header("💰 Sales - Sell By Grade")
    cust=st.text_input("Customer",value="Furniture Workshop"); g=st.selectbox("Grade",GRADES); s=st.selectbox("Size",SIZES); q=st.number_input("Qty",value=20); p=st.number_input("Price R",value=85)
    if st.button("Sell - Stock Auto-Reduces"):
        total=q*p; st.session_state.sales.append({"customer":cust,"grade":g,"size":s,"qty":q,"price":p,"total":total})
        # Reduce stock
        left=q
        for it in st.session_state.stock:
            if left<=0: break
            if it["grade"]==g:
                take=min(it["qty"],left); it["qty"]-=take; left-=take
        st.session_state.stock=[x for x in st.session_state.stock if x["qty"]>0]
        st.success(f"Sold {q} x {g} to {cust} = R{total}")
    st.dataframe(pd.DataFrame(st.session_state.sales) if st.session_state.sales else pd.DataFrame())

elif menu=="🚚 Despatch":
    st.header("🚚 Despatch")
    order=st.text_input("Order No",value="#104"); cust=st.text_input("Customer"); boards=st.number_input("Boards",value=850); g=st.selectbox("Grade",GRADES); truck=st.text_input("Truck Reg"); amt=st.number_input("Amount R",value=48500)
    if st.button("Despatch Truck"):
        st.session_state.despatch.append({"order":order,"customer":cust,"boards":boards,"grade":g,"truck":truck,"amount":amt}); st.success("Despatched!")
    st.dataframe(pd.DataFrame(st.session_state.despatch) if st.session_state.despatch else pd.DataFrame())

elif menu=="💬 WhatsApp":
    st.header("💬 WhatsApp Summary")
    total_sales=sum([x["total"] for x in st.session_state.sales]) if st.session_state.sales else 0
    total_stock=sum([x["qty"] for x in st.session_state.stock]) if st.session_state.stock else 0
    msg=f"MillPro SA Daily - eManzana Mill: Logs {len(st.session_state.logs)}, Stock {total_stock} boards (XXXX/S5/S7/S10), Sales R{total_sales:.0f}. Kiln check done. - Sbusiso Malambe"
    st.code(msg); st.link_button("📲 Send On WhatsApp", f"https://wa.me/?text={msg}")

elif menu=="📄 Report":
    st.header("📄 Report For Bank / Owner")
    if st.button("Download Report"):
        total_sales=sum([x["total"] for x in st.session_state.sales]) if st.session_state.sales else 0
        st.download_button("Download MillPro Report", data=f"MillPro SA Report - {datetime.date.today()}\nLogs {len(st.session_state.logs)}\nSales R{total_sales}\nGrades XXXX<S5<S7<S10<S12", file_name="MillPro_Report.txt")
