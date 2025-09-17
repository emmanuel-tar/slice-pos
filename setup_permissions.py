import sqlite3

conn = sqlite3.connect('database/slice_pos_database.db')
cursor = conn.cursor()

# Create user_permissions table if not exists
cursor.execute('''
CREATE TABLE IF NOT EXISTS user_permissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    function_name TEXT,
    allowed INTEGER DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
''')

# Insert default permissions for existing users if not present
cursor.execute("SELECT id FROM users")
users = cursor.fetchall()
functions = [
    "create_user",
    "edit_user",
    "delete_user",
    "view_reports",
    "manage_inventory",
    "process_sales",
    "configure_settings"
]
for user in users:
    user_id = user[0]
    for func in functions:
        cursor.execute("INSERT OR IGNORE INTO user_permissions (user_id, function_name, allowed) VALUES (?, ?, 0)", (user_id, func))

conn.commit()
print("Permissions table created and populated.")

conn.close()
