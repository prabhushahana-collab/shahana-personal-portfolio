"""SHAHANA portfolio - Flask + SQLite backend.
Public site at /, admin at /admin. Secrets come from environment variables only."""
import os, re, sqlite3, secrets
from flask import Flask, g, render_template, request, jsonify, session, redirect, url_for, abort
from werkzeug.security import generate_password_hash, check_password_hash

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get("DATABASE_PATH", os.path.join(BASE, "portfolio.db"))
GITHUB = "https://github.com/prabhushahana-collab"
LINKEDIN = "https://www.linkedin.com/in/shahana-prabhu-22736a385"

app = Flask(__name__)
app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
                  SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                  SESSION_COOKIE_SECURE=bool(os.environ.get("RENDER")))
ADMIN_USER = os.environ.get("ADMIN_USERNAME", "admin")
_pw = os.environ.get("ADMIN_PASSWORD")
ADMIN_HASH = generate_password_hash(_pw) if _pw else None  # password is hashed in memory, never stored in plain text

# Editable fields per table (whitelist used by the admin CRUD API)
ENT = {
    "projects": ["name", "tagline", "description", "category", "tags", "github_url", "sort"],
    "skills": ["name", "kind", "sort"],
    "certificates": ["title", "category", "detail", "sort"],
    "achievements": ["title", "detail", "kind", "sort"],
}

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB); g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(_):
    d = g.pop("db", None)
    if d: d.close()

SEED = {
 "projects": [
  ("KalviInai", "One State. Two Languages. Equal Learning Opportunities.", "A bilingual educational platform concept focused on Tamil and English learning resources.", "Education Concept", "Bilingual,Tamil,English,Concept"),
  ("Smart Notes", "", "A notes management web application built using Flask and SQLite.", "Web Application", "Flask,SQLite,Python"),
  ("Team Availability Tracker", "", "A team coordination application for managing and viewing member availability.", "Web Application", "Team Coordination,Web App"),
  ("Coffee Rating Application", "", "A web application that allows users to submit and store coffee ratings using SQLite.", "Web Application", "SQLite,Web App"),
  ("Random Quote Generator", "", "A quote generator that retrieves quotes using an external API.", "API Project", "External API,Web App"),
  ("MEDTRIP SHIELD", "", "A healthcare and travel-related project. Detailed description to be added once the exact scope is confirmed.", "Healthcare / Travel", "Healthcare,Travel"),
 ],
 "skills": [(s, "technical") for s in ["C","C++","Java","Python","HTML","CSS","JavaScript","SQL","Data Structures (Basic)","Operating Systems (Basic)","OOSE (Basic)"]]
         + [(s, "non-technical") for s in ["Communication","Teamwork","Problem Solving","Confidence","Adaptability","Quick Learning","Time Management","Collaboration"]],
 "certificates": [
  ("Java", "NPTEL", "Score: 79%"), ("Object-Oriented Programming", "NPTEL", "Score: 80%"),
  ("Python for Data Science", "NPTEL", ""), ("The Joy of Computing Using Python", "NPTEL", ""),
  ("Virtual Work Internship", "Internship", "Full Stack Development"), ("RISE Internship", "Internship", ""),
  ("YUVA Internship", "Internship", "Junior Mobile App Developer"),
  ("Cybersecurity", "Technical Certification", ""), ("Web Development", "Technical Certification", ""),
  ("GUVI Data Science Fundamentals Workshop", "Technical Certification", ""),
  ("50+ Certification Courses Completed", "Additional Learning", ""),
 ],
 "achievements": [
  ("Virtual Work Internship - Full Stack Development", "", "Internship"),
  ("RISE Internship", "", "Internship"),
  ("YUVA Internship - Junior Mobile App Developer", "", "Internship"),
  ("NPTEL Java (79%) and Object-Oriented Programming (80%)", "", "Certification"),
  ("NPTEL Python for Data Science and The Joy of Computing Using Python", "", "Certification"),
  ("GUVI Data Science Fundamentals Workshop", "", "Workshop"),
  ("Completed 50+ certification courses", "", "Learning"),
  ("Built six academic and personal projects", "Notes, availability, coffee ratings, quotes, KalviInai and MEDTRIP SHIELD", "Project"),
 ],
}

def init_db():
    c = sqlite3.connect(DB)
    c.executescript("""
    CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY, name TEXT, tagline TEXT, description TEXT, category TEXT, tags TEXT, github_url TEXT, sort INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS skills(id INTEGER PRIMARY KEY, name TEXT, kind TEXT, sort INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS certificates(id INTEGER PRIMARY KEY, title TEXT, category TEXT, detail TEXT, sort INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS achievements(id INTEGER PRIMARY KEY, title TEXT, detail TEXT, kind TEXT, sort INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, name TEXT, email TEXT, subject TEXT, message TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
    """)
    if not c.execute("SELECT 1 FROM projects").fetchone():  # seed only on first run
        for i, p in enumerate(SEED["projects"]):
            c.execute("INSERT INTO projects(name,tagline,description,category,tags,github_url,sort) VALUES(?,?,?,?,?,?,?)", (*p, GITHUB, i))
        for i, s in enumerate(SEED["skills"]):
            c.execute("INSERT INTO skills(name,kind,sort) VALUES(?,?,?)", (*s, i))
        for i, s in enumerate(SEED["certificates"]):
            c.execute("INSERT INTO certificates(title,category,detail,sort) VALUES(?,?,?,?)", (*s, i))
        for i, s in enumerate(SEED["achievements"]):
            c.execute("INSERT INTO achievements(title,detail,kind,sort) VALUES(?,?,?,?)", (*s, i))
    c.commit(); c.close()

init_db()

def rows(t):
    return [dict(r) for r in db().execute(f"SELECT * FROM {t} ORDER BY sort, id")]

@app.route("/")
def index():
    cert_groups = {}
    for c in rows("certificates"):
        cert_groups.setdefault(c["category"], []).append(c)
    sk = rows("skills")
    return render_template("index.html", projects=rows("projects"), cert_groups=cert_groups,
        tech=[s for s in sk if s["kind"] == "technical"], soft=[s for s in sk if s["kind"] != "technical"],
        achievements=rows("achievements"), github=GITHUB, linkedin=LINKEDIN)

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

@app.post("/api/contact")
def contact():
    d = request.get_json(silent=True) or {}
    name, email, subject, msg = (str(d.get(k, "")).strip() for k in ("name", "email", "subject", "message"))
    if not (1 <= len(name) <= 100 and EMAIL.match(email) and len(email) <= 150
            and 1 <= len(subject) <= 150 and 5 <= len(msg) <= 2000):
        return jsonify(ok=False, error="Please check all fields and try again."), 400
    db().execute("INSERT INTO messages(name,email,subject,message) VALUES(?,?,?,?)", (name, email, subject, msg))
    db().commit()
    return jsonify(ok=True)

# ---------- Admin ----------
def authed(): return session.get("admin") is True

@app.route("/admin/login", methods=["GET", "POST"])
def login():
    err = None
    if request.method == "POST":
        if ADMIN_HASH and request.form.get("username") == ADMIN_USER and check_password_hash(ADMIN_HASH, request.form.get("password", "")):
            session.clear(); session["admin"] = True; session["csrf"] = secrets.token_hex(16)
            return redirect(url_for("admin"))
        err = "Invalid credentials." if ADMIN_HASH else "Admin is disabled: set ADMIN_PASSWORD in your environment."
    return render_template("login.html", error=err)

@app.route("/admin/logout")
def logout():
    session.clear(); return redirect(url_for("index"))

@app.route("/admin")
def admin():
    if not authed(): return redirect(url_for("login"))
    return render_template("admin.html", csrf=session["csrf"], ent=ENT)

def guard():
    if not authed(): abort(401)
    if request.method != "GET" and request.headers.get("X-CSRF") != session.get("csrf"): abort(403)

def clean(table, d):
    out = {}
    for f in ENT[table]:
        v = d.get(f, "")
        if f == "sort":
            out[f] = int(v) if str(v).lstrip("-").isdigit() else 0
        else:
            v = str(v).strip()[:1000]
            if f == "github_url" and v and not v.startswith("https://"): abort(400)
            out[f] = v
    return out

@app.route("/admin/api/<table>", methods=["GET", "POST"])
@app.route("/admin/api/<table>/<int:rid>", methods=["PUT", "DELETE"])
def crud(table, rid=None):
    guard()
    if table == "messages":
        if request.method == "GET": return jsonify([dict(r) for r in db().execute("SELECT * FROM messages ORDER BY id DESC")])
        if request.method == "DELETE":
            db().execute("DELETE FROM messages WHERE id=?", (rid,)); db().commit(); return jsonify(ok=True)
        abort(405)
    if table not in ENT: abort(404)
    if request.method == "GET": return jsonify(rows(table))
    if request.method == "DELETE":
        db().execute(f"DELETE FROM {table} WHERE id=?", (rid,))
    else:
        v = clean(table, request.get_json(silent=True) or {}); cols = list(v)
        if request.method == "POST":
            db().execute(f"INSERT INTO {table}({','.join(cols)}) VALUES({','.join('?'*len(cols))})", list(v.values()))
        else:
            db().execute(f"UPDATE {table} SET {','.join(c+'=?' for c in cols)} WHERE id=?", [*v.values(), rid])
    db().commit(); return jsonify(ok=True)

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
