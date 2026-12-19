import bcrypt
from db_connection import create_connection

def create_admin(username, password):
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    db = create_connection()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO admins(username, password_hash) VALUES(%s, %s)",
        (username, hashed.decode("utf-8"))
    )
    db.commit()
    cursor.close()
    db.close()
    print("Admin created successfully!")

if __name__ == "__main__":
    username = input("Admin username: ").strip()
    password = input("Admin password: ").strip()
    if not username or not password:
        print("Username or password will not empty.")
    else:
        create_admin(username, password)