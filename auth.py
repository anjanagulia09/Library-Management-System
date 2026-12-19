import bcrypt
from getpass import getpass
from db_connection import create_connection

def login_admin(username, password):
    db = create_connection()
    cursor = db.cursor()
    cursor.execute(
        "SELECT password_hash FROM admins WHERE username = %s",
        (username,)
    )
    row = cursor.fetchone()
    cursor.close()
    db.close()

    if row is None:
         return False
    stored_hash = row[0].encode("utf-8")
    return bcrypt.checkpw(password.encode("utf-8"), stored_hash)

if __name__ == "__main__":
        username = input("Username: ").strip()
        password = getpass("Password: ").strip()
        if login_admin(username, password):
            print("Login successful!")
        else:
            print("Wrong username or password.")