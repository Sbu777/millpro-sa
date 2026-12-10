# MillPro SA - FULL VERSION v2.0 - Like TavernPro - DONE ONCE
# Founder: Sbusiso Malambe - BSc Wood Science - eManzana
# Conglomerate: Logyard, Wetmill, Stacking, Kiln, Recovery, Drymill, Despatch, Sales, Stock
# SA Grades: XXXX < S5 < S7 < S10 < S12 - SANS 1783
# Security: To be changed later - For testing with real data now
# Run: pip install flask -> python app.py -> http://127.0.0.1:5000
# Login: sbusiso / millpro123

from flask import Flask, request, redirect, session, render_template_string, send_file
import sqlite3, datetime, io, math, urllib.parse

app = Flask(__name__)
app.secret_key = "millpro-sa-2026-sbusiso"
DB = "millpro.db"
GRADES = ["XXXX","S5","S7","S10","S12","Utility"]
SIZES = ["38x76","38x114","38x152","50x76","50x152","75x75","100x100"]

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init():
    con = db()
    con.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, role TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY, species TEXT, length REAL, diam REAL, volume REAL, supplier TEXT, date TEXT, mill TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS stock (id INTEGER PRIMARY KEY, grade TEXT, size TEXT, qty INTEGER, price REAL, wetdry TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS sales (id INTEGER PRIMARY KEY, customer TEXT, grade TEXT, size TEXT, qty INTEGER, price REAL, total REAL, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS kiln (id INTEGER PRIMARY KEY, kiln_no TEXT, species TEXT, temp REAL, humidity REAL, moisture REAL, target REAL, days_left INTEGER, status TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS wetmill (id INTEGER PRIMARY KEY, log_species TEXT, boards_cut INTEGER, recovery REAL, blade TEXT, operator TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS stacking (id INTEGER PRIMARY KEY, packs INTEGER, boards INTEGER, team TEXT, sticker TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS recovery (id INTEGER PRIMARY KEY, boards_resaw INTEGER, offcuts_tons REAL, recovery_rate REAL, waste REAL, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS drymill (id INTEGER PRIMARY KEY, boards_planed INTEGER, grade_a INTEGER, grade_b INTEGER, grade_c INTEGER, grade_xxxx INTEGER, moisture REAL, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS despatch (id INTEGER PRIMARY KEY, order_no TEXT, customer TEXT, boards INTEGER, grade TEXT, truck TEXT, amount REAL, date TEXT)")
    try:
        con.execute("INSERT INTO users VALUES (NULL,?,?,?)", ("sbusiso","millpro123","Owner"))
        con.execute("INSERT INTO users VALUES (NULL,?,?,?)", ("manager","manager123","Manager"))
        con.execute("INSERT INTO users VALUES (NULL,?,?,?)", ("sawyer","sawyer123","Sawyer"))
        con.execute("INSERT INTO users VALUES (NULL,?,?,?)", ("kiln","kiln123","Kiln Operator"))
        con.execute("INSERT INTO users VALUES (NULL,?,?,?)", ("despatch","despatch123","Despatch"))
    except: pass
    con.commit(); con.close()
init()

BASE = """
<html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>MillPro SA - Full</title>
<style>
body{font-family:Arial;background:#FFF8E7;margin:0;padding:12px}h1{background:#5D4037;color:#fff;padding:14px;border-radius:12px;text-align:center;font-size:20px;line-height:1.3}
.card{background:#fff;padding:14px;margin:10px 0;border-radius:12px;box-shadow:0 2px 6px #ccc}
button,.btn{background:#8D6E63;color:#fff;border:0;padding:11px 14px;border-radius:8px;text-decoration:none;display:inline-block;margin:3px;cursor:pointer;font-size:15px}
input,select{width:100%;padding:11px;margin:5px 0;border:1px solid #ccc;border-radius:8px;box-sizing:border-box;font-size:15px}
table{width:100%;border-collapse:collapse}td,th{border-bottom:1px solid #eee;padding:8px;text-align:left;font-size:14px}
.nav{display:flex;flex-wrap:wrap;gap:5px}.nav a{background:#D7CCC8;color:#333;padding:8px 10px;border-radius:8px;text-decoration:none;font-size:13px}
.kpi{display:flex;gap:8px;flex-wrap:wrap}.kpi div{background:#fff;padding:12px;border-radius:10px;flex:1;min-width:105px;text-align:center;box-shadow:0 2px 5px #ccc}.kpi b{font-size:19px}
.badge{padding:3px 8px;border-radius:10px;font-size:12px;color:#fff}.b-XXXX{background:#9E9E9E}.b-S5{background:#795548}.b-S7{background:#2E7D32}.b-S10{background:#1565C0}.b-S12{background:#6A1B9A}.b-Utility{background:#FF8F00}
.grade-desc{font-size:13px;color:#555;background:#FFF3E0;padding:10px;border-radius:8px}
</style></head>
<body><h1>🌲 MillPro SA - FULL CONGLOMERATE<br><small>Sbusiso Malambe | BSc Wood Science | eManzana | {{role}}: {{user}}</small></h1>
<div class="nav"><a href="/">🏠 Command Centre</a><a href="/logyard">🪵 Logyard</a><a href="/wetmill">🪚 Wetmill</a><a href="/stacking">📦 Stacking</a><a href="/kiln">🔥 Kiln</a><a href="/recovery">♻️ Recovery</a><a href="/drymill">✨ Drymill</a><a href="/despatch">🚚 Despatch</a><a href="/stock">📊 Stock</a><a href="/sales">💰 Sales</a><a href="/report">📄 Report</a><a href="/whatsapp">💬 WhatsApp</a><a href="/logout">Logout</a></div>
REPLACE_BODY
<p style="text-align:center;color:#888;font-size:13px">MillPro SA v2.0 FULL - Python - Done Once, Presentation Ready | Grades: XXXX &lt; S5 &lt; S7 &lt; S10 &lt; S12 | SANS 1783</p></body></html>
"""

def page(content):
    html = BASE.replace("REPLACE_BODY", content)
    return render_template_string(html, user=session.get("user",""), role=session.get("role",""))

def login_required():
    if "user" not in session: return redirect("/login")
    return None

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        con=db(); u=con.execute("SELECT * FROM users WHERE username=? AND password=?", (request.form["u"], request.form["p"])).fetchone(); con.close()
        if u: session["user"]=u["username"]; session["role"]=u["role"]; return redirect("/")
        return "Wrong login. Try sbusiso / millpro123 <a href='/login'>Back</a>"
    return page("""<div class="card"><h2>Login - MillPro SA FULL</h2><form method="post"><input name="u" placeholder="Username - sbusiso"><input name="p" type="password" placeholder="Password - millpro123"><button>Login</button></form><p>Owner: sbusiso / millpro123<br>Manager: manager / manager123<br>Sawyer: sawyer / sawyer123<br>Kiln: kiln / kiln123<br>Despatch: despatch / despatch123<br><i>Security to be changed later as agreed</i></p></div>""")

@app.route("/logout")
def logout(): session.clear(); return redirect("/login")

@app.route("/")
def home():
    r=login_required()
    if r: return r
    con=db()
    logs=con.execute("SELECT COUNT(*) c, COALESCE(SUM(volume),0) v FROM logs").fetchone()
    stock=con.execute("SELECT COALESCE(SUM(qty),0) q, COALESCE(SUM(qty*price),0) v FROM stock").fetchone()
    sales=con.execute("SELECT COALESCE(SUM(total),0) t, COUNT(*) c FROM sales").fetchone()
    kiln=con.execute("SELECT COUNT(*) c FROM kiln WHERE status='Drying'").fetchone()
    wet=con.execute("SELECT COALESCE(SUM(boards_cut),0) b FROM wetmill").fetchone()
    desp=con.execute("SELECT COALESCE(SUM(amount),0) a, COUNT(*) c FROM despatch").fetchone()
    grades=con.execute("SELECT grade, SUM(qty) q FROM stock GROUP BY grade ORDER BY grade").fetchall()
    con.close()
    gtext="<br>".join([f"<span class='badge b-{g['grade']}'>{g['grade']}</span> : {g['q']} boards" for g in grades]) or "No stock yet - Add in Stock"
    return page(f"""
    <div class="kpi"><div>Logs<br><b>{logs['c']}</b></div><div>Volume<br><b>{logs['v']:.1f} m³</b></div><div>Boards Cut<br><b>{wet['b']}</b></div><div>Stock<br><b>{stock['q']}</b></div><div>Sales<br><b>R{sales['t']:.0f}</b></div><div>Despatched<br><b>{desp['c']} trucks</b></div></div>
    <div class="card"><h2>🏭 Conglomerate Flow - Log to Money</h2><p><b>Logyard ➜ Wetmill ➜ Stacking ➜ Kiln ➜ Recovery ➜ Drymill ➜ Despatch ➜ Sales</b></p><p>Kilns Drying: <b>{kiln['c']}</b> | Stock Value: <b>R{stock['v']:.0f}</b> | Despatch Value: <b>R{desp['a']:.0f}</b></p></div>
    <div class="card"><h2>📊 Stock By SA Grade - SANS 1783</h2><p>{gtext}</p><div class="grade-desc"><b>XXXX</b> = Pallets, Crates, Packaging, Fencing - Non-structural, Cheapest, Many Knots, LOWEST<br><b>S5</b> = Light Structural - Battens, Brandering<br><b>S7</b> = STANDARD - Roof Trusses, Rafters - <b>MONEY GRADE - 60% of Profit</b><br><b>S10</b> = Heavy Beams, Long Spans<br><b>S12</b> = Extra Heavy, Rare, Most Expensive</div></div>
    <div class="card"><h2>✅ Test With Real Data At The Mill - Do This Order</h2><p>1. Logyard: Pine 4.2m x 28cm<br>2. Wetmill: Boards Cut 312, Recovery 58%<br>3. Stacking: Packs 18, Boards 1850<br>4. Kiln: Kiln 1, 65°C, Moisture 12%<br>5. Recovery: Boards 240, Recovery 68%<br>6. Drymill: Planed 420, Grade XXXX 50, A 180, B 210, C 30<br>7. Stock: Add XXXX 38x76, 100 boards @ R35<br>8. Sales: Sell XXXX to Pallet Maker, 50 @ R35<br>9. Despatch: Truck #104<br>10. WhatsApp + Report</p></div>
    """)

@app.route("/logyard", methods=["GET","POST"])
def logyard():
    r=login_required()
    if r: return r
    if request.method=="POST":
        L=float(request.form["length"] or 0); D=float(request.form["diam"] or 0); vol=round(math.pi*(D/200)**2*L,3)
        con=db(); con.execute("INSERT INTO logs VALUES (NULL,?,?,?,?,?,?,?)", (request.form["species"],L,D,vol,request.form["supplier"],datetime.date.today().isoformat(),"eManzana Mill")); con.commit(); con.close(); return redirect("/logyard")
    con=db(); rows=con.execute("SELECT * FROM logs ORDER BY id DESC LIMIT 100").fetchall(); con.close()
    rows_html="".join([f"<tr><td>{x['species']}</td><td>{x['length']}m x {x['diam']}cm</td><td><b>{x['volume']} m³</b></td><td>{x['supplier']}</td><td>{x['date']}</td></tr>" for x in rows]) or "<tr><td>No logs yet</td></tr>"
    return page(f"""<div class="card"><h2>🪵 Logyard - Add Real Log</h2><form method="post"><select name="species"><option>Pine</option><option>Kiaat</option><option>Meranti</option><option>Gum</option><option>Other</option></select><input name="length" type="number" step="0.1" placeholder="Length (m) e.g 4.2" required><input name="diam" type="number" placeholder="Diameter (cm) e.g 28" required><input name="supplier" placeholder="Truck / Supplier"><button>Add Log - Volume Auto = π × r² × L (Python)</button></form></div><div class="card"><h2>Logs In Yard</h2><table><tr><th>Species</th><th>Size</th><th>Volume</th><th>Supplier</th><th>Date</th></tr>{rows_html}</table></div>""")

@app.route("/wetmill", methods=["GET","POST"])
def wetmill():
    r=login_required()
    if r: return r
    if request.method=="POST":
        con=db(); con.execute("INSERT INTO wetmill VALUES (NULL,?,?,?,?,?,?)", (request.form["species"],int(request.form["boards"] or 0),float(request.form["recovery"] or 0),request.form["blade"],request.form["operator"],datetime.date.today().isoformat())); con.commit(); con.close(); return redirect("/wetmill")
    con=db(); rows=con.execute("SELECT * FROM wetmill ORDER BY id DESC").fetchall(); con.close()
    rows_html="".join([f"<tr><td>{x['log_species']}</td><td>{x['boards_cut']}</td><td>{x['recovery']}%</td><td>{x['blade']}</td><td>{x['operator']}</td><td>{x['date']}</td></tr>" for x in rows]) or "<tr><td>No data</td></tr>"
    return page(f"""<div class="card"><h2>🪚 Wetmill - Sawing Line</h2><form method="post"><select name="species"><option>Pine</option><option>Kiaat</option><option>Meranti</option></select><input name="boards" type="number" placeholder="Boards Cut e.g 312" required><input name="recovery" type="number" placeholder="Recovery % e.g 58"><select name="blade"><option>Blade Good</option><option>Blade Dull - Change!</option><option>Blade Broken</option></select><input name="operator" placeholder="Sawyer Name"><button>Save Wetmill</button></form></div><div class="card"><table><tr><th>Species</th><th>Boards</th><th>Recovery</th><th>Blade</th><th>Operator</th><th>Date</th></tr>{rows_html}</table></div>""")

@app.route("/stacking", methods=["GET","POST"])
def stacking():
    r=login_required()
    if r: return r
    if request.method=="POST":
        con=db(); con.execute("INSERT INTO stacking VALUES (NULL,?,?,?,?,?)", (int(request.form["packs"] or 0),int(request.form["boards"] or 0),request.form["team"],request.form["sticker"],datetime.date.today().isoformat())); con.commit(); con.close(); return redirect("/stacking")
    con=db(); rows=con.execute("SELECT * FROM stacking ORDER BY id DESC").fetchall(); con.close()
    rows_html="".join([f"<tr><td>{x['packs']}</td><td>{x['boards']}</td><td>{x['team']}</td><td>{x['sticker']}</td><td>{x['date']}</td></tr>" for x in rows]) or "<tr><td>No data</td></tr>"
    return page(f"""<div class="card"><h2>📦 Stacking - For Kiln</h2><p>Sticker spacing MUST be correct, else boards warp in kiln. Wood Science rule!</p><form method="post"><input name="packs" type="number" placeholder="Packs Stacked e.g 18"><input name="boards" type="number" placeholder="Boards Stacked e.g 1850"><input name="team" placeholder="Stacking Team"><select name="sticker"><option>Sticker Spacing Correct ✅</option><option>Sticker Spacing WRONG ❌ - Fix!</option></select><button>Save Stacking</button></form></div><div class="card"><table><tr><th>Packs</th><th>Boards</th><th>Team</th><th>Sticker</th><th>Date</th></tr>{rows_html}</table></div>""")

@app.route("/kiln", methods=["GET","POST"])
def kiln():
    r=login_required()
    if r: return r
    if request.method=="POST":
        con=db(); con.execute("INSERT INTO kiln VALUES (NULL,?,?,?,?,?,?,?,?,?)", (request.form["kiln"],request.form["species"],float(request.form["temp"] or 0),float(request.form["hum"] or 0),float(request.form["moist"] or 0),float(request.form["target"] or 10),int(request.form["days"] or 0),"Drying",datetime.date.today().isoformat())); con.commit(); con.close(); return redirect("/kiln")
    con=db(); rows=con.execute("SELECT * FROM kiln ORDER BY id DESC").fetchall(); con.close()
    rows_html=""
    for x in rows:
        warn="✅ READY - Take Out!" if x["moisture"]<=x["target"] else f"⏳ {x['days_left']} days left - DO NOT TAKE OUT, will warp/crack!"
        rows_html+=f"<tr><td>{x['kiln_no']}</td><td>{x['species']}</td><td>{x['temp']}°C</td><td>{x['humidity']}%</td><td>{x['moisture']}% / Target {x['target']}%</td><td>{warn}</td></tr>"
    return page(f"""<div class="card"><h2>🔥 Kiln - Wood Science - Moisture Control</h2><p><b>Rule:</b> Pine 10-12%, Kiaat 10-12%. If 14%+, DO NOT take out. Boards will warp = R10,000 lost. XXXX grade can go out at 14-16% for pallets, S7/S10 MUST be 10-12%.</p><form method="post"><select name="kiln"><option>Kiln 1</option><option>Kiln 2</option><option>Kiln 3</option></select><select name="species"><option>Pine</option><option>Kiaat</option><option>Meranti</option></select><input name="temp" type="number" placeholder="Temp °C e.g 65"><input name="hum" type="number" placeholder="Humidity % e.g 45"><input name="moist" type="number" placeholder="Moisture % e.g 12"><input name="target" type="number" placeholder="Target % e.g 10"><input name="days" type="number" placeholder="Days Left e.g 3"><button>Add Kiln Reading</button></form></div><div class="card"><table><tr><th>Kiln</th><th>Species</th><th>Temp</th><th>Hum</th><th>Moisture</th><th>Status</th></tr>{rows_html or '<tr><td>No kiln data</td></tr>'}</table></div>""")

@app.route("/recovery", methods=["GET","POST"])
def recovery():
    r=login_required()
    if r: return r
    if request.method=="POST":
        con=db(); con.execute("INSERT INTO recovery VALUES (NULL,?,?,?,?,?)", (int(request.form["boards"] or 0),float(request.form["offcuts"] or 0),float(request.form["rate"] or 0),float(request.form["waste"] or 0),datetime.date.today().isoformat())); con.commit(); con.close(); return redirect("/recovery")
    con=db(); rows=con.execute("SELECT * FROM recovery ORDER BY id DESC").fetchall(); avg=con.execute("SELECT COALESCE(AVG(recovery_rate),0) a FROM recovery").fetchone(); con.close()
    rows_html="".join([f"<tr><td>{x['boards_resaw']}</td><td>{x['offcuts_tons']} tons</td><td>{x['recovery_rate']}%</td><td>{x['waste']}%</td><td>{x['date']}</td></tr>" for x in rows]) or "<tr><td>No data</td></tr>"
    return page(f"""<div class="card"><h2>♻️ Recovery Mill - Re-saw & Waste</h2><p>Average Recovery: <b>{avg['a']:.1f}%</b> | Target 70% | If below 70%, you lose money!</p><form method="post"><input name="boards" type="number" placeholder="Boards Re-sawed e.g 240"><input name="offcuts" type="number" step="0.1" placeholder="Offcuts to Chips Tons e.g 1.2"><input name="rate" type="number" placeholder="Recovery Rate % e.g 68"><input name="waste" type="number" placeholder="Waste % e.g 8"><button>Save Recovery</button></form></div><div class="card"><table><tr><th>Re-sawed</th><th>Offcuts</th><th>Recovery</th><th>Waste</th><th>Date</th></tr>{rows_html}</table></div>""")

@app.route("/drymill", methods=["GET","POST"])
def drymill():
    r=login_required()
    if r: return r
    if request.method=="POST":
        con=db(); con.execute("INSERT INTO drymill VALUES (NULL,?,?,?,?,?,?,?)", (int(request.form["planed"] or 0),int(request.form["a"] or 0),int(request.form["b"] or 0),int(request.form["c"] or 0),int(request.form["xxxx"] or 0),float(request.form["moist"] or 0),datetime.date.today().isoformat())); con.commit(); con.close(); return redirect("/drymill")
    con=db(); rows=con.execute("SELECT * FROM drymill ORDER BY id DESC").fetchall(); con.close()
    rows_html="".join([f"<tr><td>{x['boards_planed']}</td><td>{x['grade_a']}</td><td>{x['grade_b']}</td><td>{x['grade_c']}</td><td>{x['grade_xxxx']}</td><td>{x['moisture']}%</td><td>{x['date']}</td></tr>" for x in rows]) or "<tr><td>No data</td></tr>"
    return page(f"""<div class="card"><h2>✨ Drymill - Planer & Grading</h2><p>Here boards get graded: XXXX for pallets, A/B/C for S5/S7/S10. A Grade = 2x price of C Grade.</p><form method="post"><input name="planed" type="number" placeholder="Boards Planed e.g 420"><input name="a" type="number" placeholder="A Grade (S10) e.g 180"><input name="b" type="number" placeholder="B Grade (S7) e.g 210"><input name="c" type="number" placeholder="C Grade (S5) e.g 30"><input name="xxxx" type="number" placeholder="XXXX Grade (Pallets) e.g 50"><input name="moist" type="number" placeholder="Moisture % e.g 10"><button>Save Drymill</button></form></div><div class="card"><table><tr><th>Planed</th><th>A (S10)</th><th>B (S7)</th><th>C (S5)</th><th>XXXX</th><th>Moisture</th><th>Date</th></tr>{rows_html}</table></div>""")

@app.route("/stock", methods=["GET","POST"])
def stock():
    r=login_required()
    if r: return r
    if request.method=="POST":
        con=db(); con.execute("INSERT INTO stock VALUES (NULL,?,?,?,?,?,?)", (request.form["grade"],request.form["size"],int(request.form["qty"] or 0),float(request.form["price"] or 0),request.form["wetdry"],datetime.date.today().isoformat())); con.commit(); con.close(); return redirect("/stock")
    con=db(); rows=con.execute("SELECT * FROM stock ORDER BY id DESC").fetchall(); total=con.execute("SELECT COALESCE(SUM(qty*price),0) v, COALESCE(SUM(qty),0) q FROM stock").fetchone(); s7=con.execute("SELECT COALESCE(SUM(qty),0) q FROM stock WHERE grade='S7'").fetchone(); xxxx=con.execute("SELECT COALESCE(SUM(qty),0) q FROM stock WHERE grade='XXXX'").fetchone(); con.close()
    rows_html="".join([f"<tr><td><span class='badge b-{x['grade']}'>{x['grade']}</span></td><td>{x['size']}</td><td>{x['qty']}</td><td>R{x['price']}</td><td>R{x['qty']*x['price']:.0f}</td><td>{x['wetdry']}</td></tr>" for x in rows]) or "<tr><td>No stock</td></tr>"
    alert=""
    if total['q']>0:
        if s7['q']<50: alert+=f"<p style='color:red'><b>⚠️ LOW: S7 only {s7['q']} boards!</b></p>"
        if xxxx['q']<50: alert+=f"<p style='color:orange'><b>⚠️ LOW: XXXX only {xxxx['q']} boards - Pallet makers will come!</b></p>"
    grade_opts="".join([f"<option>{g}</option>" for g in GRADES])
    size_opts="".join([f"<option>{s}</option>" for s in SIZES])
    return page(f"""<div class="card"><h2>📊 Stock - SA Grades XXXX / S5 / S7 / S10 / S12</h2><div class="grade-desc"><b>XXXX</b> = Pallets, Crates, Packaging - Cheapest, R30-R40/board<br><b>S5</b> = Battens, Brandering<br><b>S7</b> = Roof Trusses - MONEY GRADE<br><b>S10 / S12</b> = Heavy Beams</div><form method="post"><select name="grade">{grade_opts}</select><select name="size">{size_opts}</select><input name="qty" type="number" placeholder="Qty Boards" required><input name="price" type="number" placeholder="Price per Board R - XXXX ~35, S5 ~55, S7 ~85, S10 ~120" required><select name="wetdry"><option>Wet / Green</option><option>Dry - Ready</option></select><button>Add To Stock</button></form></div><div class="card"><h2>Current Stock - {total['q']} boards - Value R{total['v']:.0f}</h2>{alert}<table><tr><th>Grade</th><th>Size</th><th>Qty</th><th>Price</th><th>Total</th><th>Wet/Dry</th></tr>{rows_html}</table></div>""")

@app.route("/sales", methods=["GET","POST"])
def sales():
    r=login_required()
    if r: return r
    if request.method=="POST":
        q=int(request.form["qty"] or 0); p=float(request.form["price"] or 0); total=q*p; grade=request.form["grade"]
        con=db(); con.execute("INSERT INTO sales VALUES (NULL,?,?,?,?,?,?,?)", (request.form["customer"],grade,request.form["size"],q,p,total,datetime.date.today().isoformat()))
        left=q
        for row in con.execute("SELECT * FROM stock WHERE grade=? ORDER BY id", (grade,)).fetchall():
            if left<=0: break
            take=min(row["qty"],left); con.execute("UPDATE stock SET qty=qty-? WHERE id=?", (take,row["id"])); left-=take
        con.execute("DELETE FROM stock WHERE qty<=0"); con.commit(); con.close(); return redirect("/sales")
    con=db(); rows=con.execute("SELECT * FROM sales ORDER BY id DESC").fetchall(); total=con.execute("SELECT COALESCE(SUM(total),0) t FROM sales").fetchone(); con.close()
    rows_html="".join([f"<tr><td>{x['customer']}</td><td><span class='badge b-{x['grade']}'>{x['grade']}</span></td><td>{x['size']}</td><td>{x['qty']}</td><td>R{x['price']}</td><td>R{x['total']:.0f}</td></tr>" for x in rows]) or "<tr><td>No sales</td></tr>"
    grade_opts="".join([f"<option>{g}</option>" for g in GRADES]); size_opts="".join([f"<option>{s}</option>" for s in SIZES])
    return page(f"""<div class="card"><h2>💰 Sales - Sell By Grade</h2><p>Sell XXXX to pallet makers, S7 to furniture / hardware, S10 to builders. Stock auto-reduces!</p><form method="post"><input name="customer" placeholder="Customer - e.g Pallet Maker / Furniture Workshop" required><select name="grade">{grade_opts}</select><select name="size">{size_opts}</select><input name="qty" type="number" placeholder="Qty Boards" required><input name="price" type="number" placeholder="Price per Board R" required><button>Sell - Stock Auto-Reduces</button></form></div><div class="card"><h2>Sales - Total R{total['t']:.0f}</h2><table><tr><th>Customer</th><th>Grade</th><th>Size</th><th>Qty</th><th>Price</th><th>Total</th></tr>{rows_html}</table></div>""")

@app.route("/despatch", methods=["GET","POST"])
def despatch():
    r=login_required()
    if r: return r
    if request.method=="POST":
        con=db(); con.execute("INSERT INTO despatch VALUES (NULL,?,?,?,?,?,?,?)", (request.form["order"],request.form["cust"],int(request.form["boards"] or 0),request.form["grade"],request.form["truck"],float(request.form["amt"] or 0),datetime.date.today().isoformat())); con.commit(); con.close(); return redirect("/despatch")
    con=db(); rows=con.execute("SELECT * FROM despatch ORDER BY id DESC").fetchall(); con.close()
    rows_html="".join([f"<tr><td>{x['order_no']}</td><td>{x['customer']}</td><td>{x['boards']}</td><td>{x['grade']}</td><td>{x['truck']}</td><td>R{x['amount']:.0f}</td></tr>" for x in rows]) or "<tr><td>No despatch</td></tr>"
    grade_opts="".join([f"<option>{g}</option>" for g in GRADES])
    return page(f"""<div class="card"><h2>🚚 Despatch - Truck Loading</h2><form method="post"><input name="order" placeholder="Order No e.g #104"><input name="cust" placeholder="Customer"><input name="boards" type="number" placeholder="Boards"><select name="grade">{grade_opts}</select><input name="truck" placeholder="Truck Reg"><input name="amt" type="number" placeholder="Amount R"><button>Despatch Truck</button></form></div><div class="card"><table><tr><th>Order</th><th>Customer</th><th>Boards</th><th>Grade</th><th>Truck</th><th>Amount</th></tr>{rows_html}</table></div>""")

@app.route("/whatsapp")
def whatsapp():
    r=login_required()
    if r: return r
    con=db(); logs=con.execute("SELECT COUNT(*) c FROM logs").fetchone(); sales=con.execute("SELECT COALESCE(SUM(total),0) t FROM sales").fetchone(); stock=con.execute("SELECT COALESCE(SUM(qty),0) q FROM stock").fetchone(); con.close()
    msg=f"MillPro SA Daily - eManzana Mill: Logs {logs['c']}, Stock {stock['q']} boards (XXXX/S5/S7/S10), Sales R{sales['t']:.0f}. Kiln check done. - Sbusiso Malambe, BSc Wood Science"
    link="https://wa.me/?text="+urllib.parse.quote(msg)
    return page(f"""<div class="card"><h2>💬 WhatsApp Daily Summary</h2><p>{msg}</p><a class="btn" href="{link}" target="_blank">📲 Send On WhatsApp</a></div>""")

@app.route("/report")
def report():
    r=login_required()
    if r: return r
    con=db(); sales=con.execute("SELECT COALESCE(SUM(total),0) t, COUNT(*) c FROM sales").fetchone(); stock=con.execute("SELECT COALESCE(SUM(qty*price),0) v, COALESCE(SUM(qty),0) q FROM stock").fetchone(); logs=con.execute("SELECT COUNT(*) c, COALESCE(SUM(volume),0) v FROM logs").fetchone(); grades=con.execute("SELECT grade, SUM(qty) q FROM stock GROUP BY grade").fetchall(); con.close()
    gtxt="\n".join([f"{g['grade']}: {g['q']} boards" for g in grades])
    txt=f"""MillPro SA - FULL MONTHLY REPORT
Mill: eManzana Mill | Founder: Sbusiso Malambe - BSc Wood Science
Date: {datetime.date.today()}

Logs: {logs['c']} logs, {logs['v']:.2f} m3
Stock: {stock['q']} boards, Value R{stock['v']:.0f}
Stock By Grade:
{gtxt}
Sales: {sales['c']} orders, Total R{sales['t']:.0f}
Grades: XXXX < S5 < S7 < S10 < S12 - SANS 1783 Compliant
XXXX = Pallets/Crates, S7 = Roof Trusses (Money Grade)

For Bank / SARS / Owner - Generated by Python - MillPro SA FULL
"""
    return send_file(io.BytesIO(txt.encode()), mimetype="text/plain", as_attachment=True, download_name="MillPro_FULL_Report.txt")

if __name__=="__main__":
    print("MillPro SA FULL Running - http://127.0.0.1:5000 - sbusiso / millpro123")
    app.run(debug=True)
