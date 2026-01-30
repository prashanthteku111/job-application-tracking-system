import sqlite3
VALID_STATUSES = ["Applied", "Interview", "Rejected", "Offer"]

def get_connection():
    return sqlite3.connect("database.db")

def view_applications():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT ja.id, c.company_name, ja.job_role, ja.status, ja.notes
    FROM job_applications ja
    JOIN companies c ON ja.company_id = c.id
    """)

    rows = cursor.fetchall()

    print("\n📄 Job Applications:\n")
    print("-" * 60)

    for row in rows:
        print(f"ID       : {row[0]}")
        print(f"Company  : {row[1]}")
        print(f"Role     : {row[2]}")
        print(f"Status   : {row[3]}")
        print(f"Notes    : {row[4] if row[4] else '—'}")
        print("-" * 60)

    conn.close()

def add_application():
    company = input("Company name: ").strip()
    role = input("Job role: ").strip()

    if not company or not role:
        print("❌ Company name and job role cannot be empty")
        return

    print("Valid statuses:", ", ".join(VALID_STATUSES))
    status = input("Status: ").strip()

    if status not in VALID_STATUSES:
        print("❌ Invalid status selected")
        return

    notes = input("Notes (optional): ").strip()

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

    print("✅ Job application added successfully")

def update_status():
    app_id = input("Enter application ID: ").strip()

    if not app_id.isdigit():
        print("❌ Application ID must be a number")
        return

    print("Valid statuses:", ", ".join(VALID_STATUSES))
    new_status = input("New status: ").strip()

    if new_status not in VALID_STATUSES:
        print("❌ Invalid status selected")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE job_applications
    SET status = ?, last_updated = CURRENT_TIMESTAMP
    WHERE id = ?
    """, (new_status, app_id))

    conn.commit()
    conn.close()

    print("✅ Status updated successfully")

def delete_application():
    app_id = input("Enter application ID to delete: ")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM job_applications WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()

    print("Application deleted successfully")

def view_analytics():
    conn = get_connection()
    cursor = conn.cursor()

    # total applications
    cursor.execute("SELECT COUNT(*) FROM job_applications")
    total = cursor.fetchone()[0]

    # status-wise count
    cursor.execute("""
    SELECT status, COUNT(*)
    FROM job_applications
    GROUP BY status
    """)
    status_data = cursor.fetchall()

    print("\n📊 Job Application Analytics")
    print("=" * 40)
    print(f"Total Applications : {total}\n")

    for status, count in status_data:
        print(f"{status:<12} : {count}")

    print("=" * 40)

    conn.close()

def search_applications():
    print("\nSearch by:")
    print("1. Company name")
    print("2. Status")

    choice = input("Choose option: ").strip()

    conn = get_connection()
    cursor = conn.cursor()

    if choice == "1":
        company = input("Enter company name: ").strip()

        cursor.execute("""
        SELECT ja.id, c.company_name, ja.job_role, ja.status, ja.notes
        FROM job_applications ja
        JOIN companies c ON ja.company_id = c.id
        WHERE c.company_name LIKE ?
        """, (f"%{company}%",))

    elif choice == "2":
        print("Valid statuses:", ", ".join(VALID_STATUSES))
        status = input("Enter status: ").strip()

        if status not in VALID_STATUSES:
            print("❌ Invalid status")
            conn.close()
            return

        cursor.execute("""
        SELECT ja.id, c.company_name, ja.job_role, ja.status, ja.notes
        FROM job_applications ja
        JOIN companies c ON ja.company_id = c.id
        WHERE ja.status = ?
        """, (status,))
    else:
        print("❌ Invalid choice")
        conn.close()
        return

    results = cursor.fetchall()

    print("\n🔍 Search Results:")
    print("-" * 60)

    if not results:
        print("No matching records found")
    else:
        for row in results:
            print(f"ID      : {row[0]}")
            print(f"Company : {row[1]}")
            print(f"Role    : {row[2]}")
            print(f"Status  : {row[3]}")
            print(f"Notes   : {row[4] if row[4] else '—'}")
            print("-" * 60)

    conn.close()

while True:
    print("\n--- Job Application Tracker ---")
    print("1. View applications")
    print("2. Add application")
    print("3. Update status")
    print("4. Delete application")
    print("5. View analytics")
    print("6. Exit")
    print("6. Search applications")
    print("7. Exit")


    choice = input("Choose an option: ")

    if choice == "1":
        view_applications()
    elif choice == "2":
        add_application()
    elif choice == "3":
        update_status()
    elif choice == "4":
        delete_application()
    elif choice == "5":
        view_analytics()
    elif choice == "6":
        search_applications()
    elif choice == "7":
        print("Exiting program")
        break

    else:
        print("Invalid choice, try again")


