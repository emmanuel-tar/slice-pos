# models/user_model.py

from database.db_connection import connect

def find_user_by_username(username):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()
    return user

def create_default_admin():
    from config import DEFAULT_ADMIN
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (DEFAULT_ADMIN["username"],))
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                       (DEFAULT_ADMIN["username"], DEFAULT_ADMIN["password"], DEFAULT_ADMIN["role"]))
        conn.commit()
    conn.close()

def get_all_users():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, role FROM users")
    users = cursor.fetchall()
    conn.close()
    return users
