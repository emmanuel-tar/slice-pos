from database.db_connection import connect

def create_item(item_data):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO items (name, barcode, category, price, stock)
        VALUES (?, ?, ?, ?, ?)
    """, (
        item_data["name"],
        item_data["barcode"],
        item_data["category"],
        item_data["selling_price"],
        item_data["max_qty"]
    ))
    conn.commit()
    conn.close()


def get_all_items():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, barcode, category, price, stock FROM items")
    items = cursor.fetchall()
    conn.close()
    return items


def search_items(query):
    conn = connect()
    cursor = conn.cursor()
    like_query = f"%{query}%"
    cursor.execute("""
        SELECT id, name, barcode, category, price, stock FROM items
        WHERE name LIKE ? OR category LIKE ? OR id LIKE ? OR barcode LIKE ?
    """, (like_query, like_query, like_query, like_query))
    items = cursor.fetchall()
    conn.close()
    return items


def get_categories():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT category FROM items")
    categories = [row[0] for row in cursor.fetchall() if row[0]]
    conn.close()
    return categories


def update_item(item_id, item_data):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE items SET name=?, barcode=?, category=?, price=?, stock=? WHERE id=?
    """, (
        item_data["name"],
        item_data["barcode"],
        item_data["category"],
        item_data["selling_price"],
        item_data["max_qty"],
        item_id
    ))
    conn.commit()
    conn.close()


def delete_item(item_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM items WHERE id=?", (item_id,))
    conn.commit()
    conn.close()
