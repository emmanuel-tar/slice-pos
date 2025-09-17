from database.db_connection import connect

def create_supplier(supplier_data):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO suppliers (name, contact, address, phone, email)
        VALUES (?, ?, ?, ?, ?)
    """, (
        supplier_data["name"],
        supplier_data["contact"],
        supplier_data["address"],
        supplier_data["phone"],
        supplier_data["email"]
    ))
    conn.commit()
    conn.close()

def get_all_suppliers():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, contact, address, phone, email FROM suppliers")
    suppliers = cursor.fetchall()
    conn.close()
    return suppliers

def search_suppliers(query):
    conn = connect()
    cursor = conn.cursor()
    like_query = f"%{query}%"
    cursor.execute("""
        SELECT id, name, contact, address, phone, email FROM suppliers
        WHERE name LIKE ? OR contact LIKE ? OR phone LIKE ? OR email LIKE ?
    """, (like_query, like_query, like_query, like_query))
    suppliers = cursor.fetchall()
    conn.close()
    return suppliers

def update_supplier(supplier_id, supplier_data):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE suppliers SET name=?, contact=?, address=?, phone=?, email=? WHERE id=?
    """, (
        supplier_data["name"],
        supplier_data["contact"],
        supplier_data["address"],
        supplier_data["phone"],
        supplier_data["email"],
        supplier_id
    ))
    conn.commit()
    conn.close()

def delete_supplier(supplier_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM suppliers WHERE id=?", (supplier_id,))
    conn.commit()
    conn.close()
