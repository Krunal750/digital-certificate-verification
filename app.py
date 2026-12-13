from flask import Flask, render_template, request, redirect, url_for, flash, send_file
import sqlite3
from pathlib import Path
from io import BytesIO
from datetime import date
import qrcode

app = Flask(__name__)
app.secret_key = "change-this-demo-secret"
DB_PATH = Path(__file__).with_name("certificates.db")

def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS certificates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                certificate_id TEXT UNIQUE NOT NULL,
                student_name TEXT NOT NULL,
                course_name TEXT NOT NULL,
                issue_date TEXT NOT NULL,
                grade TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Valid'
            )
        """)
        if conn.execute("SELECT COUNT(*) FROM certificates").fetchone()[0] == 0:
            conn.executemany("""
                INSERT INTO certificates
                (certificate_id, student_name, course_name, issue_date, grade, status)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [
                ("BCA2026-0001", "Rahul Sharma", "Bachelor of Computer Applications", "2026-12-01", "A", "Valid"),
                ("BCA2026-0002", "Priya Patil", "Web Development Workshop", "2026-11-20", "A+", "Valid"),
                ("BCA2026-0003", "Amit Verma", "Python Programming Course", "2026-10-15", "B", "Revoked")
            ])

@app.route("/")
def index():
    query = request.args.get("q", "").strip()
    result = None
    searched = bool(query)
    if query:
        with connect_db() as conn:
            result = conn.execute(
                "SELECT * FROM certificates WHERE certificate_id = ?", (query.upper(),)
            ).fetchone()
    with connect_db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM certificates").fetchone()[0]
        valid = conn.execute("SELECT COUNT(*) FROM certificates WHERE status='Valid'").fetchone()[0]
    return render_template("index.html", result=result, searched=searched, query=query, total=total, valid=valid)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        data = [request.form.get(k, "").strip() for k in
                ("certificate_id", "student_name", "course_name", "issue_date", "grade")]
        certificate_id, student_name, course_name, issue_date, grade = data
        if not all(data):
            flash("Please complete every field.", "error")
        else:
            try:
                with connect_db() as conn:
                    conn.execute("""
                        INSERT INTO certificates
                        (certificate_id, student_name, course_name, issue_date, grade, status)
                        VALUES (?, ?, ?, ?, ?, 'Valid')
                    """, (certificate_id.upper(), student_name, course_name, issue_date, grade))
                flash("Certificate added successfully.", "success")
            except sqlite3.IntegrityError:
                flash("That certificate ID already exists. Use a unique ID.", "error")
        return redirect(url_for("admin"))
    with connect_db() as conn:
        certificates = conn.execute("SELECT * FROM certificates ORDER BY id DESC").fetchall()
    return render_template("admin.html", certificates=certificates, today=date.today().isoformat())

@app.route("/revoke/<certificate_id>", methods=["POST"])
def revoke(certificate_id):
    with connect_db() as conn:
        conn.execute("UPDATE certificates SET status='Revoked' WHERE certificate_id=?", (certificate_id,))
    flash("Certificate status updated to Revoked.", "success")
    return redirect(url_for("admin"))

@app.route("/qr/<certificate_id>")
def qr_code(certificate_id):
    verification_url = url_for("index", q=certificate_id, _external=True)
    img = qrcode.make(verification_url)
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return send_file(buffer, mimetype="image/png", download_name=f"{certificate_id}.png")

# Create the database table when the app starts, including on Render.
init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)