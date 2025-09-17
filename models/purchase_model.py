import json
from database.db_connection import connect

def create_purchase_order(purchase_data):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO purchase_orders (supplier_id, customer_id, employee_id, date, due_date, warehouse, currency, transaction_type, items, total, status, payment_status, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        purchase_data["supplier_id"],
        purchase_data.get("customer_id"),
        purchase_data.get("employee_id"),
        purchase_data["date"],
        purchase_data.get("due_date"),
        purchase_data.get("warehouse"),
        purchase_data.get("currency"),
        purchase_data.get("transaction_type"),
        json.dumps(purchase_data["items"]),
        purchase_data["total"],
        purchase_data["status"],
        purchase_data.get("payment_status", "Unpaid"),
        purchase_data.get("notes")
    ))
    order_id = cursor.lastrowid

    # Insert order items
    for item in purchase_data["items"]:
        cursor.execute("""
            INSERT INTO purchase_order_items (order_id, item_id, qty_ordered, unit_cost, tax, discount)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            order_id,
            item["id"],
            item["qty"],
            item["unit_price"],
            item.get("tax", 0),
            item.get("discount", 0)
        ))

    conn.commit()
    conn.close()
    return order_id

def get_all_purchase_orders():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, supplier_id, customer_id, date, items, total, status FROM purchase_orders")
    orders = cursor.fetchall()
    conn.close()
    return orders

def update_purchase_order(order_id, purchase_data):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE purchase_orders SET supplier_id=?, customer_id=?, date=?, items=?, total=?, status=? WHERE id=?
    """, (
        purchase_data["supplier_id"],
        purchase_data["customer_id"],
        purchase_data["date"],
        json.dumps(purchase_data["items"]),
        purchase_data["total"],
        purchase_data["status"],
        order_id
    ))
    conn.commit()
    conn.close()

def delete_purchase_order(order_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM purchase_orders WHERE id=?", (order_id,))
    conn.commit()
    conn.close()
