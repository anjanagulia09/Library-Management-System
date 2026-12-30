
# Library Management System

A command-line Library Management System built with **Python** and **MySQL**. An admin can log in, manage books and students, issue and return books with an automatic late fine, and view reports. Output is shown as clean tables in the terminal using the `rich` library.

## Features
- Admin login with bcrypt-hashed password (3 attempts allowed)
- Add, view, search, update and delete books
- Add and view students (unique roll number)
- Issue books (14-day loan) and return books with automatic fine (Rs 5 per late day)
- Reports: most issued books and overdue books (with fine so far)
- Input validation and error handling for database and user input

## Tech Stack
- Python 3
- MySQL
- mysql-connector-python, rich, bcrypt

## Database Design
| Table | Purpose |
|---|---|
| `admins` | Admin username and hashed password |
| `books` | Book details, total and available copies |
| `students` | Student details (unique roll number) |
| `issued_books` | Which student took which book, due date, return date and fine |

`issued_books` links `students` and `books` through foreign keys. A book that is not yet returned has `return_date = NULL`.

## Project Structure
```
Library_management/
├── main.py              # Login and main menu
├── auth.py              # Admin login check
├── create_admin.py      # Creates the first admin
├── db_connection.py     # MySQL connection
├── book.py              # Book operations
├── students.py          # Student operations
├── transactions.py      # Issue and return with fine
├── reports.py           # Reports
├── schema.sql           # Database and tables
├── config.example.py    # Sample settings file
└── requirements.txt
```

## Setup
1. Clone the repository
   ```
   git clone https://github.com/anjanagulia09/Library-Management-System.git
   cd Library-Management-System
   ```
2. Create a virtual environment and install libraries
   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Create the database: run `schema.sql` in MySQL Workbench (or the MySQL command line).
4. Copy `config.example.py` to `config.py` and put your MySQL password in it.
5. Create the first admin:
   ```
   python create_admin.py
   ```
6. Run the app:
   ```
   python main.py
   ```

## Settings
The loan period (`LOAN_DAYS = 14`) and the fine per day (`FINE_PER_DAY = 5`) can be changed at the top of `transactions.py`.

## What I Learned
- Writing parameterized SQL queries to prevent SQL injection
- Using transactions (commit and rollback) so that issue and return updates stay consistent
- Joining tables and using GROUP BY for reports
- Hashing passwords and keeping secrets out of Git using `.gitignore`

## Possible Improvements
- Limit on books per student
- Multiple admin roles
- Search students and issue history
- Unit tests and a GUI

## Author
Anjana