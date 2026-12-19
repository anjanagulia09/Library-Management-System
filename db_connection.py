import mysql.connector
from config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME

def create_connection():
    connection = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        connection_timeout=5,
        use_pure=True
    )
    return connection

if __name__ == "__main__":
    print("Connecting...")
    db = create_connection()
    if db.is_connected():
        print("MySQL Connected Successfully!")
    db.close()