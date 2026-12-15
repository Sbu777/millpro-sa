# MillPro SA - FULL - AUDIT + DEMAND NOT BLOCKED + MULTI-CART + SUPABASE + TOP-UP + CATALOGUE + STOCK GUARD
import streamlit as st, pandas as pd, re, math, hashlib, os, io, json
from fpdf import FPDF
from datetime import date, datetime, timedelta
st.set_page_config(page_title="MillPro SA", layout="wide")
GRADES=["S7","S5","XXXXX"]
GRADE_DESC={"S7":"S7 - Strong","S5":"S5 - Standard","XXXXX":"XXXXX - Utility"}
VAT_RATE=0.15
MILL_NAME="MillPro SA - Bushbuckridge Timber"
MILL_ADDRESS="Main Road, Mkhondo, Mpumalanga, 0853"
MILL_PHONE="082 000 0000"
MILL_EMAIL="Sbuagri777@gmail.com"
MILL_VAT_NO="VAT No: 4000000000"
BANK_DETAILS="Bank: Capitec | Acc Name: MillPro SA | Acc No: 1234567890 | Branch: 470010"
def calc_vat(t):
    s=round(t/(1+VAT_RATE),2); return s,round(t-s,2)
def get_secret(k,d=""):
    try: return st.secrets.get(k,d)
    except: return d
def hash_pass(p): return hashlib.sha256(str(p).encode()).hexdigest()
DEFAULT={"millmanager":"Mill@2026!","wetmill":"wet123","drymill":"dry123","assistant":"assist123","foreman":"fore123","maintenance":"maint123","yard":"yard123","data":"yard123","sales":"sales123","salemanager":"sales123"}
SMAP={"millmanager":"ADMIN_PASS","wetmill":"WETMILL_PASS","drymill":"DRYMILL_PASS","assistant":"ASSISTANT_PASS","foreman":"FOREMAN_PASS","maintenance":"MAINTENANCE_PASS","yard":"YARD_PASS","data":"YARD_PASS","sales":"SALES_PASS","salemanager":"SALES_PASS"}
USERS={"millmanager":("Mill Manager","ALL"),"wetmill":("Wetmill Manager","WETMILL"),"drymill":("Drymill Manager","DRYMILL"),"assistant":("Assistant Manager","ASSISTANT"),"foreman":("Foreman","FOREMAN"),"maintenance":("Maintenance Manager","MAINTENANCE"),"yard":("Log Yard Collector","DATA"),"data":("Log Yard Collector","DATA"),"sales":("Sales Manager","SALES"),"salemanager":("Sales Manager","SALES")}
def check_login(u,p): return u in USERS and hash_pass(p)==hash_pass(get_secret(SMAP.get(u,""),DEFAULT.get(u,"")))
def now_str(): return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
DATA_FILE="millpro_data.json"
ALL_KEYS=["customers","products","machines","kiln_logs","kiln_rec","jobcards","maint_logs","maint_due","schedule","yard_logs","sales_logs","invoices","quotes","orders","log_intake","wetmill_logs","fj_logs","planer_logs","stack_logs","sawdust","despatch_logs","inv_c","qt_c","jc_c","kiln_c","rec_c","ord_c","dsp_c","audit_logs"]
def sb_headers():
    k=get_secret("SUPABASE_KEY",""); return {"apikey":k,"Authorization":f"Bearer {k}","Content-Type":"application/json","Prefer":"resolution=merge-duplicates"}
def sb_url(): return get_secret("SUPABASE_URL","").rstrip()+"/rest/v1/millpro_data"
def save_to_local():
    try:
        d={k:st.session_state[k] for k in ALL_KEYS if k in st.session_state}
        open(DATA_FILE,"w").write(json.dumps(d))
    except: pass
def save_to_supabase():
    try:
        import requests
        u=get_secret("SUPABASE_URL",""); k=get_secret("SUPABASE_KEY","")
        if not u or not k: save_to_local(); return False
        payload={k:st.session_state[k] for k in ALL_KEYS if k in st.session_state}
        r=requests.post(sb_url(),headers=sb_headers(),json={"key":"all","data":payload},timeout=10)
        if r.status_code in [200,201,204]: return True
        r2=requests.patch(sb_url()+"?key=eq.all",headers=sb_headers(),json={"data":payload},timeout=10)
        return r2.status_code in [200,201,204]
    except: save_to_local(); return False
def save_all(): save_to_supabase(); save_to_local()
def load_from_local():
    if not os.path.exists(DATA_FILE): return False
    try:
        d=json.load(open(DATA_FILE))
        for k,v in d.items():
            if k not in st.session_state: st.session_state[k]=v
        return True
    except: return False
def load_from_supabase():
    try:
        import requests
        u=get_secret("SUPABASE_URL",""); k=get_secret("SUPABASE_KEY","")
        if not u or not k: return False
        r=requests.get(sb_url()+"?key=eq.all&select=data",headers=sb_headers(),timeout=10)
        if r.status_code!=200: return False
        arr=r.json()
        if not arr: return False
        d=arr[0].get("data",{})
        if not d: return False
        for k,v in d.items():
            if k not in st.session_state: st.session_state[k]=v
        return True
    except: return False
def load_all():
    if load_from_supabase(): return True
    if load_from_local(): return True
    return False
def audit(action,details):
    try:
        if "audit_logs" not in st.session_state: st.session_state.audit_logs=[]
        u=st.session_state.get("user","?")
        r=USERS.get(u,("?","?"))[0] if u in USERS else "?"
        st.session_state.audit_logs.insert(0,{"Time":now_str(),"Who":f"{r} ({u})","Action":action,"Details":str(details)[:250]})
        st.session_state.audit_logs=st.session_state.audit_logs[:500]
    except: pass
SAWMILL_CATALOG=[("BRANDERING - 38x38 - Ceiling Battens","38x38"),("BRANDERING - 38x50 - Ceiling","38x50"),("KAPA / RAFTER - 38x114 - Rafters","38x114"),("WALLPLATE / RAFTER - 38x152 - Wallplate","38x152"),("FASCIA / BEAM - 38x228 - Fascia","38x228"),("PURLIN - 50x76 - Purlins","50x76"),("PALELO / PURLIN - 76x50 - Palelo","76x50"),("BEAM - 50x152 - Beams","50x152"),("BEAM - 50x228 - Heavy Beams","50x228"),("BEAM - 76x152 - Heavy Beams","76x152"),("BEAM - 76x228 - Large Span","76x228"),("POST - 76x76 - Posts","76x76"),("POST - 100x100 - Gum Posts","100x100"),("WALLPLATE - 76x38 - Wallplate","76x38"),("CRATING - 25x76 - Crating","25x76"),("CRATING - 25x114 - Crating","25x114"),("CRATING - 25x152 - Crating","25x152"),("PALLET - 100x20 - Pallet","100x20"),("PALLET - 76x20 - Pallet","76x20"),("DECKING - 22x73 - Planed","22x73"),("DECKING - 22x110 - Planed","22x110"),("PLANED - 22x150 - Planed","22x150")]
SA_LENGTHS=["3.0m","3.6m","4.2m","4.8m","5.4m","6.0m","6.6m","2.4m","1.8m"]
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
def pdf(title,rows):
    p=FPDF(); p.set_auto_page_break(auto=True,margin=15); p.add_page(); p.set_font("Arial","B",16); p.cell(0,10,clean(f"MillPro SA - {title}"),new_x="LMARGIN",new_y="NEXT"); p.set_font("Arial","",10)
    for r in rows: p.multi_cell(w=190,h=7,text=clean(r),new_x="LMARGIN",new_y="NEXT")
    return bytes(p.output())
def beautiful_pdf(doc_type,inv):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import mm
        from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image
        from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
        from reportlab.lib.enums import TA_LEFT,TA_RIGHT,TA_CENTER
    except: return None
    buf=io.BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4,topMargin=12*mm,bottomMargin=12*mm,leftMargin=14*mm,rightMargin=14*mm)
    styles=getSampleStyleSheet()
    tstyle=ParagraphStyle('T',parent=styles['Title'],fontSize=22,textColor=colors.HexColor('#3E2723'),alignment=TA_LEFT)
    small=ParagraphStyle('S',parent=styles['Normal'],fontSize=9,textColor=colors.HexColor('#5D4037'),leading=12)
    small_r=ParagraphStyle('SR',parent=small,alignment=TA_RIGHT)
    cell=ParagraphStyle('C',parent=styles['Normal'],fontSize=10,leading=13)
    cell_r=ParagraphStyle('CR',parent=cell,alignment=TA_RIGHT)
    cell_c=ParagraphStyle('CC',parent=cell,alignment=TA_CENTER)
    cell_h=ParagraphStyle('CH',parent=cell,alignment=TA_CENTER,textColor=colors.white,fontName='Helvetica-Bold')
    tot_s=ParagraphStyle('TS',parent=styles['Normal'],fontSize=14,textColor=colors.HexColor('#3E2723'),alignment=TA_RIGHT,fontName='Helvetica-Bold')
    story=[]
    if os.path.exists("millpro_logo.png"):
        try: left=Image("millpro_logo.png",width=55*mm,height=22*mm)
        except: left=Paragraph("🪵 <b>MillPro SA</b>",tstyle)
    else: left=Paragraph("🪵 <b>MillPro SA</b>",tstyle)
    rt="<b>"+MILL_NAME+"</b><br/>"+MILL_ADDRESS+"<br/>Tel: "+MILL_PHONE+" | "+MILL_EMAIL+"<br/>"+MILL_VAT_NO
    ht=Table([[left,Paragraph(rt,small_r)]],colWidths=[65*mm,115*mm])
    ht.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
    story.append(ht)
    story.append(Table([['']],colWidths=[180*mm],style=TableStyle([('LINEBELOW',(0,0),(-1,-1),2.5,colors.HexColor('#FFD54F'))])))
    story.append(Spacer(1,4*mm))
    story.append(Paragraph(doc_type,ParagraphStyle('Inv',parent=tstyle,fontSize=20,textColor=colors.HexColor('#FF8F00'))))
    story.append(Spacer(1,2*mm))
    doc_no=inv.get('Invoice No') or inv.get('Quote No') or inv.get('Despatch No') or 'N/A'
    extra=""
    if 'Valid Until' in inv: extra="Valid: "+str(inv['Valid Until'])
    if 'Truck Reg' in inv: extra="Truck: "+str(inv.get('Truck Reg',''))+" | Driver: "+str(inv.get('Driver',''))
    if 'Payment' in inv: extra+=" | Pay: "+str(inv['Payment'])
    g_show="Mixed - See Lines" if inv.get('Items') else inv.get('Grade','S5')
    info=[[Paragraph(f"<b>Doc No:</b> {doc_no}",small),Paragraph(f"<b>Date:</b> {inv.get('Date','')}",small_r)],[Paragraph(f"<b>Customer:</b> {inv.get('Customer','')}",small),Paragraph(extra,small_r)],[Paragraph(f"<b>Status:</b> {inv.get('Status','')}",small),Paragraph(f"<b>Grade:</b> {g_show}",small_r)]]
    it=Table(info,colWidths=[90*mm,90*mm])
    it.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#FFF8E1')),('BOX',(0,0),(-1,-1),0.5,colors.HexColor('#8D6E63')),('INNERGRID',(0,0),(-1,-1),0.25,colors.HexColor('#D7CCC8')),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LEFTPADDING',(0,0),(-1,-1),8)]))
    story.append(it); story.append(Spacer(1,4*mm))
    head=[Paragraph("<b>Product</b>",cell_h),Paragraph("<b>Grade</b>",cell_h),Paragraph("<b>Qty</b>",cell_h),Paragraph("<b>m3</b>",cell_h),Paragraph("<b>Price</b>",cell_h),Paragraph("<b>Total</b>",cell_h)]
    data=[head]; total_m3=0
    if inv.get('Items'):
        for itm in inv['Items']:
            m=float(itm.get('Volume m3',vtot(itm.get('Product',''),int(float(itm.get('Pieces',0)))))); total_m3+=m
            data.append([Paragraph(str(itm.get('Product','')),cell),Paragraph(str(itm.get('Grade','S5')),cell_c),Paragraph(str(itm.get('Pieces',0)),cell_c),Paragraph(f"{m:.2f} m3",cell_c),Paragraph(f"R {float(itm.get('Price/piece R',0)):,.2f}",cell_r),Paragraph(f"R {float(itm.get('Total R',0)):,.2f}",cell_r)])
    else:
        m3=inv.get('Volume m3',vtot(inv.get('Product','38x114x3.6m'),inv.get('Pieces',0))); total_m3=float(m3)
        data.append([Paragraph(str(inv.get('Product','')),cell),Paragraph(str(inv.get('Grade','S5')),cell_c),Paragraph(str(inv.get('Pieces',0)),cell_c),Paragraph(f"{float(m3):.2f} m3",cell_c),Paragraph(f"R {float(inv.get('Price/piece R',0)):,.2f}",cell_r),Paragraph(f"R {float(inv.get('Total R',0)):,.2f}",cell_r)])
    t=Table(data,colWidths=[38*mm,22*mm,25*mm,30*mm,30*mm,35*mm])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#3E2723')),('BACKGROUND',(0,1),(-1,-1),colors.white),('BOX',(0,0),(-1,-1),0.8,colors.HexColor('#3E2723')),('INNERGRID',(0,0),(-1,-1),0.4,colors.HexColor('#D7CCC8')),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
    story.append(t); story.append(Spacer(1,4*mm))
    total=float(inv.get('Total R',0))
    if doc_type in ["TAX INVOICE","QUOTATION"]:
        sub=inv.get('Subtotal',calc_vat(total)[0]); vat=inv.get('VAT',calc_vat(total)[1])
        tot=[[Paragraph("Subtotal (Excl VAT)",cell_r),Paragraph(f"R {sub:,.2f}",cell_r)],[Paragraph("VAT (15%)",cell_r),Paragraph(f"R {vat:,.2f}",cell_r)],[Paragraph("<b>TOTAL DUE (Incl VAT)</b>",tot_s),Paragraph(f"<b>R {total:,.2f}</b>",tot_s)]]
        tt=Table(tot,colWidths=[120*mm,60*mm])
        tt.setStyle(TableStyle([('LINEABOVE',(0,2),(-1,2),1.5,colors.HexColor('#3E2723')),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),('BACKGROUND',(0,2),(-1,2),colors.HexColor('#FFF8E1'))]))
        story.append(tt)
    else: story.append(Paragraph(f"<b>TOTAL:</b> R {total:,.2f} | Volume: {total_m3:.2f} m3",tot_s))
    story.append(Spacer(1,6*mm)); story.append(Paragraph(f"<b>Bank Details:</b> {BANK_DETAILS}",small)); story.append(Paragraph(f"<b>Volume:</b> {total_m3:.2f} m3 | S7 Strong | S5 Standard | XXXXX Utility",small)); story.append(Spacer(1,4*mm)); story.append(Paragraph("Thank you! - MillPro SA - From Log To Money",ParagraphStyle('Th',parent=small,alignment=TA_CENTER,textColor=colors.HexColor('#FF8F00'),fontSize=11)))
    doc.build(story); buf.seek(0); return buf.getvalue()
def inv_pdf(inv):
    b=beautiful_pdf("TAX INVOICE",inv)
    if b: return b
    p=FPDF(); p.add_page(); p.set_font("Arial","B",20); p.cell(0,12,"MillPro SA - INVOICE",new_x="LMARGIN",new_y="NEXT"); p.set_font("Arial","B",14); p.cell(0,10,clean(f"TOTAL: R{inv['Total R']}"),new_x="LMARGIN",new_y="NEXT"); return bytes(p.output())
def quote_pdf(q):
    b=beautiful_pdf("QUOTATION",q)
    if b: return b
    p=FPDF(); p.add_page(); p.set_font("Arial","B",20); p.cell(0,12,"MillPro SA - QUOTATION",new_x="LMARGIN",new_y="NEXT"); p.set_font("Arial","B",14); p.cell(0,10,clean(f"TOTAL: R{q['Total R']}"),new_x="LMARGIN",new_y="NEXT"); return bytes(p.output())
def desp_pdf(d):
    b=beautiful_pdf("DESPATCH NOTE",d)
    if b: return b
    p=FPDF(); p.add_page(); p.set_font("Arial","B",20); p.cell(0,12,"MillPro SA - DESPATCH",new_x="LMARGIN",new_y="NEXT"); p.set_font("Arial","B",14); p.cell(0,10,clean(f"Status: {d['Status']}"),new_x="LMARGIN",new_y="NEXT"); return bytes(p.output())
if "user" not in st.session_state: st.session_state.user=None
if "attempts" not in st.session_state: st.session_state.attempts=0
if "loaded" not in st.session_state: st.session_state.loaded=False
if not st.session_state.user:
    st.markdown("<h1 style='text-align:center'>🪵 MillPro SA</h1>",unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:white'>From Log To Money - Supabase Forever - Audit + Demand NOT Blocked!</p>",unsafe_allow_html=True)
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
with c1: st.markdown(f"### 🪵 MillPro SA | {role} - {user} | Supabase: {'✅ CONNECTED' if get_secret('SUPABASE_URL','') else '⚠️ Add Secrets - Local Backup'}")
with c2:
    if st.button("Logout"): st.session_state.user=None; st.rerun()
    if st.button("☁️ SAVE NOW"):
        audit("MANUAL SAVE","User pressed SAVE NOW"); save_all(); st.success("Saved!")
if not st.session_state.loaded:
    did_load=load_all(); st.session_state.loaded=True
    if did_load:
        for _p in st.session_state.get("products",[]):
            try: _p["Stock (pieces)"]=int(float(_p["Stock (pieces)"]))
            except: pass
            try: _p["Price per piece R"]=int(float(_p["Price per piece R"]))
            except: pass
if "customers" not in st.session_state: st.session_state.customers=["Mkhuhlu Hardware","Sabie Builders","Walk-in","Bushbuckridge Builder","Graskop Builders","Nelspruit Timber World","Hazyview Hardware","White River Builders","Lydenburg Lumber","Mkhondo Builders","Sabie Hardware","Thulamahashe Builders"]
if "products" not in st.session_state: st.session_state.products=[{"Product":"38x114x3.6m","Grade":"S7","Timber":"Pine","Stock (pieces)":400,"Price per piece R":95,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"38x114x3.6m","Grade":"S5","Timber":"Pine","Stock (pieces)":840,"Price per piece R":85,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"38x114x3.6m","Grade":"XXXXX","Timber":"Pine","Stock (pieces)":300,"Price per piece R":45,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"38x114x6.0m","Grade":"S7","Timber":"Pine","Stock (pieces)":150,"Price per piece R":165,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"38x114x6.0m","Grade":"S5","Timber":"Pine","Stock (pieces)":170,"Price per piece R":145,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"50x76x3.6m","Grade":"S7","Timber":"Pine","Stock (pieces)":300,"Price per piece R":75,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"50x76x3.6m","Grade":"S5","Timber":"Pine","Stock (pieces)":560,"Price per piece R":65,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"50x76x3.6m","Grade":"XXXXX","Timber":"Pine","Stock (pieces)":200,"Price per piece R":35,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"50x152x6.0m","Grade":"S7","Timber":"Pine","Stock (pieces)":50,"Price per piece R":210,"Status":"Low","Updated By":"System","Updated At":now_str()},{"Product":"50x152x6.0m","Grade":"S5","Timber":"Pine","Stock (pieces)":45,"Price per piece R":185,"Status":"Low","Updated By":"System","Updated At":now_str()},{"Product":"50x152x6.0m","Grade":"XXXXX","Timber":"Pine","Stock (pieces)":60,"Price per piece R":105,"Status":"Low","Updated By":"System","Updated At":now_str()},{"Product":"76x76x3.0m","Grade":"S5","Timber":"Gum","Stock (pieces)":210,"Price per piece R":120,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"38x152x3.6m","Grade":"S7","Timber":"Pine","Stock (pieces)":200,"Price per piece R":110,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"38x152x3.6m","Grade":"S5","Timber":"Pine","Stock (pieces)":280,"Price per piece R":95,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"38x152x3.6m","Grade":"XXXXX","Timber":"Pine","Stock (pieces)":150,"Price per piece R":55,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"25x100x3.6m","Grade":"S5","Timber":"Pine","Stock (pieces)":640,"Price per piece R":48,"Status":"In Stock","Updated By":"System","Updated At":now_str()},{"Product":"100x100x3.0m","Grade":"S5","Timber":"Gum","Stock (pieces)":60,"Price per piece R":155,"Status":"Low","Updated By":"System","Updated At":now_str()}]
for _p in st.session_state.products:
    try:
        if int(float(_p["Stock (pieces)"]))<0: _p["Stock (pieces)"]=0
    except: _p["Stock (pieces)"]=0
    try: _p["Stock (pieces)"]=int(float(_p["Stock (pieces)"]))
    except: pass
    if _p["Stock (pieces)"]==0: _p["Status"]="❌ Out"
    elif _p["Stock (pieces)"]<=50: _p["Status"]="⚠️ Low"
    else: _p["Status"]="✅ In Stock"
    if "Updated By" not in _p: _p["Updated By"]="System"
    if "Updated At" not in _p: _p["Updated At"]=now_str()
if "machines" not in st.session_state: st.session_state.machines=[{"Machine":"Band Saw 1","Code":"BS-01","Status":"Good","Last Service":"2026-08-01","Next Due":"2026-09-01","Cost":850},{"Machine":"Band Saw 2","Code":"BS-02","Status":"Blade Dull","Last Service":"2026-07-20","Next Due":"2026-08-10","Cost":850},{"Machine":"Band Saw 3","Code":"BS-03","Status":"Good","Last Service":"2026-08-05","Next Due":"2026-09-05","Cost":850},{"Machine":"Edger","Code":"EDG-01","Status":"Good","Last Service":"2026-08-03","Next Due":"2026-09-03","Cost":400},{"Machine":"Planer","Code":"PLN-01","Status":"Broken","Last Service":"2026-07-15","Next Due":"2026-08-01","Cost":2400},{"Machine":"Kiln 1","Code":"KLN-01","Status":"Drying","Last Service":"2026-07-25","Next Due":"2026-08-25","Cost":0},{"Machine":"Kiln 2","Code":"KLN-02","Status":"Drying","Last Service":"2026-07-25","Next Due":"2026-08-25","Cost":0},{"Machine":"Forklift","Code":"FLT-01","Status":"Good","Last Service":"2026-07-28","Next Due":"2026-08-28","Cost":1200}]
if "kiln_logs" not in st.session_state: st.session_state.kiln_logs=[{"id":1,"Date In":"2026-08-04","Kiln":"KLN-01 - Kiln 1","Product":"38x114x3.6m","Grade":"S5","Pieces In":800,"Vol In":12.48,"Temp":"65C","Days":5,"Date Out":"2026-08-09","Pieces Out":790,"Vol Out":12.32,"Moisture":"12% - Dry","Status":"Done - Out","Description":"800 in, 790 out","Created By":"Drymill Manager","Updated By":"Drymill Manager","Updated At":now_str()}]
if "kiln_rec" not in st.session_state: st.session_state.kiln_rec=[{"id":1,"Date":"2026-08-09","Kiln":"KLN-01 - Kiln 1","Product":"38x114x3.6m","Grade":"S5","Green Vol m3":13.30,"Dry Vol m3":12.32,"Recovery %":92.6,"Loss m3":0.98,"Description":"Good drying","Created By":"Drymill Manager","Updated By":"Drymill Manager","Updated At":now_str()}]
if "jobcards" not in st.session_state: st.session_state.jobcards=[{"id":1,"Date":"2026-08-06","Requested By":"Foreman","Machine":"BS-02 - Band Saw 2","Priority":"High","Title":"Blade dull","Description":"Blade dull, planks crooked","Status":"OPEN - NEEDS ATTENTION","Assigned To":"Maintenance Manager","Done Date":"","Updated By":"Foreman","Updated At":now_str()}]
if "maint_logs" not in st.session_state: st.session_state.maint_logs=[{"Date":"2026-08-01","Machine":"BS-01 - Band Saw 1","What Was Done":"Changed blade","Description":"Blade dull, changed","Cost R":850,"Logged By":"Maintenance Manager","Status After":"Good","Updated By":"Maintenance Manager","Updated At":now_str()}]
if "maint_due" not in st.session_state: st.session_state.maint_due=[{"Date":"2026-08-01","Machine":"BS-02 - Band Saw 2","Task":"Change blade + bearings","Due Date":"2026-08-10","Description":"Blade due","Status":"OVERDUE","Created By":"Foreman","Updated By":"Foreman","Updated At":now_str()}]
if "schedule" not in st.session_state: st.session_state.schedule=[{"Date":str(date.today()),"Worker":"Sipho","Shift":"Morning 06:00-14:00","Machine":"BS-01 - Band Saw 1","Task":"Cut 38x114 for Mkhuhlu","Target Vol m3":6.24,"Description":"Cut Pine for Mkhuhlu"}]
if "yard_logs" not in st.session_state: st.session_state.yard_logs=[{"Date":"2026-08-05","Product":"38x114x3.6m","Grade":"S5","Counted Pieces":1240,"Volume m3":19.34,"Sold Pieces":50,"Sold Vol m3":0.78,"Description":"Back Yard","Collected By":"Log Yard Collector","Updated By":"Log Yard Collector","Updated At":now_str()}]
if "sales_logs" not in st.session_state: st.session_state.sales_logs=[{"Date":"2026-08-05","Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Grade":"S5","Pieces":200,"Volume m3":3.12,"Price/piece R":85,"Subtotal":14782.61,"VAT":2217.39,"Total R":17000,"Payment":"Credit - Owes","Sold By":"Sales Manager","Updated By":"Sales Manager","Updated At":now_str()}]
if "invoices" not in st.session_state: st.session_state.invoices=[{"Invoice No":"INV-001","Date":"2026-08-05","Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Grade":"S5","Pieces":200,"Volume m3":3.12,"Price/piece R":85,"Subtotal":14782.61,"VAT":2217.39,"Total R":17000,"Payment":"Credit - Owes","Status":"Unpaid - Owes","Created By":"Sales Manager","Updated By":"Sales Manager","Updated At":now_str()}]
if "quotes" not in st.session_state: st.session_state.quotes=[{"Quote No":"QT-001","Date":"2026-08-06","Customer":"Graskop Builders","Product":"38x114x3.6m","Grade":"S5","Pieces":100,"Volume m3":1.56,"Price/piece R":88,"Subtotal":7652.17,"VAT":1147.83,"Total R":8800,"Valid Until":"2026-08-20","Status":"Sent - Waiting","Notes":"Delivery","Created By":"Sales Manager","Updated By":"Sales Manager","Updated At":now_str()}]
if "orders" not in st.session_state: st.session_state.orders=[{"id":1,"Date":"2026-08-08","Customer":"Mkhuhlu Hardware","Product":"38x114x3.6m","Grade":"S5","Pieces":400,"Volume m3":6.24,"Due Date":str(date.today()+timedelta(days=2)),"Priority":"URGENT - Due in 2 days!","Status":"Waiting - Not Cut Yet","Created By":"Sales Manager","Updated By":"Sales Manager","Updated At":now_str()}]
if "log_intake" not in st.session_state: st.session_state.log_intake=[{"Date":"2026-08-06","Supplier":"Sabie Timber","Species":"Pine","No. Logs":25,"Length m":6.0,"Avg Diameter cm":32,"Vol per Log m3":0.4825,"Total Vol m3":12.06,"Description":"Truck arrived","Collected By":"Log Yard Collector","Updated By":"Log Yard Collector","Updated At":now_str()}]
if "wetmill_logs" not in st.session_state: st.session_state.wetmill_logs=[{"Date":"2026-08-06","Supplier":"Sabie Timber","Species":"Pine","Logs Cut":20,"Log Vol m3":9.65,"Machine":"BS-01 - Band Saw 1","Product":"38x114x3.6m","Grade":"S5","Green Pieces Out":420,"Green Vol m3":6.55,"Recovery %":67.9,"To Kiln":"Yes - To Kiln 1","Description":"Cut 20 logs","Cut By":"Wetmill Manager","Updated By":"Wetmill Manager","Updated At":now_str()}]
if "fj_logs" not in st.session_state: st.session_state.fj_logs=[]
if "planer_logs" not in st.session_state: st.session_state.planer_logs=[]
if "stack_logs" not in st.session_state: st.session_state.stack_logs=[]
if "sawdust" not in st.session_state: st.session_state.sawdust=[]
if "despatch_logs" not in st.session_state: st.session_state.despatch_logs=[{"Despatch No":"DSP-001","Date":"2026-08-07","Customer":"Mkhuhlu Hardware","Order No":"Order #1","Product":"38x114x3.6m","Grade":"S5","Pieces":200,"Volume m3":3.12,"Truck Reg":"JXY 123 MP","Driver":"Thabo Mokoena","Driver Phone":"082 123 4567","Loaded By":"Foreman","Status":"Delivered - Signed","Notes":"Signed","Created By":"Sales Manager","Updated By":"Sales Manager","Updated At":now_str()}]
if "inv_c" not in st.session_state: st.session_state.inv_c=3
if "qt_c" not in st.session_state: st.session_state.qt_c=3
if "jc_c" not in st.session_state: st.session_state.jc_c=3
if "kiln_c" not in st.session_state: st.session_state.kiln_c=4
if "rec_c" not in st.session_state: st.session_state.rec_c=2
if "ord_c" not in st.session_state: st.session_state.ord_c=4
if "dsp_c" not in st.session_state: st.session_state.dsp_c=3
if "audit_logs" not in st.session_state: st.session_state.audit_logs=[]
for _ck in ["inv_cart","qt_cart","sale_cart","dsp_cart","ord_cart"]:
    if _ck not in st.session_state: st.session_state[_ck]=[]
def can(a): return dept=="ALL" or dept in a
def prod_vol():
    o=[]
    for p in st.session_state.products:
        try: stk=int(float(p["Stock (pieces)"]))
        except: stk=0
        vp=vpp(p["Product"]); o.append({"Product":p["Product"],"Grade":p.get("Grade","S5"),"Timber":p["Timber"],"Pieces":max(0,stk),"Volume m3":round(max(0,stk)*vp,2),"Price/piece R":p["Price per piece R"],"Price/m3 R":round(float(p["Price per piece R"])/vp,0) if vp else 0,"Status":p["Status"],"Updated By":p.get("Updated By",""),"Updated At":p.get("Updated At","")})
    return o
def mach_opts(): return [f"{m['Code']} - {m['Machine']}" for m in st.session_state.machines]
def kiln_opts():
    k=[f"{m['Code']} - {m['Machine']}" for m in st.session_state.machines if "kiln" in m["Machine"].lower() or "KLN" in m["Code"]]
    return (k if k else ["KLN-01 - Kiln 1","KLN-02 - Kiln 2"])+["TYPE NEW KILN..."]
def product_picker(label,key):
    L(f"🪵 {label} - FILTER, DON'T TYPE! Type 114, Kapa, Beam, Purlin...")
    filt=st.text_input("",placeholder="🔍 Type to filter... e.g 114, Kapa, Beam...",label_visibility="collapsed",key=f"{key}_filter")
    opts=[]
    for name,sec in SAWMILL_CATALOG:
        if not filt or filt.lower() in name.lower() or filt.lower() in sec.lower(): opts.append(name)
    for p in st.session_state.products:
        disp=f"{p['Product']} - In Stock: {p['Stock (pieces)']} - Grade {p.get('Grade','S5')}"
        if (not filt or filt.lower() in disp.lower()) and disp not in opts: opts.append(disp)
    if not opts: opts=[n for n,s in SAWMILL_CATALOG]
    ch=st.selectbox("",opts+["TYPE NEW SIZE..."],label_visibility="collapsed",key=f"{key}_ch")
    if ch=="TYPE NEW SIZE...":
        v=st.text_input("",value="38x114x3.6m",label_visibility="collapsed",key=f"{key}_new",placeholder="Type ANY size...")
        return v.strip() or "38x114x3.6m"
    if " - In Stock:" in ch: return ch.split(" - In Stock:")[0]
    sec=next((s for n,s in SAWMILL_CATALOG if n==ch),"38x114")
    L("📏 LENGTH - Pick!"); leng=st.selectbox("",SA_LENGTHS,index=1,label_visibility="collapsed",key=f"{key}_len")
    return f"{sec}x{leng}"
def size_input(label,key,default="38x114x3.6m"): return product_picker(label,key)
def grade_input(key):
    L("🏷️ GRADE - S7 / S5 / XXXXX"); return st.selectbox("",GRADES,label_visibility="collapsed",key=key)
def price_of(pn,grade="S5"):
    for p in st.session_state.products:
        if p["Product"]==pn and p.get("Grade")==grade: return p["Price per piece R"]
    for p in st.session_state.products:
        if p["Product"]==pn: return p["Price per piece R"]
    return 85
def stock_of(pn,grade="S5"):
    for p in st.session_state.products:
        if p["Product"]==pn and p.get("Grade")==grade:
            try: return max(0,int(float(p["Stock (pieces)"])))
            except: return 0
    return sum(max(0,int(float(p["Stock (pieces)"]))) if str(p["Stock (pieces)"]).replace(".","",1).replace("-","",1).isdigit() else 0 for p in st.session_state.products if p["Product"]==pn)
def kiln_in_of(pn):
    tot=0
    for k in st.session_state.kiln_logs:
        try: pi=int(float(k["Pieces In"]))
        except: pi=0
        if k["Product"]==pn and ("In Kiln" in str(k["Status"]) or "Drying" in str(k["Status"])): tot+=pi
    return tot
def deduct_stock(prod,grade,qty,reason="Sale"):
    for p in st.session_state.products:
        if p["Product"]==prod and p.get("Grade")==grade:
            try: cur=int(float(p["Stock (pieces)"]))
            except: cur=0
            p["Stock (pieces)"]=max(0,cur-qty); p["Status"]="❌ Out" if p["Stock (pieces)"]==0 else ("⚠️ Low" if p["Stock (pieces)"]<=50 else "✅ In Stock"); p["Updated By"]=role; p["Updated At"]=now_str(); audit("STOCK DEDUCT",f"{reason}: {prod} Grade {grade} -{qty} | {cur} -> {p['Stock (pieces)']}"); save_all(); return True
    return False
def edit_del(lst,prefix,fields):
    if not lst: st.info("No records yet."); return
    L("✏️ EDIT / 🗑️ DELETE - Every edit logged with WHO + TIME!")
    ix=st.number_input("",min_value=0,max_value=len(lst)-1,value=0,label_visibility="collapsed",key=f"edit_{prefix}_ix")
    cur=lst[ix]; st.info(f"Row {ix}: {str(cur)[:180]} | Last Edited By: {cur.get('Updated By','?')} at {cur.get('Updated At','?')}")
    vals={}; cols=st.columns(2)
    for i,(lab,f,typ) in enumerate(fields):
        with cols[i%2]:
            L(f"{lab} - Was: {cur.get(f,'')}")
            if typ=="number":
                try: dv=float(cur.get(f,0))
                except: dv=0
                vals[f]=st.number_input("",value=dv,label_visibility="collapsed",key=f"edit_{prefix}_{f}_{ix}")
            else: vals[f]=st.text_input("",value=str(cur.get(f,'')),label_visibility="collapsed",key=f"edit_{prefix}_{f}_{ix}")
    a,b=st.columns(2)
    with a:
        if st.button("✅ SAVE EDIT",key=f"edit_{prefix}_save"):
            old=str(cur)[:200]
            for f,v in vals.items(): lst[ix][f]=v
            lst[ix]["Updated By"]=role; lst[ix]["Updated At"]=now_str(); audit("EDIT "+prefix,f"Row {ix} {old} -> {str(lst[ix])[:200]}"); save_all(); st.success(f"Edited + Logged: {role} at {now_str()}"); st.rerun()
    with b:
        if st.button("🗑️ DELETE THIS ROW",key=f"edit_{prefix}_del"):
            audit("DELETE "+prefix,f"Deleted Row {ix}: {str(lst[ix])[:200]}"); lst.pop(ix); save_all(); st.success("Deleted + Logged!"); st.rerun()
def cust_picker(label,key):
    L(f"👤 {label} - FILTER!")
    filt=st.text_input("",placeholder="🔍 Filter customer...",label_visibility="collapsed",key=f"{key}_filter")
    opts=[c for c in st.session_state.customers if not filt or filt.lower() in str(c).lower()]
    ch=st.selectbox("",opts+["TYPE NEW CUSTOMER..."],label_visibility="collapsed",key=f"{key}_ch")
    if ch=="TYPE NEW CUSTOMER...":
        v=st.text_input("",placeholder="Type new customer...",label_visibility="collapsed",key=f"{key}_new"); return v.strip()
    return ch
def cart_ui(cart_key,prod_key,grade_key,qty_key,price_key,add_btn_key,mode="block"):
    if cart_key not in st.session_state: st.session_state[cart_key]=[]
    cart=st.session_state[cart_key]
    prod=size_input("🪵 SIZE",prod_key,"38x114x3.6m"); grade=grade_input(grade_key)
    d1,d2=st.columns(2)
    with d1: L("🔢 QTY"); qty=st.number_input("",min_value=1,value=50,label_visibility="collapsed",key=qty_key)
    with d2: L("💰 PRICE PER PIECE (Incl VAT)"); up=st.number_input("",min_value=0,value=int(price_of(prod,grade)),label_visibility="collapsed",key=price_key)
    vol=vtot(prod,qty); tot=qty*up; avail=stock_of(prod,grade); in_cart=sum([int(float(x['Pieces'])) for x in cart if x['Product']==prod and x['Grade']==grade]); left=avail-in_cart
    if mode=="demand":
        if qty>left: st.warning(f"⚠️ DEMAND > STOCK! Have {avail}, In cart {in_cart}, You want {qty} more. SHORTAGE {qty-left} - You MUST CUT {qty-left} more! Demand ALLOWED - Scheduler will show CUT NOW!")
        else: st.success(f"✅ STOCK OK: Have {avail}, In cart {in_cart}, You add {qty} x {prod} Grade {grade} = {vol:.2f} m3 = R{tot:,}")
    else:
        if qty>left: st.error(f"⛔ STOP! NOT FOR SALE! Have {avail}, In cart {in_cart}, Left {left}, You want {qty} more! Cannot sell what you don't have!")
        else: st.success(f"✅ STOCK OK: Have {avail}, In cart {in_cart}, You add {qty} x {prod} Grade {grade} = {vol:.2f} m3 = R{tot:,}")
    if st.button("➕ ADD TO CART!",key=add_btn_key):
        if mode=="block" and qty>left: st.error("⛔ BLOCKED! Not enough stock for SALE!")
        else: cart.append({"Product":prod,"Grade":grade,"Pieces":qty,"Volume m3":vol,"Price/piece R":up,"Total R":tot}); audit("ADD TO CART "+cart_key,f"{qty} x {prod} Grade {grade} = R{tot} (Mode: {mode})"); st.success(f"Added {qty} x {prod} Grade {grade} to cart!"); st.rerun()
    if cart:
        st.markdown("### 🛒 CART:"); st.dataframe(pd.DataFrame(cart),use_container_width=True)
        ct=sum([float(x['Total R']) for x in cart]); cv=sum([float(x['Volume m3']) for x in cart]); cs,cvat=calc_vat(ct)
        st.success(f"🛒 CART: {len(cart)} products | {cv:.2f} m3 | Subtotal R{cs:,.2f} + VAT R{cvat:,.2f} = TOTAL R{ct:,.2f}")
        c1,c2=st.columns(2)
        with c1:
            if st.button("🗑️ CLEAR CART",key=f"{cart_key}_clear"): audit("CLEAR CART "+cart_key,f"Cleared {len(cart)} items"); st.session_state[cart_key]=[]; st.rerun()
        with c2:
            if st.button("❌ REMOVE LAST",key=f"{cart_key}_rem"): st.session_state[cart_key].pop(); st.rerun()
        return ct,cv,cs,cvat
    return 0,0,0,0
def show_docs(docs, key_name, label):
    if not docs: return
    rows=[]
    for d in docs:
        if d.get("Items"): rows.append({key_name:d.get(key_name,""),"Date":d.get("Date",""),"Customer":d.get("Customer",""),"Products":", ".join([f"{x['Product']} {x.get('Grade','')} x{x['Pieces']}" for x in d["Items"]]),"Volume m3":d.get("Volume m3",0),"Total R":d.get("Total R",0),"Status":d.get("Status",""),"Updated By":d.get("Updated By",""),"Updated At":d.get("Updated At","")})
        else: rows.append({key_name:d.get(key_name,""),"Date":d.get("Date",""),"Customer":d.get("Customer",""),"Products":f"{d.get('Product','')} {d.get('Grade','')} x{d.get('Pieces',0)}","Volume m3":d.get("Volume m3",0),"Total R":d.get("Total R",0),"Status":d.get("Status",""),"Updated By":d.get("Updated By",""),"Updated At":d.get("Updated At","")})
    st.dataframe(pd.DataFrame(rows),use_container_width=True)
tabs=[]
if can(["ALL"]): tabs.append("👑 Admin")
if can(["ALL","SALES","FOREMAN","ASSISTANT","WETMILL","DRYMILL"]): tabs.append("🧠 Smart Scheduler")
if can(["ALL","WETMILL","ASSISTANT","FOREMAN"]): tabs.append("🪵 Wetmill LIVE")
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
if can(["ALL"]): tabs.append("📜 Audit Trail")
sel=st.tabs(tabs); ix=0
if "👑 Admin" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("👑 Admin"); st.warning("Supabase Forever + Audit Trail + Demand NOT Blocked! Every save goes to Supabase + Local.")
        st.dataframe(pd.DataFrame([{"Role":"Mill Manager","Username":"millmanager","Sees":"EVERYTHING + Audit"},{"Role":"Wetmill Manager","Username":"wetmill","Sees":"Wetmill + Scheduler + Jobcards + Production"},{"Role":"Drymill Manager","Username":"drymill","Sees":"Drymill + Stock + Scheduler + Despatch + Jobcards + Production"},{"Role":"Assistant Manager","Username":"assistant","Sees":"Scheduler + Wetmill + Drymill + Stock + Despatch + Maintenance + Jobcards + Production"},{"Role":"Foreman","Username":"foreman","Sees":"Scheduler + Wetmill + Drymill + Stock + Despatch + Maintenance + Jobcards + Foreman + Production"},{"Role":"Maintenance Manager","Username":"maintenance","Sees":"Maintenance + Jobcards ONLY"},{"Role":"Log Yard Collector","Username":"yard","Sees":"Log Yard ONLY"},{"Role":"Sales Manager","Username":"sales","Sees":"Scheduler + Stock + Sales + Invoices + Quotations + Customers + Despatch"}]),use_container_width=True)
        st.info("RULE: Orders + Quotes = DEMAND - NEVER blocked (just warn CUT NOW) | Sales + Invoices + Despatch = BLOCKED if no stock | Every edit logged with WHO + TIME in Audit Trail!")
        if st.button("☁️ FORCE SAVE ALL TO SUPABASE NOW"): audit("MANUAL SAVE","Admin forced save"); save_all(); st.success("All saved!")
        if st.button("🔄 RELOAD FROM SUPABASE"): st.session_state.loaded=False; st.rerun()
if "🧠 Smart Scheduler" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🧠 SMART SCHEDULER - Demand vs Supply - CONNECTED!")
        st.info("HOW IT WORKS: Demand = Orders + Quotes (even if stock is 0 - that is why you must CUT!). Supply = Stock + In Kiln. Shortage = Demand - Supply. If Shortage > 0, Scheduler says CUT NOW!")
        demand={}
        for o in st.session_state.orders:
            if "Waiting" in str(o.get("Status","")) or "Kiln" in str(o.get("Status","")):
                if o.get("Items"):
                    for itm in o["Items"]: demand[(itm["Product"],itm.get("Grade","S5"))]=demand.get((itm["Product"],itm.get("Grade","S5")),0)+int(float(itm["Pieces"]))
                else: demand[(o["Product"],o.get("Grade","S5"))]=demand.get((o["Product"],o.get("Grade","S5")),0)+int(float(o["Pieces"]))
        for q in st.session_state.quotes:
            if "Waiting" in str(q.get("Status","")) or "Sent" in str(q.get("Status","")):
                if q.get("Items"):
                    for itm in q["Items"]: demand[(itm["Product"],itm.get("Grade","S5"))]=demand.get((itm["Product"],itm.get("Grade","S5")),0)+int(float(itm["Pieces"]))
                else: demand[(q["Product"],q.get("Grade","S5"))]=demand.get((q["Product"],q.get("Grade","S5")),0)+int(float(q["Pieces"]))
        total_demand_pieces=sum(demand.values()); total_demand_vol=sum(vtot(p,n) for (p,g),n in demand.items())
        total_stock_pieces=sum(max(0,int(float(p["Stock (pieces)"]))) if str(p["Stock (pieces)"]).replace(".","",1).replace("-","",1).isdigit() else 0 for p in st.session_state.products); total_stock_vol=sum(vtot(p["Product"],max(0,int(float(p["Stock (pieces)"])))) if str(p["Stock (pieces)"]).replace(".","",1).replace("-","",1).isdigit() else 0 for p in st.session_state.products)
        total_kiln_pieces=sum(int(float(k["Pieces In"])) if str(k["Pieces In"]).replace(".","",1).isdigit() else 0 for k in st.session_state.kiln_logs if "In Kiln" in str(k["Status"]) or "Drying" in str(k["Status"]))
        total_logs_vol=sum(float(x["Total Vol m3"]) if str(x["Total Vol m3"]).replace(".","",1).isdigit() else 0 for x in st.session_state.log_intake)
        a,b,c,d=st.columns(4); a.metric("📦 DEMAND",f"{total_demand_pieces} pieces",f"{total_demand_vol:.2f} m3"); b.metric("📦 SUPPLY - Stock",f"{total_stock_pieces} pieces",f"{total_stock_vol:.2f} m3"); c.metric("🔥 SUPPLY - In Kiln",f"{total_kiln_pieces} pieces","Drying now"); d.metric("🪵 LOGS IN YARD",f"{total_logs_vol:.2f} m3",f"{sum(int(float(x['No. Logs'])) if str(x['No. Logs']).isdigit() else 0 for x in st.session_state.log_intake)} logs")
        rows=[]
        for (prod,grade),dem in demand.items():
            stk=stock_of(prod,grade); kiln=kiln_in_of(prod); supply=stk+kiln; shortage=max(0,dem-supply); surplus=max(0,supply-dem)
            if shortage>0: action="🔴 CUT NOW - Shortage!"; plan=f"Cut {shortage} pieces {prod} Grade {grade}"
            elif surplus>100: action="🟢 OK - Have Extra"; plan=f"Have {surplus} extra"
            else: action="🟡 OK - Just Enough"; plan="Have enough"
            rows.append({"Size":prod,"Grade":grade,"Demand Pieces":dem,"Demand m3":vtot(prod,dem),"Stock Pieces":stk,"In Kiln Pieces":kiln,"Total Supply":supply,"SHORTAGE Pieces":shortage,"SHORTAGE m3":vtot(prod,shortage),"Action":action,"Smart Plan":plan})
        if rows: st.dataframe(pd.DataFrame(rows),use_container_width=True)
        else: st.success("No demand - All orders done!")
        st.markdown("### 📋 ALL DEMAND - Orders + Quotes (This is what Scheduler reads!)")
        odisp=[]
        for o in st.session_state.orders:
            if o.get("Items"): odisp.append({"Type":"ORDER","Date":o["Date"],"Customer":o["Customer"],"Products":", ".join([f"{x['Product']} {x.get('Grade','')} x{x['Pieces']}" for x in o["Items"]]),"Volume m3":o["Volume m3"],"Due Date":o["Due Date"],"Priority":o["Priority"],"Status":o["Status"],"Updated By":o.get("Updated By",""),"Updated At":o.get("Updated At","")})
            else: odisp.append({"Type":"ORDER","Date":o["Date"],"Customer":o["Customer"],"Products":f"{o['Product']} {o.get('Grade','')} x{o['Pieces']}","Volume m3":o["Volume m3"],"Due Date":o["Due Date"],"Priority":o["Priority"],"Status":o["Status"],"Updated By":o.get("Updated By",""),"Updated At":o.get("Updated At","")})
        for q in st.session_state.quotes:
            if "Waiting" in str(q.get("Status","")) or "Sent" in str(q.get("Status","")):
                if q.get("Items"): odisp.append({"Type":"QUOTE (Demand)","Date":q["Date"],"Customer":q["Customer"],"Products":", ".join([f"{x['Product']} {x.get('Grade','')} x{x['Pieces']}" for x in q["Items"]]),"Volume m3":q["Volume m3"],"Due Date":q.get("Valid Until",""),"Priority":"Quote","Status":q["Status"],"Updated By":q.get("Updated By",""),"Updated At":q.get("Updated At","")})
                else: odisp.append({"Type":"QUOTE (Demand)","Date":q["Date"],"Customer":q["Customer"],"Products":f"{q['Product']} {q.get('Grade','')} x{q['Pieces']}","Volume m3":q["Volume m3"],"Due Date":q.get("Valid Until",""),"Priority":"Quote","Status":q["Status"],"Updated By":q.get("Updated By",""),"Updated At":q.get("Updated At","")})
        st.dataframe(pd.DataFrame(odisp),use_container_width=True)
        st.markdown("### ➕ ADD NEW DEMAND - Order! (DEMAND NEVER BLOCKED BY STOCK!)")
        ocust=cust_picker("CUSTOMER","o_cust")
        ct,cv,cs,cvat=cart_ui("ord_cart","o_prod","o_grade","o_pieces","o_up","o_add_cart",mode="demand")
        L("📅 DUE DATE"); odue=st.date_input("",value=date.today()+timedelta(days=3),label_visibility="collapsed",key="o_due")
        L("⚠️ PRIORITY"); oprio=st.selectbox("",["URGENT - Due in 2 days!","Medium - Due in 7 days","Low - Due in 14 days"],label_visibility="collapsed",key="o_prio")
        if st.button("✅ ADD ORDER - DEMAND!"):
            cart=st.session_state.get("ord_cart",[])
            if ocust and cart:
                nid=st.session_state.ord_c; st.session_state.ord_c+=1
                nd={}; nd["id"]=nid; nd["Date"]=str(date.today()); nd["Customer"]=ocust; nd["Product"]=cart[0]['Product']; nd["Grade"]=cart[0]['Grade']; nd["Pieces"]=sum([int(float(x['Pieces'])) for x in cart]); nd["Volume m3"]=cv; nd["Due Date"]=str(odue); nd["Priority"]=oprio; nd["Status"]="Waiting - Not Cut Yet"; nd["Created By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str(); nd["Items"]=list(cart)
                st.session_state.orders.append(nd)
                if ocust not in st.session_state.customers: st.session_state.customers.append(ocust)
                audit("CREATE ORDER",f"Order #{nid} for {ocust}: {len(cart)} products, {nd['Pieces']} pieces, R{ct} - Due {odue}"); st.session_state["ord_cart"]=[]; save_all(); st.success("Order Added - Demand Created! Scheduler will now show CUT NOW if shortage! + Logged!"); st.balloons(); st.rerun()
            else: st.error("Pick customer + Add products to cart!")
        edit_del(st.session_state.orders,"ord",[("🔢 CORRECT Pieces","Pieces","number"),("📅 CORRECT Due Date","Due Date","text"),("✅ CORRECT Status","Status","text")])
if "🪵 Wetmill LIVE" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🪵 Wetmill - LIVE From Log Yard")
        logs_in_n=sum(int(float(x["No. Logs"])) if str(x["No. Logs"]).replace(".","",1).isdigit() else 0 for x in st.session_state.log_intake); logs_in_v=sum(float(x["Total Vol m3"]) if str(x["Total Vol m3"]).replace(".","",1).isdigit() else 0 for x in st.session_state.log_intake)
        logs_cut_n=sum(int(float(x["Logs Cut"])) if str(x["Logs Cut"]).replace(".","",1).isdigit() else 0 for x in st.session_state.wetmill_logs); logs_cut_v=sum(float(x["Log Vol m3"]) if str(x["Log Vol m3"]).replace(".","",1).isdigit() else 0 for x in st.session_state.wetmill_logs)
        green_p=sum(int(float(x["Green Pieces Out"])) if str(x["Green Pieces Out"]).replace(".","",1).isdigit() else 0 for x in st.session_state.wetmill_logs); green_v=sum(float(x["Green Vol m3"]) if str(x["Green Vol m3"]).replace(".","",1).isdigit() else 0 for x in st.session_state.wetmill_logs)
        logs_left_n=max(0,logs_in_n-logs_cut_n); logs_left_v=round(max(0,logs_in_v-logs_cut_v),2)
        a,b,c,d=st.columns(4); a.metric("🪵 Logs In",f"{logs_in_n} Logs",f"{logs_in_v:.2f} m3"); b.metric("🪚 Logs Cut",f"{logs_cut_n} Logs",f"{logs_cut_v:.2f} m3"); c.metric("🌿 Green Planks",f"{green_p} pieces",f"{green_v:.2f} m3"); d.metric("🪵 Logs LEFT",f"{logs_left_n} Logs",f"{logs_left_v:.2f} m3")
        if logs_left_n<=0: st.warning("⛔ No logs left!")
        else: st.success(f"You still have {logs_left_n} logs waiting!")
        st.markdown("### 📦 Logs In - LIVE From Log Yard"); st.dataframe(pd.DataFrame(st.session_state.log_intake),use_container_width=True)
        st.markdown("### 🪚 What Wetmill Cut"); st.dataframe(pd.DataFrame(st.session_state.wetmill_logs),use_container_width=True)
        with st.form("wet_f"):
            c1,c2=st.columns(2)
            with c1: L("📅 DATE"); wdate=st.date_input("",value=date.today(),label_visibility="collapsed",key="w_date")
            with c2:
                L("🚚 WHICH LOGS?"); wsup_opts=[f"{x['Supplier']} - {x['Species']} - {x['No. Logs']} logs - {x['Total Vol m3']} m3 - {x['Date']}" for x in st.session_state.log_intake]
                wsup_pick=st.selectbox("",wsup_opts,label_visibility="collapsed",key="w_sup_pick") if wsup_opts else st.text_input("",label_visibility="collapsed",key="w_sup_none")
                wsup=wsup_pick.split(" - ")[0] if wsup_opts else "Unknown"; wspecies=wsup_pick.split(" - ")[1] if wsup_opts and " - " in wsup_pick else "Pine"
            d1,d2=st.columns(2)
            with d1: L("🪚 HOW MANY LOGS DID YOU CUT?"); wlogs=st.number_input("",min_value=1,value=20,label_visibility="collapsed",key="w_logs")
            with d2: L("🔧 WHICH SAW?"); wmach=st.selectbox("",mach_opts(),label_visibility="collapsed",key="w_mach")
            wprod=size_input("🪵 WHAT SIZE DID YOU CUT?","w_prod","38x114x3.6m"); wgrade=grade_input("w_grade")
            e1,e2=st.columns(2)
            with e1: L("🌿 GREEN PIECES OUT?"); wpieces=st.number_input("",min_value=0,value=420,label_visibility="collapsed",key="w_pieces")
            with e2: L("📦 TO KILN?"); wkiln=st.selectbox("",["Yes - To Kiln 1","Yes - To Kiln 2","No - Stack In Yard","Yes - To Kiln - Not Sure Which"],label_visibility="collapsed",key="w_kiln")
            avg_log_vol=round(logs_in_v/logs_in_n,4) if logs_in_n>0 else 0.5
            wlog_vol=round(wlogs*avg_log_vol,2); wgreen_vol=vtot(wprod,wpieces); wrec=round(wgreen_vol/wlog_vol*100,1) if wlog_vol>0 else 0
            if wlogs>logs_left_n: st.error(f"⛔ STOP! Only {logs_left_n} logs left!")
            else: st.success(f"Cut {wlogs} logs = {wlog_vol} m3 -> {wpieces} green Grade {wgrade} = {wgreen_vol:.2f} m3 | Recovery {wrec}%")
            L("🗣️ DESCRIPTION"); wdesc=st.text_area("",label_visibility="collapsed",key="w_desc")
            if st.form_submit_button("✅ SAVE CUTTING!"):
                if wlogs>logs_left_n: st.error(f"⛔ BLOCKED! Only {logs_left_n} logs left!")
                elif wdesc:
                    nd={}; nd["Date"]=str(wdate); nd["Supplier"]=wsup; nd["Species"]=wspecies; nd["Logs Cut"]=wlogs; nd["Log Vol m3"]=wlog_vol; nd["Machine"]=wmach; nd["Product"]=wprod; nd["Grade"]=wgrade; nd["Green Pieces Out"]=wpieces; nd["Green Vol m3"]=wgreen_vol; nd["Recovery %"]=wrec; nd["To Kiln"]=wkiln; nd["Description"]=wdesc; nd["Cut By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str()
                    st.session_state.wetmill_logs.append(nd); audit("WETMILL CUT",f"{wlogs} logs -> {wpieces} x {wprod} Grade {wgrade}"); save_all(); st.success("Saved + Logged + Supabase!"); st.balloons(); st.rerun()
                else: st.error("Write description!")
        edit_del(st.session_state.wetmill_logs,"wet",[("🪚 CORRECT Logs Cut","Logs Cut","number"),("🌿 CORRECT Green Pieces","Green Pieces Out","number"),("🗣️ CORRECT Description","Description","text")])
if "🔥 Drymill + Foreman" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🔥 Drymill + Foreman - Every save logged with WHO + TIME!")
        sub=st.tabs(["🔥 Kiln","♻️ Kiln Recovery","📝 Yard Counts","🤞 Fingerjoint","✨ Planer","📦 Stacks","🟤 Sawdust"])
        with sub[0]:
            st.markdown("### 🔥 KILN")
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
                with f1: L("🔢 PIECES OUT"); kpo=st.number_input("",min_value=0,value=790,label_visibility="collapsed",key="k_po")
                with f2: L("💧 MOISTURE"); kmo=st.selectbox("",["12% - Dry & Ready","15% - Almost Dry","20% - Still Wet","25% - Very Wet","Not Checked Yet"],label_visibility="collapsed",key="k_mo")
                L("✅ STATUS"); kst=st.selectbox("",["🔥 In Kiln - Still Drying","✅ Done - Out of Kiln","⏰ Loaded - Waiting"],label_visibility="collapsed",key="k_st")
                kvi=vtot(kp,kpi); kvo=vtot(kp,kpo); st.success(f"IN {kpi} = {kvi:.2f} m3 -> OUT {kpo} = {kvo:.2f} m3 Grade {kgrade}")
                L("🗣️ DESCRIPTION"); kdesc=st.text_area("",label_visibility="collapsed",key="k_desc")
                if st.form_submit_button("✅ SAVE KILN LOAD!"):
                    if kdesc and kk:
                        nid=st.session_state.kiln_c; st.session_state.kiln_c+=1
                        nd={}; nd["id"]=nid; nd["Date In"]=str(k_in); nd["Kiln"]=kk; nd["Product"]=kp; nd["Grade"]=kgrade; nd["Pieces In"]=kpi; nd["Vol In"]=kvi; nd["Temp"]=ktemp; nd["Days"]=kdays; nd["Date Out"]=str(k_out); nd["Pieces Out"]=kpo; nd["Vol Out"]=kvo; nd["Moisture"]=kmo; nd["Status"]=kst; nd["Description"]=kdesc; nd["Created By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str()
                        st.session_state.kiln_logs.append(nd); audit("KILN LOAD",f"{kk}: {kpi} x {kp} Grade {kgrade}"); save_all(); st.success("Saved Kiln + Logged + Supabase!"); st.balloons(); st.rerun()
                    else: st.error("Fill Kiln + Description!")
            st.dataframe(pd.DataFrame(st.session_state.kiln_logs),use_container_width=True)
        with sub[1]:
            st.markdown("### ♻️ KILN RECOVERY")
            with st.form("rec_form"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); rdate=st.date_input("",value=date.today(),label_visibility="collapsed",key="r_date")
                with c2: L("🔥 WHICH KILN?"); rkc=st.selectbox("",kiln_opts(),label_visibility="collapsed",key="r_kc"); rk=st.text_input("",placeholder="e.g KLN-01",label_visibility="collapsed",key="r_knew") if rkc=="TYPE NEW KILN..." else rkc
                rp=size_input("🪵 SIZE OUT","r_prod","38x114x3.6m"); rgrade=grade_input("r_grade")
                d1,d2=st.columns(2)
                with d1: L("🌿 GREEN VOL IN"); rg=st.number_input("",min_value=0.0,value=13.30,step=0.1,label_visibility="collapsed",key="r_green")
                with d2: L("☀️ DRY VOL OUT"); rd=st.number_input("",min_value=0.0,value=12.32,step=0.1,label_visibility="collapsed",key="r_dry")
                rpct=round(rd/rg*100,1) if rg>0 else 0; rloss=round(rg-rd,2); st.success(f"Recovery: {rg} -> {rd} = {rpct}% | Loss {rloss} m3 Grade {rgrade}")
                L("🗣️ DESCRIPTION"); rdesc=st.text_area("",label_visibility="collapsed",key="r_desc")
                if st.form_submit_button("✅ SAVE KILN RECOVERY!"):
                    if rdesc:
                        nid=st.session_state.rec_c; st.session_state.rec_c+=1
                        nd={}; nd["id"]=nid; nd["Date"]=str(rdate); nd["Kiln"]=rk; nd["Product"]=rp; nd["Grade"]=rgrade; nd["Green Vol m3"]=rg; nd["Dry Vol m3"]=rd; nd["Recovery %"]=rpct; nd["Loss m3"]=rloss; nd["Description"]=rdesc; nd["Created By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str()
                        st.session_state.kiln_rec.append(nd); audit("KILN RECOVERY",f"{rk}: {rg} -> {rd} m3 = {rpct}%"); save_all(); st.success("Saved + Logged!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.kiln_rec),use_container_width=True)
            edit_del(st.session_state.kiln_rec,"rec",[("🌿 CORRECT Green Vol","Green Vol m3","number"),("☀️ CORRECT Dry Vol","Dry Vol m3","number"),("🗣️ CORRECT Description","Description","text")])
        with sub[2]:
            st.markdown("### 📝 Yard Counts")
            with st.form("yard_f"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); ydate=st.date_input("",value=date.today(),label_visibility="collapsed",key="y_date")
                with c2: yprod=size_input("🪵 SIZE COUNTED","y_prod","38x114x3.6m")
                ygrade=grade_input("y_grade")
                c3,c4=st.columns(2)
                with c3: L("📦 WHAT IS IT?"); ywhat=st.selectbox("",["Logs","Green Planks","Dry Planks","Planed Planks","Offcuts"],label_visibility="collapsed",key="y_what")
                with c4: L("📍 WHERE?"); ywhere=st.text_input("",placeholder="Type ANY place...",label_visibility="collapsed",key="y_where")
                L("👀 HOW IS IT?"); yhow=st.selectbox("",["Dry & Ready","Still Wet","Damaged","In Kiln","Good & Clean","Mixed"],label_visibility="collapsed",key="y_how")
                d1,d2=st.columns(2)
                with d1: L("🔢 PIECES COUNTED?"); ycnt=st.number_input("",min_value=0,value=0,label_visibility="collapsed",key="y_cnt")
                with d2: L("🚚 PIECES LEFT TODAY?"); ysold=st.number_input("",min_value=0,value=0,label_visibility="collapsed",key="y_sold")
                ycv=vtot(yprod,ycnt); ysv=vtot(yprod,ysold); st.success(f"{ycnt} = {ycv:.2f} m3 | Sold {ysold} = {ysv:.2f} m3 Grade {ygrade}")
                L("🗣️ WHAT YOU SAW"); ydesc=st.text_area("",label_visibility="collapsed",key="y_desc")
                if st.form_submit_button("✅ SAVE YARD COUNT!"):
                    if ydesc:
                        nd={}; nd["Date"]=str(ydate); nd["Product"]=yprod; nd["Grade"]=ygrade; nd["Counted Pieces"]=ycnt; nd["Volume m3"]=ycv; nd["Sold Pieces"]=ysold; nd["Sold Vol m3"]=ysv; nd["Description"]=f"{ywhere} - {ywhat} - {yhow} - {ydesc}"; nd["Collected By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str()
                        st.session_state.yard_logs.append(nd); audit("YARD COUNT",f"{yprod} Grade {ygrade}: Counted {ycnt}"); save_all(); st.success("Saved + Logged!"); st.balloons(); st.rerun()
                    else: st.error("Write what you saw!")
            st.dataframe(pd.DataFrame(st.session_state.yard_logs),use_container_width=True)
            edit_del(st.session_state.yard_logs,"yard",[("🔢 CORRECT Counted","Counted Pieces","number"),("🗣️ CORRECT Description","Description","text")])
        with sub[3]:
            st.markdown("### 🤞 Fingerjoint")
            with st.form("fj_f"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); fjdate=st.date_input("",value=date.today(),label_visibility="collapsed",key="fj_date")
                with c2: fjprod=size_input("🪵 SIZE","fj_prod","38x114x3.6m")
                fjgrade=grade_input("fj_grade")
                d1,d2=st.columns(2)
                with d1: L("🪓 SHORTS IN"); fjin=st.number_input("",min_value=0,value=120,label_visibility="collapsed",key="fj_in")
                with d2: L("🤞 JOINED OUT"); fjout=st.number_input("",min_value=0,value=80,label_visibility="collapsed",key="fj_out")
                L("🗣️ DESCRIPTION"); fjdesc=st.text_area("",label_visibility="collapsed",key="fj_desc")
                if st.form_submit_button("✅ SAVE FINGERJOINT!"):
                    if fjdesc:
                        nd={}; nd["Date"]=str(fjdate); nd["Product"]=fjprod; nd["Grade"]=fjgrade; nd["Shorts In Pieces"]=fjin; nd["Shorts Vol m3"]=round(vtot(fjprod,fjin)*0.5,2); nd["Joined Out Pieces"]=fjout; nd["Joined Out Vol m3"]=vtot(fjprod,fjout); nd["Description"]=fjdesc; nd["Collected By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str()
                        st.session_state.fj_logs.append(nd); audit("FINGERJOINT",f"{fjprod} Grade {fjgrade}: {fjin} -> {fjout}"); save_all(); st.success("Saved + Logged!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.fj_logs),use_container_width=True)
        with sub[4]:
            st.markdown("### ✨ Planer")
            with st.form("pl_f"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); pldate=st.date_input("",value=date.today(),label_visibility="collapsed",key="pl_date")
                with c2: plprod=size_input("🪵 SIZE","pl_prod","38x114x3.6m")
                plgrade=grade_input("pl_grade")
                d1,d2=st.columns(2)
                with d1: L("🌿 ROUGH IN"); plin=st.number_input("",min_value=0,value=300,label_visibility="collapsed",key="pl_in")
                with d2: L("✨ PLANED OUT"); plout=st.number_input("",min_value=0,value=290,label_visibility="collapsed",key="pl_out")
                L("❌ REJECTED"); plrej=st.number_input("",min_value=0,value=10,label_visibility="collapsed",key="pl_rej")
                L("🗣️ DESCRIPTION"); pldesc=st.text_area("",label_visibility="collapsed",key="pl_desc")
                if st.form_submit_button("✅ SAVE PLANER!"):
                    if pldesc:
                        nd={}; nd["Date"]=str(pldate); nd["Product"]=plprod; nd["Grade"]=plgrade; nd["Rough In Pieces"]=plin; nd["Rough Vol m3"]=vtot(plprod,plin); nd["Planed Out Pieces"]=plout; nd["Planed Out Vol m3"]=vtot(plprod,plout); nd["Rejected"]=plrej; nd["Description"]=pldesc; nd["Collected By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str()
                        st.session_state.planer_logs.append(nd); audit("PLANER",f"{plprod} Grade {plgrade}: {plin} -> {plout}"); save_all(); st.success("Saved + Logged!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.planer_logs),use_container_width=True)
        with sub[5]:
            st.markdown("### 📦 Stacks")
            with st.form("st_f"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); sdate=st.date_input("",value=date.today(),label_visibility="collapsed",key="st_date")
                with c2: sprod=size_input("🪵 SIZE","st_prod","38x114x3.6m")
                sgrade=grade_input("st_grade")
                d1,d2=st.columns(2)
                with d1: L("📍 LOCATION"); sloc=st.text_input("",placeholder="e.g Back Yard Near Kiln 2",label_visibility="collapsed",key="st_loc")
                with d2: L("📦 HOW MANY STACKS?"); sno=st.number_input("",min_value=1,value=3,label_visibility="collapsed",key="st_no")
                L("🔢 PIECES PER STACK"); sper=st.number_input("",min_value=1,value=400,label_visibility="collapsed",key="st_per"); stot=sno*sper; st.success(f"{sno} x {sper} = {stot} = {vtot(sprod,stot):.2f} m3 Grade {sgrade}")
                L("🗣️ DESCRIPTION"); sdesc=st.text_area("",label_visibility="collapsed",key="st_desc")
                if st.form_submit_button("✅ SAVE STACKS!"):
                    if sdesc and sloc:
                        nd={}; nd["Date"]=str(sdate); nd["Product"]=sprod; nd["Grade"]=sgrade; nd["Location"]=sloc; nd["No. Stacks"]=sno; nd["Pieces per Stack"]=sper; nd["Total Pieces"]=stot; nd["Total Vol m3"]=vtot(sprod,stot); nd["Description"]=sdesc; nd["Collected By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str()
                        st.session_state.stack_logs.append(nd); audit("STACKS",f"{sprod} Grade {sgrade}: {stot} at {sloc}"); save_all(); st.success("Saved + Logged!"); st.balloons(); st.rerun()
                    else: st.error("Fill Location + Description!")
            st.dataframe(pd.DataFrame(st.session_state.stack_logs),use_container_width=True)
        with sub[6]:
            st.markdown("### 🟤 Sawdust")
            with st.form("sd_f"):
                c1,c2=st.columns(2)
                with c1: L("📅 DATE"); sddate=st.date_input("",value=date.today(),label_visibility="collapsed",key="sd_date")
                with c2: L("🔧 SOURCE"); sdsrc=st.selectbox("",mach_opts()+["All Saws Together"],label_visibility="collapsed",key="sd_src")
                d1,d2=st.columns(2)
                with d1: L("⚖️ Kg or Tons?"); sdunit=st.selectbox("",["Kilograms (Kg)","Tons"],label_visibility="collapsed",key="sd_unit")
                with d2: L("⚖️ HOW MUCH?"); sdamt=st.number_input("",min_value=0.0,value=500.0,step=10.0,label_visibility="collapsed",key="sd_amt")
                sdkg=sdamt if sdunit=="Kilograms (Kg)" else round(sdamt*1000,0); sdtons=round(sdkg/1000,3); st.success(f"{sdkg:.0f} Kg = {sdtons:.3f} Tons")
                e1,e2=st.columns(2)
                with e1: L("🛒 SOLD / USED FOR?"); sdused=st.selectbox("",["Sold to farmer","Sold to chicken house","Used in kiln","Kept in pile","Dumped"],label_visibility="collapsed",key="sd_used")
                with e2: L("💰 PRICE R"); sdprice=st.number_input("",min_value=0,value=250,label_visibility="collapsed",key="sd_price")
                L("🗣️ DESCRIPTION"); sddesc=st.text_area("",label_visibility="collapsed",key="sd_desc")
                if st.form_submit_button("✅ SAVE SAWDUST!"):
                    if sddesc:
                        nd={}; nd["Date"]=str(sddate); nd["Source"]=sdsrc; nd["Amount Kg"]=sdkg; nd["Amount Tons"]=sdtons; nd["Sold / Used For"]=sdused; nd["Price R"]=sdprice; nd["Description"]=sddesc; nd["Collected By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str()
                        st.session_state.sawdust.append(nd); audit("SAWDUST",f"{sdkg} Kg from {sdsrc} - {sdused} R{sdprice}"); save_all(); st.success("Saved + Logged!"); st.balloons(); st.rerun()
                    else: st.error("Write description!")
            st.dataframe(pd.DataFrame(st.session_state.sawdust),use_container_width=True)
if "📦 Stock" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("📦 Stock - TOP-UP + FILTER + AUDIT + SUPABASE!")
        df=pd.DataFrame(prod_vol()); st.metric("TOTAL STOCK",f"{round(df['Volume m3'].sum(),2)} m3",f"{int(df['Pieces'].sum())} pieces"); st.dataframe(df,use_container_width=True)
        gf=st.selectbox("Filter by Grade",["All Grades"]+GRADES)
        if gf!="All Grades": st.dataframe(df[df["Grade"]==gf],use_container_width=True)
        st.markdown("### ➕ ADD STOCK - TOP-UP! - Pick From Catalogue - NO TYPING!")
        with st.form("add_prod"):
            prod_new=product_picker("ADD STOCK - Pick Product","add_prod")
            c2,c3,c4=st.columns(3)
            with c2: L("🏷️ GRADE"); ng=st.selectbox("",GRADES,label_visibility="collapsed",key="add_grade")
            with c3: L("🔢 ADD HOW MANY? (TOP-UP)"); sk=st.number_input("",min_value=0,value=0,label_visibility="collapsed",key="add_sk")
            with c4: L("💰 PRICE R (Incl VAT)"); pr=st.number_input("",min_value=0,value=85,label_visibility="collapsed",key="add_pr")
            if st.form_submit_button("✅ ADD STOCK!"):
                if prod_new and sk>0:
                    found=False
                    for p in st.session_state.products:
                        if p["Product"]==prod_new and p.get("Grade")==ng:
                            old=int(float(p["Stock (pieces)"])); p["Stock (pieces)"]=old+sk; p["Price per piece R"]=pr; p["Status"]="✅ In Stock" if p["Stock (pieces)"]>50 else "⚠️ Low"; p["Updated By"]=role; p["Updated At"]=now_str(); found=True; audit("STOCK TOP-UP",f"{prod_new} Grade {ng}: {old} + {sk} = {p['Stock (pieces)']} pieces, Price R{pr}"); st.success(f"✅ TOP-UP DONE! {prod_new} Grade {ng}: {old} + {sk} = {p['Stock (pieces)']} pieces! Logged: {role} at {now_str()}"); break
                    if not found:
                        nd={}; nd["Product"]=prod_new; nd["Grade"]=ng; nd["Timber"]="Pine"; nd["Stock (pieces)"]=max(0,sk); nd["Price per piece R"]=pr; nd["Status"]="✅ In Stock" if sk>0 else "❌ Out"; nd["Updated By"]=role; nd["Updated At"]=now_str()
                        st.session_state.products.append(nd); audit("NEW PRODUCT",f"{prod_new} Grade {ng} = {sk} pieces, R{pr}"); st.success(f"✅ NEW PRODUCT ADDED! {prod_new} Grade {ng} = {sk} pieces!")
                    save_all(); st.rerun()
                elif sk==0: st.error("Add more than 0!")
                else: st.error("Pick a product!")
        if st.session_state.products:
            L("✏️ EDIT / DELETE Product")
            pidx=st.number_input("",min_value=0,max_value=len(st.session_state.products)-1,value=0,label_visibility="collapsed",key="prod_ix"); curp=st.session_state.products[pidx]; st.info(f"Editing: {curp['Product']} Grade {curp.get('Grade','S5')} - Stock: {max(0,int(float(curp['Stock (pieces)'])))} | Last Edited By: {curp.get('Updated By','?')} at {curp.get('Updated At','?')}")
            a,b,c,d=st.columns(4)
            with a: L("🪵 CORRECT Size"); fpn=st.text_input("",value=curp["Product"],label_visibility="collapsed",key="fpn")
            with b: L("🏷️ CORRECT Grade"); fgr=st.selectbox("",GRADES,index=GRADES.index(curp.get("Grade","S5")),label_visibility="collapsed",key="fgr")
            with c: L("🔢 CORRECT Stock (Total)"); fps=st.number_input("",min_value=0,value=max(0,int(float(curp["Stock (pieces)"]))),label_visibility="collapsed",key="fps")
            with d: L("💰 CORRECT Price Incl VAT"); fpp=st.number_input("",min_value=0,value=max(0,int(float(curp["Price per piece R"]))),label_visibility="collapsed",key="fpp")
            x,y=st.columns(2)
            with x:
                if st.button("✅ SAVE EDIT - Product",key="save_prod"):
                    audit("EDIT PRODUCT",f"{curp['Product']} Grade {curp.get('Grade','')} Stock {curp['Stock (pieces)']} -> {fpn} Grade {fgr} Stock {fps} Price R{fpp}")
                    st.session_state.products[pidx].update({"Product":fpn,"Grade":fgr,"Stock (pieces)":max(0,fps),"Price per piece R":max(0,fpp),"Status":"❌ Out" if fps==0 else ("⚠️ Low" if fps<=50 else "✅ In Stock"),"Updated By":role,"Updated At":now_str()}); save_all(); st.success("Edited + Logged + Saved!"); st.rerun()
            with y:
                if st.button("🗑️ DELETE PRODUCT",key="del_prod"): audit("DELETE PRODUCT",f"Deleted {curp}"); st.session_state.products.pop(pidx); save_all(); st.success("Deleted + Logged!"); st.rerun()
if "💰 Sales" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("💰 Sales - MULTI-PRODUCT CART! + STOCK GUARD (Sales BLOCKED if no stock) + SUPABASE!")
        dfs=pd.DataFrame(st.session_state.sales_logs); tr=pd.to_numeric(dfs["Total R"],errors="coerce").sum() if len(dfs)>0 else 0; tv=round(pd.to_numeric(dfs["Volume m3"],errors="coerce").sum(),2) if len(dfs)>0 else 0; ow=dfs[dfs["Payment"].str.contains("Credit|Owes",na=False)]["Total R"].sum() if len(dfs)>0 else 0
        a,b,c,d=st.columns(4); a.metric("Total Sales",f"R{tr}",f"{tv} m3"); b.metric("Owing",f"R{ow}"); c.metric("Customers",f"{len(st.session_state.customers)}"); d.metric("Despatched",f"{len(st.session_state.despatch_logs)} trucks")
        if len(dfs)>0: show_docs(st.session_state.sales_logs,"Date","Sales")
        st.markdown("### 🛒 RECORD SALE - CART - Many Products, ONE Sale! (BLOCKED if no stock - Correct!)")
        scust=cust_picker("CUSTOMER","sale_cust")
        L("📅 DATE"); sdate=st.date_input("",value=date.today(),label_visibility="collapsed",key="sale_date")
        L("💰 PAYMENT"); pay=st.selectbox("",["Cash","Credit - Owes"],label_visibility="collapsed",key="sale_pay")
        L("🧾 MAKE INVOICE TOO?"); mk=st.selectbox("",["Yes - Make Invoice Too","No - Just Sale"],label_visibility="collapsed",key="sale_mk")
        ct,cv,cs,cvat=cart_ui("sale_cart","sale_prod","sale_grade","sale_qty","sale_up","sale_add_cart",mode="block")
        if st.session_state.sale_cart:
            if st.button("✅ RECORD SALE WITH ALL CART ITEMS!",key="sale_create_cart"):
                if not scust: st.error("Pick customer!")
                else:
                    blocked=False
                    for itm in st.session_state.sale_cart:
                        if int(float(itm['Pieces']))>stock_of(itm['Product'],itm['Grade']): st.error(f"⛔ BLOCKED! {itm['Product']} Grade {itm['Grade']}: Have {stock_of(itm['Product'],itm['Grade'])}, Want {itm['Pieces']}"); blocked=True
                    if not blocked:
                        if scust not in st.session_state.customers: st.session_state.customers.append(scust)
                        nd={}; nd["Date"]=str(sdate); nd["Customer"]=scust; nd["Product"]=st.session_state.sale_cart[0]['Product']; nd["Grade"]=st.session_state.sale_cart[0]['Grade']; nd["Pieces"]=sum([int(float(x['Pieces'])) for x in st.session_state.sale_cart]); nd["Volume m3"]=cv; nd["Price/piece R"]=st.session_state.sale_cart[0]['Price/piece R']; nd["Subtotal"]=cs; nd["VAT"]=cvat; nd["Total R"]=ct; nd["Payment"]=pay; nd["Sold By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str(); nd["Items"]=list(st.session_state.sale_cart)
                        st.session_state.sales_logs.append(nd)
                        for itm in st.session_state.sale_cart: deduct_stock(itm['Product'],itm['Grade'],int(float(itm['Pieces'])),"Sale")
                        if mk=="Yes - Make Invoice Too":
                            ino=f"INV-{st.session_state.inv_c:03d}"; st.session_state.inv_c+=1
                            nd2={}; nd2["Invoice No"]=ino; nd2["Date"]=str(sdate); nd2["Customer"]=scust; nd2["Product"]=nd["Product"]; nd2["Grade"]=nd["Grade"]; nd2["Pieces"]=nd["Pieces"]; nd2["Volume m3"]=cv; nd2["Price/piece R"]=nd["Price/piece R"]; nd2["Subtotal"]=cs; nd2["VAT"]=cvat; nd2["Total R"]=ct; nd2["Payment"]=pay; nd2["Status"]="Paid" if pay=="Cash" else "Unpaid - Owes"; nd2["Created By"]=role; nd2["Updated By"]=role; nd2["Updated At"]=now_str(); nd2["Items"]=list(st.session_state.sale_cart)
                            st.session_state.invoices.append(nd2); audit("SALE + INVOICE",f"{ino} for {scust}: {len(nd['Items'])} products R{ct}"); st.success(f"SALE + INVOICE {ino} SAVED! {len(nd['Items'])} products!")
                        else: audit("SALE",f"Sale for {scust}: {len(nd['Items'])} products R{ct}"); st.success("SALE SAVED!")
                        st.session_state.sale_cart=[]; save_all(); st.balloons(); st.rerun()
        if st.session_state.sales_logs: edit_del(st.session_state.sales_logs,"sale",[("🔢 CORRECT Pieces","Pieces","number"),("💰 CORRECT Total R","Total R","number"),("👤 CORRECT Customer","Customer","text")])
if "🧾 Invoices" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🧾 Invoices - MULTI-PRODUCT CART! ONE Invoice, Many Products! + STOCK GUARD + SUPABASE!")
        dfi=pd.DataFrame(st.session_state.invoices); ti=pd.to_numeric(dfi["Total R"],errors="coerce").sum() if len(dfi)>0 else 0; un=dfi[dfi["Status"].str.contains("Unpaid|Owes",na=False)]["Total R"].sum() if len(dfi)>0 else 0; pd_=dfi[dfi["Status"]=="Paid"]["Total R"].sum() if len(dfi)>0 else 0
        a,b,c,d=st.columns(4); a.metric("Total",f"R{ti}",f"{len(dfi)}"); b.metric("Paid",f"R{pd_}"); c.metric("Unpaid",f"R{un}"); d.metric("Next",f"INV-{st.session_state.inv_c:03d}")
        if len(dfi)>0: show_docs(st.session_state.invoices,"Invoice No","Invoices")
        st.markdown("### 🛒 STEP 1 - ADD PRODUCTS TO CART")
        icust=cust_picker("CUSTOMER","inv_cust")
        L("📅 DATE"); idate=st.date_input("",value=date.today(),label_visibility="collapsed",key="inv_date")
        L("💰 PAYMENT"); ipay=st.selectbox("",["Cash","Credit - Owes"],label_visibility="collapsed",key="inv_pay")
        ct,cv,cs,cvat=cart_ui("inv_cart","inv_prod","inv_grade","inv_qty","inv_up","inv_add_cart",mode="block")
        if st.session_state.inv_cart:
            if st.button("✅ CREATE INVOICE WITH ALL CART ITEMS!",key="create_inv_cart"):
                if not icust: st.error("Pick customer!")
                else:
                    blocked=False
                    for itm in st.session_state.inv_cart:
                        if int(float(itm['Pieces']))>stock_of(itm['Product'],itm['Grade']): st.error(f"⛔ BLOCKED! {itm['Product']} Grade {itm['Grade']}: Have {stock_of(itm['Product'],itm['Grade'])}, Want {itm['Pieces']}"); blocked=True
                    if not blocked:
                        ino_prev=f"INV-{st.session_state.inv_c:03d}"
                        nd={}; nd["Invoice No"]=ino_prev; nd["Date"]=str(idate); nd["Customer"]=icust; nd["Product"]=st.session_state.inv_cart[0]['Product']; nd["Grade"]=st.session_state.inv_cart[0]['Grade']; nd["Pieces"]=sum([int(float(x['Pieces'])) for x in st.session_state.inv_cart]); nd["Volume m3"]=cv; nd["Price/piece R"]=st.session_state.inv_cart[0]['Price/piece R']; nd["Subtotal"]=cs; nd["VAT"]=cvat; nd["Total R"]=ct; nd["Payment"]=ipay; nd["Status"]="Paid" if ipay=="Cash" else "Unpaid - Owes"; nd["Created By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str(); nd["Items"]=list(st.session_state.inv_cart)
                        if icust not in st.session_state.customers: st.session_state.customers.append(icust)
                        st.session_state.invoices.append(nd); st.session_state.inv_c+=1
                        for itm in st.session_state.inv_cart: deduct_stock(itm['Product'],itm['Grade'],int(float(itm['Pieces'])),"Invoice "+ino_prev)
                        nd2={}; nd2["Date"]=str(idate); nd2["Customer"]=icust; nd2["Product"]=nd["Product"]; nd2["Grade"]=nd["Grade"]; nd2["Pieces"]=nd["Pieces"]; nd2["Volume m3"]=cv; nd2["Price/piece R"]=nd["Price/piece R"]; nd2["Subtotal"]=cs; nd2["VAT"]=cvat; nd2["Total R"]=ct; nd2["Payment"]=ipay; nd2["Sold By"]=role; nd2["Updated By"]=role; nd2["Updated At"]=now_str(); nd2["Items"]=list(st.session_state.inv_cart)
                        st.session_state.sales_logs.append(nd2); audit("CREATE INVOICE",f"{ino_prev} for {icust}: {len(nd['Items'])} products R{ct}"); st.session_state.inv_cart=[]; save_all(); st.success(f"Invoice {ino_prev} created with {len(nd['Items'])} products! + Logged!"); st.balloons(); st.rerun()
        if st.session_state.invoices:
            L("Which Invoice To Print?"); iix=st.number_input("",min_value=0,max_value=len(st.session_state.invoices)-1,value=0,label_visibility="collapsed",key="inv_print_ix"); curi=st.session_state.invoices[iix]
            if curi.get('Items'): st.info(f"{curi['Invoice No']} - {curi['Customer']} - {len(curi['Items'])} products: "+", ".join([f"{x['Product']} {x['Grade']} x{x['Pieces']}" for x in curi['Items']])+" - R{curi['Total R']} | Edited By: {curi.get('Updated By','?')} at {curi.get('Updated At','?')}")
            else: st.info(f"{curi['Invoice No']} - {curi['Customer']} - {curi['Product']} Grade {curi.get('Grade','S5')} - R{curi['Total R']} | Edited By: {curi.get('Updated By','?')} at {curi.get('Updated At','?')}")
            st.download_button("📄 Download BEAUTIFUL Invoice PDF - Multi-Product!",data=inv_pdf(curi),file_name=f"{curi['Invoice No']}.pdf",mime="application/pdf",key=f"pdf_inv_{iix}")
            edit_del(st.session_state.invoices,"inv",[("🔢 CORRECT Pieces","Pieces","number"),("💰 CORRECT Total R","Total R","number"),("✅ CORRECT Status","Status","text")])
if "📋 Quotations" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("📋 Quotations - MULTI-PRODUCT CART! DEMAND - NEVER BLOCKED! + GRADE + VAT + SUPABASE!")
        dfq=pd.DataFrame(st.session_state.quotes); a,b,c=st.columns(3); a.metric("Total Quotes",f"{len(dfq)}",f"R{pd.to_numeric(dfq['Total R'],errors='coerce').sum() if len(dfq)>0 else 0}"); b.metric("Waiting",f"{len(dfq[dfq['Status'].str.contains('Waiting|Sent',na=False)]) if len(dfq)>0 else 0}"); c.metric("Next",f"QT-{st.session_state.qt_c:03d}")
        if len(dfq)>0: show_docs(st.session_state.quotes,"Quote No","Quotes")
        st.markdown("### 🛒 CREATE QUOTATION - CART! (DEMAND - NEVER BLOCKED - Just warn CUT NOW!)")
        qcust=cust_picker("CUSTOMER","q_cust")
        L("📅 DATE"); qdate=st.date_input("",value=date.today(),label_visibility="collapsed",key="q_date")
        L("📅 VALID UNTIL"); qvalid=st.date_input("",value=date.today(),label_visibility="collapsed",key="q_valid")
        L("🗣️ NOTES"); qnotes=st.text_area("",label_visibility="collapsed",key="q_notes")
        ct,cv,cs,cvat=cart_ui("qt_cart","q_prod","q_grade","q_qty","q_up","q_add_cart",mode="demand")
        if st.session_state.qt_cart:
            if st.button("✅ CREATE QUOTATION WITH ALL CART ITEMS!",key="create_qt_cart"):
                if not qcust: st.error("Pick customer!")
                else:
                    qno=f"QT-{st.session_state.qt_c:03d}"
                    nd={}; nd["Quote No"]=qno; nd["Date"]=str(qdate); nd["Customer"]=qcust; nd["Product"]=st.session_state.qt_cart[0]['Product']; nd["Grade"]=st.session_state.qt_cart[0]['Grade']; nd["Pieces"]=sum([int(float(x['Pieces'])) for x in st.session_state.qt_cart]); nd["Volume m3"]=cv; nd["Price/piece R"]=st.session_state.qt_cart[0]['Price/piece R']; nd["Subtotal"]=cs; nd["VAT"]=cvat; nd["Total R"]=ct; nd["Valid Until"]=str(qvalid); nd["Status"]="Sent - Waiting"; nd["Notes"]=qnotes; nd["Created By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str(); nd["Items"]=list(st.session_state.qt_cart)
                    if qcust not in st.session_state.customers: st.session_state.customers.append(qcust)
                    st.session_state.quotes.append(nd); st.session_state.qt_c+=1; audit("CREATE QUOTE",f"{qno} for {qcust}: {len(nd['Items'])} products R{ct}"); st.session_state.qt_cart=[]; save_all(); st.success(f"Quote {qno} created with {len(nd['Items'])} products! (Stock NOT deducted for Quote) + Logged!"); st.balloons(); st.rerun()
        if st.session_state.quotes:
            L("Which Quote?"); qix=st.number_input("",min_value=0,max_value=len(st.session_state.quotes)-1,value=0,label_visibility="collapsed",key="q_conv_ix"); curq=st.session_state.quotes[qix]
            if curq.get("Items"): st.info(f"{curq['Quote No']} - {curq['Customer']} - {len(curq['Items'])} products: "+", ".join([f"{x['Product']} {x['Grade']} x{x['Pieces']}" for x in curq['Items']])+" - R{curq['Total R']} | Edited By: {curq.get('Updated By','?')} at {curq.get('Updated At','?')}")
            else: st.info(f"{curq['Quote No']} - {curq['Customer']} - {curq['Product']} Grade {curq.get('Grade','S5')} - R{curq['Total R']}")
            a,b=st.columns(2)
            with a: st.download_button("📄 Download Quote PDF - Beautiful Multi-Product",data=quote_pdf(curq),file_name=f"{curq['Quote No']}.pdf",mime="application/pdf",key=f"pdf_qt_{qix}")
            with b:
                if st.button("✅ CONVERT TO INVOICE + SALE!",key="conv_q"):
                    items=curq.get("Items",[{"Product":curq["Product"],"Grade":curq.get("Grade","S5"),"Pieces":curq["Pieces"],"Volume m3":curq["Volume m3"],"Price/piece R":curq["Price/piece R"],"Total R":curq["Total R"]}])
                    blocked=False
                    for itm in items:
                        if int(float(itm["Pieces"]))>stock_of(itm["Product"],itm.get("Grade","S5")): st.error(f"⛔ BLOCKED! {itm['Product']} Grade {itm.get('Grade','S5')}: Have {stock_of(itm['Product'],itm.get('Grade','S5'))}, Need {itm['Pieces']} - Cut more first!"); blocked=True
                    if not blocked:
                        ino=f"INV-{st.session_state.inv_c:03d}"; st.session_state.inv_c+=1
                        nd={}; nd["Invoice No"]=ino; nd["Date"]=str(date.today()); nd["Customer"]=curq["Customer"]; nd["Product"]=curq["Product"]; nd["Grade"]=curq.get("Grade","S5"); nd["Pieces"]=curq["Pieces"]; nd["Volume m3"]=curq["Volume m3"]; nd["Price/piece R"]=curq["Price/piece R"]; nd["Subtotal"]=curq.get("Subtotal",0); nd["VAT"]=curq.get("VAT",0); nd["Total R"]=curq["Total R"]; nd["Payment"]="Credit - Owes"; nd["Status"]="Unpaid - Owes"; nd["Created By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str(); nd["Items"]=list(items)
                        st.session_state.invoices.append(nd)
                        nd2={}; nd2["Date"]=str(date.today()); nd2["Customer"]=curq["Customer"]; nd2["Product"]=curq["Product"]; nd2["Grade"]=curq.get("Grade","S5"); nd2["Pieces"]=curq["Pieces"]; nd2["Volume m3"]=curq["Volume m3"]; nd2["Price/piece R"]=curq["Price/piece R"]; nd2["Subtotal"]=curq.get("Subtotal",0); nd2["VAT"]=curq.get("VAT",0); nd2["Total R"]=curq["Total R"]; nd2["Payment"]="Credit - Owes"; nd2["Sold By"]=role; nd2["Updated By"]=role; nd2["Updated At"]=now_str(); nd2["Items"]=list(items)
                        st.session_state.sales_logs.append(nd2)
                        for itm in items: deduct_stock(itm["Product"],itm.get("Grade","S5"),int(float(itm["Pieces"])),"Convert Quote "+curq["Quote No"])
                        st.session_state.quotes[qix]["Status"]="Accepted - "+ino; st.session_state.quotes[qix]["Updated By"]=role; st.session_state.quotes[qix]["Updated At"]=now_str(); audit("CONVERT QUOTE",f"{curq['Quote No']} -> {ino} for {curq['Customer']} R{curq['Total R']}"); save_all(); st.success(f"Converted to {ino}! + Logged!"); st.balloons(); st.rerun()
            edit_del(st.session_state.quotes,"quote",[("🔢 CORRECT Pieces","Pieces","number"),("💰 CORRECT Total R","Total R","number"),("🗣️ CORRECT Notes","Notes","text")])
if "👥 Customers" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("👥 Customers - FILTER!")
        L("🔍 FILTER CUSTOMERS"); filt_cu=st.text_input("",placeholder="🔍 Type to filter customers...",label_visibility="collapsed",key="cust_filter")
        dfs2=pd.DataFrame(st.session_state.sales_logs); dfi2=pd.DataFrame(st.session_state.invoices); rows=[]
        for cust in st.session_state.customers:
            if filt_cu and filt_cu.lower() not in str(cust).lower(): continue
            stot=dfs2[dfs2["Customer"]==cust]["Total R"].sum() if len(dfs2)>0 else 0; svol=round(pd.to_numeric(dfs2[dfs2["Customer"]==cust]["Volume m3"],errors="coerce").sum(),2) if len(dfs2)>0 else 0; owes=dfi2[(dfi2["Customer"]==cust)&(dfi2["Status"].str.contains("Unpaid|Owes",na=False))]["Total R"].sum() if len(dfi2)>0 else 0; rows.append({"Customer":cust,"Total Bought R":stot,"Total Volume m3":svol,"Still Owes R":owes,"Status":"OWES!" if owes>0 else "Paid Up"})
        st.dataframe(pd.DataFrame(rows),use_container_width=True)
        L("👤 NEW CUSTOMER - Type ANY!"); nc2=st.text_input("",label_visibility="collapsed",key="nc2",placeholder="Type ANY customer...")
        if st.button("➕ ADD NEW CUSTOMER",key="add_cust2"):
            if nc2 and nc2 not in st.session_state.customers: st.session_state.customers.append(nc2); audit("ADD CUSTOMER",f"Added {nc2}"); save_all(); st.success(f"Added {nc2}! + Logged!"); st.rerun()
            elif nc2 in st.session_state.customers: st.warning("Already exists!")
            else: st.error("Type name!")
if "🚚 Despatch" in tabs:
    with sel[ix]:
        ix += 1
        st.subheader("Despatch - MULTI-PRODUCT CART + STOCK GUARD + SUPABASE!")
        if len(st.session_state.despatch_logs) > 0:
            show_docs(st.session_state.despatch_logs, "Despatch No", "Despatch")
        st.markdown("### CREATE DESPATCH - CART - Many Products, ONE Truck!")
        dcust = cust_picker("CUSTOMER", "dsp_cust")
        L("DATE")
        ddate = st.date_input("", value=date.today(), label_visibility="collapsed", key="dsp_date")
        L("TRUCK REG")
        dtruck = st.text_input("", placeholder="e.g JXY 123 MP", label_visibility="collapsed", key="dsp_truck")
        L("DRIVER")
        ddriver = st.text_input("", placeholder="Driver name", label_visibility="collapsed", key="dsp_driver")
        L("DRIVER PHONE")
        dphone = st.text_input("", placeholder="082 ...", label_visibility="collapsed", key="dsp_phone")
        L("NOTES")
        dnotes = st.text_area("", label_visibility="collapsed", key="dsp_notes")
        ct, cv, cs, cvat = cart_ui("dsp_cart", "dsp_prod", "dsp_grade", "dsp_pieces", "dsp_up", "dsp_add_cart", mode="block")
        if st.session_state.dsp_cart:
            if st.button("CREATE DESPATCH WITH ALL CART ITEMS!", key="create_dsp_cart"):
                if not dcust:
                    st.error("Pick customer!")
                elif not dtruck or not ddriver:
                    st.error("Fill Truck + Driver!")
                else:
                    blocked = False
                    for itm in st.session_state.dsp_cart:
                        if int(float(itm["Pieces"])) > stock_of(itm["Product"], itm["Grade"]):
                            st.error("BLOCKED! Not enough stock!")
                            blocked = True
                    if not blocked:
                        dno = f"DSP-{st.session_state.dsp_c:03d}"
                        st.session_state.dsp_c += 1
                        nd = {}
                        nd["Despatch No"] = dno
                        nd["Date"] = str(ddate)
                        nd["Customer"] = dcust
                        nd["Order No"] = "-"
                        nd["Product"] = st.session_state.dsp_cart[0]["Product"]
                        nd["Grade"] = st.session_state.dsp_cart[0]["Grade"]
                        nd["Pieces"] = sum([int(float(x["Pieces"])) for x in st.session_state.dsp_cart])
                        nd["Volume m3"] = cv
                        nd["Total R"] = ct
                        nd["Truck Reg"] = dtruck
                        nd["Driver"] = ddriver
                        nd["Driver Phone"] = dphone
                        nd["Loaded By"] = role
                        nd["Status"] = "On Truck - On The Road"
                        nd["Notes"] = dnotes
                        nd["Created By"] = role
                        nd["Updated By"] = role
                        nd["Updated At"] = now_str()
                        nd["Items"] = list(st.session_state.dsp_cart)
                        st.session_state.despatch_logs.append(nd)
                        for itm in st.session_state.dsp_cart:
                            deduct_stock(itm["Product"], itm["Grade"], int(float(itm["Pieces"])), "Despatch")
                        st.session_state.dsp_cart = []
                        audit("DESPATCH", f"{dno} for {dcust}: {len(nd['Items'])} products, Truck {dtruck}")
                        save_all()
                        st.success(f"Despatch {dno} created!")
                        st.balloons()
                        st.rerun()
        if st.session_state.despatch_logs:
            L("Which Despatch To Print?")
            dix = st.number_input("", min_value=0, max_value=len(st.session_state.despatch_logs) - 1, value=0, label_visibility="collapsed", key="dsp_print_ix")
            curd = st.session_state.despatch_logs[dix]
            st.download_button("Download Despatch PDF", data=desp_pdf(curd), file_name=f"{curd['Despatch No']}.pdf", mime="application/pdf", key=f"pdf_dsp_{dix}")
            edit_del(st.session_state.despatch_logs, "dsp", [("CORRECT Pieces", "Pieces", "number"), ("CORRECT Status", "Status", "text"), ("CORRECT Truck", "Truck Reg", "text")])
if "🔧 Maintenance" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🔧 Maintenance - Machines - Every save logged!")
        st.dataframe(pd.DataFrame(st.session_state.machines),use_container_width=True)
        with st.form("maint_f"):
            L("🔧 MACHINE"); mm=st.selectbox("",mach_opts(),label_visibility="collapsed",key="maint_mach")
            L("🗣️ WHAT WAS DONE?"); mw=st.text_input("",label_visibility="collapsed",key="maint_what",placeholder="e.g Changed blade")
            L("💰 COST R"); mc=st.number_input("",min_value=0,value=850,label_visibility="collapsed",key="maint_cost")
            if st.form_submit_button("✅ SAVE MAINTENANCE!"):
                if mw:
                    nd={}; nd["Date"]=str(date.today()); nd["Machine"]=mm; nd["What Was Done"]=mw; nd["Description"]=mw; nd["Cost R"]=mc; nd["Logged By"]=role; nd["Status After"]="Good"; nd["Updated By"]=role; nd["Updated At"]=now_str()
                    st.session_state.maint_logs.append(nd); audit("MAINTENANCE",f"{mm}: {mw} R{mc}"); save_all(); st.success("Saved + Logged!"); st.rerun()
                else: st.error("Write what was done!")
        st.dataframe(pd.DataFrame(st.session_state.maint_logs),use_container_width=True)
        st.markdown("### 📅 Maintenance Due"); st.dataframe(pd.DataFrame(st.session_state.maint_due),use_container_width=True)
if "🛠️ Jobcards" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🛠️ Jobcards - Broken Machines - Fix It! - Logged!")
        st.dataframe(pd.DataFrame(st.session_state.jobcards),use_container_width=True)
        with st.form("jc_f"):
            L("🔧 MACHINE"); jm=st.selectbox("",mach_opts(),label_visibility="collapsed",key="jc_mach")
            L("⚠️ PRIORITY"); jp=st.selectbox("",["High","Medium","Low"],label_visibility="collapsed",key="jc_prio")
            L("📌 TITLE"); jt=st.text_input("",label_visibility="collapsed",key="jc_title",placeholder="e.g Blade dull")
            L("🗣️ DESCRIPTION"); jd=st.text_area("",label_visibility="collapsed",key="jc_desc")
            if st.form_submit_button("✅ CREATE JOBCARD!"):
                if jt and jd:
                    nid=st.session_state.jc_c; st.session_state.jc_c+=1
                    nd={}; nd["id"]=nid; nd["Date"]=str(date.today()); nd["Requested By"]=role; nd["Machine"]=jm; nd["Priority"]=jp; nd["Title"]=jt; nd["Description"]=jd; nd["Status"]="OPEN - NEEDS ATTENTION"; nd["Assigned To"]="Maintenance Manager"; nd["Done Date"]=""; nd["Updated By"]=role; nd["Updated At"]=now_str()
                    st.session_state.jobcards.append(nd); audit("JOBCARD",f"#{nid} {jm}: {jt} Priority {jp}"); save_all(); st.success("Jobcard created + Logged!"); st.rerun()
                else: st.error("Fill Title + Description!")
        edit_del(st.session_state.jobcards,"jc",[("✅ CORRECT Status","Status","text"),("🗣️ CORRECT Description","Description","text")])
if "👷 Foreman - Today" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("👷 Foreman - Today's Work")
        m1,m2,m3=st.columns(3); m1.metric("Target Today","400 planks 38x114"); m2.metric("Done So Far","280 planks"); m3.metric("Workers","12 Present / 2 Absent")
        st.write("**Workers:** 12 present, 2 absent - Sipho, Thabo absent")
        st.write("**Machines:** Band Saw 1 Working, Band Saw 2 Blade Dull, Planer Broken - Call Mechanic")
        st.dataframe(pd.DataFrame(st.session_state.schedule),use_container_width=True)
        if st.button("✅ Report Day Done"): audit("FOREMAN REPORT","Day reported done"); st.success("Day reported to Mill Manager!")
if "🏭 Production" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🏭 Production - Schedule")
        st.dataframe(pd.DataFrame(st.session_state.schedule),use_container_width=True)
        with st.form("sched_f"):
            L("👷 WORKER"); sw=st.text_input("",value="Sipho",label_visibility="collapsed",key="sched_worker")
            L("🔧 MACHINE"); sm=st.selectbox("",mach_opts(),label_visibility="collapsed",key="sched_mach")
            L("📋 TASK"); stask=st.text_input("",label_visibility="collapsed",key="sched_task",placeholder="e.g Cut 38x114 for Mkhuhlu")
            if st.form_submit_button("✅ ADD TO SCHEDULE!"):
                if stask:
                    nd={}; nd["Date"]=str(date.today()); nd["Worker"]=sw; nd["Shift"]="Morning 06:00-14:00"; nd["Machine"]=sm; nd["Task"]=stask; nd["Target Vol m3"]=6.24; nd["Description"]=stask
                    st.session_state.schedule.append(nd); audit("SCHEDULE",f"{sw} on {sm}: {stask}"); save_all(); st.success("Scheduled + Logged!"); st.rerun()
if "🪵 Log Yard" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🪵 Log Yard - Diameter + Length ONLY - Collector - Logged!")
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
                if lsup and ldesc:
                    nd={}; nd["Date"]=str(ldate); nd["Supplier"]=lsup; nd["Species"]=lsp; nd["No. Logs"]=lno; nd["Length m"]=llen; nd["Avg Diameter cm"]=ldia; nd["Vol per Log m3"]=lvol_per; nd["Total Vol m3"]=ltot; nd["Description"]=ldesc; nd["Collected By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str()
                    st.session_state.log_intake.append(nd); audit("LOG INTAKE",f"{lsup} {lsp}: {lno} logs = {ltot} m3"); save_all(); st.success("Saved! Wetmill will see this LIVE! + Logged!"); st.balloons(); st.rerun()
                else: st.error("Fill Supplier + Description!")
        edit_del(st.session_state.log_intake,"log",[("🪵 CORRECT No. Logs","No. Logs","number"),("🗣️ CORRECT Description","Description","text")])
if "📜 Audit Trail" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("📜 Audit Trail - Who Changed What, When? - Admin Only!")
        st.info("Every create, edit, delete, top-up, sale, invoice, despatch is logged here with WHO + TIME! If stock is wrong, check here first!")
        L("🔍 FILTER AUDIT"); filt_a=st.text_input("",placeholder="🔍 Type to filter... e.g Foreman, TOP-UP, Invoice...",label_visibility="collapsed",key="audit_filter")
        logs=st.session_state.get("audit_logs",[])
        if filt_a: logs=[x for x in logs if filt_a.lower() in str(x).lower()]
        if logs: st.dataframe(pd.DataFrame(logs),use_container_width=True)
        else: st.info("No changes yet - Make a change and it will appear here with your name + time!")
        if st.button("🗑️ CLEAR AUDIT LOG (Admin Only)"):
            audit("CLEAR AUDIT","Admin cleared audit log"); st.session_state.audit_logs=[]; save_all(); st.success("Audit cleared!"); st.rerun()
        # --- AUDIT TRAIL - FIXED LINE 915 - SAFE, NO NESTED QUOTES ---
audit_lines = []
for x in st.session_state.audit_logs:
    t = x.get('Time', '')
    w = x.get('Who', '')
    a = x.get('Action', '')
    d = x.get('Details', '')
    audit_lines.append(t + " | " + w + " | " + a + " - " + d)
st.download_button("Download Audit PDF", data=pdf("Audit Trail", audit_lines), file_name="audit.pdf", mime="application/pdf", key="pdf_audit")
            curd=st.session_state.despatch_logs[dix]
            st.download_button("📄 Download Despatch PDF - Beautiful Multi-Product",data=desp_pdf(curd),file_name=f"{curd['Despatch No']}.pdf",mime="application/pdf",key=f"pdf_dsp_{dix}")
            edit_del(st.session_state.despatch_logs,"dsp",[("🔢 CORRECT Pieces","Pieces","number"),("✅ CORRECT Status","Status","text"),("🚚 CORRECT Truck","Truck Reg","text")])
if "🔧 Maintenance" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🔧 Maintenance - Machines - Every save logged!")
        st.dataframe(pd.DataFrame(st.session_state.machines),use_container_width=True)
        with st.form("maint_f"):
            L("🔧 MACHINE"); mm=st.selectbox("",mach_opts(),label_visibility="collapsed",key="maint_mach")
            L("🗣️ WHAT WAS DONE?"); mw=st.text_input("",label_visibility="collapsed",key="maint_what",placeholder="e.g Changed blade")
            L("💰 COST R"); mc=st.number_input("",min_value=0,value=850,label_visibility="collapsed",key="maint_cost")
            if st.form_submit_button("✅ SAVE MAINTENANCE!"):
                if mw:
                    nd={}; nd["Date"]=str(date.today()); nd["Machine"]=mm; nd["What Was Done"]=mw; nd["Description"]=mw; nd["Cost R"]=mc; nd["Logged By"]=role; nd["Status After"]="Good"; nd["Updated By"]=role; nd["Updated At"]=now_str()
                    st.session_state.maint_logs.append(nd); audit("MAINTENANCE",f"{mm}: {mw} R{mc}"); save_all(); st.success("Saved + Logged!"); st.rerun()
                else: st.error("Write what was done!")
        st.dataframe(pd.DataFrame(st.session_state.maint_logs),use_container_width=True)
        st.markdown("### 📅 Maintenance Due"); st.dataframe(pd.DataFrame(st.session_state.maint_due),use_container_width=True)
if "🛠️ Jobcards" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🛠️ Jobcards - Broken Machines - Fix It! - Logged!")
        st.dataframe(pd.DataFrame(st.session_state.jobcards),use_container_width=True)
        with st.form("jc_f"):
            L("🔧 MACHINE"); jm=st.selectbox("",mach_opts(),label_visibility="collapsed",key="jc_mach")
            L("⚠️ PRIORITY"); jp=st.selectbox("",["High","Medium","Low"],label_visibility="collapsed",key="jc_prio")
            L("📌 TITLE"); jt=st.text_input("",label_visibility="collapsed",key="jc_title",placeholder="e.g Blade dull")
            L("🗣️ DESCRIPTION"); jd=st.text_area("",label_visibility="collapsed",key="jc_desc")
            if st.form_submit_button("✅ CREATE JOBCARD!"):
                if jt and jd:
                    nid=st.session_state.jc_c; st.session_state.jc_c+=1
                    nd={}; nd["id"]=nid; nd["Date"]=str(date.today()); nd["Requested By"]=role; nd["Machine"]=jm; nd["Priority"]=jp; nd["Title"]=jt; nd["Description"]=jd; nd["Status"]="OPEN - NEEDS ATTENTION"; nd["Assigned To"]="Maintenance Manager"; nd["Done Date"]=""; nd["Updated By"]=role; nd["Updated At"]=now_str()
                    st.session_state.jobcards.append(nd); audit("JOBCARD",f"#{nid} {jm}: {jt} Priority {jp}"); save_all(); st.success("Jobcard created + Logged!"); st.rerun()
                else: st.error("Fill Title + Description!")
        edit_del(st.session_state.jobcards,"jc",[("✅ CORRECT Status","Status","text"),("🗣️ CORRECT Description","Description","text")])
if "👷 Foreman - Today" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("👷 Foreman - Today's Work")
        m1,m2,m3=st.columns(3); m1.metric("Target Today","400 planks 38x114"); m2.metric("Done So Far","280 planks"); m3.metric("Workers","12 Present / 2 Absent")
        st.write("**Workers:** 12 present, 2 absent - Sipho, Thabo absent")
        st.write("**Machines:** Band Saw 1 Working, Band Saw 2 Blade Dull, Planer Broken - Call Mechanic")
        st.dataframe(pd.DataFrame(st.session_state.schedule),use_container_width=True)
        if st.button("✅ Report Day Done"): audit("FOREMAN REPORT","Day reported done"); st.success("Day reported to Mill Manager!")
if "🏭 Production" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🏭 Production - Schedule")
        st.dataframe(pd.DataFrame(st.session_state.schedule),use_container_width=True)
        with st.form("sched_f"):
            L("👷 WORKER"); sw=st.text_input("",value="Sipho",label_visibility="collapsed",key="sched_worker")
            L("🔧 MACHINE"); sm=st.selectbox("",mach_opts(),label_visibility="collapsed",key="sched_mach")
            L("📋 TASK"); stask=st.text_input("",label_visibility="collapsed",key="sched_task",placeholder="e.g Cut 38x114 for Mkhuhlu")
            if st.form_submit_button("✅ ADD TO SCHEDULE!"):
                if stask:
                    nd={}; nd["Date"]=str(date.today()); nd["Worker"]=sw; nd["Shift"]="Morning 06:00-14:00"; nd["Machine"]=sm; nd["Task"]=stask; nd["Target Vol m3"]=6.24; nd["Description"]=stask
                    st.session_state.schedule.append(nd); audit("SCHEDULE",f"{sw} on {sm}: {stask}"); save_all(); st.success("Scheduled + Logged!"); st.rerun()
if "🪵 Log Yard" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("🪵 Log Yard - Diameter + Length ONLY - Collector - Logged!")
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
                if lsup and ldesc:
                    nd={}; nd["Date"]=str(ldate); nd["Supplier"]=lsup; nd["Species"]=lsp; nd["No. Logs"]=lno; nd["Length m"]=llen; nd["Avg Diameter cm"]=ldia; nd["Vol per Log m3"]=lvol_per; nd["Total Vol m3"]=ltot; nd["Description"]=ldesc; nd["Collected By"]=role; nd["Updated By"]=role; nd["Updated At"]=now_str()
                    st.session_state.log_intake.append(nd); audit("LOG INTAKE",f"{lsup} {lsp}: {lno} logs = {ltot} m3"); save_all(); st.success("Saved! Wetmill will see this LIVE! + Logged!"); st.balloons(); st.rerun()
                else: st.error("Fill Supplier + Description!")
        edit_del(st.session_state.log_intake,"log",[("🪵 CORRECT No. Logs","No. Logs","number"),("🗣️ CORRECT Description","Description","text")])
if "📜 Audit Trail" in tabs:
    with sel[ix]:
        ix+=1; st.subheader("📜 Audit Trail - Who Changed What, When? - Admin Only!")
        st.info("Every create, edit, delete, top-up, sale, invoice, despatch is logged here with WHO + TIME! If stock is wrong, check here first!")
        L("🔍 FILTER AUDIT"); filt_a=st.text_input("",placeholder="🔍 Type to filter... e.g Foreman, TOP-UP, Invoice...",label_visibility="collapsed",key="audit_filter")
        logs=st.session_state.get("audit_logs",[])
        if filt_a: logs=[x for x in logs if filt_a.lower() in str(x).lower()]
        if logs: st.dataframe(pd.DataFrame(logs),use_container_width=True)
        else: st.info("No changes yet - Make a change and it will appear here with your name + time!")
        if st.button("🗑️ CLEAR AUDIT LOG (Admin Only)"):
            audit("CLEAR AUDIT","Admin cleared audit log"); st.session_state.audit_logs=[]; save_all(); st.success("Audit cleared!"); st.rerun()
        st.download_button("📄 Download Audit PDF",data=pdf("Audit Trail",[f"{x.get('Time','')} | {x.get('Who','')} | {x.get('Action','')} | {x.get('Details','')}" for x in st.session_state.get("audit_logs",[])]),file_name="audit.pdf",mime="application/pdf",key="pdf_audit")
st.markdown("<p style='color:white;text-align:center'>MillPro SA © 2026 - From Log To Money - Grades S7 / S5 / XXXXX - VAT 15% - STOCK GUARD ON (Sales Only) - SUPABASE FOREVER - MULTI-CART - AUDIT TRAIL - DEMAND NEVER BLOCKED</p>",unsafe_allow_html=True)
