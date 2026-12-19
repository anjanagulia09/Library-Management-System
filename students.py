from rich.console import Console
from rich.table import Table
from mysql.connector import Error
from db_connection import create_connection
from book import get_text

console = Console()

def get_phone():
    while True:
        phone = input("Phone (10 digits): ").strip()
        if phone.isdigit() and len(phone) == 10:
            return phone
        console.print("[red]Phone 10 digit ka number hona chahiye.[/red]")

def add_student():
    roll_no = get_text("Roll number: ")
    name = get_text("Name: ")
    branch = get_text("Branch: ")
    phone = get_phone()

    db = None
    try:
        db = create_connection()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO students (roll_no, name, branch, phone) "
            "VALUES (%s, %s, %s, %s)",
            (roll_no, name, branch, phone)
        )
        db.commit()
        console.print(f"[green]Student added! Student ID: {cursor.lastrowid}[/green]")
    except Error as e:
        if e.errno == 1062:
            console.print("[red]Is roll number ka student pehle se hai.[/red]")
        else:
            console.print(f"[red]Database error: {e}[/red]")
    finally:
        if db is not None and db.is_connected():
            db.close()

def view_students():
    db = None
    try:
        db = create_connection()
        cursor = db.cursor()
        cursor.execute(
            "SELECT student_id, roll_no, name, branch, phone "
            "FROM students ORDER BY name"
        )
        rows = cursor.fetchall()
        if not rows:
            console.print("[yellow]Koi student nahi mila.[/yellow]")
            return
        table = Table(title="Students")
        table.add_column("ID", justify="right")
        table.add_column("Roll No")
        table.add_column("Name")
        table.add_column("Branch")
        table.add_column("Phone")
        for row in rows:
            table.add_row(*[str(item) for item in row])
        console.print(table)
    except Error as e:
        console.print(f"[red]Database error: {e}[/red]")
    finally:
        if db is not None and db.is_connected():
            db.close()

def get_student_by_roll(roll_no):
    db = None
    try:
        db = create_connection()
        cursor = db.cursor()
        cursor.execute(
            "SELECT student_id, roll_no, name, branch, phone "
            "FROM students WHERE roll_no = %s",
            (roll_no,)
        )
        return cursor.fetchone()
    except Error as e:
        console.print(f"[red]Database error: {e}[/red]")
        return None
    finally:
        if db is not None and db.is_connected():
            db.close()

if __name__ == "__main__":
    print("1. Add student   2. View all students")
    choice = input("Choose: ").strip()
    if choice == "1":
        add_student()
    elif choice == "2":
        view_students()
    else:
        console.print("[red]Galat choice.[/red]")