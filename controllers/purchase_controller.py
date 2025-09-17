from models.purchase_model import create_purchase_order, get_all_purchase_orders, update_purchase_order, delete_purchase_order
from models.item_model import update_item
from database.db_connection import connect
import json
from datetime import datetime

class PurchaseController:
    def __init__(self):
        pass

    def create_order(self, purchase_data):
        # Business rules: Validate supplier, items exist, etc.
        if not purchase_data.get("supplier_id"):
            raise ValueError("Supplier is required")
        if not purchase_data.get("items"):
            raise ValueError("At least one item is required")
        # Check if items exist and have valid quantities
        for item in purchase_data["items"]:
            if item["qty"] <= 0:
                raise ValueError(f"Invalid quantity for item {item['name']}")
        order_id = create_purchase_order(purchase_data)
        return order_id

    def get_orders(self, filters=None):
        orders = get_all_purchase_orders()
        if filters:
            # Apply filters like status, supplier, date range
            pass
        return orders

    def update_order_status(self, order_id, status):
        # Update status: Pending, Approved, Received, Cancelled
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("UPDATE purchase_orders SET status=? WHERE id=?", (status, order_id))
        conn.commit()
        conn.close()

    def receive_order(self, order_id, received_items):
        # Update qty_received for items and adjust inventory stock
        conn = connect()
        cursor = conn.cursor()
        for item in received_items:
            cursor.execute("""
                UPDATE purchase_order_items SET qty_received=? WHERE order_id=? AND item_id=?
            """, (item["qty_received"], order_id, item["item_id"]))
            # Update inventory stock
            cursor.execute("UPDATE items SET stock = stock + ? WHERE id=?", (item["qty_received"], item["item_id"]))
        # Check if all items received, update order status
        cursor.execute("SELECT SUM(qty_ordered), SUM(qty_received) FROM purchase_order_items WHERE order_id=?", (order_id,))
        total_ordered, total_received = cursor.fetchone()
        if total_received >= total_ordered:
            self.update_order_status(order_id, "Received")
        conn.commit()
        conn.close()

    def record_payment(self, payment_data):
        # Insert into purchase_payments
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO purchase_payments (order_id, amount, method, date, reference, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            payment_data["order_id"],
            payment_data["amount"],
            payment_data["method"],
            payment_data["date"],
            payment_data.get("reference"),
            payment_data.get("notes")
        ))
        # Update payment_status if fully paid
        cursor.execute("SELECT total FROM purchase_orders WHERE id=?", (payment_data["order_id"],))
        total = cursor.fetchone()[0]
        cursor.execute("SELECT SUM(amount) FROM purchase_payments WHERE order_id=?", (payment_data["order_id"],))
        paid = cursor.fetchone()[0] or 0
        if paid + payment_data["amount"] >= total:
            cursor.execute("UPDATE purchase_orders SET payment_status='Paid' WHERE id=?", (payment_data["order_id"],))
        conn.commit()
        conn.close()

    def cancel_order(self, order_id):
        # Set status to Cancelled, perhaps refund payments if any
        self.update_order_status(order_id, "Cancelled")

    def get_order_details(self, order_id):
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT po.*, s.name as supplier_name, u.username as employee_name
            FROM purchase_orders po
            LEFT JOIN suppliers s ON po.supplier_id = s.id
            LEFT JOIN users u ON po.employee_id = u.id
            WHERE po.id=?
        """, (order_id,))
        order = cursor.fetchone()
        if order:
            cursor.execute("""
                SELECT poi.*, i.name as item_name
                FROM purchase_order_items poi
                JOIN items i ON poi.item_id = i.id
                WHERE poi.order_id=?
            """, (order_id,))
            items = cursor.fetchall()
            cursor.execute("SELECT * FROM purchase_payments WHERE order_id=?", (order_id,))
            payments = cursor.fetchall()
            conn.close()
            return {"order": order, "items": items, "payments": payments}
        conn.close()
        return None

    def get_purchase_reports(self, report_type, filters):
        # Implement reports: by supplier, date, status, etc.
        conn = connect()
        cursor = conn.cursor()
        if report_type == "supplier_summary":
            cursor.execute("""
                SELECT s.name, COUNT(po.id), SUM(po.total)
                FROM purchase_orders po
                JOIN suppliers s ON po.supplier_id = s.id
                WHERE po.status != 'Cancelled'
                GROUP BY s.id
            """)
        # Add more report types
        results = cursor.fetchall()
        conn.close()
        return results
