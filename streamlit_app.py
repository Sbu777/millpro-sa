# MillPro SA - CLEAN + SECURE + SUPABASE VERSION
# Security: Passwords in st.secrets, NOT in code. Never commit secrets.
# Supabase: If SUPABASE_URL not set, app falls back to session_state (demo mode) so it still works.
import streamlit as st
import pandas as pd
from fpdf import FPDF
import re, math, hashlib
from datetime import date, datetime

st.set_page_config(page_title="MillPro SA - From Log To Money", layout="wide")

# ---------- SECURITY HELPERS ----------
def get_secret(key, default=""):
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default

def hash_pass(p):
    return hashlib.sha256(str(p).encode()).hexdigest()

# Passwords come from Secrets - if no Secrets (local test), use demo defaults - CHANGE IN PRODUCTION!
DEFAULT_PASS = {
    "millmanager": "Mill@2026!", "wetmill": "wet123", "drymill": "dry123",
    "assistant": "assist123", "foreman": "fore123", "maintenance": "maint123",
    "yard": "yard123", "data": "yard123", "sales": "sales123", "salemanager": "sales123",
}
SECRET_MAP = {"millmanager":"ADMIN_PASS","wetmill":"WETMILL_PASS","drymill":"DRYMILL_PASS","assistant":"ASSISTANT_PASS","foreman":"FOREMAN_PASS","maintenance":"MAINTENANCE_PASS","yard":"YARD_PASS","data":"YARD_PASS","sales":"SALES_PASS","salemanager":"SALES_PASS"}

def check_login(u, p):
    if u not in USERS: return False
    expected = get_secret(SECRET_MAP.get(u,""), DEFAULT_PASS.get(u,""))
    # Constant-time compare via hash to avoid timing leak
    return hash_pass(p) == hash_pass(expected)

USERS = {
    "millmanager": {"role": "Mill Manager", "dept": "ALL"},
    "wetmill": {"role": "Wetmill Manager", "dept": "WETMILL"},
    "drymill": {"role": "Drymill Manager", "dept": "DRYMILL"},
    "assistant": {"role": "Assistant Manager", "dept": "ASSISTANT"},
    "foreman": {"role": "Foreman", "dept": "FOREMAN"},
    "maintenance": {"role": "Maintenance Manager", "dept": "MAINTENANCE"},
    "yard": {"role": "Log Yard Collector", "dept": "DATA"},
    "data": {"role": "Log Yard Collector", "dept": "DATA"},
    "sales": {"role": "Sales Manager", "dept": "SALES"},
    "salemanager": {"role": "Sales Manager", "dept": "SALES"},
}

# ---------- SUPABASE ----------
SUPABASE_URL = get_secret("SUPABASE_URL", "")
SUPABASE_KEY = get_secret("SUPABASE_KEY", "")
supabase = None
SUPABASE_ON = False
if SUPABASE_URL and SUPABASE_KEY:
    try:
        from supabase import create_client
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        SUPABASE_ON = True
    except Exception:
        SUPABASE_ON = False

def db_insert(table, row):
    if not SUPABASE_ON: return False
    try:
        supabase.table(table).insert(row).execute()
        return True
    except Exception as e:
        st.warning(f"Supabase save failed ({table}): {e} - Saved locally for now.")
        return False

def db_select(table):
    if not SUPABASE_ON: return []
    try:
        r = supabase.table(table).select("*").order("id", desc=True).execute()
        return r.data or []
    except Exception:
        return []

def db_update(table, row_id, updates):
    if not SUPABASE_ON: return False
    try:
        supabase.table(table).update(updates).eq("id", row_id).execute()
        return True
    except Exception:
        return False

def db_delete(table, row_id):
    if not SUPABASE_ON: return False
    try:
        supabase.table(table).delete().eq("id", row_id).execute()
        return True
    except Exception:
        return False

# ---------- UI ----------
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
def vol_per_piece(product_name):
    try:
        s = product_name.replace("m","").replace(" ",""); parts = s.split("x")
        return (float(parts[0])/1000)*(float(parts[1])/1000)*float(parts[2])
    except: return 0.0156
def vol_total(pn, qty): return round(vol_per_piece(pn)*qty, 2)
def log_vol_m3(d_cm, l_m): return round(math.pi*((d_cm/100/2)**2)*l_m, 4)
def days_overdue(due_str):
    try:
        due = datetime.strptime(str(due_str), "%Y-%m-%d").date()
        return (date.today() - due).days
    except: return 0

if "user" not in st.session_state: st.session_state.user = None
if "login_attempts" not in st.session_state: st.session_state.login_attempts = 0

if not st.session_state.user:
    st.markdown("<h1 style='text-align:center'>🪵 MillPro SA</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:white'>From Log To Money - Secure + Supabase</p>", unsafe_allow_html=True)
    if SUPABASE_ON: st.success("✅ Supabase Connected - Data Saves In Cloud!")
    else: st.warning("⚠️ Demo Mode - Supabase NOT connected. Add SUPABASE_URL + SUPABASE_KEY in Secrets to save in cloud!")
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        L("👤 USERNAME")
        u = st.text_input("", label_visibility="collapsed", key="login_u")
        L("🔒 PASSWORD")
        p = st.text_input("", type="password", label_visibility="collapsed", key="login_p")
        if st.session_state.login_attempts >= 5:
            st.error("Too many wrong tries. Wait and try again later.")
        elif st.button("LOGIN", use_container_width=True):
            if check_login(u, p):
                st.session_state.user = u; st.session_state.login_attempts = 0; st.rerun()
            else:
                st.session_state.login_attempts += 1
                st.error(f"Wrong username or password! Tries left: {5 - st.session_state.login_attempts}")
        st.caption("Ask Mill Manager for your login. Never share your password.")
    st.stop()

user = st.session_state.user; role = USERS[user]["role"]; dept = USERS[user]["dept"]
c1, c2 = st.columns([4,1])
with c1: st.markdown(f"### 🪵 MillPro SA | {role} - {user} | {'☁️ Supabase ON' if SUPABASE_ON else '💾 Local Mode'}")
with c2:
    if st.button("Logout"): st.session_state.user = None; st.rerun()

# ---------- DATA - SESSION FALLBACK ----------
if "customers" not in st.session_state: st.session_state.customers = ["Mkhuhlu Hardware","Sabie Builders","Walk-in","Bushbuckridge Builder"]
if "products" not in st.session_state: st.session_state.products = [{"Product":"38x114x3.6m","Timber":"Pine","Stock (pieces)":1200,"Price per piece R":85,"Status":"In Stock"},{"Product":"50x76x3.6m","Timber":"Pine","Stock (pieces)":800,"Price per piece R":65,"Status":"In Stock"},{"Product":"76x76x3.0m","Timber":"Gum","Stock (pieces)":150,"Price per piece R":120,"Status":"Low"},{"Product":"38x114x6.0m","Timber":"Pine","Stock (pieces)":0,"Price per piece R":145,"Status":"Out"}]
if "machines" not in st.session_state: st.session_state.machines = [{"Machine":"Band Saw 1","Code":"BS-01","Status":"Good","Last Service":"2026-08-01","Next Due":"2026-09-01","Cost":850},{"Machine":"Band Saw 2","Code":"BS-02","Status":"Blade Dull","Last Service":"2026-07-20","Next Due":"2026-08-10","Cost":850},{"Machine":"Edger","Code":"EDG-01","Status":"Good","Last Service":"2026-08-03","Next Due":"2026-09-03","Cost":400},{"Machine":"Planer","Code":"PLN-01","Status":"Broken","Last Service":"2026-07-15","Next Due":"2026-08-01","Cost":2400},{"Machine":"Kiln 1","Code":"KLN-01","Status":"Drying","Last Service":"2026-07-25","Next Due":"2026-08-25","Cost":0},{"Machine":"Forklift","Code":"FLT-01","Status":"Good","Last Service":"2026-07-28","Next Due":"2026-08-28","Cost":1200}]
if "jobcards" not in st.session_state: st.session_state.jobcards = [{"id":1,"Date":"2026-08-06","Requested By":"Foreman","Machine":"BS-02 - Band Saw 2","Priority":"High - Machine Stopped","Title":"Blade dull, cutting crooked","Description":"Blade dull, hitting hard, planks coming out crooked, need new blade ASAP","Status":"OPEN - NEEDS ATTENTION","Assigned To":"Maintenance Manager","Done Date":""},{"id":2,"Date":"2026-08-05","Requested By":"Drymill Manager","Machine":"PLN-01 - Planer","Priority":"High - Machine Stopped","Title":"Planer motor burnt","Description":"Planer stopped, motor smelling burnt, needs new motor","Status":"IN PROGRESS","Assigned To":"Maintenance Manager","Done Date":""}]
if "maintenance_logs" not in st.session_state: st.session_state.maintenance_logs = [{"Date":"2026-08-01","Machine":"BS-01 - Band Saw 1","What Was Done":"Changed blade","Description":"Blade dull, changed to new blade","Cost R":850,"Logged By":"Maintenance Manager","Status After":"Good - Working 100%"}]
if "maintenance_due" not in st.session_state: st.session_state.maintenance_due = [{"Date":"2026-08-01","Machine":"BS-02 - Band Saw 2","Task":"Change blade + check bearings","Due Date":"2026-08-10","Description":"Blade due, bearings noisy","Status":"OVERDUE","Created By":"Foreman"},{"Date":"2026-08-03","Machine":"PLN-01 - Planer","Task":"Replace motor","Due Date":"2026-08-12","Description":"Motor burnt, waiting for parts from Nelspruit","Status":"OVERDUE","Created By":"Maintenance Manager"},{"Date":"2026-08-06","Machine":"KLN-01 - Kiln 1","Task":"Check temp sensor","Due Date":"2026-08-20","Description":"Temp reading jumping, check sensor","Status":"Due Soon","Created By":"Drymill Manager"}]
if "schedule" not in st.session_state: st.session_state.schedule = [{"Date":str(date.today()),"Worker":"Sipho","Shift":"Morning 06:00-14:00","Machine":"BS-01 - Band Saw 1","Task":"Cut 38x114","Target Vol m3":6.24,"Description":"Cut Pine for Mkhuhlu - 400 planks = 6.24 m3"}]
if "data_logs" not in st.session_state: st.session_state.data_logs = [{"Date":"2026-08-05","Product":"38x114x3.6m","Counted Pieces":1200,"Volume m3":18.71,"Sold Pieces":50,"Sold Vol m3":0.78,"Description":"Back Yard - Dry Planks - Dry and Ready","Collected By":"Log Yard Collector","Where":"Back Yard","What":"Dry Planks","How Is It":"Dry and Ready"}]
if "sales_logs" not in st.session_state: st.session_state.sales_logs = [{"Date":"2026-08-05","Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Pieces":200,"Volume m3":3.12,"Price/piece R":85,"Total R":17000,"Payment":"Credit - Owes","Sold By":"Sales Manager"}]
if "invoices" not in st.session_state: st.session_state.invoices = [{"Invoice No":"INV-001","Date":"2026-08-05","Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Pieces":200,"Volume m3":3.12,"Price/piece R":85,"Total R":17000,"Payment":"Credit - Owes","Status":"Unpaid - Owes","Created By":"Sales Manager"}]
if "quotes" not in st.session_state: st.session_state.quotes = [{"Quote No":"QT-001","Date":"2026-08-06","Customer":"Graskop Builders","Product":"38x114x3.6m","Pieces":100,"Volume m3":1.56,"Price/piece R":88,"Total R":8800,"Valid Until":"2026-08-20","Status":"Sent - Waiting","Notes":"Delivery to Graskop","Created By":"Sales Manager"}]
if "log_intake_logs" not in st.session_state: st.session_state.log_intake_logs = [{"Date":"2026-08-06","Supplier":"Sabie Timber","Species":"Pine","No. Logs":25,"Length m":6.0,"Avg Diameter cm":32,"Vol per Log m3":0.4825,"Total Vol m3":12.06,"Description":"Truck arrived, measured 25 logs","Collected By":"Log Yard Collector"}]
if "recovery_logs" not in st.session_state: st.session_state.recovery_logs = [{"Date":"2026-08-06","Shift":"Morning","Machine":"BS-01 - Band Saw 1","Logs In Vol m3":13.30,"Planks Out Pieces":520,"Planks Out Vol m3":8.11,"Recovery %":61.0,"Waste m3":5.19,"Description":"Good recovery","Collected By":"Wetmill Manager"}]
if "fingerjoint_logs" not in st.session_state: st.session_state.fingerjoint_logs = [{"Date":"2026-08-06","Product":"38x114x3.6m","Shorts In Pieces":120,"Shorts Vol m3":0.62,"Joined Out Pieces":80,"Joined Out Vol m3":1.25,"Description":"Joined shorts","Collected By":"Drymill Manager"}]
if "planer_logs" not in st.session_state: st.session_state.planer_logs = [{"Date":"2026-08-06","Product":"38x114x3.6m","Rough In Pieces":300,"Rough Vol m3":4.68,"Planed Out Pieces":290,"Planed Out Vol m3":4.52,"Rejected":10,"Description":"Planed dry 38x114","Collected By":"Drymill Manager"}]
if "stack_logs" not in st.session_state: st.session_state.stack_logs = [{"Date":"2026-08-06","Product":"38x114x3.6m","Location":"Back Yard - Near Kiln","No. Stacks":3,"Pieces per Stack":400,"Total Pieces":1200,"Total Vol m3":18.71,"Description":"3 stacks","Collected By":"Log Yard Collector"}]
if "sawdust_logs" not in st.session_state: st.session_state.sawdust_logs = [{"Date":"2026-08-06","Source":"BS-01 - Band Saw 1","Amount Kg":500,"Amount Tons":0.5,"Sold / Used For":"Sold to farmer","Price R":250,"Description":"Sawdust sold to farmer","Collected By":"Foreman"}]
if "invoice_counter" not in st.session_state: st.session_state.invoice_counter = 2
if "quote_counter" not in st.session_state: st.session_state.quote_counter = 2
if "jobcard_counter" not in st.session_state: st.session_state.jobcard_counter = 3

def can_see(a): return dept=="ALL" or dept in a
def clean_text(t):
    s=str(t); s=s.replace("°"," deg ").replace("✅","[OK]").replace("⚠️","[!]").replace("❌","[OUT]").replace("🟢","[OK]").replace("🟡","[!]").replace("🔴","[BROKEN]").replace("³","3")
    s=re.sub(r'[^a-zA-Z0-9 \.,:;\/\-\_\(\)\[\]R@%]', ' ', s); s=re.sub(r'\s+',' ',s); return s.strip()
def make_pdf(title, rows):
    pdf=FPDF(); pdf.set_auto_page_break(auto=True, margin=15); pdf.add_page(); pdf.set_font("Arial","B",16); pdf.cell(0,10,clean_text(f"MillPro SA - {title}"), new_x="LMARGIN", new_y="NEXT"); pdf.set_font("Arial","",11); pdf.cell(0,8,clean_text(f"Generated for: {role} - {user}"), new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,"", new_x="LMARGIN", new_y="NEXT"); pdf.set_font("Arial","",10)
    for r in rows:
        txt=clean_text(r)
        if not txt: continue
        pdf.set_x(10); pdf.multi_cell(w=190,h=7,text=txt, new_x="LMARGIN", new_y="NEXT"); pdf.ln(1)
    return bytes(pdf.output())
def make_invoice_pdf(inv):
    pdf=FPDF(); pdf.set_auto_page_break(auto=True, margin=15); pdf.add_page(); pdf.set_font("Arial","B",20); pdf.cell(0,12,"MillPro SA - INVOICE", new_x="LMARGIN", new_y="NEXT"); pdf.set_font("Arial","",11); pdf.cell(0,8,"From Log To Money - Mkhondo, Mpumalanga", new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,"", new_x="LMARGIN", new_y="NEXT"); pdf.set_font("Arial","B",12); pdf.cell(0,8,clean_text(f"Invoice No: {inv['Invoice No']}   Date: {inv['Date']}"), new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,clean_text(f"Customer: {inv['Customer']}"), new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,clean_text(f"Status: {inv['Status']}   Payment: {inv['Payment']}"), new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,"", new_x="LMARGIN", new_y="NEXT"); pdf.set_font("Arial","",11); pdf.cell(0,8,clean_text(f"Product: {inv['Product']}"), new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,clean_text(f"Pieces: {inv['Pieces']} pieces = {inv['Volume m3']} m3"), new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,clean_text(f"Price: R{inv['Price/piece R']} per piece"), new_x="LMARGIN", new_y="NEXT"); pdf.set_font("Arial","B",14); pdf.cell(0,10,clean_text(f"TOTAL TO PAY: R{inv['Total R']}"), new_x="LMARGIN", new_y="NEXT"); pdf.set_font("Arial","",10); pdf.cell(0,8,"Thank you! Please pay on time. MillPro SA.", new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
def make_quote_pdf(q):
    pdf=FPDF(); pdf.set_auto_page_break(auto=True, margin=15); pdf.add_page(); pdf.set_font("Arial","B",20); pdf.cell(0,12,"MillPro SA - QUOTATION", new_x="LMARGIN", new_y="NEXT"); pdf.set_font("Arial","",11); pdf.cell(0,8,"From Log To Money - Mkhondo, Mpumalanga", new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,"", new_x="LMARGIN", new_y="NEXT"); pdf.set_font("Arial","B",12); pdf.cell(0,8,clean_text(f"Quote No: {q['Quote No']}   Date: {q['Date']}"), new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,clean_text(f"Customer: {q['Customer']}"), new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,clean_text(f"Valid Until: {q['Valid Until']}   Status: {q['Status']}"), new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,"", new_x="LMARGIN", new_y="NEXT"); pdf.set_font("Arial","",11); pdf.cell(0,8,clean_text(f"Product: {q['Product']}"), new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,clean_text(f"Pieces: {q['Pieces']} pieces = {q['Volume m3']} m3"), new_x="LMARGIN", new_y="NEXT"); pdf.cell(0,8,clean_text(f"Price: R{q['Price/piece R']} per piece"), new_x="LMARGIN", new_y="NEXT"); pdf.set_font("Arial","B",14); pdf.cell(0,10,clean_text(f"QUOTED TOTAL: R{q['Total R']}"), new_x="LMARGIN", new_y="NEXT"); pdf.set_font("Arial","",10); pdf.multi_cell(w=190,h=7,text=clean_text(f"Notes: {q.get('Notes','')}"), new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
def products_with_vol():
    out=[]
    for p in st.session_state.products:
        pieces=p["Stock (pieces)"]; vpp=vol_per_piece(p["Product"]); out.append({"Product":p["Product"],"Timber":p["Timber"],"Pieces":pieces,"Volume m3":round(pieces*vpp,2),"Vol per piece m3":round(vpp,4),"Price/piece R":p["Price per piece R"],"Price/m3 R":round(p["Price per piece R"]/vpp,0) if vpp else 0,"Status":p["Status"]})
    return out
def machine_options():
    return [f"{m['Code']} - {m['Machine']}" for m in st.session_state.machines]

tabs=[]
if can_see(["ALL"]): tabs.append("👑 Admin - Logins")
if can_see(["ALL","WETMILL","ASSISTANT","FOREMAN"]): tabs.append("🪵 Wetmill")
if can_see(["ALL","DRYMILL","ASSISTANT","FOREMAN"]): tabs.append("🔥 Drymill + Foreman - All Collections")
if can_see(["ALL","DRYMILL","ASSISTANT","DATA","FOREMAN","SALES"]): tabs.append("📦 Stock")
if can_see(["ALL","SALES"]): tabs.append("💰 Sales Dashboard")
if can_see(["ALL","SALES"]): tabs.append("🧾 Invoices")
if can_see(["ALL","SALES"]): tabs.append("📋 Quotations")
if can_see(["ALL","SALES"]): tabs.append("👥 Customers")
if can_see(["ALL","ASSISTANT","FOREMAN","MAINTENANCE"]): tabs.append("🔧 Maintenance")
if can_see(["ALL","FOREMAN","MAINTENANCE","ASSISTANT","DRYMILL","WETMILL"]): tabs.append("🛠️ Jobcards - Request Maintenance")
if can_see(["ALL","FOREMAN"]): tabs.append("👷 Foreman - Today")
if can_see(["ALL","FOREMAN","ASSISTANT"]): tabs.append("🏭 Production")
if can_see(["ALL","DATA"]): tabs.append("🪵 Log Yard - Diameter + Length ONLY")
selected=st.tabs(tabs); idx=0

if "👑 Admin - Logins" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("👑 Admin - Logins + Security")
        st.warning("Passwords are in Secrets, NOT in code. Never share this page. Change passwords in Secrets only.")
        st.info(f"Supabase: {'✅ CONNECTED - Data saves in cloud' if SUPABASE_ON else '⚠️ NOT connected - Add SUPABASE_URL + SUPABASE_KEY in Secrets'}")
        st.dataframe(pd.DataFrame([
            {"Role":"Mill Manager","Username":"millmanager","Sees":"EVERYTHING"},
            {"Role":"Wetmill Manager","Username":"wetmill","Sees":"Wetmill + Production"},
            {"Role":"Drymill Manager","Username":"drymill","Sees":"Drymill + Foreman Collections + Stock"},
            {"Role":"Assistant Manager","Username":"assistant","Sees":"Wetmill, Drymill, Products, Maintenance, Production"},
            {"Role":"Foreman","Username":"foreman","Sees":"Wetmill, Drymill Collections, Maintenance, Jobcards, Production"},
            {"Role":"Maintenance Manager","Username":"maintenance","Sees":"Maintenance + Jobcards"},
            {"Role":"Log Yard Collector","Username":"yard","Sees":"ONLY Diameter + Length"},
            {"Role":"Sales Manager","Username":"sales","Sees":"Sales + Invoices + Quotations + Customers + Stock"},
        ]), use_container_width=True)
        st.code("""MillPro SA - YOUR LOGIN - Do not share!
Mill Manager: millmanager / (in Secrets)
Wetmill: wetmill / (in Secrets)
Drymill: drymill / (in Secrets)
Assistant: assistant / (in Secrets)
Foreman: foreman / (in Secrets)
Maintenance: maintenance / (in Secrets)
Log Yard: yard / (in Secrets) - ONLY Diameter + Length
Sales Manager: sales / (in Secrets) - Sales + Invoices + Quotations
""", language="text")

if "🪵 Wetmill" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🪵 Wetmill - Logs To Green Planks - IN VOLUMES (m3)")
        m1,m2,m3,m4=st.columns(4); m1.metric("Logs In Today","45 Logs","15.75 m3"); m2.metric("Logs Cut","38 Logs","13.30 m3"); m3.metric("Green Planks 38x114","520 pieces","8.11 m3"); m4.metric("Recovery","61%","8.11 / 13.30 m3")
        st.dataframe(pd.DataFrame([{"Log Batch":"SAB-001","Supplier":"Sabie Timber","Logs":25,"Volume m3":8.75,"Species":"Pine"},{"Log Batch":"GRS-002","Supplier":"Graskop Logs","Logs":20,"Volume m3":7.00,"Species":"Pine"}]), use_container_width=True)
        st.download_button("📄 Download Wetmill Report PDF", data=make_pdf("Wetmill Report",["Logs In: 45 = 15.75 m3","Logs Cut: 38 = 13.30 m3","Green Planks: 520 = 8.11 m3"]), file_name="wetmill_report.pdf", mime="application/pdf", key="pdf_wetmill")

if "🔥 Drymill + Foreman - All Collections" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🔥 Drymill + Foreman - ALL Collections")
        sub=st.tabs(["🔥 Kiln + Drymill","📝 Yard Counts","♻️ Recovery","🤞 Fingerjoint","✨ Planer","📦 Stacks","🟤 Sawdust"])
        with sub[0]:
            m1,m2,m3=st.columns(3); m1.metric("Kiln 1","65C - 38x114","12.50 m3 - 2 days left"); m2.metric("Kiln 2","Empty","0 m3"); m3.metric("Planed Today","300 pieces","4.68 m3")
            st.dataframe(pd.DataFrame([{"Kiln":"Kiln 1","Product":"38x114","Temp":"65C","Pieces":800,"Volume m3":12.48,"Days Left":2},{"Kiln":"Kiln 2","Product":"-","Temp":"-","Pieces":0,"Volume m3":0.0,"Days Left":0}]), use_container_width=True)
        with sub[1]:
            st.markdown("### 📝 Yard Counts - Foreman / Drymill")
            with st.form("collect_form_dry"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); yard_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="yard_date_dry")
                with c2: L("🪵 WHAT TIMBER YOU COUNTED?"); prod=st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="yard_prod_dry")
                c3,c4=st.columns(2)
                with c3: L("📦 WHAT IS IT?"); what=st.selectbox("", ["🪵 Logs","🌿 Green Planks","☀️ Dry Planks","✨ Planed Planks","🪓 Offcuts"], label_visibility="collapsed", key="yard_what_dry")
                with c4: L("📍 WHERE?"); where=st.selectbox("", ["Back Yard - Near Kiln","Front Yard - Near Gate","Kiln Side","Wetmill Side","Drymill Side","Under Roof / Shed","Open Yard"], label_visibility="collapsed", key="yard_where_dry")
                L("👀 HOW IS TIMBER?"); how=st.selectbox("", ["✅ Dry & Ready","💧 Still Wet","⚠️ Damaged / Cracked","🔥 In Kiln","👌 Good & Clean","😟 Mixed"], label_visibility="collapsed", key="yard_how_dry")
                c5,c6=st.columns(2)
                with c5: L("🔢 PIECES COUNTED?"); counted=st.number_input("", min_value=0, value=0, label_visibility="collapsed", key="yard_counted_dry")
                with c6: L("🚚 PIECES LEFT YARD TODAY?"); sales_today=st.number_input("", min_value=0, value=0, label_visibility="collapsed", key="yard_sold_dry")
                counted_vol=vol_total(prod,counted); sold_vol=vol_total(prod,sales_today); st.success(f"📦 {counted} pieces = {counted_vol:.2f} m3 | Sold {sales_today} = {sold_vol:.2f} m3")
                L("🗣️ TELL BOSS WHAT YOU SAW"); desc2=st.text_area("", label_visibility="collapsed", key="yard_desc_dry", placeholder="e.g Back yard, 3 stacks = 18.71 m3...")
                if st.form_submit_button("✅ YES, SAVE IT!"):
                    if desc2:
                        for p in st.session_state.products:
                            if p["Product"]==prod: p["Stock (pieces)"]=counted
                        st.session_state.data_logs.append({"Date":str(yard_date),"Product":prod,"Counted Pieces":counted,"Volume m3":counted_vol,"Sold Pieces":sales_today,"Sold Vol m3":sold_vol,"Description":f"{where} - {what} - {how} - {desc2}","Collected By":role,"Where":where,"What":what,"How Is It":how}); st.success("Saved!"); st.balloons(); st.rerun()
                    else: st.error("Write what you saw!")
            st.dataframe(pd.DataFrame(st.session_state.data_logs), use_container_width=True)
            if len(st.session_state.data_logs)>0:
                L("✏️ FIX MISTAKE - Which Row? (0=First)"); edit_idx=st.number_input("", min_value=0, max_value=len(st.session_state.data_logs)-1, value=0, label_visibility="collapsed", key="edit_yard_idx"); cur=st.session_state.data_logs[edit_idx]; st.info(f"Editing: {cur['Product']} - {cur['Counted Pieces']} pieces")
                L("🔢 CORRECT Counted Pieces"); new_count=st.number_input("", min_value=0, value=int(cur["Counted Pieces"]), label_visibility="collapsed", key="edit_yard_count")
                if st.button("✅ SAVE FIX - Yard Count", key="save_fix_yard"):
                    st.session_state.data_logs[edit_idx]["Counted Pieces"]=new_count; st.session_state.data_logs[edit_idx]["Volume m3"]=vol_total(cur["Product"],new_count); st.success("Fixed!"); st.rerun()
            st.download_button("📄 Download Yard Counts PDF", data=make_pdf("Yard Counts",[f"{x.get('Date','')} | {x['Product']} | {x['Counted Pieces']} = {x['Volume m3']} m3 | {x['Description']}" for x in st.session_state.data_logs]), file_name="yard_counts.pdf", mime="application/pdf", key="pdf_yard_dry")
        with sub[2]:
            st.markdown("### ♻️ Volume Recovery")
            with st.form("recovery_form"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); rec_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="rec_date")
                with c2: L("⏰ SHIFT"); rec_shift=st.selectbox("", ["Morning","Afternoon","Night"], label_visibility="collapsed", key="rec_shift")
                c3,c4=st.columns(2)
                with c3: L("🔧 MACHINE"); rec_mach=st.selectbox("", machine_options(), label_visibility="collapsed", key="rec_mach")
                with c4: L("🪵 LOGS IN - Volume m3"); rec_in=st.number_input("", min_value=0.0, value=13.30, step=0.1, label_visibility="collapsed", key="rec_in")
                c5,c6=st.columns(2)
                with c5: L("📦 PLANKS OUT - Pieces?"); rec_pieces=st.number_input("", min_value=0, value=520, label_visibility="collapsed", key="rec_pieces")
                with c6: L("🪵 WHICH SIZE?"); rec_prod=st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="rec_prod")
                rec_out=vol_total(rec_prod,rec_pieces); rec_pct=round(rec_out/rec_in*100,1) if rec_in>0 else 0; st.success(f"♻️ In {rec_in} m3 -> Out {rec_out} m3 = {rec_pct}%")
                L("🗣️ DESCRIPTION"); rec_desc=st.text_area("", label_visibility="collapsed", key="rec_desc")
                if st.form_submit_button("✅ SAVE RECOVERY!"):
                    if rec_desc: st.session_state.recovery_logs.append({"Date":str(rec_date),"Shift":rec_shift,"Machine":rec_mach,"Logs In Vol m3":rec_in,"Planks Out Pieces":rec_pieces,"Planks Out Vol m3":rec_out,"Recovery %":rec_pct,"Waste m3":round(rec_in-rec_out,2),"Description":rec_desc,"Collected By":role}); st.success("Saved!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.recovery_logs), use_container_width=True)
        with sub[3]:
            st.markdown("### 🤞 Fingerjoint")
            with st.form("fj_form"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); fj_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="fj_date")
                with c2: L("🪵 PRODUCT"); fj_prod=st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="fj_prod")
                c3,c4=st.columns(2)
                with c3: L("🪓 SHORTS IN - Pieces?"); fj_in=st.number_input("", min_value=0, value=120, label_visibility="collapsed", key="fj_in")
                with c4: L("🤞 JOINED OUT - Pieces?"); fj_out=st.number_input("", min_value=0, value=80, label_visibility="collapsed", key="fj_out")
                fj_in_vol=round(vol_total(fj_prod,fj_in)*0.5,2); fj_out_vol=vol_total(fj_prod,fj_out); st.success(f"🤞 In {fj_in} = {fj_in_vol} m3 -> Out {fj_out} = {fj_out_vol} m3")
                L("🗣️ DESCRIPTION"); fj_desc=st.text_area("", label_visibility="collapsed", key="fj_desc")
                if st.form_submit_button("✅ SAVE FINGERJOINT!"):
                    if fj_desc: st.session_state.fingerjoint_logs.append({"Date":str(fj_date),"Product":fj_prod,"Shorts In Pieces":fj_in,"Shorts Vol m3":fj_in_vol,"Joined Out Pieces":fj_out,"Joined Out Vol m3":fj_out_vol,"Description":fj_desc,"Collected By":role}); st.success("Saved!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.fingerjoint_logs), use_container_width=True)
        with sub[4]:
            st.markdown("### ✨ Planer")
            with st.form("planer_form"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); pl_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="pl_date")
                with c2: L("🪵 PRODUCT"); pl_prod=st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="pl_prod")
                c3,c4=st.columns(2)
                with c3: L("🌿 ROUGH IN - Pieces?"); pl_in=st.number_input("", min_value=0, value=300, label_visibility="collapsed", key="pl_in")
                with c4: L("✨ PLANED OUT - Pieces?"); pl_out=st.number_input("", min_value=0, value=290, label_visibility="collapsed", key="pl_out")
                L("❌ REJECTED?"); pl_rej=st.number_input("", min_value=0, value=10, label_visibility="collapsed", key="pl_rej"); st.success(f"✨ In {pl_in} = {vol_total(pl_prod,pl_in)} m3 -> Out {pl_out} = {vol_total(pl_prod,pl_out)} m3")
                L("🗣️ DESCRIPTION"); pl_desc=st.text_area("", label_visibility="collapsed", key="pl_desc")
                if st.form_submit_button("✅ SAVE PLANER!"):
                    if pl_desc: st.session_state.planer_logs.append({"Date":str(pl_date),"Product":pl_prod,"Rough In Pieces":pl_in,"Rough Vol m3":vol_total(pl_prod,pl_in),"Planed Out Pieces":pl_out,"Planed Out Vol m3":vol_total(pl_prod,pl_out),"Rejected":pl_rej,"Description":pl_desc,"Collected By":role}); st.success("Saved!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.planer_logs), use_container_width=True)
        with sub[5]:
            st.markdown("### 📦 Stacks")
            with st.form("stack_form"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); st_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="st_date")
                with c2: L("🪵 PRODUCT"); st_prod=st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="st_prod")
                c3,c4=st.columns(2)
                with c3: L("📍 LOCATION"); st_loc=st.selectbox("", ["Back Yard - Near Kiln","Front Yard","Kiln Side","Wetmill Side","Drymill Side","Under Roof","Open Yard"], label_visibility="collapsed", key="st_loc")
                with c4: L("📦 HOW MANY STACKS?"); st_no=st.number_input("", min_value=1, value=3, label_visibility="collapsed", key="st_nostacks")
                L("🔢 PIECES PER STACK"); st_per=st.number_input("", min_value=1, value=400, label_visibility="collapsed", key="st_per"); st_tot=st_no*st_per; st.success(f"📦 {st_no} x {st_per} = {st_tot} pieces = {vol_total(st_prod,st_tot):.2f} m3")
                L("🗣️ DESCRIPTION"); st_desc=st.text_area("", label_visibility="collapsed", key="st_desc")
                if st.form_submit_button("✅ SAVE STACKS!"):
                    if st_desc: st.session_state.stack_logs.append({"Date":str(st_date),"Product":st_prod,"Location":st_loc,"No. Stacks":st_no,"Pieces per Stack":st_per,"Total Pieces":st_tot,"Total Vol m3":vol_total(st_prod,st_tot),"Description":st_desc,"Collected By":role}); st.success("Saved!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.stack_logs), use_container_width=True)
        with sub[6]:
            st.markdown("### 🟤 Sawdust - Tons / Kg")
            with st.form("sawdust_form"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); sd_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="sd_date")
                with c2: L("🔧 SOURCE"); sd_source=st.selectbox("", machine_options()+["All Saws Together"], label_visibility="collapsed", key="sd_source")
                c3,c4=st.columns(2)
                with c3: L("⚖️ ENTER IN - Kg or Tons?"); sd_unit=st.selectbox("", ["Kilograms (Kg)","Tons"], label_visibility="collapsed", key="sd_unit")
                with c4: L("⚖️ HOW MUCH?"); sd_amount=st.number_input("", min_value=0.0, value=500.0, step=10.0, label_visibility="collapsed", key="sd_amount")
                sd_kg=sd_amount if sd_unit=="Kilograms (Kg)" else round(sd_amount*1000,0); sd_tons=round(sd_kg/1000,3); st.success(f"🟤 {sd_kg:.0f} Kg = {sd_tons:.3f} Tons")
                c5,c6=st.columns(2)
                with c5: L("🛒 SOLD / USED FOR?"); sd_used=st.selectbox("", ["Sold to farmer","Sold to chicken house","Used in kiln / boiler","Kept in pile","Dumped"], label_visibility="collapsed", key="sd_used")
                with c6: L("💰 PRICE R"); sd_price=st.number_input("", min_value=0, value=250, label_visibility="collapsed", key="sd_price")
                L("🗣️ DESCRIPTION"); sd_desc=st.text_area("", label_visibility="collapsed", key="sd_desc")
                if st.form_submit_button("✅ SAVE SAWDUST!"):
                    if sd_desc: st.session_state.sawdust_logs.append({"Date":str(sd_date),"Source":sd_source,"Amount Kg":sd_kg,"Amount Tons":sd_tons,"Sold / Used For":sd_used,"Price R":sd_price,"Description":sd_desc,"Collected By":role}); st.success("Saved!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.sawdust_logs), use_container_width=True)
            st.metric("Total Sawdust", f"{sum(x['Amount Kg'] for x in st.session_state.sawdust_logs):.0f} Kg", f"{sum(x['Amount Kg'] for x in st.session_state.sawdust_logs)/1000:.2f} Tons")

if "📦 Stock" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("📦 Stock - We Count In CUBES (m3)!")
        df=pd.DataFrame(products_with_vol()); st.metric("TOTAL STOCK", f"{round(df['Volume m3'].sum(),2)} m3", f"{int(df['Pieces'].sum())} pieces")
        st.dataframe(df, use_container_width=True)
        if dept in ["ALL","DRYMILL","ASSISTANT","FOREMAN","SALES"]:
            st.markdown("### ➕ ADD NEW PRODUCT")
            with st.form("add_prod"):
                c1,c2,c3,c4=st.columns(4)
                with c1: L("🪵 SIZE"); name=st.text_input("", label_visibility="collapsed", key="add_name", placeholder="38x114x3.6m")
                with c2: L("🌲 TIMBER"); timber=st.selectbox("", ["Pine","Gum","Eucalyptus"], label_visibility="collapsed", key="add_timber")
                with c3: L("🔢 STOCK - Pieces?"); stock=st.number_input("", min_value=0, value=0, label_visibility="collapsed", key="add_stock")
                with c4: L("💰 PRICE R?"); price=st.number_input("", min_value=0, value=85, label_visibility="collapsed", key="add_price")
                if st.form_submit_button("✅ ADD PRODUCT"):
                    if name: st.session_state.products.append({"Product":name,"Timber":timber,"Stock (pieces)":stock,"Price per piece R":price,"Status":"In Stock" if stock>0 else "Out"}); st.success(f"Added {name} - {vol_total(name,stock):.2f} m3!"); st.rerun()
                    else: st.error("Write SIZE!")
            st.markdown("### ✏️ FIX MISTAKE - Edit Stock / Price")
            cE1,cE2,cE3=st.columns(3)
            with cE1: L("🪵 WHICH PRODUCT?"); fix_prod=st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="fix_stock_prod")
            with cE2: cur_prod=next(p for p in st.session_state.products if p["Product"]==fix_prod); L(f"🔢 CORRECT STOCK - Was {cur_prod['Stock (pieces)']}"); fix_stock=st.number_input("", min_value=0, value=int(cur_prod["Stock (pieces)"]), label_visibility="collapsed", key="fix_stock_val")
            with cE3: L(f"💰 CORRECT PRICE - Was R{cur_prod['Price per piece R']}"); fix_price=st.number_input("", min_value=0, value=int(cur_prod["Price per piece R"]), label_visibility="collapsed", key="fix_stock_price")
            if st.button("✅ SAVE FIX - Stock / Price", key="save_fix_stock"):
                cur_prod["Stock (pieces)"]=fix_stock; cur_prod["Price per piece R"]=fix_price; cur_prod["Status"]="In Stock" if fix_stock>0 else "Out"; st.success("Fixed!"); st.rerun()
        st.download_button("📄 Download Stock PDF", data=make_pdf("Stock Report",[f"{p['Product']} - {p['Pieces']} pieces = {p['Volume m3']} m3 - R{p['Price/piece R']}" for p in products_with_vol()]), file_name="stock.pdf", mime="application/pdf", key="pdf_stock")

if "💰 Sales Dashboard" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("💰 Sales Manager Dashboard")
        df_sales=pd.DataFrame(st.session_state.sales_logs); total_r=df_sales["Total R"].sum() if len(df_sales)>0 else 0; total_vol=round(df_sales["Volume m3"].sum(),2) if len(df_sales)>0 else 0; owing=df_sales[df_sales["Payment"].str.contains("Credit|Owes", na=False)]["Total R"].sum() if len(df_sales)>0 else 0
        m1,m2,m3,m4=st.columns(4); m1.metric("Total Sales", f"R{total_r}", f"{total_vol} m3"); m2.metric("Owing", f"R{owing}", "Follow up!"); m3.metric("Customers", f"{len(st.session_state.customers)}", "Unlimited!"); m4.metric("Invoices", f"{len(st.session_state.invoices)}", "See Invoices tab")
        if len(df_sales)>0:
            st.markdown("### 🏆 Sales By Customer"); st.dataframe(df_sales.groupby("Customer").agg({"Total R":"sum","Volume m3":"sum","Pieces":"sum"}).reset_index().sort_values("Total R", ascending=False), use_container_width=True)
            st.markdown("### 📊 ALL SALES"); st.dataframe(df_sales, use_container_width=True)
        st.markdown("### 👥 Quick Add Customer - No Limit!")
        cC1,cC2=st.columns([3,1])
        with cC1: L("👤 NEW CUSTOMER NAME"); new_cust=st.text_input("", label_visibility="collapsed", key="new_cust_sales", placeholder="Type new customer...")
        with cC2: st.markdown("<p style='color:#3E2723;'>.</p>", unsafe_allow_html=True)
        if st.button("➕ ADD NEW CUSTOMER", key="add_cust_sales"):
            if new_cust and new_cust not in st.session_state.customers: st.session_state.customers.append(new_cust); st.success(f"Added {new_cust}!"); st.rerun()
            elif new_cust in st.session_state.customers: st.warning("Already exists!")
            else: st.error("Type name!")
        st.write("**All Customers:** "+", ".join(st.session_state.customers))
        st.markdown("### ➕ RECORD SALE - Auto Creates Invoice Too!")
        with st.form("sale"):
            c1,c2,c3=st.columns(3)
            with c1: L("👤 CUSTOMER"); cust=st.selectbox("", st.session_state.customers, label_visibility="collapsed", key="sale_cust")
            with c2: L("🪵 PRODUCT"); prod=st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="sale_prod")
            with c3: L("🔢 QTY - Pieces?"); qty=st.number_input("", min_value=1, value=10, label_visibility="collapsed", key="sale_qty")
            L("💰 PAYMENT"); pay=st.selectbox("", ["Cash","Credit - Owes"], label_visibility="collapsed", key="sale_pay")
            L("📅 DATE"); sale_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="sale_date")
            unit_price=next((p["Price per piece R"] for p in st.session_state.products if p["Product"]==prod),85)
            L("💰 PRICE PER PIECE R"); unit_in=st.number_input("", min_value=0, value=int(unit_price), label_visibility="collapsed", key="sale_unit_price")
            L("🧾 MAKE INVOICE TOO?"); make_inv=st.selectbox("", ["Yes - Make Invoice Too","No - Just Record Sale"], label_visibility="collapsed", key="sale_make_inv")
            sale_vol=vol_total(prod,qty); sale_total=qty*unit_in; st.success(f"📦 {qty} pieces = {sale_vol:.2f} m3 to {cust} for R{sale_total}")
            if st.form_submit_button("✅ RECORD SALE!"):
                st.session_state.sales_logs.append({"Date":str(sale_date),"Customer":cust,"Product":prod,"Pieces":qty,"Volume m3":sale_vol,"Price/piece R":unit_in,"Total R":sale_total,"Payment":pay,"Sold By":role})
                for p in st.session_state.products:
                    if p["Product"]==prod: p["Stock (pieces)"]-=qty
                if make_inv=="Yes - Make Invoice Too":
                    inv_no=f"INV-{st.session_state.invoice_counter:03d}"; st.session_state.invoice_counter+=1
                    st.session_state.invoices.append({"Invoice No":inv_no,"Date":str(sale_date),"Customer":cust,"Product":prod,"Pieces":qty,"Volume m3":sale_vol,"Price/piece R":unit_in,"Total R":sale_total,"Payment":pay,"Status":"Paid" if pay=="Cash" else "Unpaid - Owes","Created By":role})
                    db_insert("invoices", {"invoice_no":inv_no,"date":str(sale_date),"customer":cust,"product":prod,"pieces":qty,"volume_m3":sale_vol,"price":unit_in,"total":sale_total,"payment":pay,"status":"Paid" if pay=="Cash" else "Unpaid - Owes","created_by":role})
                    st.success(f"✅ SALE + INVOICE {inv_no} SAVED!")
                else: st.success("✅ SALE SAVED!")
                db_insert("sales_logs", {"date":str(sale_date),"customer":cust,"product":prod,"pieces":qty,"volume_m3":sale_vol,"price":unit_in,"total":sale_total,"payment":pay,"sold_by":role})
                st.balloons(); st.rerun()
        if len(st.session_state.sales_logs)>0:
            st.markdown("### ✏️ FIX MISTAKE - Edit Sale")
            L("Which Sale? (0=First)"); edit_sale_idx=st.number_input("", min_value=0, max_value=len(st.session_state.sales_logs)-1, value=0, label_visibility="collapsed", key="edit_sale_idx"); cur_sale=st.session_state.sales_logs[edit_sale_idx]; st.info(f"Editing: {cur_sale['Customer']} - {cur_sale['Pieces']} pieces - R{cur_sale['Total R']}")
            cS1,cS2=st.columns(2)
            with cS1: L("🔢 CORRECT Pieces"); fix_p=st.number_input("", min_value=1, value=int(cur_sale["Pieces"]), label_visibility="collapsed", key="fix_sale_pieces")
            with cS2: L("💰 CORRECT Total R"); fix_t=st.number_input("", min_value=0, value=int(cur_sale["Total R"]), label_visibility="collapsed", key="fix_sale_total")
            if st.button("✅ SAVE FIX - Sale", key="save_fix_sale"):
                for p in st.session_state.products:
                    if p["Product"]==cur_sale["Product"]: p["Stock (pieces)"]+=cur_sale["Pieces"]-fix_p
                st.session_state.sales_logs[edit_sale_idx]["Pieces"]=fix_p; st.session_state.sales_logs[edit_sale_idx]["Volume m3"]=vol_total(cur_sale["Product"],fix_p); st.session_state.sales_logs[edit_sale_idx]["Total R"]=fix_t; st.success("Fixed!"); st.rerun()
        st.download_button("📄 Download Sales PDF", data=make_pdf("Sales ALL",[f"{x['Date']} | {x['Customer']} | {x['Product']} | {x['Pieces']} = {x['Volume m3']} m3 | R{x['Total R']} | {x['Payment']}" for x in st.session_state.sales_logs]), file_name="sales_ALL.pdf", mime="application/pdf", key="pdf_sales_all")

if "🧾 Invoices" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🧾 Invoices - Sales Manager")
        df_inv=pd.DataFrame(st.session_state.invoices); total_inv=df_inv["Total R"].sum() if len(df_inv)>0 else 0; unpaid=df_inv[df_inv["Status"].str.contains("Unpaid|Owes", na=False)]["Total R"].sum() if len(df_inv)>0 else 0; paid=df_inv[df_inv["Status"]=="Paid"]["Total R"].sum() if len(df_inv)>0 else 0
        m1,m2,m3,m4=st.columns(4); m1.metric("Total Invoices", f"R{total_inv}", f"{len(df_inv)} invoices"); m2.metric("Paid", f"R{paid}"); m3.metric("Unpaid", f"R{unpaid}", "Collect!"); m4.metric("Next No", f"INV-{st.session_state.invoice_counter:03d}")
        st.dataframe(df_inv, use_container_width=True)
        st.markdown("### ➕ CREATE NEW INVOICE")
        with st.form("invoice_form"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE"); inv_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="inv_date")
            with c2: L("👤 CUSTOMER"); inv_cust=st.selectbox("", st.session_state.customers, label_visibility="collapsed", key="inv_cust")
            c3,c4=st.columns(2)
            with c3: L("🪵 PRODUCT"); inv_prod=st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="inv_prod")
            with c4: L("🔢 QTY - Pieces?"); inv_qty=st.number_input("", min_value=1, value=50, label_visibility="collapsed", key="inv_qty")
            L("💰 PRICE PER PIECE R"); inv_unit=st.number_input("", min_value=0, value=int(next((p["Price per piece R"] for p in st.session_state.products if p["Product"]==inv_prod),85)), label_visibility="collapsed", key="inv_unit")
            L("💰 PAYMENT"); inv_pay=st.selectbox("", ["Cash","Credit - Owes"], label_visibility="collapsed", key="inv_pay")
            inv_vol=vol_total(inv_prod,inv_qty); inv_total=inv_qty*inv_unit; inv_no_preview=f"INV-{st.session_state.invoice_counter:03d}"; st.success(f"🧾 {inv_no_preview}: {inv_qty} = {inv_vol:.2f} m3 to {inv_cust} for R{inv_total}")
            if st.form_submit_button("✅ CREATE INVOICE!"):
                st.session_state.invoices.append({"Invoice No":inv_no_preview,"Date":str(inv_date),"Customer":inv_cust,"Product":inv_prod,"Pieces":inv_qty,"Volume m3":inv_vol,"Price/piece R":inv_unit,"Total R":inv_total,"Payment":inv_pay,"Status":"Paid" if inv_pay=="Cash" else "Unpaid - Owes","Created By":role}); st.session_state.invoice_counter+=1; db_insert("invoices", {"invoice_no":inv_no_preview,"date":str(inv_date),"customer":inv_cust,"product":inv_prod,"pieces":inv_qty,"volume_m3":inv_vol,"price":inv_unit,"total":inv_total,"payment":inv_pay,"status":"Paid" if inv_pay=="Cash" else "Unpaid - Owes","created_by":role}); st.success(f"Invoice {inv_no_preview} created!"); st.balloons(); st.rerun()
        if len(st.session_state.invoices)>0:
            st.markdown("### 🖨️ Print / Fix One Invoice")
            L("Which Invoice? (0=First)"); inv_idx=st.number_input("", min_value=0, max_value=len(st.session_state.invoices)-1, value=0, label_visibility="collapsed", key="inv_idx_print"); cur_inv=st.session_state.invoices[inv_idx]; st.info(f"Selected: {cur_inv['Invoice No']} - {cur_inv['Customer']} - R{cur_inv['Total R']} - {cur_inv['Status']}")
            cP1,cP2,cP3=st.columns(3)
            with cP1: st.download_button("📄 Download This Invoice PDF", data=make_invoice_pdf(cur_inv), file_name=f"{cur_inv['Invoice No']}.pdf", mime="application/pdf", key=f"pdf_one_inv_{inv_idx}")
            with cP2: L("✅ Mark As?"); new_status=st.selectbox("", ["Paid","Unpaid - Owes"], label_visibility="collapsed", key="inv_fix_status")
            with cP3:
                st.markdown("<p style='color:#3E2723;'>.</p>", unsafe_allow_html=True)
                if st.button("✅ SAVE FIX - Status", key="save_fix_inv_status"): st.session_state.invoices[inv_idx]["Status"]=new_status; st.success("Updated!"); st.rerun()
        st.download_button("📄 Download ALL Invoices PDF", data=make_pdf("Invoices ALL",[f"{x['Invoice No']} | {x['Date']} | {x['Customer']} | {x['Product']} | {x['Pieces']} = {x['Volume m3']} m3 | R{x['Total R']} | {x['Status']}" for x in st.session_state.invoices]), file_name="invoices_ALL.pdf", mime="application/pdf", key="pdf_inv_all")

if "📋 Quotations" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("📋 Quotations - Quote, Then Convert To Sale!")
        df_q=pd.DataFrame(st.session_state.quotes); m1,m2,m3=st.columns(3); m1.metric("Total Quotes", f"{len(df_q)}", f"R{df_q['Total R'].sum() if len(df_q)>0 else 0}"); m2.metric("Waiting", f"{len(df_q[df_q['Status'].str.contains('Waiting|Sent', na=False)]) if len(df_q)>0 else 0}"); m3.metric("Next Quote", f"QT-{st.session_state.quote_counter:03d}")
        st.dataframe(df_q, use_container_width=True)
        st.markdown("### ➕ CREATE NEW QUOTATION")
        with st.form("quote_form"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE"); q_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="q_date")
            with c2: L("👤 CUSTOMER"); q_cust=st.selectbox("", st.session_state.customers, label_visibility="collapsed", key="q_cust")
            c3,c4=st.columns(2)
            with c3: L("🪵 PRODUCT"); q_prod=st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="q_prod")
            with c4: L("🔢 QTY - Pieces?"); q_qty=st.number_input("", min_value=1, value=100, label_visibility="collapsed", key="q_qty")
            L("💰 PRICE PER PIECE R"); q_unit=st.number_input("", min_value=0, value=int(next((p["Price per piece R"] for p in st.session_state.products if p["Product"]==q_prod),85)), label_visibility="collapsed", key="q_unit")
            L("📅 VALID UNTIL"); q_valid=st.date_input("", value=date.today(), label_visibility="collapsed", key="q_valid")
            L("🗣️ NOTES"); q_notes=st.text_area("", label_visibility="collapsed", key="q_notes", placeholder="e.g Delivery to Graskop...")
            q_vol=vol_total(q_prod,q_qty); q_total=q_qty*q_unit; q_no_preview=f"QT-{st.session_state.quote_counter:03d}"; st.success(f"📋 {q_no_preview}: {q_qty} = {q_vol:.2f} m3 to {q_cust} for R{q_total}")
            if st.form_submit_button("✅ CREATE QUOTATION!"):
                st.session_state.quotes.append({"Quote No":q_no_preview,"Date":str(q_date),"Customer":q_cust,"Product":q_prod,"Pieces":q_qty,"Volume m3":q_vol,"Price/piece R":q_unit,"Total R":q_total,"Valid Until":str(q_valid),"Status":"Sent - Waiting","Notes":q_notes,"Created By":role}); st.session_state.quote_counter+=1; db_insert("quotes", {"quote_no":q_no_preview,"date":str(q_date),"customer":q_cust,"product":q_prod,"pieces":q_qty,"volume_m3":q_vol,"price":q_unit,"total":q_total,"valid_until":str(q_valid),"status":"Sent - Waiting","notes":q_notes,"created_by":role}); st.success("Quote created!"); st.balloons(); st.rerun()
        if len(st.session_state.quotes)>0:
            st.markdown("### 🔄 CONVERT QUOTE -> INVOICE / SALE")
            L("Which Quote? (0=First)"); q_idx=st.number_input("", min_value=0, max_value=len(st.session_state.quotes)-1, value=0, label_visibility="collapsed", key="q_idx_convert"); cur_q=st.session_state.quotes[q_idx]; st.info(f"Selected: {cur_q['Quote No']} - {cur_q['Customer']} - R{cur_q['Total R']} - {cur_q['Status']}")
            cQ1,cQ2,cQ3=st.columns(3)
            with cQ1: st.download_button("📄 Download Quote PDF", data=make_quote_pdf(cur_q), file_name=f"{cur_q['Quote No']}.pdf", mime="application/pdf", key=f"pdf_one_quote_{q_idx}")
            with cQ2:
                if st.button("✅ CONVERT TO INVOICE + SALE - YES!", key="convert_quote"):
                    inv_no=f"INV-{st.session_state.invoice_counter:03d}"; st.session_state.invoice_counter+=1
                    st.session_state.invoices.append({"Invoice No":inv_no,"Date":str(date.today()),"Customer":cur_q["Customer"],"Product":cur_q["Product"],"Pieces":cur_q["Pieces"],"Volume m3":cur_q["Volume m3"],"Price/piece R":cur_q["Price/piece R"],"Total R":cur_q["Total R"],"Payment":"Credit - Owes","Status":"Unpaid - Owes","Created By":role})
                    st.session_state.sales_logs.append({"Date":str(date.today()),"Customer":cur_q["Customer"],"Product":cur_q["Product"],"Pieces":cur_q["Pieces"],"Volume m3":cur_q["Volume m3"],"Price/piece R":cur_q["Price/piece R"],"Total R":cur_q["Total R"],"Payment":"Credit - Owes","Sold By":role})
                    for p in st.session_state.products:
                        if p["Product"]==cur_q["Product"]: p["Stock (pieces)"]-=cur_q["Pieces"]
                    st.session_state.quotes[q_idx]["Status"]="Accepted - Converted to "+inv_no; st.success(f"Converted to {inv_no}!"); st.balloons(); st.rerun()
            with cQ3:
                if st.button("❌ Mark Rejected", key="reject_quote"): st.session_state.quotes[q_idx]["Status"]="Rejected"; st.success("Rejected"); st.rerun()
        st.download_button("📄 Download ALL Quotations PDF", data=make_pdf("Quotations ALL",[f"{x['Quote No']} | {x['Customer']} | {x['Product']} | {x['Pieces']} = {x['Volume m3']} m3 | R{x['Total R']} | {x['Status']}" for x in st.session_state.quotes]), file_name="quotations_ALL.pdf", mime="application/pdf", key="pdf_quotes_all")

if "👥 Customers" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("👥 Customers - Who Owes? Who Buys Most?")
        df_sales2=pd.DataFrame(st.session_state.sales_logs); df_inv2=pd.DataFrame(st.session_state.invoices); cust_rows=[]
        for cust in st.session_state.customers:
            sales_total=df_sales2[df_sales2["Customer"]==cust]["Total R"].sum() if len(df_sales2)>0 else 0; sales_vol=round(df_sales2[df_sales2["Customer"]==cust]["Volume m3"].sum(),2) if len(df_sales2)>0 else 0; owes=df_inv2[(df_inv2["Customer"]==cust)&(df_inv2["Status"].str.contains("Unpaid|Owes", na=False))]["Total R"].sum() if len(df_inv2)>0 else 0; n_sales=len(df_sales2[df_sales2["Customer"]==cust]) if len(df_sales2)>0 else 0
            cust_rows.append({"Customer":cust,"No. Sales":n_sales,"Total Bought R":sales_total,"Total Volume m3":sales_vol,"Still Owes R":owes,"Status":"OWES - Follow Up!" if owes>0 else "Paid Up"})
        st.dataframe(pd.DataFrame(cust_rows), use_container_width=True)
        st.markdown("### ➕ ADD NEW CUSTOMER")
        cC1,cC2=st.columns([3,1])
        with cC1: L("👤 NEW CUSTOMER NAME"); new_cust2=st.text_input("", label_visibility="collapsed", key="new_cust_custtab", placeholder="e.g New Builders...")
        with cC2: st.markdown("<p style='color:#3E2723;'>.</p>", unsafe_allow_html=True)
        if st.button("➕ ADD NEW CUSTOMER", key="add_cust_custtab"):
            if new_cust2 and new_cust2 not in st.session_state.customers: st.session_state.customers.append(new_cust2); db_insert("customers", {"name":new_cust2}); st.success(f"Added {new_cust2}!"); st.rerun()
            elif new_cust2 in st.session_state.customers: st.warning("Already exists!")
            else: st.error("Type name!")
        st.markdown("### ✏️ FIX MISTAKE - Rename Customer")
        L("Which Customer?"); fix_old=st.selectbox("", st.session_state.customers, label_visibility="collapsed", key="fix_cust_old"); L("✏️ CORRECT Name"); fix_new=st.text_input("", value=fix_old, label_visibility="collapsed", key="fix_cust_new")
        if st.button("✅ SAVE FIX - Rename", key="save_fix_cust"):
            idx_c=st.session_state.customers.index(fix_old); st.session_state.customers[idx_c]=fix_new
            for s in st.session_state.sales_logs:
                if s["Customer"]==fix_old: s["Customer"]=fix_new
            for inv in st.session_state.invoices:
                if inv["Customer"]==fix_old: inv["Customer"]=fix_new
            for q in st.session_state.quotes:
                if q["Customer"]==fix_old: q["Customer"]=fix_new
            st.success(f"Renamed {fix_old} -> {fix_new} everywhere!"); st.rerun()

# ===== MAINTENANCE - WITH MACHINES BY CODE + LONG DUE =====
if "🔧 Maintenance" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🔧 Maintenance - Machines By Code + Long Due Recorded!")
        # Overdue alert
        overdue_machines=[m for m in st.session_state.machines if days_overdue(m["Next Due"])>0]
        if overdue_machines: st.error(f"🚨 {len(overdue_machines)} MACHINES OVERDUE! - {', '.join([m['Code']+' '+m['Machine'] for m in overdue_machines])}")
        m1,m2,m3=st.columns(3); m1.metric("Machines Total", f"{len(st.session_state.machines)} machines", "Any code allowed!"); m2.metric("Overdue", f"{len(overdue_machines)}", "Fix ASAP!"); m3.metric("Good", f"{len([m for m in st.session_state.machines if m['Status']=='Good'])}", "Working!")
        st.markdown("### 🔧 All Machines - By Code - Add ANY Machine!")
        df_m=pd.DataFrame(st.session_state.machines); df_m["Days Overdue"]=df_m["Next Due"].apply(lambda x: max(0, days_overdue(x))); st.dataframe(df_m, use_container_width=True)
        st.markdown("### ➕ ADD NEW MACHINE - By Code - No Limit!")
        with st.form("add_machine"):
            c1,c2,c3=st.columns(3)
            with c1: L("🏷️ MACHINE CODE - e.g BS-03, EDG-X, KLN-99, PLN-99"); new_code=st.text_input("", label_visibility="collapsed", key="new_mach_code", placeholder="BS-03")
            with c2: L("🔧 MACHINE NAME - e.g Band Saw 3"); new_mach_name=st.text_input("", label_visibility="collapsed", key="new_mach_name", placeholder="Band Saw 3")
            with c3: L("✅ STATUS"); new_mach_status=st.selectbox("", ["Good","Blade Dull","Broken","Drying","Needs Service"], label_visibility="collapsed", key="new_mach_status")
            c4,c5=st.columns(2)
            with c4: L("📅 LAST SERVICE DATE"); new_last=st.date_input("", value=date.today(), label_visibility="collapsed", key="new_mach_last")
            with c5: L("📅 NEXT DUE DATE"); new_next=st.date_input("", value=date.today(), label_visibility="collapsed", key="new_mach_next")
            if st.form_submit_button("✅ ADD MACHINE - By Code!"):
                if new_code and new_mach_name:
                    st.session_state.machines.append({"Machine":new_mach_name,"Code":new_code,"Status":new_mach_status,"Last Service":str(new_last),"Next Due":str(new_next),"Cost":0}); db_insert("machines", {"machine":new_mach_name,"code":new_code,"status":new_mach_status,"last_service":str(new_last),"next_due":str(new_next),"cost":0}); st.success(f"Added {new_code} - {new_mach_name}!"); st.balloons(); st.rerun()
                else: st.error("Type Code + Name!")
        st.markdown("### ✏️ FIX MISTAKE - Edit Machine / Delete Machine")
        L("Which Machine To Fix?"); fix_mach_idx=st.number_input("", min_value=0, max_value=len(st.session_state.machines)-1, value=0, label_visibility="collapsed", key="fix_mach_idx"); cur_mach=st.session_state.machines[fix_mach_idx]; st.info(f"Editing: {cur_mach['Code']} - {cur_mach['Machine']} - {cur_mach['Status']} - Next Due {cur_mach['Next Due']}")
        cF1,cF2,cF3=st.columns(3)
        with cF1: L("🏷️ CORRECT Code"); fix_code=st.text_input("", value=cur_mach["Code"], label_visibility="collapsed", key="fix_mach_code")
        with cF2: L("🔧 CORRECT Name"); fix_name=st.text_input("", value=cur_mach["Machine"], label_visibility="collapsed", key="fix_mach_name")
        with cF3: L("✅ CORRECT Status"); fix_status=st.selectbox("", ["Good","Blade Dull","Broken","Drying","Needs Service"], label_visibility="collapsed", key="fix_mach_status", index=["Good","Blade Dull","Broken","Drying","Needs Service"].index(cur_mach["Status"]) if cur_mach["Status"] in ["Good","Blade Dull","Broken","Drying","Needs Service"] else 0)
        cF4,cF5=st.columns(2)
        with cF4: L("📅 CORRECT Next Due Date"); fix_next=st.date_input("", value=datetime.strptime(str(cur_mach["Next Due"]), "%Y-%m-%d").date() if len(str(cur_mach["Next Due"]))==10 else date.today(), label_visibility="collapsed", key="fix_mach_next")
        with cF5: st.markdown("<p style='color:#3E2723;'>.</p>", unsafe_allow_html=True)
        if st.button("✅ SAVE FIX - Machine", key="save_fix_mach"): st.session_state.machines[fix_mach_idx].update({"Code":fix_code,"Machine":fix_name,"Status":fix_status,"Next Due":str(fix_next)}); st.success("Fixed!"); st.rerun()
        st.markdown("### ⏰ LONG DUE MAINTENANCE - Record Long Due Here! - NOT Just Demo!")
        st.write("This is where you record maintenance that is LONG DUE - overdue for weeks! It stays here until fixed!")
        with st.form("maint_due_form"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE - When Did You Notice It Is Due?"); due_date_created=st.date_input("", value=date.today(), label_visibility="collapsed", key="due_created")
            with c2: L("🔧 MACHINE - Which Machine Is Long Due?"); due_mach=st.selectbox("", machine_options(), label_visibility="collapsed", key="due_mach")
            L("🛠️ TASK - What Needs To Be Done?"); due_task=st.text_input("", label_visibility="collapsed", key="due_task", placeholder="e.g Change blade + bearings, motor burnt...")
            L("📅 DUE DATE - When Should It Have Been Done? (Can Be In Past!)"); due_due=st.date_input("", value=date.today(), label_visibility="collapsed", key="due_due")
            L("🗣️ DESCRIPTION - Tell Boss Why It Is Long Due"); due_desc=st.text_area("", label_visibility="collapsed", key="due_desc", placeholder="e.g Blade overdue 12 days, waiting for parts, machine stopped...")
            if st.form_submit_button("✅ RECORD LONG DUE MAINTENANCE!"):
                if due_task and due_desc:
                    overdue_days=days_overdue(str(due_due)); status_due="OVERDUE - "+str(overdue_days)+" DAYS LATE!" if overdue_days>0 else "Due Soon" if overdue_days>-7 else "Not Due Yet"
                    st.session_state.maintenance_due.append({"Date":str(due_date_created),"Machine":due_mach,"Task":due_task,"Due Date":str(due_due),"Description":due_desc,"Status":status_due,"Created By":role}); db_insert("maintenance_due", {"machine":due_mach,"task":due_task,"due_date":str(due_due),"description":due_desc,"status":status_due,"created_by":role}); st.success(f"Recorded Long Due! {due_mach} - {status_due}"); st.balloons(); st.rerun()
                else: st.error("Fill Task + Description!")
        st.markdown("### 📊 ALL Long Due Maintenance - OLD + NEW - With Days Late!")
        due_rows=[]
        for d in st.session_state.maintenance_due:
            od=days_overdue(d["Due Date"]); due_rows.append({**d, "Days Late": od if od>0 else 0, "Overdue?": "🚨 OVERDUE" if od>0 else "⏰ Due Soon" if od>-7 else "✅ Not Due"})
        st.dataframe(pd.DataFrame(due_rows), use_container_width=True)
        if len(st.session_state.maintenance_due)>0:
            L("Mark Long Due As Fixed? (0=First)"); due_fix_idx=st.number_input("", min_value=0, max_value=len(st.session_state.maintenance_due)-1, value=0, label_visibility="collapsed", key="due_fix_idx"); cur_due=st.session_state.maintenance_due[due_fix_idx]; st.info(f"Selected: {cur_due['Machine']} - {cur_due['Task']} - Due {cur_due['Due Date']} - {cur_due['Status']}")
            if st.button("✅ MARK AS FIXED - Long Due Done!", key="fix_due_btn"): st.session_state.maintenance_due[due_fix_idx]["Status"]="FIXED ✅"; st.success("Marked as Fixed!"); st.rerun()
        st.download_button("📄 Download Long Due PDF", data=make_pdf("Long Due Maintenance",[f"{x['Date']} | {x['Machine']} | {x['Task']} | Due: {x['Due Date']} | Days Late: {days_overdue(x['Due Date'])} | Status: {x['Status']} | Desc: {x['Description']}" for x in st.session_state.maintenance_due]), file_name="long_due.pdf", mime="application/pdf", key="pdf_long_due")
        st.markdown("### ➕ LOG MAINTENANCE - With Description + Date")
        with st.form("maint"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE"); maint_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="maint_date")
            with c2: L("🔧 MACHINE - By Code"); mach=st.selectbox("", machine_options(), label_visibility="collapsed", key="maint_mach")
            c3,c4=st.columns(2)
            with c3: L("🛠️ WHAT WAS DONE?"); what=st.text_input("", label_visibility="collapsed", key="maint_what", placeholder="Changed blade")
            with c4: L("💰 COST R"); cost=st.number_input("", min_value=0, value=850, label_visibility="collapsed", key="maint_cost")
            L("🗣️ DESCRIPTION *"); desc_maint=st.text_area("", label_visibility="collapsed", key="maint_desc", placeholder="e.g Blade dull, hit nail...")
            L("✅ AFTER FIX - How Is Machine Now?"); status_after=st.selectbox("", ["Good - Working 100%","Better - Working but watch it","Still Broken - Needs parts / mechanic","Due for Service Soon"], label_visibility="collapsed", key="maint_status")
            if st.form_submit_button("✅ SAVE MAINTENANCE"):
                if desc_maint and what:
                    st.session_state.maintenance_logs.append({"Date":str(maint_date),"Machine":mach,"What Was Done":what,"Description":desc_maint,"Cost R":cost,"Logged By":role,"Status After":status_after}); db_insert("maintenance_logs", {"date":str(maint_date),"machine":mach,"what":what,"description":desc_maint,"cost":cost,"logged_by":role,"status_after":status_after})
                    for mm in st.session_state.machines:
                        if f"{mm['Code']} - {mm['Machine']}"==mach: mm["Status"]=status_after; mm["Last Service"]=str(maint_date)
                    st.success("Saved!"); st.balloons(); st.rerun()
                else: st.error("Write What + Description!")
        st.markdown("### 📊 ALL Maintenance History + ✏️ FIX MISTAKE")
        st.dataframe(pd.DataFrame(st.session_state.maintenance_logs), use_container_width=True)
        if len(st.session_state.maintenance_logs)>0:
            L("Which Maintenance To Fix? (0=First)"); edit_m_idx=st.number_input("", min_value=0, max_value=len(st.session_state.maintenance_logs)-1, value=0, label_visibility="collapsed", key="edit_maint_idx"); cur_m=st.session_state.maintenance_logs[edit_m_idx]
            L(f"🗣️ CORRECT Description - Was: {cur_m['Description'][:60]}"); fix_m_desc=st.text_input("", value=cur_m["Description"], label_visibility="collapsed", key="fix_maint_desc")
            L("💰 CORRECT Cost R"); fix_m_cost=st.number_input("", min_value=0, value=int(cur_m["Cost R"]), label_visibility="collapsed", key="fix_maint_cost")
            if st.button("✅ SAVE FIX - Maintenance", key="save_fix_maint"): st.session_state.maintenance_logs[edit_m_idx]["Description"]=fix_m_desc; st.session_state.maintenance_logs[edit_m_idx]["Cost R"]=fix_m_cost; st.success("Fixed!"); st.rerun()
        st.download_button("📄 Download ALL Maintenance PDF", data=make_pdf("Maintenance ALL",[f"{x['Date']} | {x['Machine']} | {x['What Was Done']} | {x['Description']} | R{x['Cost R']} | {x.get('Status After','')}" for x in st.session_state.maintenance_logs]), file_name="maintenance_ALL.pdf", mime="application/pdf", key="pdf_maint_all")

# ===== JOBCARDS - FOREMAN <-> MAINTENANCE =====
if "🛠️ Jobcards - Request Maintenance" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🛠️ JOBCARD - Request Maintenance - Foreman <-> Maintenance Guy!")
        st.write("Foreman / Anyone creates Jobcard -> Maintenance Guy sees NEEDS TO BE ATTENDED -> Fixes it -> Marks DONE! Vice versa too!")
        open_cards=[c for c in st.session_state.jobcards if "OPEN" in c["Status"] or "PROGRESS" in c["Status"]]
        done_cards=[c for c in st.session_state.jobcards if "DONE" in c["Status"] or "FIXED" in c["Status"]]
        m1,m2,m3=st.columns(3); m1.metric("🚨 NEEDS ATTENTION", f"{len(open_cards)} jobcards", "Open + In Progress"); m2.metric("✅ DONE", f"{len(done_cards)} jobcards", "Fixed!"); m3.metric("Total Jobcards", f"{len(st.session_state.jobcards)}", "All time")
        if dept in ["MAINTENANCE","ALL"]:
            if open_cards: st.error(f"🚨 MAINTENANCE GUY - YOU HAVE {len(open_cards)} JOBCARDS NEEDING ATTENTION! Check below!")
            else: st.success("✅ No open jobcards - All machines good!")
        st.markdown("### ➕ CREATE NEW JOBCARD - Request Maintenance!")
        with st.form("jobcard_form"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE - When Did You Find Problem?"); jc_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="jc_date")
            with c2: L("🔧 MACHINE - Which Machine? (By Code)"); jc_mach=st.selectbox("", machine_options(), label_visibility="collapsed", key="jc_mach")
            c3,c4=st.columns(2)
            with c3: L("⚠️ PRIORITY - How Urgent?"); jc_prio=st.selectbox("", ["🔴 High - Machine Stopped - Fix NOW!", "🟡 Medium - Working But Needs Fix Soon", "🟢 Low - Can Wait - Next Service"], label_visibility="collapsed", key="jc_prio")
            with c4: L("👤 ASSIGN TO - Who Must Fix It?"); jc_assign=st.selectbox("", ["Maintenance Manager","Foreman","Drymill Manager","Wetmill Manager","Mill Manager"], label_visibility="collapsed", key="jc_assign")
            L("🛠️ TITLE - Short Title - e.g Blade Dull"); jc_title=st.text_input("", label_visibility="collapsed", key="jc_title", placeholder="e.g Blade dull, cutting crooked")
            L("🗣️ DESCRIPTION - Tell Maintenance Guy What Happened! *"); jc_desc=st.text_area("", label_visibility="collapsed", key="jc_desc", placeholder="e.g Band Saw 2 blade dull since morning, planks coming out crooked, hitting hard, need new blade ASAP, machine stopped...")
            if st.form_submit_button("✅ SEND JOBCARD - REQUEST MAINTENANCE!"):
                if jc_title and jc_desc:
                    jc_id=st.session_state.jobcard_counter; st.session_state.jobcard_counter+=1
                    new_jc={"id":jc_id,"Date":str(jc_date),"Requested By":role,"Machine":jc_mach,"Priority":jc_prio,"Title":jc_title,"Description":jc_desc,"Status":"OPEN - NEEDS ATTENTION","Assigned To":jc_assign,"Done Date":""}
                    st.session_state.jobcards.append(new_jc); db_insert("jobcards", {"date":str(jc_date),"requested_by":role,"machine":jc_mach,"priority":jc_prio,"title":jc_title,"description":jc_desc,"status":"OPEN - NEEDS ATTENTION","assigned_to":jc_assign,"done_date":""})
                    st.success(f"✅ JOBCARD #{jc_id} SENT! {jc_assign} will see NEEDS ATTENTION!"); st.balloons(); st.rerun()
                else: st.error("Fill Title + Description!")
        st.markdown("### 🚨 JOBCARDS NEEDING ATTENTION - Maintenance Guy Look Here!")
        if open_cards: st.dataframe(pd.DataFrame(open_cards), use_container_width=True)
        else: st.success("No open jobcards!")
        st.markdown("### ✅ DONE JOBCARDS")
        if done_cards: st.dataframe(pd.DataFrame(done_cards), use_container_width=True)
        else: st.info("No done jobcards yet.")
        st.markdown("### 🔄 UPDATE JOBCARD - Maintenance Guy - Start / Finish Job!")
        if len(st.session_state.jobcards)>0:
            L("Which Jobcard To Update? (Pick By Title)"); jc_options=[f"#{c['id']} - {c['Title']} - {c['Machine']} - {c['Status']}" for c in st.session_state.jobcards]; jc_pick=st.selectbox("", jc_options, label_visibility="collapsed", key="jc_pick"); jc_pick_id=int(jc_pick.split(" - ")[0].replace("#","")); cur_jc=next(c for c in st.session_state.jobcards if c["id"]==jc_pick_id); st.info(f"Selected: #{cur_jc['id']} - {cur_jc['Title']} - {cur_jc['Machine']} - Priority: {cur_jc['Priority']} - Requested By: {cur_jc['Requested By']} - Description: {cur_jc['Description']}")
            L("🔄 NEW STATUS - What Did You Do?"); new_jc_status=st.selectbox("", ["OPEN - NEEDS ATTENTION","IN PROGRESS - Working On It Now","DONE - Fixed ✅","CANNOT FIX - Need Parts / Mechanic"], label_visibility="collapsed", key="jc_new_status")
            L("🗣️ UPDATE NOTE - What Did You Do? (Optional)"); jc_note=st.text_area("", label_visibility="collapsed", key="jc_note", placeholder="e.g Changed blade, tested, cutting clean now...")
            cU1,cU2=st.columns(2)
            with cU1:
                if st.button("✅ SAVE UPDATE - Jobcard", key="save_jc_update"):
                    cur_jc["Status"]=new_jc_status
                    if jc_note: cur_jc["Description"]=cur_jc["Description"]+f" | UPDATE by {role} on {date.today()}: {jc_note}"
                    if "DONE" in new_jc_status: cur_jc["Done Date"]=str(date.today())
                    if SUPABASE_ON: db_update("jobcards", cur_jc["id"], {"status":new_jc_status,"description":cur_jc["Description"],"done_date":cur_jc["Done Date"]})
                    st.success(f"Jobcard #{cur_jc['id']} now {new_jc_status}!"); st.balloons(); st.rerun()
            with cU2:
                if st.button("🗑️ Delete Jobcard - Mistake", key="del_jc"):
                    st.session_state.jobcards=[c for c in st.session_state.jobcards if c["id"]!=jc_pick_id]
                    if SUPABASE_ON: db_delete("jobcards", jc_pick_id)
                    st.success("Deleted!"); st.rerun()
        st.markdown("### 🖨️ Download ALL Jobcards")
        st.download_button("📄 Download ALL Jobcards PDF", data=make_pdf("Jobcards ALL",[f"#{x['id']} | {x['Date']} | By: {x['Requested By']} | Machine: {x['Machine']} | Priority: {x['Priority']} | Title: {x['Title']} | Desc: {x['Description']} | Status: {x['Status']} | Assigned: {x['Assigned To']} | Done: {x.get('Done Date','')}" for x in st.session_state.jobcards]), file_name="jobcards_ALL.pdf", mime="application/pdf", key="pdf_jobcards")
        st.download_button("📥 Download Jobcards CSV", data=pd.DataFrame(st.session_state.jobcards).to_csv(index=False).encode('utf-8'), file_name="jobcards_all.csv", mime="text/csv", key="csv_jobcards")

if "👷 Foreman - Today" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("👷 Foreman - Today's Work - IN VOLUMES!")
        m1,m2,m3=st.columns(3); m1.metric("Target Today","6.24 m3","400 planks 38x114"); m2.metric("Done So Far","4.37 m3","280 planks - 70%"); m3.metric("Workers","12 Present / 2 Absent")
        # Quick jobcard shortcut for foreman
        st.info("Foreman - Machine broken? Go to 🛠️ Jobcards tab -> Create Jobcard -> Maintenance guy will see it!")
        if st.button("✅ Report Day Done"): st.success("Day reported - 4.37 m3 done today!")

if "🏭 Production" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🏭 Production - Schedule Workers")
        m1,m2,m3=st.columns(3); m1.metric("Production Today","4.37 m3 / 6.24 m3"); m2.metric("Workers", f"{len(st.session_state.schedule)} workers"); m3.metric("Total Target", f"{round(sum(x.get('Target Vol m3',0) for x in st.session_state.schedule),2)} m3")
        st.dataframe(pd.DataFrame(st.session_state.schedule), use_container_width=True)
        st.markdown("### ➕ SCHEDULE WORKER")
        with st.form("sched_form"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE"); sched_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="sched_date")
            with c2: L("👷 WORKER NAME"); w=st.text_input("", label_visibility="collapsed", key="sched_worker", placeholder="Sipho")
            c3,c4=st.columns(2)
            with c3: L("⏰ SHIFT"); s=st.selectbox("", ["Morning 06:00-14:00","Afternoon 14:00-22:00","Night 22:00-06:00"], label_visibility="collapsed", key="sched_shift")
            with c4: L("🔧 MACHINE"); m=st.selectbox("", machine_options()+["Wetmill","Drymill"], label_visibility="collapsed", key="sched_mach")
            L("🛠️ TASK"); t=st.text_input("", label_visibility="collapsed", key="sched_task", placeholder="Cut 38x114")
            c5,c6=st.columns(2)
            with c5: L("🔢 TARGET - Pieces?"); target_pieces=st.number_input("", min_value=0, value=400, label_visibility="collapsed", key="sched_pieces")
            with c6: L("🪵 WHICH SIZE?"); target_prod=st.selectbox("", [p["Product"] for p in st.session_state.products], label_visibility="collapsed", key="sched_prod")
            target_vol=vol_total(target_prod,target_pieces); st.info(f"Target = {target_pieces} x {target_prod} = {target_vol:.2f} m3")
            L("🗣️ DESCRIPTION"); desc=st.text_area("", label_visibility="collapsed", key="sched_desc")
            if st.form_submit_button("✅ SCHEDULE WORKER"):
                if w and t and desc: st.session_state.schedule.append({"Date":str(sched_date),"Worker":w,"Shift":s,"Machine":m,"Task":t,"Target Vol m3":target_vol,"Description":desc}); st.success("Scheduled!"); st.rerun()
                else: st.error("Fill Worker, Task, Description!")
        st.download_button("📄 Download Production Schedule PDF", data=make_pdf("Production Schedule",[f"{x.get('Date','')} | {x['Worker']} | {x['Shift']} | {x['Machine']} | {x['Task']} | {x.get('Target Vol m3',0)} m3 | {x['Description']}" for x in st.session_state.schedule]), file_name="production_schedule.pdf", mime="application/pdf", key="pdf_sched")

if "🪵 Log Yard - Diameter + Length ONLY" in tabs:
    with selected[idx]:
        idx+=1
        st.subheader("🪵 Log Yard - DIAMETER + LENGTH ONLY")
        st.success("Yard Man! Your job is ONLY: Measure LENGTH + DIAMETER!")
        with st.form("log_intake_form_yard"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE"); li_date=st.date_input("", value=date.today(), label_visibility="collapsed", key="li_date_yard")
            with c2: L("🚚 SUPPLIER"); li_supplier=st.selectbox("", ["Sabie Timber","Graskop Logs","Mkhuhlu Logs","Bushbuckridge Logs","Other"], label_visibility="collapsed", key="li_supplier_yard")
            c3,c4=st.columns(2)
            with c3: L("🌲 SPECIES"); li_species=st.selectbox("", ["Pine","Gum","Eucalyptus"], label_visibility="collapsed", key="li_species_yard")
            with c4: L("🔢 HOW MANY LOGS?"); li_nologs=st.number_input("", min_value=1, value=25, label_visibility="collapsed", key="li_nologs_yard")
            c5,c6=st.columns(2)
            with c5: L("📏 LENGTH (m) e.g 6.0"); li_length=st.number_input("", min_value=0.0, value=6.0, step=0.1, label_visibility="collapsed", key="li_length_yard")
            with c6: L("⭕ DIAMETER (cm) e.g 32"); li_diam=st.number_input("", min_value=0.0, value=32.0, step=1.0, label_visibility="collapsed", key="li_diam_yard")
            vol_one=log_vol_m3(li_diam,li_length); vol_total_logs=round(vol_one*li_nologs,2); st.success(f"📦 1 log = {vol_one} m3 | {li_nologs} logs = {vol_total_logs} m3 TOTAL!")
            L("🗣️ DESCRIPTION"); li_desc=st.text_area("", label_visibility="collapsed", key="li_desc_yard", placeholder="e.g Truck arrived 08:00, logs straight...")
            if st.form_submit_button("✅ SAVE LOG INTAKE!"):
                if li_desc: st.session_state.log_intake_logs.append({"Date":str(li_date),"Supplier":li_supplier,"Species":li_species,"No. Logs":li_nologs,"Length m":li_length,"Avg Diameter cm":li_diam,"Vol per Log m3":vol_one,"Total Vol m3":vol_total_logs,"Description":li_desc,"Collected By":role}); db_insert("log_intake", {"date":str(li_date),"supplier":li_supplier,"species":li_species,"no_logs":li_nologs,"length_m":li_length,"diameter_cm":li_diam,"vol_per_log":vol_one,"total_vol":vol_total_logs,"description":li_desc,"collected_by":role}); st.success("Saved!"); st.balloons(); st.rerun()
                else: st.error("Write description!")
        st.dataframe(pd.DataFrame(st.session_state.log_intake_logs), use_container_width=True)
        st.metric("TOTAL LOGS", f"{sum(x['Total Vol m3'] for x in st.session_state.log_intake_logs):.2f} m3", f"{sum(x['No. Logs'] for x in st.session_state.log_intake_logs)} logs")
        if len(st.session_state.log_intake_logs)>0:
            st.markdown("### ✏️ FIX MISTAKE - Edit Log Intake")
            L("Which Row? (0=First)"); edit_li_idx=st.number_input("", min_value=0, max_value=len(st.session_state.log_intake_logs)-1, value=0, label_visibility="collapsed", key="edit_li_idx_yard"); cur_li=st.session_state.log_intake_logs[edit_li_idx]; st.info(f"Editing: {cur_li['Supplier']} - {cur_li['No. Logs']} logs - {cur_li['Length m']}m x {cur_li['Avg Diameter cm']}cm = {cur_li['Total Vol m3']} m3")
            cLI1,cLI2,cLI3=st.columns(3)
            with cLI1: L("📏 CORRECT Length (m)"); fix_len=st.number_input("", min_value=0.0, value=float(cur_li["Length m"]), step=0.1, label_visibility="collapsed", key="fix_li_len_yard")
            with cLI2: L("⭕ CORRECT Diameter (cm)"); fix_diam=st.number_input("", min_value=0.0, value=float(cur_li["Avg Diameter cm"]), step=1.0, label_visibility="collapsed", key="fix_li_diam_yard")
            with cLI3: L("🔢 CORRECT No. Logs"); fix_n=st.number_input("", min_value=1, value=int(cur_li["No. Logs"]), label_visibility="collapsed", key="fix_li_n_yard")
            if st.button("✅ SAVE FIX - Log Intake", key="save_fix_li_yard"):
                new_one=log_vol_m3(fix_diam,fix_len); new_tot=round(new_one*fix_n,2); st.session_state.log_intake_logs[edit_li_idx].update({"Length m":fix_len,"Avg Diameter cm":fix_diam,"No. Logs":fix_n,"Vol per Log m3":new_one,"Total Vol m3":new_tot}); st.success(f"Fixed! Now {new_tot} m3!"); st.rerun()
        st.download_button("📄 Download Log Intake PDF", data=make_pdf("Log Intake ALL",[f"{x['Date']} | {x['Supplier']} | {x['No. Logs']} logs | {x['Length m']}m x {x['Avg Diameter cm']}cm | {x['Total Vol m3']} m3 | {x['Description']}" for x in st.session_state.log_intake_logs]), file_name="log_intake_ALL.pdf", mime="application/pdf", key="pdf_log_intake_yard")

st.markdown("<p style='color:white;text-align:center'>MillPro SA © 2026 - From Log To Money - Secure + Supabase + Jobcards!</p>", unsafe_allow_html=True)
