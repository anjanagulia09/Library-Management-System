from datetime import date, timedelta
from rich.console import Console
from mysql.connector import Error
from db_connection import create_connection
from book import get_book_by_id, get_text, get_positive_int
from students import get_student_by_roll

console = Console()
LOAN_DAYS = 14
FINE_PER_DAY = 5

def issue_book():
    roll_no = get_text("Student roll number: ")
    student = get_student_by_roll(roll_no)
    if student is None:
        console.print("[red]Is roll number ka student nahi mila.[/red]")
        return

    book_id = get_positive_int("Book ID: ")
    book = get_book_by_id(book_id)
    if book is None:
        console.print("[red]Is ID ki book nahi mili.[/red]")
        return
    if book[6] <= 0:
        console.print("[red]Is book ki koi copy available nahi hai.[/red]")
        return

    db = None
    try:
        db = create_connection()
        cursor = db.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM issued_books "
            "WHERE student_id = %s AND book_id = %s AND return_date IS NULL",
            (student[0], book_id)
        )
        if cursor.fetchone()[0] > 0:
            console.print("[red]Ye book is student ke paas pehle se issue hai.[/red]")
            return

        issue_date = date.today()
        due_date = issue_date + timedelta(days=LOAN_DAYS)
        cursor.execute(
            "INSERT INTO issued_books "
            "(book_id, student_id, issue_date, due_date, fine) "
            "VALUES (%s, %s, %s, %s, 0)",
            (book_id, student[0], issue_date, due_date)
        )
        cursor.execute(
            "UPDATE books SET available_copies = available_copies - 1 "
            "WHERE book_id = %s AND available_copies > 0",
            (book_id,)
        )
        if cursor.rowcount == 0:
            db.rollback()
            console.print("[red]Book issue nahi ho saki, dobara try karo.[/red]")
            return
        db.commit()
        console.print(f"[green]Book issued to {student[2]}. Due date: {due_date}[/green]")
    except Error as e:
        if db is not None:
            db.rollback()
        console.print(f"[red]Database error: {e}[/red]")
    finally:
        if db is not None and db.is_connected():
            db.close()
def return_book():
    roll_no = get_text("Student roll number: ")
    student = get_student_by_roll(roll_no)
    if student is None:
        console.print("[red]Is roll number ka student nahi mila.[/red]")
        return

    book_id = get_positive_int("Book ID: ")

    db = None
    try:
        db = create_connection()
        cursor = db.cursor()
        cursor.execute(
            "SELECT issue_id, GREATEST(DATEDIFF(CURDATE(), due_date), 0) "
            "FROM issued_books "
            "WHERE student_id = %s AND book_id = %s AND return_date IS NULL",
            (student[0], book_id)
        )
        record = cursor.fetchone()
        if record is None:
            console.print("[red]Is student ke paas ye book issue nahi hai.[/red]")
            return

        issue_id = record[0]
        late_days = record[1]
        fine = late_days * FINE_PER_DAY

        cursor.execute(
            "UPDATE issued_books SET return_date = CURDATE(), fine = %s "
            "WHERE issue_id = %s",
            (fine, issue_id)
        )
        cursor.execute(
            "UPDATE books SET available_copies = available_copies + 1 "
            "WHERE book_id = %s",
            (book_id,)
        )
        db.commit()
        console.print(f"[green]Book returned by {student[2]}.[/green]")
        if fine > 0:
            console.print(f"[yellow]Late days: {late_days}  |  Fine: Rs {fine}[/yellow]")
        else:
            console.print("[green]Koi fine nahi.[/green]")
    except Error as e:
        if db is not None:
            db.rollback()
        console.print(f"[red]Database error: {e}[/red]")
    finally:
        if db is not None and db.is_connected():
            db.close()


if __name__ == "__main__":
    print("1. Issue book   2. Return book")
    choice = input("Choose: ").strip()
    if choice == "1":
        issue_book()
    elif choice == "2":
        return_book()
    else:
        console.print("[red]Galat choice.[/red]")