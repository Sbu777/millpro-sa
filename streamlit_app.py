# MillPro SA - FULL CLEAN - LIVE Wetmill + Despatch + Smart Scheduler + Kiln Recovery + GRADES + VAT + BEAUTIFUL PDF
import streamlit as st, pandas as pd, re, math, hashlib, io
from fpdf import FPDF
from datetime import date, datetime, timedelta
st.set_page_config(page_title="MillPro SA - Smart Scheduler", layout="wide")

# --- COMPANY + VAT + GRADES ---
GRADES = ["S7", "S5", "XXXXX"]
GRADE_DESC = {"S7": "S7 - Strong Structural", "S5": "S5 - Standard Structural", "XXXXX": "XXXXX - Utility / Non-Structural"}
VAT_RATE = 0.15
MILL_NAME = "MillPro SA - Bushbuckridge Timber"
MILL_ADDRESS = "Main Road, Mkhondo, Mpumalanga, 0853"
MILL_PHONE = "082 000 0000"
MILL_EMAIL = "Sbuagri777@gmail.com"
MILL_VAT_NO = "VAT No: 4000000000"
BANK_DETAILS = "Bank: Capitec | Acc Name: MillPro SA | Acc No: 1234567890 | Branch: 470010"

def get_secret(k,d=""):
    try: return st.secrets.get(k,d)
    except: return d
def hash_pass(p): return hashlib.sha256(str(p).encode()).hexdigest()
DEFAULT={"millmanager":"Mill@2026!","wetmill":"wet123","drymill":"dry123","assistant":"assist123","foreman":"fore123","maintenance":"maint123","yard":"yard123","data":"yard123","sales":"sales123","salemanager":"sales123"}
SMAP={"millmanager":"ADMIN_PASS","wetmill":"WETMILL_PASS","drymill":"DRYMILL_PASS","assistant":"ASSISTANT_PASS","foreman":"FOREMAN_PASS","maintenance":"MAINTENANCE_PASS","yard":"YARD_PASS","data":"YARD_PASS","sales":"SALES_PASS","salemanager":"SALES_PASS"}
USERS={"millmanager":("Mill Manager","ALL"),"wetmill":("Wetmill Manager","WETMILL"),"drymill":("Drymill Manager","DRYMILL"),"assistant":("Assistant Manager","ASSISTANT"),"foreman":("Foreman","FOREMAN"),"maintenance":("Maintenance Manager","MAINTENANCE"),"yard":("Log Yard Collector","DATA"),"data":("Log Yard Collector","DATA"),"sales":("Sales Manager","SALES"),"salemanager":("Sales Manager","SALES")}
def check_login(u,p): return u in USERS and hash_pass(p)==hash_pass(get_secret(SMAP.get(u,""),DEFAULT.get(u,"")))
st.markdown("<style>.stApp{background-color:#3E2723;} h1,h2,h3{color:#FFD54F !important;} label{color:#FFD54F !important;font-weight:bold !important;font-size:18px !important;} div[data-testid='stWidgetLabel'] p{color:#FFD54F !important;font-weight:bold !important;} div[data-testid='stMetric']{background-color:#FFF8E1;border-radius:10px;padding:10px;} .stButton>button{background-color:#8D6E63;color:white;border-radius:10px;font-weight:bold;} input,select,textarea{color:black !important;background-color:white !important;}</style>",unsafe_allow_html=True)
def L(x): st.markdown(f"<p style='color:#FFD54F;font-weight:bold;font-size:18px;margin-top:10px;'>{x}</p>",unsafe_allow_html=True)
def vpp(pn):
    try:
        s=pn.replace("m","").replace(" ",""); a=s.split("x"); return (float(a[0])/1000)*(float(a[1])/1000)*float(a[2])
    except: return 0.0156
def vtot(pn,q): return round(vpp(pn)*q,2)
def logv(d,l): return round(math.pi*((d/100/2)**2)*l,4)
def overdue(ds):
    try: return (date.today()-datetime.strptime(str(ds),"%Y-%m-%d").date()).days
    except: return 0
def clean(t):
    s=str(t); s=s.replace("°"," deg ").replace("✅","[OK]").replace("⚠️","[!]").replace("❌","[OUT]").replace("³","3"); s=re.sub(r'[^a-zA-Z0-9 \.,:;\/\-\_\(\)\[\]R@%]',' ',s); return re.sub(r'\s+',' ',s).strip()
def calc_vat(total_incl):
    sub=round(total_incl/(1+VAT_RATE),2); vat=round(total_incl-sub,2); return sub, vat

# --- GENERIC PDF (fallback) ---
def pdf(title,rows):
    p=FPDF(); p.set_auto_page_break(auto=True,margin=15); p.add_page(); p.set_font("Arial","B",16); p.cell(0,10,clean(f"MillPro SA - {title}"),new_x="LMARGIN",new_y="NEXT"); p.set_font("Arial","",10)
    for r in rows: p.multi_cell(w=190,h=7,text=clean(r),new_x="LMARGIN",new_y="NEXT")
    return bytes(p.output())

# --- BEAUTIFUL PDF WITH REPORTLAB + LOGO + VAT + m3 ---
def beautiful_pdf(doc_type, inv):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import mm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
    except:
        return None
    buf=io.BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4,topMargin=12*mm,bottomMargin=12*mm,leftMargin=14*mm,rightMargin=14*mm)
    styles=getSampleStyleSheet()
    title_style=ParagraphStyle('Title2',parent=styles['Title'],fontSize=22,textColor=colors.HexColor('#3E2723'),alignment=TA_LEFT)
    small=ParagraphStyle('Small',parent=styles['Normal'],fontSize=9,textColor=colors.HexColor('#5D4037'),leading=12)
    small_r=ParagraphStyle('SmallR',parent=small,alignment=TA_RIGHT)
    cell=ParagraphStyle('Cell',parent=styles['Normal'],fontSize=10,leading=13)
    cell_r=ParagraphStyle('CellR',parent=cell,alignment=TA_RIGHT)
    cell_c=ParagraphStyle('CellC',parent=cell,alignment=TA_CENTER)
    cell_h=ParagraphStyle('CellH',parent=cell,alignment=TA_CENTER,textColor=colors.white,fontName='Helvetica-Bold')
    total_style=ParagraphStyle('Total',parent=styles['Normal'],fontSize=14,textColor=colors.HexColor('#3E2723'),alignment=TA_RIGHT,fontName='Helvetica-Bold')
    story=[]
    try:
        logo=Image("millpro_logo.png",width=55*mm,height=22*mm); left=logo
    except:
        left=Paragraph("🪵 <b>MillPro SA</b>",title_style)
    right_text=f"<b>{MILL_NAME}</b><br/>{MILL_ADDRESS}<br/>Tel: {MILL_PHONE} | {MILL_EMAIL}<br/>{MILL_VAT_NO}"
    ht=Table([[left,Paragraph(right_text,small_r)]],colWidths=[65*mm,115*mm])
    ht.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
    story.append(ht)
    story.append(Table([['']],colWidths=[180*mm],style=TableStyle([('LINEBELOW',(0,0),(-1,-1),2.5,colors.HexColor('#FFD54F'))])))
    story.append(Spacer(1,4*mm))
    story.append(Paragraph(doc_type,ParagraphStyle('Inv',parent=title_style,fontSize=20,textColor=colors.HexColor('#FF8F00'))))
    story.append(Spacer(1,2*mm))
    # Info box - works for Invoice / Quote / Despatch
    doc_no=inv.get('Invoice No') or inv.get('Quote No') or inv.get('Despatch No') or 'N/A'
    cust=inv.get('Customer','')
    dt=inv.get('Date','')
    extra=""
    if 'Valid Until' in inv: extra=f"<b>Valid Until:</b> {inv['Valid Until']}"
    if 'Truck Reg' in inv: extra=f"<b>Truck:</b> {inv.get('Truck Reg','')} | <b>Driver:</b> {inv.get('Driver','')}"
    if 'Payment' in inv: extra+=f" | <b>Payment:</b> {inv['Payment']}"
    info=[[Paragraph(f"<b>Doc No:</b> {doc_no}",small),Paragraph(f"<b>Date:</b> {dt}",small_r)],[Paragraph(f"<b>Customer:</b> {cust}",small),Paragraph(extra,small_r)],[Paragraph(f"<b>Status:</b> {inv.get('Status','')}",small),Paragraph(f"<b>Grade:</b> {inv.get('Grade','S5')} - {GRADE_DESC.get(inv.get('Grade','S5'),'')}",small_r)]]
    it=Table(info,colWidths=[90*mm,90*mm])
    it.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#FFF8E1')),('BOX',(0,0),(-1,-1),0.5,colors.HexColor('#8D6E63')),('INNERGRID',(0,0),(-1,-1),0.25,colors.HexColor('#D7CCC8')),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LEFTPADDING',(0,0),(-1,-1),8)]))
    story.append(it); story.append(Spacer(1,4*mm))
    m3=inv.get('Volume m3', vtot(inv.get('Product','38x114x3.6m'), inv.get('Pieces',0)))
    price=inv.get('Price/piece R', inv.get('Price',0))
    total=inv.get('Total R', inv.get('Total',0))
    header=[Paragraph("<b>Product</b>",cell_h),Paragraph("<b>Grade</b>",cell_h),Paragraph("<b>Qty (Pcs)</b>",cell_h),Paragraph("<b>Volume (m3)</b>",cell_h),Paragraph("<b>Price Each</b>",cell_h),Paragraph("<b>Total</b>",cell_h)]
    row=[Paragraph(inv.get('Product',''),cell),Paragraph(inv.get('Grade','S5'),cell_c),Paragraph(str(inv.get('Pieces',0)),cell_c),Paragraph(f"{m3:.2f} m3",cell_c),Paragraph(f"R {float(price):,.2f}",cell_r),Paragraph(f"R {float(total):,.2f}",cell_r)]
    t=Table([header,row],colWidths=[38*mm,22*mm,25*mm,30*mm,30*mm,35*mm])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#3E2723')),('BACKGROUND',(0,1),(-1,-1),colors.white),('BOX',(0,0),(-1,-1),0.8,colors.HexColor('#3E2723')),('INNERGRID',(0,0),(-1,-1),0.4,colors.HexColor('#D7CCC8')),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6)]))
    story.append(t); story.append(Spacer(1,4*mm))
    if doc_type in ["TAX INVOICE","QUOTATION"]:
        sub=inv.get('Subtotal', calc_vat(float(total))[0]); vat=inv.get('VAT', calc_vat(float(total))[1])
        totals=[[Paragraph("Subtotal (Excl VAT)",cell_r),Paragraph(f"R {sub:,.2f}",cell_r)],[Paragraph("VAT (15%)",cell_r),Paragraph(f"R {vat:,.2f}",cell_r)],[Paragraph("<b>TOTAL DUE (Incl VAT)</b>",total_style),Paragraph(f"<b>R {float(total):,.2f}</b>",total_style)]]
        tt=Table(totals,colWidths=[120*mm,60*mm])
        tt.setStyle(TableStyle([('LINEABOVE',(0,2),(-1,2),1.5,colors.HexColor('#3E2723')),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),('BACKGROUND',(0,2),(-1,2),colors.HexColor('#FFF8E1'))]))
        story.append(tt)
    else:
        story.append(Paragraph(f"<b>TOTAL:</b> R {float(total):,.2f} | <b>Volume:</b> {m3:.2f} m3",total_style))
    story.append(Spacer(1,6*mm))
    story.append(Paragraph(f"<b>Bank Details:</b> {BANK_DETAILS}",small))
    story.append(Paragraph(f"<b>Total Volume:</b> {m3:.2f} m3 | <b>Grade Note:</b> S7 = Strong Structural | S5 = Standard | XXXXX = Utility / Non-Structural",small))
    story.append(Spacer(1,4*mm))
    story.append(Paragraph("Thank you for your business! - MillPro SA - From Log To Money",ParagraphStyle('Thanks',parent=small,alignment=TA_CENTER,textColor=colors.HexColor('#FF8F00'),fontSize=11)))
    story.append(Paragraph("MillPro SA 2026 | Generated automatically by MillPro SA",ParagraphStyle('Foot',parent=small,alignment=TA_CENTER,fontSize=8)))
    doc.build(story); buf.seek(0); return buf.getvalue()

def inv_pdf(inv):
    b=beautiful_pdf("TAX INVOICE", inv)
    if b: return b
    p=FPDF(); p.add_page(); p.set_font("Arial","B",20); p.cell(0,12,"MillPro SA - INVOICE",new_x="LMARGIN",new_y="NEXT"); p.set_font("Arial","",11); p.cell(0,8,clean(f"Invoice: {inv['Invoice No']} Date: {inv['Date']} Customer: {inv['Customer']}"),new_x="LMARGIN",new_y="NEXT"); p.cell(0,8,clean(f"Product: {inv['Product']} Grade: {inv.get('Grade','S5')} Pieces: {inv['Pieces']} = {inv['Volume m3']} m3 Price: R{inv['Price/piece R']}"),new_x="LMARGIN",new_y="NEXT"); p.set_font("Arial","B",14); p.cell(0,10,clean(f"TOTAL: R{inv['Total R']} Status: {inv['Status']}"),new_x="LMARGIN",new_y="NEXT"); return bytes(p.output())
def quote_pdf(q):
    b=beautiful_pdf("QUOTATION", q)
    if b: return b
    p=FPDF(); p.add_page(); p.set_font("Arial","B",20); p.cell(0,12,"MillPro SA - QUOTATION",new_x="LMARGIN",new_y="NEXT"); p.set_font("Arial","",11); p.cell(0,8,clean(f"Quote: {q['Quote No']} Date: {q['Date']} Customer: {q['Customer']} Valid: {q['Valid Until']}"),new_x="LMARGIN",new_y="NEXT"); p.cell(0,8,clean(f"Product: {q['Product']} Grade: {q.get('Grade','S5')} Pieces: {q['Pieces']} = {q['Volume m3']} m3 Price: R{q['Price/piece R']}"),new_x="LMARGIN",new_y="NEXT"); p.set_font("Arial","B",14); p.cell(0,10,clean(f"TOTAL: R{q['Total R']}"),new_x="LMARGIN",new_y="NEXT"); return bytes(p.output())
def desp_pdf(d):
    b=beautiful_pdf("DESPATCH NOTE", d)
    if b: return b
    p=FPDF(); p.add_page(); p.set_font("Arial","B",20); p.cell(0,12,"MillPro SA - DESPATCH NOTE",new_x="LMARGIN",new_y="NEXT"); p.set_font("Arial","",11); p.cell(0,8,clean(f"Despatch: {d['Despatch No']} Date: {d['Date']} Customer: {d['Customer']}"),new_x="LMARGIN",new_y="NEXT"); p.cell(0,8,clean(f"Product: {d['Product']} Grade: {d.get('Grade','S5')} Pieces: {d['Pieces']} = {d['Volume m3']} m3 Truck: {d['Truck Reg']} Driver: {d['Driver']}"),new_x="LMARGIN",new_y="NEXT"); p.set_font("Arial","B",14); p.cell(0,10,clean(f"Status: {d['Status']}"),new_x="LMARGIN",new_y="NEXT"); return bytes(p.output())

if "user" not in st.session_state: st.session_state.user=None
if "attempts" not in st.session_state: st.session_state.attempts=0
if not st.session_state.user:
    st.markdown("<h1 style='text-align:center'>🪵 MillPro SA</h1>",unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:white'>From Log To Money - Live Wetmill + Despatch + Smart Scheduler</p>",unsafe_allow_html=True)
    _,c,_=st.columns([1,2,1])
    with c:
        L("👤 USERNAME"); u=st.text_input("",label_visibility="collapsed",key="login_u")
        L("🔒 PASSWORD"); pw=st.text_input("",type="password",label_visibility="collapsed",key="login_p")
        if st.session_state.attempts>=5: st.error("Too many tries. Wait.")
        elif st.button("LOGIN",use_container_width=True):
            if check_login(u,pw): st.session_state.user=u; st.session_state.attempts=0; st.rerun()
            else: st.session_state.attempts+=1; st.error("Wrong login!")
    st.stop()
user=st.session_state.user; role,dept=USERS[user]
c1,c2=st.columns([4,1])
with c1: st.markdown(f"### 🪵 MillPro SA | {role} - {user}")
with c2:
    if st.button("Logout"): st.session_state.user=None; st.rerun()

if "customers" not in st.session_state: st.session_state.customers=["Mkhuhlu Hardware","Sabie Builders","Walk-in","Bushbuckridge Builder","Graskop Builders","Nelspruit Timber World","Hazyview Hardware","White River Builders","Lydenburg Lumber","Mkhondo Builders","Sabie Hardware","Thulamahashe Builders"]
if "products" not in st.session_state: st.session_state.products=[
    {"Product":"38x114x3.6m","Grade":"S7","Timber":"Pine","Stock (pieces)":400,"Price per piece R":95,"Status":"In Stock"},
    {"Product":"38x114x3.6m","Grade":"S5","Timber":"Pine","Stock (pieces)":840,"Price per piece R":85,"Status":"In Stock"},
    {"Product":"38x114x3.6m","Grade":"XXXXX","Timber":"Pine","Stock (pieces)":300,"Price per piece R":45,"Status":"In Stock"},
    {"Product":"38x114x6.0m","Grade":"S7","Timber":"Pine","Stock (pieces)":150,"Price per piece R":165,"Status":"In Stock"},
    {"Product":"38x114x6.0m","Grade":"S5","Timber":"Pine","Stock (pieces)":170,"Price per piece R":145,"Status":"In Stock"},
    {"Product":"38x114x6.0m","Grade":"XXXXX","Timber":"Pine","Stock (pieces)":100,"Price per piece R":80,"Status":"In Stock"},
    {"Product":"50x76x3.6m","Grade":"S7","Timber":"Pine","Stock (pieces)":300,"Price per piece R":75,"Status":"In Stock"},
    {"Product":"50x76x3.6m","Grade":"S5","Timber":"Pine","Stock (pieces)":560,"Price per piece R":65,"Status":"In Stock"},
    {"Product":"50x76x3.6m","Grade":"XXXXX","Timber":"Pine","Stock (pieces)":200,"Price per piece R":35,"Status":"In Stock"},
    {"Product":"50x152x6.0m","Grade":"S7","Timber":"Pine","Stock (pieces)":50,"Price per piece R":210,"Status":"Low"},
    {"Product":"50x152x6.0m","Grade":"S5","Timber":"Pine","Stock (pieces)":45,"Price per piece R":185,"Status":"Low"},
    {"Product":"50x152x6.0m","Grade":"XXXXX","Timber":"Pine","Stock (pieces)":60,"Price per piece R":105,"Status":"Low"},
    {"Product":"76x76x3.0m","Grade":"S5","Timber":"Gum","Stock (pieces)":210,"Price per piece R":120,"Status":"In Stock"},
    {"Product":"76x76x3.0m","Grade":"XXXXX","Timber":"Gum","Stock (pieces)":80,"Price per piece R":60,"Status":"Low"},
    {"Product":"38x152x3.6m","Grade":"S7","Timber":"Pine","Stock (pieces)":200,"Price per piece R":110,"Status":"In Stock"},
    {"Product":"38x152x3.6m","Grade":"S5","Timber":"Pine","Stock (pieces)":280,"Price per piece R":95,"Status":"In Stock"},
    {"Product":"38x152x3.6m","Grade":"XXXXX","Timber":"Pine","Stock (pieces)":150,"Price per piece R":55,"Status":"In Stock"},
    {"Product":"25x100x3.6m","Grade":"S5","Timber":"Pine","Stock (pieces)":640,"Price per piece R":48,"Status":"In Stock"},
    {"Product":"100x100x3.0m","Grade":"S5","Timber":"Gum","Stock (pieces)":60,"Price per piece R":155,"Status":"Low"},
]
if "machines" not in st.session_state: st.session_state.machines=[{"Machine":"Band Saw 1","Code":"BS-01","Status":"Good","Last Service":"2026-08-01","Next Due":"2026-09-01","Cost":850},{"Machine":"Band Saw 2","Code":"BS-02","Status":"Blade Dull","Last Service":"2026-07-20","Next Due":"2026-08-10","Cost":850},{"Machine":"Band Saw 3","Code":"BS-03","Status":"Good","Last Service":"2026-08-05","Next Due":"2026-09-05","Cost":850},{"Machine":"Edger","Code":"EDG-01","Status":"Good","Last Service":"2026-08-03","Next Due":"2026-09-03","Cost":400},{"Machine":"Planer","Code":"PLN-01","Status":"Broken","Last Service":"2026-07-15","Next Due":"2026-08-01","Cost":2400},{"Machine":"Kiln 1","Code":"KLN-01","Status":"Drying","Last Service":"2026-07-25","Next Due":"2026-08-25","Cost":0},{"Machine":"Kiln 2","Code":"KLN-02","Status":"Drying","Last Service":"2026-07-25","Next Due":"2026-08-25","Cost":0},{"Machine":"Forklift","Code":"FLT-01","Status":"Good","Last Service":"2026-07-28","Next Due":"2026-08-28","Cost":1200}]
if "kiln_logs" not in st.session_state: st.session_state.kiln_logs=[{"id":1,"Date In":"2026-08-04","Kiln":"KLN-01 - Kiln 1","Product":"38x114x3.6m","Grade":"S5","Pieces In":800,"Vol In":12.48,"Temp":"65C","Days":5,"Date Out":"2026-08-09","Pieces Out":790,"Vol Out":12.32,"Moisture":"12% - Dry","Status":"Done - Out","Description":"800 in, 790 out, 10 cracked","Created By":"Drymill Manager"}]
if "kiln_rec" not in st.session_state: st.session_state.kiln_rec=[{"id":1,"Date":"2026-08-09","Kiln":"KLN-01 - Kiln 1","Product":"38x114x3.6m","Grade":"S5","Green Vol m3":13.30,"Dry Vol m3":12.32,"Recovery %":92.6,"Loss m3":0.98,"Description":"Good drying","Created By":"Drymill Manager"}]
if "jobcards" not in st.session_state: st.session_state.jobcards=[{"id":1,"Date":"2026-08-06","Requested By":"Foreman","Machine":"BS-02 - Band Saw 2","Priority":"High","Title":"Blade dull, cutting crooked","Description":"Blade dull, planks crooked","Status":"OPEN - NEEDS ATTENTION","Assigned To":"Maintenance Manager","Done Date":""}]
if "maint_logs" not in st.session_state: st.session_state.maint_logs=[{"Date":"2026-08-01","Machine":"BS-01 - Band Saw 1","What Was Done":"Changed blade","Description":"Blade dull, changed","Cost R":850,"Logged By":"Maintenance Manager","Status After":"Good"}]
if "maint_due" not in st.session_state: st.session_state.maint_due=[{"Date":"2026-08-01","Machine":"BS-02 - Band Saw 2","Task":"Change blade + bearings","Due Date":"2026-08-10","Description":"Blade due, bearings noisy","Status":"OVERDUE","Created By":"Foreman"}]
if "schedule" not in st.session_state: st.session_state.schedule=[{"Date":str(date.today()),"Worker":"Sipho","Shift":"Morning 06:00-14:00","Machine":"BS-01 - Band Saw 1","Task":"Cut 38x114 for Mkhuhlu","Target Vol m3":6.24,"Description":"Cut Pine for Mkhuhlu - 400 planks"}]
if "yard_logs" not in st.session_state: st.session_state.yard_logs=[{"Date":"2026-08-05","Product":"38x114x3.6m","Grade":"S5","Counted Pieces":1240,"Volume m3":19.34,"Sold Pieces":50,"Sold Vol m3":0.78,"Description":"Back Yard - Dry Planks","Collected By":"Log Yard Collector"}]
if "sales_logs" not in st.session_state: st.session_state.sales_logs=[{"Date":"2026-08-05","Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Grade":"S5","Pieces":200,"Volume m3":3.12,"Price/piece R":85,"Subtotal":14782.61,"VAT":2217.39,"Total R":17000,"Payment":"Credit - Owes","Sold By":"Sales Manager"}]
if "invoices" not in st.session_state: st.session_state.invoices=[{"Invoice No":"INV-001","Date":"2026-08-05","Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Grade":"S5","Pieces":200,"Volume m3":3.12,"Price/piece R":85,"Subtotal":14782.61,"VAT":2217.39,"Total R":17000,"Payment":"Credit - Owes","Status":"Unpaid - Owes","Created By":"Sales Manager"}]
if "quotes" not in st.session_state: st.session_state.quotes=[{"Quote No":"QT-001","Date":"2026-08-06","Customer":"Graskop Builders","Product":"38x114x3.6m","Grade":"S5","Pieces":100,"Volume m3":1.56,"Price/piece R":88,"Subtotal":7652.17,"VAT":1147.83,"Total R":8800,"Valid Until":"2026-08-20","Status":"Sent - Waiting","Notes":"Delivery to Graskop","Created By":"Sales Manager"}]
if "orders" not in st.session_state: st.session_state.orders=[{"id":1,"Date":"2026-08-08","Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Grade":"S5","Pieces":400,"Volume m3":6.24,"Due Date":str(date.today()+timedelta(days=2)),"Priority":"URGENT - Due in 2 days!","Status":"Waiting - Not Cut Yet","Created By":"Sales Manager"}]
if "log_intake" not in st.session_state: st.session_state.log_intake=[{"Date":"2026-08-06","Supplier":"Sabie Timber","Species":"Pine","No. Logs":25,"Length m":6.0,"Avg Diameter cm":32,"Vol per Log m3":0.4825,"Total Vol m3":12.06,"Description":"Truck arrived","Collected By":"Log Yard Collector"}]
if "wetmill_logs" not in st.session_state: st.session_state.wetmill_logs=[{"Date":"2026-08-06","Supplier":"Sabie Timber","Species":"Pine","Logs Cut":20,"Log Vol m3":9.65,"Machine":"BS-01 - Band Saw 1","Product":"38x114x3.6m","Grade":"S5","Green Pieces Out":420,"Green Vol m3":6.55,"Recovery %":67.9,"To Kiln":"Yes - To Kiln 1","Description":"Cut 20 logs, 420 planks","Cut By":"Wetmill Manager"}]
if "fj_logs" not in st.session_state: st.session_state.fj_logs=[]
if "planer_logs" not in st.session_state: st.session_state.planer_logs=[]
if "stack_logs" not in st.session_state: st.session_state.stack_logs=[]
if "sawdust" not in st.session_state: st.session_state.sawdust=[]
if "despatch_logs" not in st.session_state: st.session_state.despatch_logs=[{"Despatch No":"DSP-001","Date":"2026-08-07","Customer":"Mkhuhlu Hardware","Order No":"Order #1","Product":"38x114x3.6m","Grade":"S5","Pieces":200,"Volume m3":3.12,"Total R":17000,"Truck Reg":"JXY 123 MP","Driver":"Thabo Mokoena","Driver Phone":"082 123 4567","Loaded By":"Foreman","Status":"Delivered - Signed","Notes":"Customer signed, happy","Created By":"Sales Manager"}]
if "inv_c" not in st.session_state: st.session_state.inv_c=3
if "qt_c" not in st.session_state: st.session_state.qt_c=3
if "jc_c" not in st.session_state: st.session_state.jc_c=3
if "kiln_c" not in st.session_state: st.session_state.kiln_c=4
if "rec_c" not in st.session_state: st.session_state.rec_c=2
if "ord_c" not in st.session_state: st.session_state.ord_c=4
if "dsp_c" not in st.session_state: st.session_state.dsp_c=3

def can(a): return dept=="ALL" or dept in a
def prod_vol():
    o=[]
    for p in st.session_state.products:
        vp=vpp(p["Product"]); o.append({"Product":p["Product"],"Grade":p.get("Grade","S5"),"Timber":p["Timber"],"Pieces":p["Stock (pieces)"],"Volume m3":round(p["Stock (pieces)"]*vp,2),"Price/piece R":p["Price per piece R"],"Price/m3 R":round(p["Price per piece R"]/vp,0) if vp else 0,"Status":p["Status"]})
    return o
def mach_opts(): return [f"{m['Code']} - {m['Machine']}" for m in st.session_state.machines]
def kiln_opts():
    k=[f"{m['Code']} - {m['Machine']}" for m in st.session_state.machines if "kiln" in m["Machine"].lower() or "KLN" in m["Code"]]
    return (k if k else ["KLN-01 - Kiln 1","KLN-02 - Kiln 2"])+["TYPE NEW KILN..."]
def size_input(label,key,default="38x114x3.6m"):
    L(f"{label} - TYPE ANY SIZE! NO LIMIT!")
    ex=sorted(list(set(p["Product"] for p in st.session_state.products)))
    ch=st.selectbox("",ex+["TYPE NEW SIZE..."],label_visibility="collapsed",key=key+"_ch")
    if ch=="TYPE NEW SIZE...":
        v=st.text_input("",value=default,label_visibility="collapsed",key=key+"_new",placeholder="Type ANY size...")
        return v.strip() or default
    return ch
def grade_input(key):
    L("🏷️ GRADE - S7 / S5 / XXXXX")
    return st.selectbox("",GRADES,label_visibility="collapsed",key=key)
def price_of(pn, grade="S5"):
    for p in st.session_state.products:
        if p["Product"]==pn and p.get("Grade")==grade: return p["Price per piece R"]
    for p in st.session_state.products:
        if p["Product"]==pn: return p["Price per piece R"]
    return 85
def stock_of(pn, grade="S5"):
    for p in st.session_state.products:
        if p["Product"]==pn and p.get("Grade")==grade: return p["Stock (pieces)"]
    return sum(p["Stock (pieces)"] for p in st.session_state.products if p["Product"]==pn)
def kiln_in_of(pn):
    tot=0
    for k in st.session_state.kiln_logs:
        if k["Product"]==pn and ("In Kiln" in k["Status"] or "Drying" in k["Status"]): tot+=k["Pieces In"]
    return tot
def edit_del(lst,prefix,fields):
    if not lst: st.info("No records yet."); return
    L("✏️ EDIT / 🗑️ DELETE - All Data Can Be Edited!")
    ix=st.number_input("",min_value=0,max_value=len(lst)-1,value=0,label_visibility="collapsed",key=f"{prefix}_ix")
    cur=lst[ix]; st.info(f"Row {ix}: {str(cur)[:200]}")
    vals={}; cols=st.columns(2)
    for i,(lab,f,typ) in enumerate(fields):
        with cols[i%2]:
            L(f"{lab} - Was: {cur.get(f,'')}")
            if typ=="number":
                try: dv=float(cur.get(f,0))
                except: dv=0
                vals[f]=st.number_input("",value=dv,label_visibility="collapsed",key=f"{prefix}_{f}_{ix}")
            else: vals[f]=st.text_input("",value=str(cur.get(f,'')),label_visibility="collapsed",key=f"{prefix}_{f}_{ix}")
    a,b=st.columns(2)
    with a:
        if st.button("✅ SAVE EDIT",key=f"{prefix}_save"):
            for f,v in vals.items(): lst[ix][f]=v
            st.success("Edited!"); st.rerun()
    with b:
        if st.button("🗑️ DELETE THIS ROW",key=f"{prefix}_del"): lst.pop(ix); st.success("Deleted!"); st.rerun()

tabs=[]
if can(["ALL"]): tabs.append("👑 Admin")
if can(["ALL","SALES","FOREMAN","ASSISTANT","WETMILL","DRYMILL"]): tabs.append("🧠 Smart Scheduler")
if can(["ALL","WETMILL","ASSISTANT","FOREMAN"]): tabs.append("🪵 Wetmill - LIVE")
if can(["ALL","DRYMILL","ASSISTANT","FOREMAN"]): tabs.append("🔥 Drymill + Foreman")
if can(["ALL","DRYMILL","ASSISTANT","DATA","FOREMAN","SALES"]): tabs.append("📦 Stock")
if can(["ALL","SALES"]): tabs.append("💰 Sales")
if can(["ALL","SALES"]): tabs.append("🧾 Invoices")
if can(["ALL","SALES"]): tabs.append("📋 Quotations")
if can(["ALL","SALES"]): tabs.append("👥 Customers")
if can(["ALL","SALES","FOREMAN","ASSISTANT","DRYMILL"]): tabs.append("🚚 Despatch")
if can(["ALL","ASSISTANT","FOREMAN","MAINTENANCE"]): tabs.append("🔧 Maintenance")
if can(["ALL","FOREMAN","MAINTENANCE","ASSISTANT","DRYMILL","WETMILL"]): tabs.append("🛠️ Jobcards")
if can(["ALL","FOREMAN"]): tabs.append("👷 Foreman - Today")
if can(["ALL","FOREMAN","ASSISTANT","WETMILL","DRYMILL"]): tabs.append("🏭 Production")
if can(["ALL","DATA"]): tabs.append("🪵 Log Yard")
sel=st.tabs(tabs); ix=0

if "👑 Admin" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("👑 Admin - Logins + Security"); st.warning("Passwords in Secrets, NOT in code. VAT 15% - Prices are VAT INCLUSIVE. Grades: S7 / S5 / XXXXX")
        st.dataframe(pd.DataFrame([{"Role":"Mill Manager","Username":"millmanager","Sees":"EVERYTHING"},{"Role":"Wetmill Manager","Username":"wetmill","Sees":"Wetmill LIVE + Smart Scheduler + Jobcards + Production"},{"Role":"Drymill Manager","Username":"drymill","Sees":"Drymill + Stock + Smart Scheduler + Despatch + Jobcards + Production"},{"Role":"Assistant Manager","Username":"assistant","Sees":"Smart Scheduler + Wetmill + Drymill + Stock + Despatch + Maintenance + Jobcards + Production"},{"Role":"Foreman","Username":"foreman","Sees":"Smart Scheduler + Wetmill + Drymill + Stock + Despatch + Maintenance + Jobcards + Foreman Today + Production"},{"Role":"Maintenance Manager","Username":"maintenance","Sees":"Maintenance + Jobcards ONLY"},{"Role":"Log Yard Collector","Username":"yard","Sees":"Log Yard ONLY"},{"Role":"Sales Manager","Username":"sales","Sees":"Smart Scheduler + Stock + Sales + Invoices + Quotations + Customers + Despatch"}]),use_container_width=True)
        st.info("DATA FLOW: Log Yard -> Wetmill (LIVE) -> Kiln -> Drymill -> Stock (By Grade) -> Despatch -> Customer | VAT 15% on all invoices")

if "🧠 Smart Scheduler" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🧠 SMART SCHEDULER - Demand vs Supply - Cut What Customers Want!")
        st.info("DEMAND = Orders + Quotes Waiting | SUPPLY = Stock + In Kiln | SHORTAGE = What We Must Cut!")
        demand={}
        for o in st.session_state.orders:
            if "Waiting" in o["Status"] or "Kiln" in o["Status"]: demand[o["Product"]]=demand.get(o["Product"],0)+o["Pieces"]
        for q in st.session_state.quotes:
            if "Waiting" in q["Status"] or "Sent" in q["Status"]: demand[q["Product"]]=demand.get(q["Product"],0)+q["Pieces"]
        total_demand_pieces=sum(demand.values()); total_demand_vol=sum(vtot(p,n) for p,n in demand.items())
        total_stock_pieces=sum(p["Stock (pieces)"] for p in st.session_state.products); total_stock_vol=sum(vtot(p["Product"],p["Stock (pieces)"]) for p in st.session_state.products)
        total_kiln_pieces=sum(k["Pieces In"] for k in st.session_state.kiln_logs if "In Kiln" in k["Status"] or "Drying" in k["Status"])
        total_logs_vol=sum(x["Total Vol m3"] for x in st.session_state.log_intake)
        a,b,c,d=st.columns(4); a.metric("📦 DEMAND",f"{total_demand_pieces} pieces",f"{total_demand_vol:.2f} m3"); b.metric("📦 SUPPLY - Stock",f"{total_stock_pieces} pieces",f"{total_stock_vol:.2f} m3"); c.metric("🔥 SUPPLY - In Kiln",f"{total_kiln_pieces} pieces","Drying now"); d.metric("🪵 LOGS IN YARD",f"{total_logs_vol:.2f} m3",f"{sum(x['No. Logs'] for x in st.session_state.log_intake)} logs")
        rows=[]
        for prod,dem in demand.items():
            stk=sum(p["Stock (pieces)"] for p in st.session_state.products if p["Product"]==prod); kiln=kiln_in_of(prod); supply=stk+kiln; shortage=max(0,dem-supply); surplus=max(0,supply-dem)
            need_green=round(vtot(prod,shortage)/0.92,2) if shortage>0 else 0; need_logs_vol=round(need_green/0.60,2) if shortage>0 else 0; need_logs=round(need_logs_vol/0.50,0) if shortage>0 else 0
            action="🔴 CUT NOW - Shortage!" if shortage>0 else ("🟢 OK - Have Extra" if surplus>100 else "🟡 OK - Just Enough")
            plan=f"Cut {shortage} pieces | Need {need_green} m3 green | Need {need_logs_vol} m3 logs = ~{int(need_logs)} logs" if shortage>0 else f"Have {surplus} extra"
            rows.append({"Size":prod,"Demand Pieces":dem,"Demand m3":vtot(prod,dem),"Stock Pieces":stk,"In Kiln Pieces":kiln,"Total Supply":supply,"SHORTAGE Pieces":shortage,"SHORTAGE m3":vtot(prod,shortage),"Action":action,"Smart Plan":plan})
        if rows: st.dataframe(pd.DataFrame(rows),use_container_width=True)
        else: st.success("No demand - All orders done!")
        st.markdown("### 📋 ALL DEMAND - Customer Orders"); st.dataframe(pd.DataFrame(st.session_state.orders),use_container_width=True)
        st.markdown("### ➕ ADD NEW DEMAND - New Customer Order!")
        with st.form("order_f"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE"); odate=st.date_input("",value=date.today(),label_visibility="collapsed",key="o_date")
            with c2: L("👤 CUSTOMER - Type Any!"); ocust=st.text_input("",placeholder="Type ANY customer...",label_visibility="collapsed",key="o_cust")
            oprod=size_input("🪵 SIZE WANTED","o_prod","38x114x3.6m")
            ograde=grade_input("o_grade")
            d1,d2=st.columns(2)
            with d1: L("🔢 PIECES WANTED?"); opieces=st.number_input("",min_value=1,value=200,label_visibility="collapsed",key="o_pieces")
            with d2: L("📅 DUE DATE"); odue=st.date_input("",value=date.today()+timedelta(days=3),label_visibility="collapsed",key="o_due")
            L("⚠️ PRIORITY"); oprio=st.selectbox("",["URGENT - Due in 2 days!","Medium - Due in 7 days","Low - Due in 14 days"],label_visibility="collapsed",key="o_prio")
            ovol=vtot(oprod,opieces); ostk=stock_of(oprod,ograde); okiln=kiln_in_of(oprod); oshort=max(0,opieces-ostk-okiln)
            if oshort>0: st.error(f"⚠️ SHORTAGE! Want {opieces}, Have Stock {ostk} (Grade {ograde}) + Kiln {okiln} = {ostk+okiln} | Must Cut {oshort} pieces!")
            else: st.success(f"✅ OK! Have enough! Stock {ostk} + Kiln {okiln} = {ostk+okiln} vs Want {opieces}")
            if st.form_submit_button("✅ ADD ORDER - DEMAND!"):
                if ocust:
                    nid=st.session_state.ord_c; st.session_state.ord_c+=1; st.session_state.orders.append({"id":nid,"Date":str(odate),"Customer":ocust,"Product":oprod,"Grade":ograde,"Pieces":opieces,"Volume m3":ovol,"Due Date":str(odue),"Priority":oprio,"Status":"Waiting - Not Cut Yet","Created By":role})
                    if ocust not in st.session_state.customers: st.session_state.customers.append(ocust)
                    st.success("Order Added!"); st.balloons(); st.rerun()
                else: st.error("Type customer!")
        edit_del(st.session_state.orders,"ord",[("🔢 CORRECT Pieces","Pieces","number"),("📅 CORRECT Due Date","Due Date","text"),("✅ CORRECT Status","Status","text")])

if "🪵 Wetmill - LIVE" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🪵 Wetmill - LIVE From Log Yard - Logs To Green Planks!")
        logs_in_n=sum(x["No. Logs"] for x in st.session_state.log_intake); logs_in_v=sum(x["Total Vol m3"] for x in st.session_state.log_intake)
        logs_cut_n=sum(x["Logs Cut"] for x in st.session_state.wetmill_logs); logs_cut_v=sum(x["Log Vol m3"] for x in st.session_state.wetmill_logs)
        green_p=sum(x["Green Pieces Out"] for x in st.session_state.wetmill_logs); green_v=sum(x["Green Vol m3"] for x in st.session_state.wetmill_logs)
        logs_left_n=max(0,logs_in_n-logs_cut_n); logs_left_v=round(max(0,logs_in_v-logs_cut_v),2)
        a,b,c,d=st.columns(4); a.metric("🪵 Logs In - LIVE",f"{logs_in_n} Logs",f"{logs_in_v:.2f} m3"); b.metric("🪚 Logs Cut",f"{logs_cut_n} Logs",f"{logs_cut_v:.2f} m3"); c.metric("🌿 Green Planks",f"{green_p} pieces",f"{green_v:.2f} m3"); d.metric("🪵 Logs LEFT",f"{logs_left_n} Logs",f"{logs_left_v:.2f} m3")
        st.markdown("### 📦 Logs In - LIVE From Log Yard"); st.dataframe(pd.DataFrame(st.session_state.log_intake),use_container_width=True)
        st.markdown("### 🪚 What Wetmill Cut"); st.dataframe(pd.DataFrame(st.session_state.wetmill_logs),use_container_width=True)
        st.markdown("### ➕ RECORD CUTTING - Cut Logs -> Green Planks!")
        with st.form("wet_f"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE"); wdate=st.date_input("",value=date.today(),label_visibility="collapsed",key="w_date")
            with c2:
                L("🚚 WHICH LOGS?"); wsup_opts=[f"{x['Supplier']} - {x['Species']} - {x['No. Logs']} logs - {x['Total Vol m3']} m3 - {x['Date']}" for x in st.session_state.log_intake]
                wsup_pick=st.selectbox("",wsup_opts,label_visibility="collapsed",key="w_sup_pick") if wsup_opts else "Unknown"
                wsup=wsup_pick.split(" - ")[0] if wsup_opts else "Unknown"; wspecies=wsup_pick.split(" - ")[1] if wsup_opts and " - " in wsup_pick else "Pine"
            d1,d2=st.columns(2)
            with d1: L("🪚 HOW MANY LOGS DID YOU CUT?"); wlogs=st.number_input("",min_value=1,value=20,label_visibility="collapsed",key="w_logs")
            with d2: L("🔧 WHICH SAW?"); wmach=st.selectbox("",mach_opts(),label_visibility="collapsed",key="w_mach")
            wprod=size_input("🪵 WHAT SIZE DID YOU CUT?","w_prod","38x114x3.6m")
            wgrade=grade_input("w_grade")
            e1,e2=st.columns(2)
            with e1: L("🌿 GREEN PIECES OUT?"); wpieces=st.number_input("",min_value=0,value=420,label_visibility="collapsed",key="w_pieces")
            with e2: L("📦 TO KILN?"); wkiln=st.selectbox("",["Yes - To Kiln 1","Yes - To Kiln 2","No - Stack In Yard"],label_visibility="collapsed",key="w_kiln")
            avg_log_vol=round(logs_in_v/logs_in_n,4) if logs_in_n>0 else 0.5
            wlog_vol=round(wlogs*avg_log_vol,2); wgreen_vol=vtot(wprod,wpieces); wrec=round(wgreen_vol/wlog_vol*100,1) if wlog_vol>0 else 0
            st.success(f"You cut {wlogs} logs = {wlog_vol} m3 -> Got {wpieces} green planks Grade {wgrade} = {wgreen_vol:.2f} m3 | Recovery {wrec}%")
            L("🗣️ DESCRIPTION"); wdesc=st.text_area("",label_visibility="collapsed",key="w_desc",placeholder="e.g Cut 20 logs, 5 cracked...")
            if st.form_submit_button("✅ SAVE CUTTING!"):
                if wdesc:
                    st.session_state.wetmill_logs.append({"Date":str(wdate),"Supplier":wsup,"Species":wspecies,"Logs Cut":wlogs,"Log Vol m3":wlog_vol,"Machine":wmach,"Product":wprod,"Grade":wgrade,"Green Pieces Out":wpieces,"Green Vol m3":wgreen_vol,"Recovery %":wrec,"To Kiln":wkiln,"Description":wdesc,"Cut By":role}); st.success("Saved!"); st.balloons(); st.rerun()
                else: st.error("Write description!")
        edit_del(st.session_state.wetmill_logs,"wet",[("🪚 CORRECT Logs Cut","Logs Cut","number"),("🌿 CORRECT Green Pieces","Green Pieces Out","number"),("🗣️ CORRECT Description","Description","text")])
        st.download_button("📄 Download Wetmill PDF",data=pdf("Wetmill LIVE",[f"{x['Date']} | {x['Supplier']} | Cut {x['Logs Cut']} logs = {x['Log Vol m3']} m3 -> {x['Green Pieces Out']} green Grade {x.get('Grade','S5')} = {x['Green Vol m3']} m3 | {x['Recovery %']}% | {x['Description']}" for x in st.session_state.wetmill_logs]),file_name="wetmill.pdf",mime="application/pdf",key="pdf_wet")

if "🔥 Drymill + Foreman" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🔥 Drymill + Foreman - Kiln + Recovery + Yard + Planer")
        sub=st.tabs(["🔥 Kiln","♻️ Kiln Recovery","📝 Yard Counts","🤞 Fingerjoint","✨ Planer","📦 Stacks","🟤 Sawdust"])
        with sub[0]:
            st.markdown("### 🔥 KILN - Record EVERY Load!")
            with st.form("kiln_form"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE IN"); k_in=st.date_input("",value=date.today(),label_visibility="collapsed",key="k_in")
                with c2: L("🔥 WHICH KILN?"); kc=st.selectbox("",kiln_opts(),label_visibility="collapsed",key="k_ch"); kk=st.text_input("",placeholder="e.g KLN-03",label_visibility="collapsed",key="k_new") if kc=="TYPE NEW KILN..." else kc
                kp=size_input("🪵 SIZE IN KILN","k_prod","38x114x3.6m"); kgrade=grade_input("k_grade")
                d1,d2=st.columns(2)
                with d1: L("🔢 PIECES IN"); kpi=st.number_input("",min_value=0,value=800,label_visibility="collapsed",key="k_pi")
                with d2: L("🌡️ TEMP"); ktemp=st.text_input("",value="65C",label_visibility="collapsed",key="k_temp")
                e1,e2=st.columns(2)
                with e1: L("📅 DAYS"); kdays=st.number_input("",min_value=0,value=5,label_visibility="collapsed",key="k_days")
                with e2: L("📅 DATE OUT"); k_out=st.date_input("",value=date.today(),label_visibility="collapsed",key="k_out")
                f1,f2=st.columns(2)
                with f1: L("🔢 PIECES OUT (0 if still in kiln)"); kpo=st.number_input("",min_value=0,value=790,label_visibility="collapsed",key="k_po")
                with f2: L("💧 MOISTURE"); kmo=st.selectbox("",["12% - Dry & Ready","15% - Almost Dry","20% - Still Wet","25% - Very Wet","Not Checked Yet"],label_visibility="collapsed",key="k_mo")
                L("✅ STATUS"); kst=st.selectbox("",["🔥 In Kiln - Still Drying","✅ Done - Out of Kiln","⏰ Loaded - Waiting"],label_visibility="collapsed",key="k_st")
                kvi=vtot(kp,kpi); kvo=vtot(kp,kpo); st.success(f"IN {kpi} = {kvi:.2f} m3 -> OUT {kpo} = {kvo:.2f} m3 | Grade {kgrade}")
                L("🗣️ DESCRIPTION"); kdesc=st.text_area("",label_visibility="collapsed",key="k_desc")
                if st.form_submit_button("✅ SAVE KILN LOAD!"):
                    if kdesc and kk:
                        nid=st.session_state.kiln_c; st.session_state.kiln_c+=1; st.session_state.kiln_logs.append({"id":nid,"Date In":str(k_in),"Kiln":kk,"Product":kp,"Grade":kgrade,"Pieces In":kpi,"Vol In":kvi,"Temp":ktemp,"Days":kdays,"Date Out":str(k_out),"Pieces Out":kpo,"Vol Out":kvo,"Moisture":kmo,"Status":kst,"Description":kdesc,"Created By":role}); st.success("Saved Kiln!"); st.balloons(); st.rerun()
                    else: st.error("Fill Kiln + Description!")
            st.dataframe(pd.DataFrame(st.session_state.kiln_logs),use_container_width=True)
            edit_del(st.session_state.kiln_logs,"kiln",[("🔢 CORRECT Pieces In","Pieces In","number"),("🔢 CORRECT Pieces Out","Pieces Out","number"),("🗣️ CORRECT Description","Description","text")])
        with sub[1]:
            st.markdown("### ♻️ KILN RECOVERY")
            with st.form("rec_form"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); rdate=st.date_input("",value=date.today(),label_visibility="collapsed",key="r_date")
                with c2: L("🔥 WHICH KILN?"); rkc=st.selectbox("",kiln_opts(),label_visibility="collapsed",key="r_kc"); rk=st.text_input("",placeholder="e.g KLN-01",label_visibility="collapsed",key="r_knew") if rkc=="TYPE NEW KILN..." else rkc
                rp=size_input("🪵 SIZE","r_prod","38x114x3.6m"); rgrade=grade_input("r_grade")
                d1,d2=st.columns(2)
                with d1: L("🌿 GREEN VOL IN"); rg=st.number_input("",min_value=0.0,value=13.30,step=0.1,label_visibility="collapsed",key="r_green")
                with d2: L("☀️ DRY VOL OUT"); rd=st.number_input("",min_value=0.0,value=12.32,step=0.1,label_visibility="collapsed",key="r_dry")
                rpct=round(rd/rg*100,1) if rg>0 else 0; rloss=round(rg-rd,2); st.success(f"Recovery: {rg} -> {rd} = {rpct}% | Loss {rloss} m3 | Grade {rgrade}")
                L("🗣️ DESCRIPTION"); rdesc=st.text_area("",label_visibility="collapsed",key="r_desc")
                if st.form_submit_button("✅ SAVE RECOVERY!"):
                    if rdesc:
                        nid=st.session_state.rec_c; st.session_state.rec_c+=1; st.session_state.kiln_rec.append({"id":nid,"Date":str(rdate),"Kiln":rk,"Product":rp,"Grade":rgrade,"Green Vol m3":rg,"Dry Vol m3":rd,"Recovery %":rpct,"Loss m3":rloss,"Description":rdesc,"Created By":role}); st.success("Saved!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.kiln_rec),use_container_width=True)
        with sub[2]:
            st.markdown("### 📝 Yard Counts")
            with st.form("yard_f"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); ydate=st.date_input("",value=date.today(),label_visibility="collapsed",key="y_date")
                with c2: yprod=size_input("🪵 SIZE COUNTED","y_prod","38x114x3.6m")
                ygrade=grade_input("y_grade")
                d1,d2=st.columns(2)
                with d1: L("🔢 PIECES COUNTED?"); ycnt=st.number_input("",min_value=0,value=0,label_visibility="collapsed",key="y_cnt")
                with d2: L("🚚 PIECES SOLD TODAY?"); ysold=st.number_input("",min_value=0,value=0,label_visibility="collapsed",key="y_sold")
                ycv=vtot(yprod,ycnt); ysv=vtot(yprod,ysold); st.success(f"{ycnt} = {ycv:.2f} m3 | Sold {ysold} = {ysv:.2f} m3 | Grade {ygrade}")
                L("🗣️ WHAT YOU SAW"); ydesc=st.text_area("",label_visibility="collapsed",key="y_desc")
                if st.form_submit_button("✅ SAVE YARD COUNT!"):
                    if ydesc: st.session_state.yard_logs.append({"Date":str(ydate),"Product":yprod,"Grade":ygrade,"Counted Pieces":ycnt,"Volume m3":ycv,"Sold Pieces":ysold,"Sold Vol m3":ysv,"Description":ydesc,"Collected By":role}); st.success("Saved!"); st.balloons(); st.rerun()
                    else: st.error("Write what you saw!")
            st.dataframe(pd.DataFrame(st.session_state.yard_logs),use_container_width=True)
        with sub[3]:
            st.markdown("### 🤞 Fingerjoint")
            with st.form("fj_f"):
                fjprod=size_input("🪵 SIZE","fj_prod","38x114x3.6m"); fjgrade=grade_input("fj_grade")
                d1,d2=st.columns(2)
                with d1: L("🪓 SHORTS IN"); fjin=st.number_input("",min_value=0,value=120,label_visibility="collapsed",key="fj_in")
                with d2: L("🤞 JOINED OUT"); fjout=st.number_input("",min_value=0,value=80,label_visibility="collapsed",key="fj_out")
                L("🗣️ DESCRIPTION"); fjdesc=st.text_area("",label_visibility="collapsed",key="fj_desc")
                if st.form_submit_button("✅ SAVE FINGERJOINT!"):
                    if fjdesc: st.session_state.fj_logs.append({"Date":str(date.today()),"Product":fjprod,"Grade":fjgrade,"Shorts In Pieces":fjin,"Shorts Vol m3":round(vtot(fjprod,fjin)*0.5,2),"Joined Out Pieces":fjout,"Joined Out Vol m3":vtot(fjprod,fjout),"Description":fjdesc,"Collected By":role}); st.success("Saved!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.fj_logs),use_container_width=True)
        with sub[4]:
            st.markdown("### ✨ Planer")
            with st.form("pl_f"):
                plprod=size_input("🪵 SIZE","pl_prod","38x114x3.6m"); plgrade=grade_input("pl_grade")
                d1,d2=st.columns(2)
                with d1: L("🌿 ROUGH IN"); plin=st.number_input("",min_value=0,value=300,label_visibility="collapsed",key="pl_in")
                with d2: L("✨ PLANED OUT"); plout=st.number_input("",min_value=0,value=290,label_visibility="collapsed",key="pl_out")
                L("❌ REJECTED"); plrej=st.number_input("",min_value=0,value=10,label_visibility="collapsed",key="pl_rej")
                L("🗣️ DESCRIPTION"); pldesc=st.text_area("",label_visibility="collapsed",key="pl_desc")
                if st.form_submit_button("✅ SAVE PLANER!"):
                    if pldesc: st.session_state.planer_logs.append({"Date":str(date.today()),"Product":plprod,"Grade":plgrade,"Rough In Pieces":plin,"Rough Vol m3":vtot(plprod,plin),"Planed Out Pieces":plout,"Planed Out Vol m3":vtot(plprod,plout),"Rejected":plrej,"Description":pldesc,"Collected By":role}); st.success("Saved!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.planer_logs),use_container_width=True)
        with sub[5]:
            st.markdown("### 📦 Stacks")
            with st.form("st_f"):
                sprod=size_input("🪵 SIZE","st_prod","38x114x3.6m"); sgrade=grade_input("st_grade")
                d1,d2=st.columns(2)
                with d1: L("📍 LOCATION"); sloc=st.text_input("",placeholder="e.g Back Yard Near Kiln 2",label_visibility="collapsed",key="st_loc")
                with d2: L("📦 HOW MANY STACKS?"); sno=st.number_input("",min_value=1,value=3,label_visibility="collapsed",key="st_no")
                L("🔢 PIECES PER STACK"); sper=st.number_input("",min_value=1,value=400,label_visibility="collapsed",key="st_per"); stot=sno*sper; st.success(f"{sno} x {sper} = {stot} = {vtot(sprod,stot):.2f} m3 | Grade {sgrade}")
                L("🗣️ DESCRIPTION"); sdesc=st.text_area("",label_visibility="collapsed",key="st_desc")
                if st.form_submit_button("✅ SAVE STACKS!"):
                    if sdesc and sloc: st.session_state.stack_logs.append({"Date":str(date.today()),"Product":sprod,"Grade":sgrade,"Location":sloc,"No. Stacks":sno,"Pieces per Stack":sper,"Total Pieces":stot,"Total Vol m3":vtot(sprod,stot),"Description":sdesc,"Collected By":role}); st.success("Saved!"); st.balloons(); st.rerun()
                    else: st.error("Fill Location + Description!")
            st.dataframe(pd.DataFrame(st.session_state.stack_logs),use_container_width=True)
        with sub[6]:
            st.markdown("### 🟤 Sawdust")
            with st.form("sd_f"):
                L("🔧 SOURCE"); sdsrc=st.selectbox("",mach_opts()+["All Saws Together"],label_visibility="collapsed",key="sd_src")
                L("⚖️ HOW MUCH Kg?"); sdamt=st.number_input("",min_value=0.0,value=500.0,step=10.0,label_visibility="collapsed",key="sd_amt")
                L("💰 PRICE R"); sdprice=st.number_input("",min_value=0,value=250,label_visibility="collapsed",key="sd_price")
                L("🗣️ DESCRIPTION"); sddesc=st.text_area("",label_visibility="collapsed",key="sd_desc")
                if st.form_submit_button("✅ SAVE SAWDUST!"):
                    if sddesc: st.session_state.sawdust.append({"Date":str(date.today()),"Source":sdsrc,"Amount Kg":sdamt,"Amount Tons":round(sdamt/1000,3),"Sold / Used For":"Sold","Price R":sdprice,"Description":sddesc,"Collected By":role}); st.success("Saved!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.sawdust),use_container_width=True)

if "📦 Stock" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("📦 Stock - By Size + GRADE (S7 / S5 / XXXXX) - Edit/Delete ALL!")
        df=pd.DataFrame(prod_vol()); st.metric("TOTAL STOCK",f"{round(df['Volume m3'].sum(),2)} m3",f"{int(df['Pieces'].sum())} pieces")
        gf=st.selectbox("Filter by Grade", ["All Grades"]+GRADES)
        dff=df if gf=="All Grades" else df[df["Grade"]==gf]
        st.dataframe(dff,use_container_width=True)
        c1,c2,c3=st.columns(3)
        for i,g in enumerate(GRADES):
            tot=sum(p["Stock (pieces)"] for p in st.session_state.products if p.get("Grade")==g)
            [c1,c2,c3][i].metric(f"Total {g}", f"{tot} pieces")
        st.markdown("### ➕ ADD NEW PRODUCT - WITH GRADE!")
        with st.form("add_prod"):
            c1,c2,c3,c4=st.columns(4)
            with c1: L("🪵 SIZE"); nm=st.text_input("",label_visibility="collapsed",key="add_nm",placeholder="e.g 38x114x3.6m")
            with c2: L("🏷️ GRADE"); ng=st.selectbox("",GRADES,label_visibility="collapsed",key="add_grade")
            with c3: L("🔢 STOCK"); sk=st.number_input("",min_value=0,value=0,label_visibility="collapsed",key="add_sk")
            with c4: L("💰 PRICE R (Incl VAT)"); pr=st.number_input("",min_value=0,value=85,label_visibility="collapsed",key="add_pr")
            if st.form_submit_button("✅ ADD PRODUCT!"):
                if nm:
                    exists=any(p["Product"]==nm and p.get("Grade")==ng for p in st.session_state.products)
                    if exists: st.error(f"Already exists: {nm} - {ng}! Edit below!")
                    else: st.session_state.products.append({"Product":nm,"Grade":ng,"Timber":"Pine","Stock (pieces)":sk,"Price per piece R":pr,"Status":"In Stock" if sk>0 else "Out"}); st.success(f"Added {nm} Grade {ng}!"); st.rerun()
                else: st.error("Write SIZE!")
        if st.session_state.products:
            L("✏️ EDIT / DELETE Product"); pidx=st.number_input("",min_value=0,max_value=len(st.session_state.products)-1,value=0,label_visibility="collapsed",key="prod_ix"); curp=st.session_state.products[pidx]; st.info(f"Editing: {curp['Product']} Grade {curp.get('Grade','S5')}")
            a,b,c,d=st.columns(4)
            with a: L("🪵 Size"); fpn=st.text_input("",value=curp["Product"],label_visibility="collapsed",key="fpn")
            with b: L("🏷️ Grade"); fgr=st.selectbox("",GRADES,index=GRADES.index(curp.get("Grade","S5")),label_visibility="collapsed",key="fgr")
            with c: L("🔢 Stock"); fps=st.number_input("",min_value=0,value=int(curp["Stock (pieces)"]),label_visibility="collapsed",key="fps")
            with d: L("💰 Price Incl VAT"); fpp=st.number_input("",min_value=0,value=int(curp["Price per piece R"]),label_visibility="collapsed",key="fpp")
            x,y=st.columns(2)
            with x:
                if st.button("✅ SAVE EDIT - Product",key="save_prod"): st.session_state.products[pidx].update({"Product":fpn,"Grade":fgr,"Stock (pieces)":fps,"Price per piece R":fpp,"Status":"In Stock" if fps>0 else "Out"}); st.success("Edited!"); st.rerun()
            with y:
                if st.button("🗑️ DELETE PRODUCT",key="del_prod"): st.session_state.products.pop(pidx); st.success("Deleted!"); st.rerun()

if "💰 Sales" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("💰 Sales Manager Dashboard - With GRADE + VAT!")
        dfs=pd.DataFrame(st.session_state.sales_logs); tr=dfs["Total R"].sum() if len(dfs)>0 else 0; tv=round(dfs["Volume m3"].sum(),2) if len(dfs)>0 else 0; ow=dfs[dfs["Payment"].str.contains("Credit|Owes",na=False)]["Total R"].sum() if len(dfs)>0 else 0
        a,b,c,d=st.columns(4); a.metric("Total Sales",f"R{tr}",f"{tv} m3"); b.metric("Owing",f"R{ow}"); c.metric("Customers",f"{len(st.session_state.customers)}"); d.metric("Despatched",f"{len(st.session_state.despatch_logs)} trucks")
        if len(dfs)>0: st.dataframe(dfs,use_container_width=True)
        st.markdown("### ➕ RECORD SALE - MUST PICK GRADE! - Immediate Invoice!")
        with st.form("sale_f"):
            c1,c2,c3=st.columns(3)
            with c1:
                L("👤 CUSTOMER"); cch=st.selectbox("",st.session_state.customers+["TYPE NEW CUSTOMER..."],label_visibility="collapsed",key="sale_cch"); cust=st.text_input("",placeholder="Type new customer...",label_visibility="collapsed",key="sale_cnew") if cch=="TYPE NEW CUSTOMER..." else cch
            with c2: prod=size_input("🪵 SIZE SOLD","sale_prod","38x114x3.6m")
            with c3: L("🏷️ GRADE *"); sgrade=st.selectbox("",GRADES,label_visibility="collapsed",key="sale_grade")
            d1,d2=st.columns(2)
            with d1: L("🔢 QTY"); qty=st.number_input("",min_value=1,value=10,label_visibility="collapsed",key="sale_qty")
            with d2: L("💰 PRICE PER PIECE R (Incl VAT)"); up=st.number_input("",min_value=0,value=int(price_of(prod,sgrade)),label_visibility="collapsed",key="sale_up")
            L("💰 PAYMENT"); pay=st.selectbox("",["Cash","Credit - Owes"],label_visibility="collapsed",key="sale_pay")
            L("📅 DATE"); sdate=st.date_input("",value=date.today(),label_visibility="collapsed",key="sale_date")
            L("🧾 MAKE INVOICE TOO?"); mk=st.selectbox("",["Yes - Make Invoice Too","No - Just Sale"],label_visibility="collapsed",key="sale_mk")
            svol=vtot(prod,qty); stot=qty*up; sub_v,vat_v=calc_vat(stot); st.success(f"{qty} x {prod} Grade {sgrade} = {svol:.2f} m3 | Subtotal Excl VAT R{sub_v:,.2f} + VAT 15% R{vat_v:,.2f} = TOTAL R{stot:,} to {cust}")
            if st.form_submit_button("✅ RECORD SALE!"):
                if cust:
                    if cust not in st.session_state.customers: st.session_state.customers.append(cust)
                    st.session_state.sales_logs.append({"Date":str(sdate),"Customer":cust,"Product":prod,"Grade":sgrade,"Pieces":qty,"Volume m3":svol,"Price/piece R":up,"Subtotal":sub_v,"VAT":vat_v,"Total R":stot,"Payment":pay,"Sold By":role})
                    for p in st.session_state.products:
                        if p["Product"]==prod and p.get("Grade")==sgrade: p["Stock (pieces)"]-=qty
                    if mk=="Yes - Make Invoice Too":
                        ino=f"INV-{st.session_state.inv_c:03d}"; st.session_state.inv_c+=1; st.session_state.invoices.append({"Invoice No":ino,"Date":str(sdate),"Customer":cust,"Product":prod,"Grade":sgrade,"Pieces":qty,"Volume m3":svol,"Price/piece R":up,"Subtotal":sub_v,"VAT":vat_v,"Total R":stot,"Payment":pay,"Status":"Paid" if pay=="Cash" else "Unpaid - Owes","Created By":role}); st.success(f"SALE + INVOICE {ino} SAVED! Download PDF in Invoices tab!")
                    else: st.success("SALE SAVED!")
                    st.balloons(); st.rerun()
                else: st.error("Type customer!")
        if st.session_state.sales_logs: edit_del(st.session_state.sales_logs,"sale",[("🔢 CORRECT Pieces","Pieces","number"),("💰 CORRECT Total R","Total R","number"),("👤 CORRECT Customer","Customer","text")])

if "🧾 Invoices" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🧾 Invoices - With GRADE + VAT + Beautiful PDF!")
        dfi=pd.DataFrame(st.session_state.invoices); ti=dfi["Total R"].sum() if len(dfi)>0 else 0; un=dfi[dfi["Status"].str.contains("Unpaid|Owes",na=False)]["Total R"].sum() if len(dfi)>0 else 0; pd_=dfi[dfi["Status"]=="Paid"]["Total R"].sum() if len(dfi)>0 else 0
        a,b,c,d=st.columns(4); a.metric("Total",f"R{ti}",f"{len(dfi)}"); b.metric("Paid",f"R{pd_}"); c.metric("Unpaid",f"R{un}"); d.metric("Next",f"INV-{st.session_state.inv_c:03d}")
        st.dataframe(dfi,use_container_width=True)
        st.markdown("### ➕ CREATE INVOICE - WITH GRADE + VAT")
        with st.form("inv_f"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE"); idate=st.date_input("",value=date.today(),label_visibility="collapsed",key="inv_date")
            with c2: L("👤 CUSTOMER - Type Any!"); icust=st.text_input("",placeholder="Type ANY customer...",label_visibility="collapsed",key="inv_cust")
            iprod=size_input("🪵 SIZE","inv_prod","38x114x3.6m"); igrade=grade_input("inv_grade")
            d1,d2=st.columns(2)
            with d1: L("🔢 QTY"); iqty=st.number_input("",min_value=1,value=50,label_visibility="collapsed",key="inv_qty")
            with d2: L("💰 PRICE PER PIECE (Incl VAT)"); iup=st.number_input("",min_value=0,value=int(price_of(iprod,igrade)),label_visibility="collapsed",key="inv_up")
            L("💰 PAYMENT"); ipay=st.selectbox("",["Cash","Credit - Owes"],label_visibility="collapsed",key="inv_pay")
            ivol=vtot(iprod,iqty); itot=iqty*iup; isub,ivat=calc_vat(itot); ino_prev=f"INV-{st.session_state.inv_c:03d}"; st.success(f"{ino_prev}: {iqty} x {iprod} Grade {igrade} = {ivol:.2f} m3 | Subtotal R{isub:,.2f} + VAT R{ivat:,.2f} = TOTAL R{itot:,} to {icust}")
            if st.form_submit_button("✅ CREATE INVOICE!"):
                if icust: st.session_state.invoices.append({"Invoice No":ino_prev,"Date":str(idate),"Customer":icust,"Product":iprod,"Grade":igrade,"Pieces":iqty,"Volume m3":ivol,"Price/piece R":iup,"Subtotal":isub,"VAT":ivat,"Total R":itot,"Payment":ipay,"Status":"Paid" if ipay=="Cash" else "Unpaid - Owes","Created By":role}); st.session_state.inv_c+=1; st.success("Invoice created!"); st.balloons(); st.rerun()
                else: st.error("Type customer!")
        if st.session_state.invoices:
            L("Which Invoice To Print?"); iix=st.number_input("",min_value=0,max_value=len(st.session_state.invoices)-1,value=0,label_visibility="collapsed",key="inv_print_ix"); curi=st.session_state.invoices[iix]; st.info(f"{curi['Invoice No']} - {curi['Customer']} - {curi['Product']} Grade {curi.get('Grade','S5')} - R{curi['Total R']} Incl VAT - Subtotal R{curi.get('Subtotal',0):,.2f} + VAT R{curi.get('VAT',0):,.2f}")
            st.download_button("📄 Download This BEAUTIFUL Invoice PDF - With Logo + VAT + m3",data=inv_pdf(curi),file_name=f"{curi['Invoice No']}.pdf",mime="application/pdf",key=f"pdf_inv_{iix}")
            edit_del(st.session_state.invoices,"inv",[("🔢 CORRECT Pieces","Pieces","number"),("💰 CORRECT Total R","Total R","number"),("✅ CORRECT Status","Status","text")])

if "📋 Quotations" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("📋 Quotations - With GRADE + VAT + Beautiful PDF!")
        dfq=pd.DataFrame(st.session_state.quotes); a,b,c=st.columns(3); a.metric("Total Quotes",f"{len(dfq)}",f"R{dfq['Total R'].sum() if len(dfq)>0 else 0}"); b.metric("Waiting",f"{len(dfq[dfq['Status'].str.contains('Waiting|Sent',na=False)]) if len(dfq)>0 else 0}"); c.metric("Next",f"QT-{st.session_state.qt_c:03d}")
        st.dataframe(dfq,use_container_width=True)
        st.markdown("### ➕ CREATE QUOTATION - WITH GRADE + VAT")
        with st.form("qt_f"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE"); qdate=st.date_input("",value=date.today(),label_visibility="collapsed",key="q_date")
            with c2: L("👤 CUSTOMER - Type Any!"); qcust=st.text_input("",placeholder="Type ANY customer...",label_visibility="collapsed",key="q_cust")
            qprod=size_input("🪵 SIZE","q_prod","38x114x3.6m"); qgrade=grade_input("q_grade")
            d1,d2=st.columns(2)
            with d1: L("🔢 QTY"); qqty=st.number_input("",min_value=1,value=100,label_visibility="collapsed",key="q_qty")
            with d2: L("💰 PRICE PER PIECE (Incl VAT)"); qup=st.number_input("",min_value=0,value=int(price_of(qprod,qgrade)),label_visibility="collapsed",key="q_up")
            L("📅 VALID UNTIL"); qvalid=st.date_input("",value=date.today(),label_visibility="collapsed",key="q_valid")
            L("🗣️ NOTES"); qnotes=st.text_area("",label_visibility="collapsed",key="q_notes")
            qvol=vtot(qprod,qqty); qtot=qqty*qup; qsub,qvat=calc_vat(qtot); qno=f"QT-{st.session_state.qt_c:03d}"; st.success(f"{qno}: {qqty} x {qprod} Grade {qgrade} = {qvol:.2f} m3 | Subtotal R{qsub:,.2f} + VAT R{qvat:,.2f} = TOTAL R{qtot:,} to {qcust}")
            if st.form_submit_button("✅ CREATE QUOTATION!"):
                if qcust: st.session_state.quotes.append({"Quote No":qno,"Date":str(qdate),"Customer":qcust,"Product":qprod,"Grade":qgrade,"Pieces":qqty,"Volume m3":qvol,"Price/piece R":qup,"Subtotal":qsub,"VAT":qvat,"Total R":qtot,"Valid Until":str(qvalid),"Status":"Sent - Waiting","Notes":qnotes,"Created By":role}); st.session_state.qt_c+=1; st.success("Quote created!"); st.balloons(); st.rerun()
                else: st.error("Type customer!")
        if st.session_state.quotes:
            L("Which Quote?"); qix=st.number_input("",min_value=0,max_value=len(st.session_state.quotes)-1,value=0,label_visibility="collapsed",key="q_conv_ix"); curq=st.session_state.quotes[qix]; st.info(f"{curq['Quote No']} - {curq['Customer']} - {curq['Product']} Grade {curq.get('Grade','S5')} - R{curq['Total R']}")
            a,b=st.columns(2)
            with a: st.download_button("📄 Download Quote PDF - Beautiful",data=quote_pdf(curq),file_name=f"{curq['Quote No']}.pdf",mime="application/pdf",key=f"pdf_qt_{qix}")
            with b:
                if st.button("✅ CONVERT TO INVOICE + SALE!",key="conv_q"):
                    ino=f"INV-{st.session_state.inv_c:03d}"; st.session_state.inv_c+=1; st.session_state.invoices.append({"Invoice No":ino,"Date":str(date.today()),"Customer":curq["Customer"],"Product":curq["Product"],"Grade":curq.get("Grade","S5"),"Pieces":curq["Pieces"],"Volume m3":curq["Volume m3"],"Price/piece R":curq["Price/piece R"],"Subtotal":curq.get("Subtotal",0),"VAT":curq.get("VAT",0),"Total R":curq["Total R"],"Payment":"Credit - Owes","Status":"Unpaid - Owes","Created By":role}); st.session_state.sales_logs.append({"Date":str(date.today()),"Customer":curq["Customer"],"Product":curq["Product"],"Grade":curq.get("Grade","S5"),"Pieces":curq["Pieces"],"Volume m3":curq["Volume m3"],"Price/piece R":curq["Price/piece R"],"Subtotal":curq.get("Subtotal",0),"VAT":curq.get("VAT",0),"Total R":curq["Total R"],"Payment":"Credit - Owes","Sold By":role}); st.session_state.quotes[qix]["Status"]="Accepted - "+ino; st.success(f"Converted to {ino}!"); st.balloons(); st.rerun()
            edit_del(st.session_state.quotes,"quote",[("🔢 CORRECT Pieces","Pieces","number"),("💰 CORRECT Total R","Total R","number"),("🗣️ CORRECT Notes","Notes","text")])

if "👥 Customers" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("👥 Customers - Who Owes What?")
        dfs2=pd.DataFrame(st.session_state.sales_logs); dfi2=pd.DataFrame(st.session_state.invoices); rows=[]
        for cust in st.session_state.customers:
            stot=dfs2[dfs2["Customer"]==cust]["Total R"].sum() if len(dfs2)>0 else 0; svol=round(dfs2[dfs2["Customer"]==cust]["Volume m3"].sum(),2) if len(dfs2)>0 else 0; owes=dfi2[(dfi2["Customer"]==cust)&(dfi2["Status"].str.contains("Unpaid|Owes",na=False))]["Total R"].sum() if len(dfi2)>0 else 0; rows.append({"Customer":cust,"Total Bought R":stot,"Total Volume m3":svol,"Still Owes R":owes,"Status":"OWES!" if owes>0 else "Paid Up"})
        st.dataframe(pd.DataFrame(rows),use_container_width=True)
        L("👤 NEW CUSTOMER - Type ANY!"); nc2=st.text_input("",label_visibility="collapsed",key="nc2",placeholder="Type ANY customer...")
        if st.button("➕ ADD NEW CUSTOMER",key="add_cust2"):
            if nc2 and nc2 not in st.session_state.customers: st.session_state.customers.append(nc2); st.success(f"Added {nc2}!"); st.rerun()
            elif nc2 in st.session_state.customers: st.warning("Already exists!")
            else: st.error("Type name!")

if "🚚 Despatch" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🚚 Despatch - Trucks Out - With GRADE + Beautiful PDF!")
        st.dataframe(pd.DataFrame(st.session_state.despatch_logs),use_container_width=True)
        st.markdown("### ➕ NEW DESPATCH - Truck Leaving!")
        with st.form("dsp_f"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE"); ddate=st.date_input("",value=date.today(),label_visibility="collapsed",key="dsp_date")
            with c2: L("👤 CUSTOMER"); dcust=st.selectbox("",st.session_state.customers,label_visibility="collapsed",key="dsp_cust")
            dprod=size_input("🪵 SIZE","dsp_prod","38x114x3.6m"); dgrade=grade_input("dsp_grade")
            d1,d2=st.columns(2)
            with d1: L("🔢 PIECES"); dpieces=st.number_input("",min_value=1,value=200,label_visibility="collapsed",key="dsp_pieces")
            with d2: L("🚚 TRUCK REG"); dtruck=st.text_input("",placeholder="e.g JXY 123 MP",label_visibility="collapsed",key="dsp_truck")
            e1,e2=st.columns(2)
            with e1: L("👨 DRIVER"); ddriver=st.text_input("",placeholder="Driver name",label_visibility="collapsed",key="dsp_driver")
            with e2: L("📞 DRIVER PHONE"); dphone=st.text_input("",placeholder="082 ...",label_visibility="collapsed",key="dsp_phone")
            L("🗣️ NOTES"); dnotes=st.text_area("",label_visibility="collapsed",key="dsp_notes")
            dvol=vtot(dprod,dpieces); dtot=dpieces*price_of(dprod,dgrade); st.success(f"{dpieces} x {dprod} Grade {dgrade} = {dvol:.2f} m3 to {dcust} - R{dtot:,} - Truck {dtruck}")
            if st.form_submit_button("✅ CREATE DESPATCH!"):
                if dtruck and ddriver:
                    dno=f"DSP-{st.session_state.dsp_c:03d}"; st.session_state.dsp_c+=1; st.session_state.despatch_logs.append({"Despatch No":dno,"Date":str(ddate),"Customer":dcust,"Order No":"-","Product":dprod,"Grade":dgrade,"Pieces":dpieces,"Volume m3":dvol,"Total R":dtot,"Truck Reg":dtruck,"Driver":ddriver,"Driver Phone":dphone,"Loaded By":role,"Status":"On Truck - On The Road","Notes":dnotes,"Created By":role}); st.success(f"Despatch {dno} created!"); st.balloons(); st.rerun()
                else: st.error("Fill Truck + Driver!")
        if st.session_state.despatch_logs:
            L("Which Despatch To Print?"); dix=st.number_input("",min_value=0,max_value=len(st.session_state.despatch_logs)-1,value=0,label_visibility="collapsed",key="dsp_ix"); curd=st.session_state.despatch_logs[dix]; st.download_button("📄 Download Despatch PDF - Beautiful",data=desp_pdf(curd),file_name=f"{curd['Despatch No']}.pdf",mime="application/pdf",key=f"pdf_dsp_{dix}")
            edit_del(st.session_state.despatch_logs,"dsp",[("🔢 CORRECT Pieces","Pieces","number"),("✅ CORRECT Status","Status","text"),("🚚 CORRECT Truck","Truck Reg","text")])

if "🔧 Maintenance" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🔧 Maintenance - Machines")
        st.dataframe(pd.DataFrame(st.session_state.machines),use_container_width=True)
        st.markdown("### ➕ Log Maintenance")
        with st.form("maint_f"):
            L("🔧 MACHINE"); mm=st.selectbox("",mach_opts(),label_visibility="collapsed",key="maint_mach")
            L("🗣️ WHAT WAS DONE?"); mw=st.text_input("",label_visibility="collapsed",key="maint_what",placeholder="e.g Changed blade")
            L("💰 COST R"); mc=st.number_input("",min_value=0,value=850,label_visibility="collapsed",key="maint_cost")
            if st.form_submit_button("✅ SAVE MAINTENANCE!"):
                if mw: st.session_state.maint_logs.append({"Date":str(date.today()),"Machine":mm,"What Was Done":mw,"Description":mw,"Cost R":mc,"Logged By":role,"Status After":"Good"}); st.success("Saved!"); st.rerun()
                else: st.error("Write what was done!")
        st.dataframe(pd.DataFrame(st.session_state.maint_logs),use_container_width=True)
        st.markdown("### 📅 Maintenance Due"); st.dataframe(pd.DataFrame(st.session_state.maint_due),use_container_width=True)

if "🛠️ Jobcards" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🛠️ Jobcards - Broken Machines - Fix It!")
        st.dataframe(pd.DataFrame(st.session_state.jobcards),use_container_width=True)
        st.markdown("### ➕ NEW JOBCARD")
        with st.form("jc_f"):
            L("🔧 MACHINE"); jm=st.selectbox("",mach_opts(),label_visibility="collapsed",key="jc_mach")
            L("⚠️ PRIORITY"); jp=st.selectbox("",["High","Medium","Low"],label_visibility="collapsed",key="jc_prio")
            L("📌 TITLE"); jt=st.text_input("",label_visibility="collapsed",key="jc_title",placeholder="e.g Blade dull")
            L("🗣️ DESCRIPTION"); jd=st.text_area("",label_visibility="collapsed",key="jc_desc")
            if st.form_submit_button("✅ CREATE JOBCARD!"):
                if jt and jd:
                    nid=st.session_state.jc_c; st.session_state.jc_c+=1; st.session_state.jobcards.append({"id":nid,"Date":str(date.today()),"Requested By":role,"Machine":jm,"Priority":jp,"Title":jt,"Description":jd,"Status":"OPEN - NEEDS ATTENTION","Assigned To":"Maintenance Manager","Done Date":""}); st.success("Jobcard created!"); st.rerun()
                else: st.error("Fill Title + Description!")
        edit_del(st.session_state.jobcards,"jc",[("✅ CORRECT Status","Status","text"),("🗣️ CORRECT Description","Description","text")])

if "👷 Foreman - Today" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("👷 Foreman - Today's Work")
        m1,m2,m3=st.columns(3); m1.metric("Target Today","400 planks 38x114"); m2.metric("Done So Far","280 planks"); m3.metric("Workers","12 Present / 2 Absent")
        st.write("**Workers:** 12 present, 2 absent - Sipho, Thabo absent")
        st.write("**Machines:** Band Saw 1 Working, Band Saw 2 Blade Dull, Planer Broken - Call Mechanic")
        st.dataframe(pd.DataFrame(st.session_state.schedule),use_container_width=True)
        if st.button("✅ Report Day Done"): st.success("Day reported to Mill Manager!")

if "🏭 Production" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🏭 Production - Schedule")
        st.dataframe(pd.DataFrame(st.session_state.schedule),use_container_width=True)
        with st.form("sched_f"):
            L("👷 WORKER"); sw=st.text_input("",value="Sipho",label_visibility="collapsed",key="sched_worker")
            L("🔧 MACHINE"); sm=st.selectbox("",mach_opts(),label_visibility="collapsed",key="sched_mach")
            L("📋 TASK"); stask=st.text_input("",label_visibility="collapsed",key="sched_task",placeholder="e.g Cut 38x114 for Mkhuhlu")
            if st.form_submit_button("✅ ADD TO SCHEDULE!"):
                if stask: st.session_state.schedule.append({"Date":str(date.today()),"Worker":sw,"Shift":"Morning 06:00-14:00","Machine":sm,"Task":stask,"Target Vol m3":6.24,"Description":stask}); st.success("Scheduled!"); st.rerun()

if "🪵 Log Yard" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🪵 Log Yard - Diameter + Length ONLY - Collector")
        st.info("Collector: Enter Diameter + Length ONLY! System calculates Volume!")
        st.dataframe(pd.DataFrame(st.session_state.log_intake),use_container_width=True)
        with st.form("log_f"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE"); ldate=st.date_input("",value=date.today(),label_visibility="collapsed",key="log_date")
            with c2: L("🚚 SUPPLIER"); lsup=st.text_input("",label_visibility="collapsed",key="log_sup",placeholder="e.g Sabie Timber")
            d1,d2=st.columns(2)
            with d1: L("🌲 SPECIES"); lsp=st.selectbox("",["Pine","Gum","Eucalyptus"],label_visibility="collapsed",key="log_sp")
            with d2: L("🪵 NO. LOGS"); lno=st.number_input("",min_value=1,value=25,label_visibility="collapsed",key="log_no")
            e1,e2=st.columns(2)
            with e1: L("📏 LENGTH m"); llen=st.number_input("",min_value=1.0,value=6.0,step=0.1,label_visibility="collapsed",key="log_len")
            with e2: L("📐 AVG DIAMETER cm"); ldia=st.number_input("",min_value=10,value=32,label_visibility="collapsed",key="log_dia")
            lvol_per=logv(ldia,llen); ltot=round(lvol_per*lno,2); st.success(f"1 log = {lvol_per:.4f} m3 | {lno} logs = {ltot:.2f} m3")
            L("🗣️ DESCRIPTION"); ldesc=st.text_area("",label_visibility="collapsed",key="log_desc")
            if st.form_submit_button("✅ SAVE LOG INTAKE!"):
                if lsup and ldesc: st.session_state.log_intake.append({"Date":str(ldate),"Supplier":lsup,"Species":lsp,"No. Logs":lno,"Length m":llen,"Avg Diameter cm":ldia,"Vol per Log m3":lvol_per,"Total Vol m3":ltot,"Description":ldesc,"Collected By":role}); st.success("Saved! Wetmill will see this LIVE!"); st.balloons(); st.rerun()
                else: st.error("Fill Supplier + Description!")
        edit_del(st.session_state.log_intake,"log",[("🪵 CORRECT No. Logs","No. Logs","number"),("🗣️ CORRECT Description","Description","text")])

st.markdown("<p style='color:white;text-align:center'>MillPro SA © 2026 - From Log To Money - Grades S7 / S5 / XXXXX - VAT 15%</p>",unsafe_allow_html=True)
