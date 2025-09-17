import customtkinter as ctk
from tkinter import messagebox
import logging
import datetime
import tkinter.simpledialog
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.item_model import get_all_items, get_categories
import sqlite3
from database.db_connection import connect

class SalesScreen(ctk.CTkFrame):
    def __init__(self, master=None, on_back=None, on_logout=None):
        super().__init__(master)
        self.pack(fill="both", expand=True)
        self.grid_columnconfigure((0, 1), weight=1)

        self.on_back = on_back
        self.on_logout = on_logout

        logging.info("SalesScreen opened.")
        self.cart = []  # List of cart items: {name, price, qty, barcode}
        self.tax_rate = 0.075
        self.discount = 0.0
        self.on_hold_carts = []
        self.recalled_cart_id = None
        self.selected_category = None
        self.search_query = ""

        # Top Bar: Navigation Buttons
        nav_frame = ctk.CTkFrame(self)
        nav_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        nav_frame.grid_columnconfigure((0, 1, 2), weight=1)
        back_btn = ctk.CTkButton(nav_frame, text="Back", command=self.handle_back, width=100)
        back_btn.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        logout_btn = ctk.CTkButton(nav_frame, text="Logout", command=self.handle_logout, width=100)
        logout_btn.grid(row=0, column=2, padx=10, pady=10, sticky="e")

        # Product Area (Left)
        self.product_frame = ctk.CTkFrame(self, fg_color="white")
        self.product_frame.grid(row=2, column=0, sticky="nsew", padx=(0, 10))
        self.product_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Remove custom search bar and category button UI
        # Product grid will be in row=0
        self.products_grid_frame = ctk.CTkFrame(self.product_frame)
        self.products_grid_frame.grid(row=0, column=0, columnspan=3, sticky="nsew")
        self.display_products()

        # Shopping Cart Panel (Right)
        self.cart_frame = ctk.CTkFrame(self)
        self.cart_frame.grid(row=2, column=1, sticky="nsew")
        self.create_cart_ui()

        self.create_barcode_input()
        self.create_category_filter_ui()

    def load_categories(self):
        categories = get_categories() or ["All"]
        # Remove old buttons
        for btn in self.category_buttons:
            btn.destroy()
        self.category_buttons = []
        # Add 'All' button
        def show_all():
            self.selected_category = None
            self.display_products()
            self.update_category_styles()
        all_btn = ctk.CTkButton(self.category_inner_frame, text="All", command=show_all, width=100, fg_color="#111827" if not self.selected_category else "#f4f4f5", text_color="#fff" if not self.selected_category else "#111827")
        all_btn.pack(side="left", padx=5, pady=5)
        self.category_buttons.append(all_btn)
        # Add category buttons
        for cat in categories:
            def make_cmd(category):
                return lambda: self.select_category(category)
            is_selected = (self.selected_category == cat)
            btn = ctk.CTkButton(self.category_inner_frame, text=cat, command=make_cmd(cat), width=100, fg_color="#111827" if is_selected else "#f4f4f5", text_color="#fff" if is_selected else "#111827")
            btn.pack(side="left", padx=5, pady=5)
            self.category_buttons.append(btn)
        self.update_category_styles()

    def update_category_styles(self):
        # Update button styles to highlight selected
        for btn in self.category_buttons:
            if btn.cget("text") == (self.selected_category or "All"):
                btn.configure(fg_color="#111827", text_color="#fff")
            else:
                btn.configure(fg_color="#f4f4f5", text_color="#111827")

    def select_category(self, category):
        self.selected_category = category
        self.display_products()
        self.update_category_styles()

    def handle_search(self):
        self.search_query = self.search_entry.get().strip()
        self.display_products()

    def display_products(self):
        # Clear previous product grid
        for widget in self.products_grid_frame.winfo_children():
            widget.destroy()
        db_items = get_all_items()
        # Filter by category if selected
        if self.selected_category and self.selected_category != "All":
            db_items = [item for item in db_items if item[3] == self.selected_category]
        # Filter by search query
        if self.search_query:
            db_items = [item for item in db_items if self.search_query.lower() in item[1].lower() or self.search_query in str(item[0])]
        self.sample_products = [
            {"name": item[1], "price": item[4], "barcode": item[2]} for item in db_items
        ]
        if not self.sample_products:
            ctk.CTkLabel(self.products_grid_frame, text="No products found.", font=("Arial", 16, "bold")).pack(pady=20)
            return
        for i, prod in enumerate(self.sample_products):
            frame = ctk.CTkFrame(self.products_grid_frame, border_width=1, border_color="#ccc")
            frame.grid(row=i//3, column=i%3, padx=10, pady=10, sticky="nsew")
            name = ctk.CTkLabel(frame, text=prod["name"])
            name.pack(pady=(10, 5))
            price = ctk.CTkLabel(frame, text=f"${prod['price']:.2f}", font=("Arial", 14, "bold"))
            price.pack()
            add_button = ctk.CTkButton(frame, text="Add to Cart", command=lambda p=prod: self.add_to_cart(p))
            add_button.pack(pady=(10, 10))

    def handle_back(self):
        if self.on_back:
            logging.info("User clicked Back on SalesScreen.")
            self.destroy()
            self.on_back()

    def handle_logout(self):
        if self.on_logout:
            logging.info("User clicked Logout on SalesScreen.")
            self.destroy()
            self.on_logout()

    def create_cart_ui(self):
        ctk.CTkLabel(self.cart_frame, text="Shopping Cart", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=10)

        # Cart Table
        self.cart_table_frame = ctk.CTkScrollableFrame(self.cart_frame, height=220, width=400)
        self.cart_table_frame.pack(fill="both", expand=True, pady=(0, 10))
        self.refresh_cart_display()

        # Discount and Tax
        discount_tax_frame = ctk.CTkFrame(self.cart_frame)
        discount_tax_frame.pack(pady=5)
        ctk.CTkLabel(discount_tax_frame, text="Discount ($):").grid(row=0, column=0, padx=5)
        self.discount_entry = ctk.CTkEntry(discount_tax_frame, width=80)
        self.discount_entry.grid(row=0, column=1, padx=5)
        self.discount_entry.bind("<KeyRelease>", lambda e: self.update_totals())
        ctk.CTkLabel(discount_tax_frame, text="Tax (%):").grid(row=0, column=2, padx=5)
        self.tax_entry = ctk.CTkEntry(discount_tax_frame, width=80)
        self.tax_entry.grid(row=0, column=3, padx=5)
        self.tax_entry.insert(0, str(self.tax_rate * 100))
        self.tax_entry.bind("<KeyRelease>", lambda e: self.update_totals())

        # Totals Section
        self.subtotal_label = ctk.CTkLabel(self.cart_frame, text="Subtotal: $0.00")
        self.subtotal_label.pack(pady=(10, 2))
        self.tax_label = ctk.CTkLabel(self.cart_frame, text="Tax: $0.00")
        self.tax_label.pack(pady=2)
        self.total_label = ctk.CTkLabel(self.cart_frame, text="Total: $0.00", font=("Arial", 16, "bold"))
        self.total_label.pack(pady=5)

        # On Hold and Recall Buttons
        hold_recall_frame = ctk.CTkFrame(self.cart_frame)
        hold_recall_frame.pack(pady=5)
        ctk.CTkButton(hold_recall_frame, text="On Hold", width=100, command=self.on_hold_cart_action).pack(side="left", padx=5)
        ctk.CTkButton(hold_recall_frame, text="Recall", width=100, command=self.recall_cart_action).pack(side="left", padx=5)

        # Payment Button
        ctk.CTkButton(self.cart_frame, text="Checkout / Print Receipt", font=("Arial", 14, "bold"), command=lambda: self.checkout("Any")).pack(pady=15)

    def add_to_cart(self, product):
        for item in self.cart:
            if item["name"] == product["name"]:
                item["qty"] += 1
                break
        else:
            self.cart.append({"name": product["name"], "price": product["price"], "qty": 1, "barcode": product["barcode"]})
        logging.info(f"Added to cart: {product['name']}")
        self.refresh_cart_display()
        self.update_totals()

    def increase_qty(self, item):
        item["qty"] += 1
        self.refresh_cart_display()
        self.update_totals()

    def decrease_qty(self, item):
        if item["qty"] > 1:
            item["qty"] -= 1
        else:
            self.cart.remove(item)
        self.refresh_cart_display()
        self.update_totals()

    def refresh_cart_display(self):
        for widget in self.cart_table_frame.winfo_children():
            widget.destroy()
        # Header
        header = ctk.CTkFrame(self.cart_table_frame)
        header.pack(fill="x")
        for i, col in enumerate(["Item", "Qty", "Price", "Subtotal"]):
            ctk.CTkLabel(header, text=col, font=("Arial", 12, "bold"), width=12).grid(row=0, column=i, padx=2, pady=2)
        # Items
        for row, item in enumerate(self.cart, start=1):
            row_frame = ctk.CTkFrame(self.cart_table_frame)
            row_frame.pack(fill="x")
            ctk.CTkLabel(row_frame, text=item["name"], width=12).grid(row=0, column=0, padx=2, pady=2)
            # Qty with buttons
            qty_frame = ctk.CTkFrame(row_frame)
            qty_frame.grid(row=0, column=1, padx=2, pady=2)
            minus_btn = ctk.CTkButton(qty_frame, text="-", width=25, height=25, command=lambda i=item: self.decrease_qty(i))
            minus_btn.pack(side="left", padx=1)
            qty_label = ctk.CTkLabel(qty_frame, text=str(item["qty"]), width=30)
            qty_label.pack(side="left", padx=1)
            plus_btn = ctk.CTkButton(qty_frame, text="+", width=25, height=25, command=lambda i=item: self.increase_qty(i))
            plus_btn.pack(side="left", padx=1)
            ctk.CTkLabel(row_frame, text=f"${item['price']:.2f}", width=10).grid(row=0, column=2, padx=2, pady=2)
            ctk.CTkLabel(row_frame, text=f"${item['qty']*item['price']:.2f}", width=12).grid(row=0, column=3, padx=2, pady=2)

    def update_totals(self):
        subtotal = sum(item["price"] * item["qty"] for item in self.cart)
        try:
            discount = float(self.discount_entry.get()) if self.discount_entry.get() else 0.0
        except ValueError:
            discount = 0.0
        try:
            tax_rate = float(self.tax_entry.get()) / 100.0 if self.tax_entry.get() else self.tax_rate
        except ValueError:
            tax_rate = self.tax_rate
        subtotal = max(subtotal - discount, 0)
        tax = subtotal * tax_rate
        total = subtotal + tax
        self.subtotal_label.configure(text=f"Subtotal: ${subtotal:.2f}")
        self.tax_label.configure(text=f"Tax: ${tax:.2f}")
        self.total_label.configure(text=f"Total: ${total:.2f}")

    def handle_barcode(self, event):
        code = self.barcode_input.get().strip()
        # Fetch item from DB by barcode
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, barcode, price FROM items WHERE barcode=?", (code,))
        row = cursor.fetchone()
        conn.close()
        if row:
            product = {"name": row[1], "price": row[3], "barcode": row[2]}
            self.add_to_cart(product)
            self.barcode_input.delete(0, "end")
        else:
            messagebox.showwarning("Not Found", f"No product found for barcode: {code}")
            logging.warning(f"Barcode not found: {code}")

    def on_hold_cart_action(self):
        if self.cart:
            hold_entry = {
                "cart": [item.copy() for item in self.cart],
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "id": datetime.datetime.now().strftime("%Y%m%d%H%M%S%f")
            }
            self.on_hold_carts.append(hold_entry)
            self.cart.clear()
            self.refresh_cart_display()
            self.update_totals()
            logging.info(f"Cart placed on hold at {hold_entry['timestamp']} (id={hold_entry['id']}).")
        else:
            logging.info("On Hold clicked with empty cart.")

    def recall_cart_action(self):
        if not self.on_hold_carts:
            logging.info("Recall clicked with no on-hold carts.")
            messagebox.showinfo("Recall", "No transactions on hold.")
            return
        # Show a simple dialog to select which cart to recall
        options = [f"{i+1}. {len(entry['cart'])} items @ {entry['timestamp']}" for i, entry in enumerate(self.on_hold_carts)]
        selected = self.simple_list_dialog("Recall Transaction", "Select a transaction to recall:", options)
        if selected is not None:
            idx = selected
            recalled = self.on_hold_carts[idx]
            self.cart = [item.copy() for item in recalled["cart"]]
            self.recalled_cart_id = recalled["id"]
            self.refresh_cart_display()
            self.update_totals()
            logging.info(f"Recalled on-hold cart from {recalled['timestamp']} (id={recalled['id']}).")

    def simple_list_dialog(self, title, prompt, options):
        # Returns the index of the selected option, or None
        dialog = tkinter.Toplevel(self)
        dialog.title(title)
        dialog.geometry("350x250")
        ctk.CTkLabel(dialog, text=prompt, font=("Arial", 14)).pack(pady=10)
        var = tkinter.IntVar(value=-1)
        frame = ctk.CTkFrame(dialog)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        btns = []
        for i, opt in enumerate(options):
            b = ctk.CTkButton(frame, text=opt, command=lambda idx=i: (var.set(idx), dialog.destroy()))
            b.pack(fill="x", pady=2)
            btns.append(b)
        dialog.transient(self)
        dialog.grab_set()
        self.wait_window(dialog)
        idx = var.get()
        return idx if 0 <= idx < len(options) else None

    def checkout(self, method):
        if not self.cart:
            messagebox.showinfo("Empty Cart", "Please add items to the cart before checkout.")
            logging.info("Checkout attempted with empty cart.")
            return
        
        # Calculate totals
        subtotal = sum(item["price"] * item["qty"] for item in self.cart)
        try:
            discount = float(self.discount_entry.get()) if self.discount_entry.get() else 0.0
        except ValueError:
            discount = 0.0
        try:
            tax_rate = float(self.tax_entry.get()) / 100.0 if self.tax_entry.get() else self.tax_rate
        except ValueError:
            tax_rate = self.tax_rate
        
        subtotal_after_discount = max(subtotal - discount, 0)
        tax = subtotal_after_discount * tax_rate
        total = subtotal_after_discount + tax
        
        # Open payment screen
        from views.payment_view import PaymentScreen
        
        def on_payment_complete(payment_details):
            """Callback when payment is completed"""
            logging.info(f"Payment completed: {payment_details}")
            
            # If this cart was recalled from on-hold, remove it from the on-hold list
            if self.recalled_cart_id:
                self.on_hold_carts = [entry for entry in self.on_hold_carts if entry["id"] != self.recalled_cart_id]
                logging.info(f"On-hold cart id={self.recalled_cart_id} completed and removed from on-hold list.")
                self.recalled_cart_id = None
            
            # Clear cart and refresh display
            self.cart.clear()
            self.refresh_cart_display()
            self.update_totals()
        
        # Create payment screen
        PaymentScreen(
            master=self,
            cart_items=self.cart,
            subtotal=subtotal,
            tax=tax,
            discount=discount,
            total=total,
            cashier="Admin",  # You can get this from user session
            on_complete=on_payment_complete
        )

    def create_barcode_input(self):
        barcode_frame = ctk.CTkFrame(self)
        barcode_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        barcode_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(barcode_frame, text="Scan Barcode:", font=("Arial", 14)).grid(row=0, column=0, padx=10)
        self.barcode_input = ctk.CTkEntry(barcode_frame, height=30, font=("Arial", 14))
        self.barcode_input.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.barcode_input.bind("<Return>", self.handle_barcode)
        self.barcode_input.focus_set()

    def create_category_filter_ui(self):
        category_scroll = ctk.CTkScrollableFrame(self.product_frame, orientation="horizontal", height=60)
        category_scroll.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(10, 10))
        self.category_inner_frame = category_scroll
        self.category_buttons = []
        self.load_categories()

if __name__ == "__main__":
    app = SalesScreen()
    app.mainloop()
