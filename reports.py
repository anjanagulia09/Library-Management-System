from rich.console import Console
from rich.table import Table
from mysql.connector import Error
from db_connection import create_connection
from transactions import FINE_PER_DAY

console = Console()

def run_query(query):
    db = None
    try:
        db = create_connection()
        cursor = db.cursor()
        cursor.execute(query)
        return cursor.fetchall()
    except Error as e:
        console.print(f"[red]Database error: {e}[/red]")
        return None
    finally:
        if db is not None and db.is_connected():
            db.close()

def most_issued_report():
    rows = run_query(
        "SELECT b.title, b.author, COUNT(*) AS times_issued "
        "FROM issued_books ib "
        "JOIN books b ON ib.book_id = b.book_id "
        "GROUP BY b.book_id, b.title, b.author "
        "ORDER BY times_issued DESC, b.title "
        "LIMIT 5"
    )
    if rows is None:
        return
    if not rows:
        console.print("[yellow]Abhi koi book issue nahi hui.[/yellow]")
        return

    table = Table(title="Most Issued Books (Top 5)")
    table.add_column("Rank", justify="right")
    table.add_column("Title")
    table.add_column("Author")
    table.add_column("Times Issued", justify="center")
    for rank, row in enumerate(rows, start=1):
        table.add_row(str(rank), row[0], row[1], str(row[2]))
    console.print(table)

def overdue_report():
    rows = run_query(
        "SELECT b.title, s.name, s.roll_no, ib.due_date, "
        "DATEDIFF(CURDATE(), ib.due_date) AS days_late "
        "FROM issued_books ib "
        "JOIN books b ON ib.book_id = b.book_id "
        "JOIN students s ON ib.student_id = s.student_id "
        "WHERE ib.return_date IS NULL AND ib.due_date < CURDATE() "
        "ORDER BY days_late DESC"
    )
    if rows is None:
        return
    if not rows:
        console.print("[green]Koi book overdue nahi hai.[/green]")
        return

    table = Table(title="Overdue Books")
    table.add_column("Title")
    table.add_column("Student")
    table.add_column("Roll No")
    table.add_column("Due Date")
    table.add_column("Days Late", justify="right")
    table.add_column("Fine (Rs)", justify="right")
    for row in rows:
        fine = row[4] * FINE_PER_DAY
        table.add_row(row[0], row[1], row[2], str(row[3]), str(row[4]), str(fine))
    console.print(table)

if __name__ == "__main__":
    print("1. Most issued books   2. Overdue books")
    choice = input("Choose: ").strip()
    if choice == "1":
        most_issued_report()
    elif choice == "2":
        overdue_report()
    else:
        console.print("[red]Galat choice.[/red]")