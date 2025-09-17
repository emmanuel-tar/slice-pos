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

def get_user_permissions(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT function_name, allowed FROM user_permissions WHERE user_id = ?", (user_id,))
    permissions = cursor.fetchall()
    conn.close()
    return {func: bool(allowed) for func, allowed in permissions}

def update_user_permissions(user_id, permissions):
    conn = connect()
    cursor = conn.cursor()
    for func, allowed in permissions.items():
        cursor.execute(
            "UPDATE user_permissions SET allowed = ? WHERE user_id = ? AND function_name = ?",
            (1 if allowed else 0, user_id, func)
        )
    conn.commit()
    conn.close()

def create_user(username, password, role):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                   (username, password, role))
    conn.commit()
    conn.close()

def update_user(user_id, username, password, role):
    conn = connect()
    cursor = conn.cursor()
    if password:
        cursor.execute("UPDATE users SET username = ?, password = ?, role = ? WHERE id = ?",
                       (username, password, role, user_id))
    else:
        cursor.execute("UPDATE users SET username = ?, role = ? WHERE id = ?",
                       (username, role, user_id))
    conn.commit()
    conn.close()

def delete_user(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
