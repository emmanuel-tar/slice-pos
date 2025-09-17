from database.db_connection import connect

def create_customer(customer_data):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO customers (name, contact, address, phone, email)
        VALUES (?, ?, ?, ?, ?)
    """, (
        customer_data["name"],
        customer_data["contact"],
        customer_data["address"],
        customer_data["phone"],
        customer_data["email"]
    ))
    conn.commit()
    conn.close()

def get_all_customers():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, contact, address, phone, email FROM customers")
    customers = cursor.fetchall()
    conn.close()
    return customers

def search_customers(query):
    conn = connect()
    cursor = conn.cursor()
    like_query = f"%{query}%"
    cursor.execute("""
        SELECT id, name, contact, address, phone, email FROM customers
        WHERE name LIKE ? OR contact LIKE ? OR phone LIKE ? OR email LIKE ?
    """, (like_query, like_query, like_query, like_query))
    customers = cursor.fetchall()
    conn.close()
    return customers

def update_customer(customer_id, customer_data):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE customers SET name=?, contact=?, address=?, phone=?, email=? WHERE id=?
    """, (
        customer_data["name"],
        customer_data["contact"],
        customer_data["address"],
        customer_data["phone"],
        customer_data["email"],
        customer_id
    ))
    conn.commit()
    conn.close()

def delete_customer(customer_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM customers WHERE id=?", (customer_id,))
    conn.commit()
    conn.close()
