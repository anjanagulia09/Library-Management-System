from rich.console import Console
from rich.table import Table
from mysql.connector import Error
from db_connection import create_connection

console = Console()

def get_text(message):
    while True:
        value = input(message).strip()
        if value:
            return value
        console.print("[red]Ye khali nahi ho sakta.[/red]")

def get_positive_int(message):
    while True:
        value = input(message).strip()
        if value.isdigit() and int(value) > 0:
            return int(value)
        console.print("[red]0 se bada number likho.[/red]")

def add_book():
    isbn = get_text("ISBN: ")
    title = get_text("Title: ")
    author = get_text("Author: ")
    category = get_text("Category: ")
    copies = get_positive_int("Number of copies: ")

    db = None
    try:
        db = create_connection()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO books (isbn, title, author, category, "
            "total_copies, available_copies) VALUES (%s, %s, %s, %s, %s, %s)",
            (isbn, title, author, category, copies, copies)
        )
        db.commit()
        console.print(f"[green]Book added! Book ID: {cursor.lastrowid}[/green]")
    except Error as e:
        console.print(f"[red]Database error: {e}[/red]")
    finally:
        if db is not None and db.is_connected():
            db.close()

def show_books(rows):
    if not rows:
        console.print("[yellow]Koi book nahi mili.[/yellow]")
        return
    table = Table(title="Books")
    table.add_column("ID", justify="right")
    table.add_column("ISBN")
    table.add_column("Title")
    table.add_column("Author")
    table.add_column("Category")
    table.add_column("Available", justify="center")
    for row in rows:
        table.add_row(
            str(row[0]), str(row[1]), str(row[2]), str(row[3]),
            str(row[4]), f"{row[6]}/{row[5]}"
        )
    console.print(table)

def view_books(keyword=None):
    db = None
    try:
        db = create_connection()
        cursor = db.cursor()
        query = ("SELECT book_id, isbn, title, author, category, "
                 "total_copies, available_copies FROM books")
        values = ()
        if keyword:
            query += (" WHERE title LIKE %s OR author LIKE %s"
                      " OR category LIKE %s OR isbn LIKE %s")
            pattern = f"%{keyword}%"
            values = (pattern, pattern, pattern, pattern)
        query += " ORDER BY title"
        cursor.execute(query, values)
        rows = cursor.fetchall()
        show_books(rows)
    except Error as e:
        console.print(f"[red]Database error: {e}[/red]")
    finally:
        if db is not None and db.is_connected():
            db.close()

def search_books():
    keyword = get_text("Search (title/author/category/ISBN): ")
    view_books(keyword)

def get_book_by_id(book_id):
    db = None
    try:
        db = create_connection()
        cursor = db.cursor()
        cursor.execute(
            "SELECT book_id, isbn, title, author, category, "
            "total_copies, available_copies FROM books WHERE book_id = %s",
            (book_id,)
        )
        return cursor.fetchone()
    except Error as e:
        console.print(f"[red]Database error: {e}[/red]")
        return None
    finally:
        if db is not None and db.is_connected():
            db.close()

def update_book():
    book_id = get_positive_int("Update karne wali Book ID: ")
    book = get_book_by_id(book_id)
    if book is None:
        console.print("[red]Is ID ki koi book nahi mili.[/red]")
        return

    console.print("[cyan]Naya value likho, ya purana rakhne ke liye sirf Enter dabao.[/cyan]")
    title = input(f"Title [{book[2]}]: ").strip() or book[2]
    author = input(f"Author [{book[3]}]: ").strip() or book[3]
    category = input(f"Category [{book[4]}]: ").strip() or book[4]

    issued = book[5] - book[6]
    total = book[5]
    copies_text = input(f"Total copies [{book[5]}]: ").strip()
    if copies_text:
        if not copies_text.isdigit() or int(copies_text) < max(issued, 1):
            console.print("[red]Copies galat hain (0 se bade aur issue hui copies se kam nahi).[/red]")
            return
        total = int(copies_text)
    available = total - issued

    db = None
    try:
        db = create_connection()
        cursor = db.cursor()
        cursor.execute(
            "UPDATE books SET title = %s, author = %s, category = %s, "
            "total_copies = %s, available_copies = %s WHERE book_id = %s",
            (title, author, category, total, available, book_id)
        )
        db.commit()
        console.print("[green]Book updated![/green]")
    except Error as e:
        console.print(f"[red]Database error: {e}[/red]")
    finally:
        if db is not None and db.is_connected():
            db.close()
def delete_book():
    book_id = get_positive_int("Delete karne wali Book ID: ")
    book = get_book_by_id(book_id)
    if book is None:
        console.print("[red]Is ID ki koi book nahi mili.[/red]")
        return

    print(f"Book: {book[2]} by {book[3]}")
    confirm = input("Pakka delete karni hai? (yes/no): ").strip().lower()
    if confirm != "yes":
        print("Delete cancel kiya.")
        return

    db = None
    try:
        db = create_connection()
        cursor = db.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM issued_books "
            "WHERE book_id = %s AND return_date IS NULL",
            (book_id,)
        )
        pending = cursor.fetchone()[0]
        if pending > 0:
            console.print(f"[red]Delete nahi ho sakti: {pending} copy abhi issue hai.[/red]")
            return
        cursor.execute("DELETE FROM books WHERE book_id = %s", (book_id,))
        db.commit()
        console.print("[green]Book deleted![/green]")
    except Error as e:
        if e.errno == 1451:
            console.print("[red]Is book ka issue record hai, isliye delete nahi ho sakti.[/red]")
        else:
            console.print(f"[red]Database error: {e}[/red]")
    finally:
        if db is not None and db.is_connected():
            db.close()

if __name__ == "__main__":
    print("1. Add  2. View all  3. Search  4. Update  5. Delete")
    choice = input("Choose: ").strip()
    if choice == "1":
        add_book()
    elif choice == "2":
        view_books()
    elif choice == "3":
        search_books()
    elif choice == "4":
        update_book()
    elif choice == "5":
        delete_book()
    else:
        console.print("[red]Galat choice.[/red]")