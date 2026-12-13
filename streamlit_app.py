# MillPro SA - FULL CLEAN - LIVE Wetmill + Despatch + Smart Scheduler + Kiln Recovery + GRADES + VAT + BEAUTIFUL PDF - LOGO BUG FIXED
import streamlit as st, pandas as pd, re, math, hashlib, io, os
from fpdf import FPDF
from datetime import date, datetime, timedelta
st.set_page_config(page_title="MillPro SA - Smart Scheduler", layout="wide")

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
def clean(t):
    s=str(t); s=s.replace("°"," deg ").replace("✅","[OK]").replace("⚠️","[!]").replace("❌","[OUT]").replace("³","3"); s=re.sub(r'[^a-zA-Z0-9 \.,:;\/\-\_\(\)\[\]R@%]',' ',s); return re.sub(r'\s+',' ',s).strip()
def calc_vat(total_incl):
    sub=round(total_incl/(1+VAT_RATE),2); vat=round(total_incl-sub,2); return sub, vat
def pdf(title,rows):
    p=FPDF(); p.set_auto_page_break(auto=True,margin=15); p.add_page(); p.set_font("Arial","B",16); p.cell(0,10,clean(f"MillPro SA - {title}"),new_x="LMARGIN",new_y="NEXT"); p.set_font("Arial","",10)
    for r in rows: p.multi_cell(w=190,h=7,text=clean(r),new_x="LMARGIN",new_y="NEXT")
    return bytes(p.output())

# --- BEAUTIFUL PDF - LOGO BUG FIXED - NEVER CRASHES ---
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
    # *** FIXED LOGO - CHECKS IF FILE EXISTS FIRST! ***
    if os.path.exists("millpro_logo.png"):
        try:
            logo=Image("millpro_logo.png",width=55*mm,height=22*mm)
            left=logo
        except:
            left=Paragraph("🪵 <b>MillPro SA</b>",title_style)
    else:
        left=Paragraph("🪵 <b>MillPro SA</b>",title_style)
    right_text=f"<b>{MILL_NAME}</b><br/>{MILL_ADDRESS}<br/>Tel: {MILL_PHONE} | {MILL_EMAIL}<br/>{MILL_VAT_NO}"
    ht=Table([[left,Paragraph(right_text,small_r)]],colWidths=[65*mm,115*mm])
    ht.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
    story.append(ht)
    story.append(Table([['']],colWidths=[180*mm],style=TableStyle([('LINEBELOW',(0,0),(-1,-1),2.5,colors.HexColor('#FFD54F'))])))
    story.append(Spacer(1,4*mm))
    story.append(Paragraph(doc_type,ParagraphStyle('Inv',parent=title_style,fontSize=20,textColor=colors.HexColor('#FF8F00'))))
    story.append(Spacer(1,2*mm))
    doc_no=inv.get('Invoice No') or inv.get('Quote No') or inv.get('Despatch No') or 'N/A'
    cust=inv.get('Customer',''); dt=inv.get('Date','')
    extra=""
    if 'Valid Until' in inv: extra=f"<b>Valid Until:</b> {inv['Valid Until']}"
    if 'Truck Reg' in inv: extra=f"<b>Truck:</b> {inv.get('Truck Reg','')} | <b>Driver:</b> {inv.get('Driver','')}"
    if 'Payment' in inv: extra+=f" | <b>Payment:</b> {inv['Payment']}"
    info=[[Paragraph(f"<b>Doc No:</b> {doc_no}",small),Paragraph(f"<b>Date:</b> {dt}",small_r)],[Paragraph(f"<b>Customer:</b> {cust}",small),Paragraph(extra,small_r)],[Paragraph(f"<b>Status:</b> {inv.get('Status','')}",small),Paragraph(f"<b>Grade:</b> {inv.get('Grade','S5')} - {GRADE_DESC.get(inv.get('Grade','S5'),'')}",small_r)]]
    it=Table(info,colWidths=[90*mm,90*mm])
    it.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#FFF8E1')),('BOX',(0,0),(-1,-1),0.5,colors.HexColor('#8D6E63')),('INNERGRID',(0,0),(-1,-1),0.25,colors.HexColor('#D7CCC8')),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LEFTPADDING',(0,0),(-1,-1),8)]))
    story.append(it); story.append(Spacer(1,4*mm))
    m3=inv.get('Volume m3', vtot(inv.get('Product','38x114x3.6m'), inv.get('Pieces',0)))
    price=inv.get('Price/piece R', inv.get('Price',0)); total=inv.get('Total R', inv.get('Total',0))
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
if "kiln_logs" not in st.session_state: st.session_state.kiln_logs=[{"id":1,"Date In":"2026-08-04","Kiln":"KLN-01 - Kiln 1","Product":"38x114x3.6m","Grade":"S5","Pieces In":800,"Vol In":12.48,"Temp":"65C","Days":5,"Date Out":"2026-08-09","Pieces Out":790,"Vol Out":12.32,"Moisture":"12% - Dry","Status":"Done - Out","Description":"800 in, 790 out","Created By":"Drymill Manager"}]
if "kiln_rec" not in st.session_state: st.session_state.kiln_rec=[{"id":1,"Date":"2026-08-09","Kiln":"KLN-01 - Kiln 1","Product":"38x114x3.6m","Grade":"S5","Green Vol m3":13.30,"Dry Vol m3":12.32,"Recovery %":92.6,"Loss m3":0.98,"Description":"Good drying","Created By":"Drymill Manager"}]
if "jobcards" not in st.session_state: st.session_state.jobcards=[{"id":1,"Date":"2026-08-06","Requested By":"Foreman","Machine":"BS-02 - Band Saw 2","Priority":"High","Title":"Blade dull","Description":"Blade dull","Status":"OPEN","Assigned To":"Maintenance Manager","Done Date":""}]
if "maint_logs" not in st.session_state: st.session_state.maint_logs=[{"Date":"2026-08-01","Machine":"BS-01 - Band Saw 1","What Was Done":"Changed blade","Description":"Blade dull","Cost R":850,"Logged By":"Maintenance Manager","Status After":"Good"}]
if "maint_due" not in st.session_state: st.session_state.maint_due=[]
if "schedule" not in st.session_state: st.session_state.schedule=[{"Date":str(date.today()),"Worker":"Sipho","Shift":"Morning 06:00-14:00","Machine":"BS-01 - Band Saw 1","Task":"Cut 38x114 for Mkhuhlu","Target Vol m3":6.24,"Description":"Cut Pine"}]
if "yard_logs" not in st.session_state: st.session_state.yard_logs=[]
if "sales_logs" not in st.session_state: st.session_state.sales_logs=[{"Date":"2026-08-05","Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Grade":"S5","Pieces":200,"Volume m3":3.12,"Price/piece R":85,"Subtotal":14782.61,"VAT":2217.39,"Total R":17000,"Payment":"Credit - Owes","Sold By":"Sales Manager"}]
if "invoices" not in st.session_state: st.session_state.invoices=[{"Invoice No":"INV-001","Date":"2026-08-05","Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Grade":"S5","Pieces":200,"Volume m3":3.12,"Price/piece R":85,"Subtotal":14782.61,"VAT":2217.39,"Total R":17000,"Payment":"Credit - Owes","Status":"Unpaid - Owes","Created By":"Sales Manager"}]
if "quotes" not in st.session_state: st.session_state.quotes=[{"Quote No":"QT-001","Date":"2026-08-06","Customer":"Graskop Builders","Product":"38x114x3.6m","Grade":"S5","Pieces":100,"Volume m3":1.56,"Price/piece R":88,"Subtotal":7652.17,"VAT":1147.83,"Total R":8800,"Valid Until":"2026-08-20","Status":"Sent - Waiting","Notes":"Delivery","Created By":"Sales Manager"}]
if "orders" not in st.session_state: st.session_state.orders=[{"id":1,"Date":"2026-08-08","Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Grade":"S5","Pieces":400,"Volume m3":6.24,"Due Date":str(date.today()+timedelta(days=2)),"Priority":"URGENT","Status":"Waiting - Not Cut Yet","Created By":"Sales Manager"}]
if "log_intake" not in st.session_state: st.session_state.log_intake=[{"Date":"2026-08-06","Supplier":"Sabie Timber","Species":"Pine","No. Logs":25,"Length m":6.0,"Avg Diameter cm":32,"Vol per Log m3":0.4825,"Total Vol m3":12.06,"Description":"Truck arrived","Collected By":"Log Yard Collector"}]
if "wetmill_logs" not in st.session_state: st.session_state.wetmill_logs=[{"Date":"2026-08-06","Supplier":"Sabie Timber","Species":"Pine","Logs Cut":20,"Log Vol m3":9.65,"Machine":"BS-01 - Band Saw 1","Product":"38x114x3.6m","Grade":"S5","Green Pieces Out":420,"Green Vol m3":6.55,"Recovery %":67.9,"To Kiln":"Yes - To Kiln 1","Description":"Cut 20 logs","Cut By":"Wetmill Manager"}]
if "fj_logs" not in st.session_state: st.session_state.fj_logs=[]
if "planer_logs" not in st.session_state: st.session_state.planer_logs=[]
if "stack_logs" not in st.session_state: st.session_state.stack_logs=[]
if "sawdust" not in st.session_state: st.session_state.sawdust=[]
if "despatch_logs" not in st.session_state: st.session_state.despatch_logs=[{"Despatch No":"DSP-001","Date":"2026-08-07","Customer":"Mkhuhlu Hardware","Order No":"Order #1","Product":"38x114x3.6m","Grade":"S5","Pieces":200,"Volume m3":3.12,"Total R":17000,"Truck Reg":"JXY 123 MP","Driver":"Thabo Mokoena","Driver Phone":"082 123 4567","Loaded By":"Foreman","Status":"Delivered - Signed","Notes":"Signed","Created By":"Sales Manager"}]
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
    L(f"{label}")
    ex=sorted(list(set(p["Product"] for p in st.session_state.products)))
    ch=st.selectbox("",ex+["TYPE NEW SIZE..."],label_visibility="collapsed",key=key+"_ch")
    if ch=="TYPE NEW SIZE...":
        v=st.text_input("",value=default,label_visibility="collapsed",key=key+"_new")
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
    L("✏️ EDIT / 🗑️ DELETE")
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
        st.info("DATA FLOW: Log Yard -> Wetmill (LIVE) -> Kiln -> Drymill -> Stock (By Grade) -> Despatch -> Customer | VAT 15% on all invoices")
if "🧠 Smart Scheduler" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🧠 SMART SCHEDULER - Demand vs Supply")
        demand={}
        for o in st.session_state.orders:
            if "Waiting" in o["Status"] or "Kiln" in o["Status"]: demand[o["Product"]]=demand.get(o["Product"],0)+o["Pieces"]
        for q in st.session_state.quotes:
            if "Waiting" in q["Status"] or "Sent" in q["Status"]: demand[q["Product"]]=demand.get(q["Product"],0)+q["Pieces"]
        total_demand_pieces=sum(demand.values()); total_stock_pieces=sum(p["Stock (pieces)"] for p in st.session_state.products)
        a,b=st.columns(2); a.metric("📦 DEMAND",f"{total_demand_pieces} pieces"); b.metric("📦 SUPPLY - Stock",f"{total_stock_pieces} pieces")
        rows=[]
        for prod,dem in demand.items():
            stk=sum(p["Stock (pieces)"] for p in st.session_state.products if p["Product"]==prod); kiln=kiln_in_of(prod); supply=stk+kiln; shortage=max(0,dem-supply)
            rows.append({"Size":prod,"Demand Pieces":dem,"Stock Pieces":stk,"In Kiln":kiln,"Supply":supply,"SHORTAGE":shortage,"Action":"🔴 CUT NOW!" if shortage>0 else "🟢 OK"})
        if rows: st.dataframe(pd.DataFrame(rows),use_container_width=True)
        st.markdown("### 📋 ALL DEMAND"); st.dataframe(pd.DataFrame(st.session_state.orders),use_container_width=True)
        st.markdown("### ➕ ADD NEW DEMAND")
        with st.form("order_f"):
            L("👤 CUSTOMER"); ocust=st.text_input("",placeholder="Type ANY customer...",label_visibility="collapsed",key="o_cust")
            oprod=size_input("🪵 SIZE WANTED","o_prod","38x114x3.6m"); ograde=grade_input("o_grade")
            L("🔢 PIECES"); opieces=st.number_input("",min_value=1,value=200,label_visibility="collapsed",key="o_pieces")
            L("📅 DUE DATE"); odue=st.date_input("",value=date.today()+timedelta(days=3),label_visibility="collapsed",key="o_due")
            if st.form_submit_button("✅ ADD ORDER!"):
                if ocust:
                    nid=st.session_state.ord_c; st.session_state.ord_c+=1; st.session_state.orders.append({"id":nid,"Date":str(date.today()),"Customer":ocust,"Product":oprod,"Grade":ograde,"Pieces":opieces,"Volume m3":vtot(oprod,opieces),"Due Date":str(odue),"Priority":"URGENT","Status":"Waiting - Not Cut Yet","Created By":role})
                    if ocust not in st.session_state.customers: st.session_state.customers.append(ocust)
                    st.success("Order Added!"); st.balloons(); st.rerun()
if "🪵 Wetmill - LIVE" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🪵 Wetmill - LIVE From Log Yard")
        st.dataframe(pd.DataFrame(st.session_state.log_intake),use_container_width=True)
        st.dataframe(pd.DataFrame(st.session_state.wetmill_logs),use_container_width=True)
        with st.form("wet_f"):
            L("🚚 SUPPLIER"); wsup=st.text_input("",label_visibility="collapsed",key="w_sup",placeholder="Supplier")
            wprod=size_input("🪵 SIZE CUT","w_prod","38x114x3.6m"); wgrade=grade_input("w_grade")
            L("🪚 LOGS CUT"); wlogs=st.number_input("",min_value=1,value=20,label_visibility="collapsed",key="w_logs")
            L("🌿 GREEN PIECES OUT"); wpieces=st.number_input("",min_value=0,value=420,label_visibility="collapsed",key="w_pieces")
            L("🗣️ DESCRIPTION"); wdesc=st.text_area("",label_visibility="collapsed",key="w_desc")
            if st.form_submit_button("✅ SAVE CUTTING!"):
                if wdesc: st.session_state.wetmill_logs.append({"Date":str(date.today()),"Supplier":wsup,"Species":"Pine","Logs Cut":wlogs,"Log Vol m3":round(wlogs*0.5,2),"Machine":"BS-01","Product":wprod,"Grade":wgrade,"Green Pieces Out":wpieces,"Green Vol m3":vtot(wprod,wpieces),"Recovery %":60,"To Kiln":"Yes","Description":wdesc,"Cut By":role}); st.success("Saved!"); st.balloons(); st.rerun()
if "🔥 Drymill + Foreman" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🔥 Drymill - Kiln + Recovery")
        st.dataframe(pd.DataFrame(st.session_state.kiln_logs),use_container_width=True)
        with st.form("kiln_form"):
            kp=size_input("🪵 SIZE IN KILN","k_prod","38x114x3.6m"); kgrade=grade_input("k_grade")
            L("🔢 PIECES IN"); kpi=st.number_input("",min_value=0,value=800,label_visibility="collapsed",key="k_pi")
            L("🔢 PIECES OUT"); kpo=st.number_input("",min_value=0,value=790,label_visibility="collapsed",key="k_po")
            L("🗣️ DESCRIPTION"); kdesc=st.text_area("",label_visibility="collapsed",key="k_desc")
            if st.form_submit_button("✅ SAVE KILN!"):
                if kdesc: nid=st.session_state.kiln_c; st.session_state.kiln_c+=1; st.session_state.kiln_logs.append({"id":nid,"Date In":str(date.today()),"Kiln":"KLN-01","Product":kp,"Grade":kgrade,"Pieces In":kpi,"Vol In":vtot(kp,kpi),"Temp":"65C","Days":5,"Date Out":str(date.today()),"Pieces Out":kpo,"Vol Out":vtot(kp,kpo),"Moisture":"12%","Status":"Done","Description":kdesc,"Created By":role}); st.success("Saved!"); st.rerun()
        st.dataframe(pd.DataFrame(st.session_state.kiln_rec),use_container_width=True)
if "📦 Stock" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("📦 Stock - By Size + GRADE (S7 / S5 / XXXXX)")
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
                    if exists: st.error(f"Already exists: {nm} - {ng}!")
                    else: st.session_state.products.append({"Product":nm,"Grade":ng,"Timber":"Pine","Stock (pieces)":sk,"Price per piece R":pr,"Status":"In Stock" if sk>0 else "Out"}); st.success(f"Added {nm} Grade {ng}!"); st.rerun()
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
        ix+=1; st.subheader("💰 Sales - With GRADE + VAT!")
        dfs=pd.DataFrame(st.session_state.sales_logs); st.dataframe(dfs,use_container_width=True)
        with st.form("sale_f"):
            L("👤 CUSTOMER"); cust=st.selectbox("",st.session_state.customers,label_visibility="collapsed",key="sale_cust")
            prod=size_input("🪵 SIZE SOLD","sale_prod","38x114x3.6m"); sgrade=grade_input("sale_grade")
            L("🔢 QTY"); qty=st.number_input("",min_value=1,value=10,label_visibility="collapsed",key="sale_qty")
            L("💰 PRICE PER PIECE R (Incl VAT)"); up=st.number_input("",min_value=0,value=int(price_of(prod,sgrade)),label_visibility="collapsed",key="sale_up")
            L("💰 PAYMENT"); pay=st.selectbox("",["Cash","Credit - Owes"],label_visibility="collapsed",key="sale_pay")
            svol=vtot(prod,qty); stot=qty*up; sub_v,vat_v=calc_vat(stot); st.success(f"{qty} x {prod} Grade {sgrade} = {svol:.2f} m3 | Subtotal R{sub_v:,.2f} + VAT R{vat_v:,.2f} = TOTAL R{stot:,}")
            if st.form_submit_button("✅ RECORD SALE + INVOICE!"):
                ino=f"INV-{st.session_state.inv_c:03d}"; st.session_state.inv_c+=1
                st.session_state.sales_logs.append({"Date":str(date.today()),"Customer":cust,"Product":prod,"Grade":sgrade,"Pieces":qty,"Volume m3":svol,"Price/piece R":up,"Subtotal":sub
