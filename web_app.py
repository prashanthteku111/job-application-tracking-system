from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def get_connection():
    return sqlite3.connect("database.db")

@app.route("/")
def home():
    search_type = request.args.get("type")
    query = request.args.get("query")

    conn = get_connection()
    cursor = conn.cursor()

    if search_type and query:
        if search_type == "company":
            cursor.execute("""
            SELECT ja.id, c.company_name, ja.job_role, ja.status, ja.notes
            FROM job_applications ja
            JOIN companies c ON ja.company_id = c.id
            WHERE c.company_name LIKE ?
            """, (f"%{query}%",))
        elif search_type == "status":
            cursor.execute("""
            SELECT ja.id, c.company_name, ja.job_role, ja.status, ja.notes
            FROM job_applications ja
            JOIN companies c ON ja.company_id = c.id
            WHERE ja.status LIKE ?
            """, (f"%{query}%",))
        applications = cursor.fetchall()
    else:
        cursor.execute("""
        SELECT ja.id, c.company_name, ja.job_role, ja.status, ja.notes
        FROM job_applications ja
        JOIN companies c ON ja.company_id = c.id
        """)
        applications = cursor.fetchall()

    conn.close()
    return render_template("index.html", applications=applications)


@app.route("/add", methods=["POST"])
def add_application():
    company = request.form["company"]
    role = request.form["role"]
    status = request.form["status"]
    notes = request.form["notes"]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO companies (company_name) VALUES (?)",
        (company,)
    )
    company_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO job_applications
        (user_id, company_id, job_role, status, applied_date, notes)
        VALUES (1, ?, ?, ?, DATE('now'), ?)
    """, (company_id, role, status, notes))

    conn.commit()
    conn.close()

    return redirect("/")
@app.route("/delete/<int:app_id>", methods=["POST"])
def delete_application(app_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM job_applications WHERE id = ?",
        (app_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/update/<int:app_id>", methods=["POST"])
def update_status(app_id):
    new_status = request.form["status"]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE job_applications
        SET status = ?, last_updated = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (new_status, app_id))

    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/analytics")
def analytics():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM job_applications")
    total = cursor.fetchone()[0]

    cursor.execute("""
    SELECT status, COUNT(*)
    FROM job_applications
    GROUP BY status
    """)
    status_data = cursor.fetchall()

    conn.close()

    return render_template(
        "analytics.html",
        total=total,
        status_data=status_data
    )

if __name__ == "__main__":
    app.run(debug=True)
