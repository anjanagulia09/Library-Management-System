from getpass import getpass
from rich.console import Console
from rich.panel import Panel
from auth import login_admin
from book import add_book, view_books, search_books, update_book, delete_book
from students import add_student, view_students
from transactions import issue_book, return_book
from reports import most_issued_report, overdue_report
from mysql.connector import Error

console = Console()

MENU = """[bold]1.[/bold] Add book
[bold]2.[/bold] View all books
[bold]3.[/bold] Search books
[bold]4.[/bold] Update book
[bold]5.[/bold] Delete book
[bold]6.[/bold] Add student
[bold]7.[/bold] View students
[bold]8.[/bold] Issue book
[bold]9.[/bold] Return book
[bold]10.[/bold] Most issued books report
[bold]11.[/bold] Overdue books report
[bold]0.[/bold] Exit"""

ACTIONS = {
    "1": add_book,
    "2": view_books,
    "3": search_books,
    "4": update_book,
    "5": delete_book,
    "6": add_student,
    "7": view_students,
    "8": issue_book,
    "9": return_book,
    "10": most_issued_report,
    "11": overdue_report,
}

def admin_login():
    for attempt in range(1, 4):
        username = input("Username: ").strip()
        password = getpass("Password: ").strip()
        if not username or not password:
            console.print("[red]Username aur password khali nahi ho sakte.[/red]")
            continue
        try:
            success = login_admin(username, password)
        except Error as e:
            console.print(f"[red]Database se connect nahi ho paya: {e}[/red]")
            return False
        if success:
            console.print("[green]Login successful![/green]")
            return True
        console.print(f"[red]Wrong username or password. Attempts left: {3 - attempt}[/red]")
    return False

def main():
    console.print(Panel("Library Management System", style="bold cyan"))
    if not admin_login():
        console.print("[red]Login nahi ho paya. Program band kiya ja raha hai.[/red]")
        return

    while True:
        console.print(Panel(MENU, title="Main Menu"))
        choice = input("Choose: ").strip()
        if choice == "0":
            console.print("[cyan]Goodbye![/cyan]")
            break
        action = ACTIONS.get(choice)
        if action is None:
            console.print("[red]Galat choice, dobara try karo.[/red]")
        else:
            try:
                action()
            except Exception as e:
                console.print(f"[red]Kuch galat ho gaya: {e}[/red]")
            input("\nMenu par wapas jaane ke liye Enter dabao...")
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[cyan]Program band kiya.[/cyan]")