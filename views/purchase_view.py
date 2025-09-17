import customtkinter as ctk
from tkinter import messagebox, ttk
from models.supplier_model import get_all_suppliers, create_supplier
from models.purchase_model import create_purchase_order, get_all_purchase_orders
from models.item_model import search_items
from models.user_model import get_all_users
import datetime
import json
import logging
from tkcalendar import DateEntry  # Added for date picker

class PurchaseView(ctk.CTkScrollableFrame):
    def __init__(self, master=None, on_back=None):
        super().__init__(master)
        self.pack(fill="both", expand=True)
        self.on_back = on_back

        self.suppliers = []
        self.selected_supplier = None
        self.cart = []

        self.employees = []
        self.selected_employee = None

        self.warehouses = ["Main Warehouse", "Secondary Warehouse", "Outlet Warehouse"]
        self.selected_warehouse = None

        self.currencies = ["Naira", "Euro", "Dollar"]
        self.currency_symbols = {"Naira": "₦", "Euro": "€", "Dollar": "$"}
        self.selected_currency = None

        self.transaction_types = ["Purchase Order", "Invoice"]
        self.selected_transaction_type = None

        self.transaction_date = datetime.datetime.now()

        self._build_ui()
        self.load_suppliers()
        self.load_employees()

    def _build_ui(self):
        # Top bar with back button and new transaction horizontally
        top_bar = ctk.CTkFrame(self)
        top_bar.pack(fill="x", pady=10, padx=10)
        back_btn = ctk.CTkButton(top_bar, text="Back", command=self.handle_back, width=100, fg_color="#3b82f6", text_color="white", hover_color="#2563eb", font=("Arial", 12, "bold"))
        back_btn.pack(side="left", padx=(0, 10))
        new_transaction_btn = ctk.CTkButton(top_bar, text="New Transaction", command=self.new_transaction, width=150, fg_color="#3b82f6", text_color="white", hover_color="#2563eb", font=("Arial", 12, "bold"))
        new_transaction_btn.pack(side="left")

        # Button frame for additional features horizontally
        button_frame = ctk.CTkFrame(self)
        button_frame.pack(fill="x", padx=10, pady=5)
        report_btn = ctk.CTkButton(button_frame, text="Purchase History Report", command=self.show_purchase_history, width=200, fg_color="#3b82f6", text_color="white", hover_color="#2563eb", font=("Arial", 12, "bold"))
        report_btn.pack(side="left", padx=(0, 10))
        settings_btn = ctk.CTkButton(button_frame, text="Settings", command=self.settings, width=100, fg_color="#3b82f6", text_color="white", hover_color="#2563eb", font=("Arial", 12, "bold"))
        settings_btn.pack(side="left")

        # Info frame with all controls in one horizontal row
        info_frame = ctk.CTkFrame(self)
        info_frame.pack(fill="x", padx=10, pady=5)

        # Use grid with one row and multiple columns for horizontal layout
        # Supplier label and combobox
        ctk.CTkLabel(info_frame, text="Supplier:", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=(0,5), pady=5, sticky="w")
        self.supplier_combobox = ctk.CTkComboBox(info_frame, values=[], width=150, command=self.on_supplier_select)
        self.supplier_combobox.grid(row=0, column=1, padx=(0,15), pady=5)

        # New Supplier button
        self.new_supplier_btn = ctk.CTkButton(info_frame, text="New Supplier", command=self.add_new_supplier, width=120, fg_color="#3b82f6", text_color="white", hover_color="#2563eb", font=("Arial", 12, "bold"))
        self.new_supplier_btn.grid(row=0, column=2, padx=(0,15), pady=5)

        # Date label and DateEntry widget from tkcalendar
        ctk.CTkLabel(info_frame, text="Date:", font=("Arial", 12, "bold")).grid(row=0, column=3, padx=(0,5), pady=5, sticky="w")
        self.date_entry = DateEntry(info_frame, width=15, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-MM-dd')
        self.date_entry.grid(row=0, column=4, padx=(0,15), pady=5)
        self.date_entry.set_date(self.transaction_date)

        # Employee label and combobox
        ctk.CTkLabel(info_frame, text="Employee:", font=("Arial", 12, "bold")).grid(row=0, column=5, padx=(0,5), pady=5, sticky="w")
        self.employee_combobox = ctk.CTkComboBox(info_frame, values=[], width=150, command=self.on_employee_select)
        self.employee_combobox.grid(row=0, column=6, padx=(0,15), pady=5)

        # Warehouse label and combobox
        ctk.CTkLabel(info_frame, text="Warehouse:", font=("Arial", 12, "bold")).grid(row=0, column=7, padx=(0,5), pady=5, sticky="w")
        self.warehouse_combobox = ctk.CTkComboBox(info_frame, values=self.warehouses, width=150, command=self.on_warehouse_select)
        self.warehouse_combobox.grid(row=0, column=8, padx=(0,15), pady=5)
        if self.warehouses:
            self.warehouse_combobox.set(self.warehouses[0])
            self.selected_warehouse = self.warehouses[0]

        # Currency label and combobox
        ctk.CTkLabel(info_frame, text="Currency:", font=("Arial", 12, "bold")).grid(row=0, column=9, padx=(0,5), pady=5, sticky="w")
        self.currency_combobox = ctk.CTkComboBox(info_frame, values=self.currencies, width=120, command=self.on_currency_select)
        self.currency_combobox.grid(row=0, column=10, padx=(0,15), pady=5)
        if self.currencies:
            self.currency_combobox.set(self.currencies[0])
            self.selected_currency = self.currencies[0]

        # Transaction Type label and combobox
        ctk.CTkLabel(info_frame, text="Transaction Type:", font=("Arial", 12, "bold")).grid(row=0, column=11, padx=(0,5), pady=5, sticky="w")
        self.transaction_type_combobox = ctk.CTkComboBox(info_frame, values=self.transaction_types, width=150, command=self.on_transaction_type_select)
        self.transaction_type_combobox.grid(row=0, column=12, padx=(0,15), pady=5)
        if self.transaction_types:
            self.transaction_type_combobox.set(self.transaction_types[0])
            self.selected_transaction_type = self.transaction_types[0]

        # Preview History button
        self.preview_history_btn = ctk.CTkButton(info_frame, text="Preview History", command=self.show_purchase_history, width=150, fg_color="#3b82f6", text_color="white", hover_color="#2563eb", font=("Arial", 12, "bold"))
        self.preview_history_btn.grid(row=0, column=13, padx=(0,15), pady=5)

        # Search bar for barcode or text with search button on right
        search_frame = ctk.CTkFrame(self)
        search_frame.pack(fill="x", padx=10, pady=5)

        self.search_var = ctk.StringVar()
        self.search_entry = ctk.CTkEntry(search_frame, textvariable=self.search_var, placeholder_text="Search barcode or text")
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.search_entry.bind("<Return>", self.handle_search)

        search_icon = ctk.CTkButton(search_frame, text="🔍", width=40, command=self.handle_search, fg_color="#3b82f6", text_color="white", hover_color="#2563eb", font=("Arial", 12, "bold"))
        search_icon.pack(side="left")

        # Table for found items
        self.table_frame = ctk.CTkFrame(self)
        self.table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Treeview for table
        self.tree = ttk.Treeview(self.table_frame, columns=("name", "qty", "unit_price", "tax", "total"), show="headings")
        self.tree.heading("name", text="Name/Description")
        self.tree.heading("qty", text="Quantity")
        self.tree.heading("unit_price", text="Unit Price")
        self.tree.heading("tax", text="Tax")
        self.tree.heading("total", text="Total")
        self.tree.column("name", width=150)
        self.tree.column("qty", width=80)
        self.tree.column("unit_price", width=100)
        self.tree.column("tax", width=50)
        self.tree.column("total", width=100)

        # Scrollbars
        v_scroll = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        h_scroll = ttk.Scrollbar(self.table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        # Pack
        self.tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")

        # Adjust the height of the table frame to be closer to the bottom of the window
        self.table_frame.update_idletasks()
        current_height = self.table_frame.winfo_height()
        desired_height = self.winfo_height() - 150  # Adjust 150 as needed for spacing
        if desired_height > current_height:
            self.table_frame.config(height=desired_height)

        # Increase text size for better readability
        style = ttk.Style()
        style.configure("Treeview", font=("Arial", 14))
        style.configure("Treeview.Heading", font=("Arial", 14, "bold"))

        # Bind double-click for editing
        self.tree.bind("<Double-1>", self.on_tree_double_click)

        # Total label at bottom right on gray background
        total_frame = ctk.CTkFrame(self)
        total_frame.pack(fill="x", padx=10, pady=10)
        total_frame.configure(fg_color="#d3d3d3")  # light gray background
        self.total_label = ctk.CTkLabel(total_frame, text="Total: $0.00", font=("Arial", 16, "bold"))
        self.total_label.pack(side="right")

        # Checkout button centered below table
        checkout_btn = ctk.CTkButton(self, text="Place Purchase Order", font=("Arial", 14, "bold"), command=self.place_order, fg_color="#3b82f6", text_color="white", hover_color="#2563eb")
        checkout_btn.pack(pady=10)

    def load_suppliers(self):
        self.suppliers = get_all_suppliers()
        supplier_names = [s[1] for s in self.suppliers]
        self.supplier_combobox.configure(values=supplier_names)
        if supplier_names:
            self.supplier_combobox.set(supplier_names[0])
            self.selected_supplier = self.suppliers[0]

    def load_employees(self):
        self.employees = get_all_users()
        employee_names = [e[1] for e in self.employees]
        self.employee_combobox.configure(values=employee_names)
        if employee_names:
            self.employee_combobox.set(employee_names[0])
            self.selected_employee = self.employees[0]

    def on_supplier_select(self, value):
        for s in self.suppliers:
            if s[1] == value:
                self.selected_supplier = s
                break

    def on_employee_select(self, value):
        for e in self.employees:
            if e[1] == value:
                self.selected_employee = e
                break

    def on_warehouse_select(self, value):
        self.selected_warehouse = value

    def on_currency_select(self, value):
        self.selected_currency = value
        self.refresh_table()

    def on_transaction_type_select(self, value):
        self.selected_transaction_type = value

    def add_new_supplier(self):
        # Open supplier management view
        from views.supplier_view import SupplierView
        def back_to_purchase():
            for widget in self.master.winfo_children():
                widget.destroy()
            PurchaseView(self.master, on_back=self.on_back)
        for widget in self.master.winfo_children():
            widget.destroy()
        SupplierView(self.master, on_back=back_to_purchase)

    def handle_search(self, event=None):
        query = self.search_var.get().strip()
        if not query:
            return
        items = search_items(query)
        if not items:
            messagebox.showinfo("No Results", "No items found matching the search.")
            return
        # For simplicity, add the first item found
        item_data = items[0]
        item = {
            "id": item_data[0],
            "name": item_data[1],
            "qty": 1,
            "unit_price": item_data[4],  # price
            "tax": 0.0,  # default tax, can be configured
        }
        self.cart.append(item)
        self.refresh_table()
        self.search_var.set("")

    def refresh_table(self):
        # Clear the tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        symbol = self.currency_symbols.get(self.selected_currency, '₦')
        total_sum = 0.0
        for item in self.cart:
            total_price = item["qty"] * item["unit_price"] * (1 + item["tax"])
            total_sum += total_price
            self.tree.insert("", "end", values=(item["name"], item["qty"], f"{symbol}{item['unit_price']:.2f}", item["tax"], f"{symbol}{total_price:.2f}"))
        self.total_label.configure(text=f"Total: {symbol}{total_sum:.2f}")

    def on_tree_double_click(self, event):
        item_id = self.tree.selection()[0]
        col = self.tree.identify_column(event.x)
        col_index = int(col[1:]) - 1  # columns start from 1
        if col_index == 1:  # qty
            self.edit_cell(item_id, "qty")
        elif col_index == 3:  # tax
            self.edit_cell(item_id, "tax")

    def edit_cell(self, item_id, col):
        x, y, w, h = self.tree.bbox(item_id, col)
        entry = ttk.Entry(self.table_frame)
        entry.place(x=x, y=y, width=w, height=h)
        entry.focus()
        current_value = self.tree.item(item_id, "values")[1 if col == "qty" else 3]
        entry.insert(0, current_value)
        def save():
            val = entry.get()
            try:
                if col == "qty":
                    qty = int(val)
                    index = self.tree.index(item_id)
                    self.cart[index]["qty"] = qty
                elif col == "tax":
                    tax = float(val)
                    index = self.tree.index(item_id)
                    self.cart[index]["tax"] = tax
                entry.destroy()
                self.refresh_table()
            except ValueError:
                entry.destroy()
        entry.bind("<Return>", lambda e: save())
        entry.bind("<FocusOut>", lambda e: entry.destroy())

    def place_order(self):
        if not self.selected_supplier:
            messagebox.showerror("Error", "Please select a supplier.")
            return
        if not self.cart:
            messagebox.showerror("Error", "Cart is empty.")
            return
        total = sum(item["qty"] * item["unit_price"] * (1 + item["tax"]) for item in self.cart)
        purchase_data = {
            "supplier_id": self.selected_supplier[0],
            "customer_id": None,
            "date": self.date_entry.get(),
            "employee_id": self.selected_employee[0] if self.selected_employee else None,
            "warehouse": self.selected_warehouse,
            "currency": self.selected_currency,
            "transaction_type": self.selected_transaction_type,
            "items": self.cart,
            "total": total,
            "status": "Pending"
        }
        create_purchase_order(purchase_data)
        messagebox.showinfo("Success", "Purchase order placed successfully.")
        self.cart.clear()
        self.refresh_table()

    def show_purchase_history(self):
        history_window = ctk.CTkToplevel(self)
        history_window.title("Purchase History")
        history_window.geometry("800x600")

        # Frame for the treeview
        frame = ctk.CTkFrame(history_window)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Treeview for orders
        columns = ("id", "supplier", "date", "total", "status")
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=20)
        tree.heading("id", text="ID")
        tree.heading("supplier", text="Supplier")
        tree.heading("date", text="Date")
        tree.heading("total", text="Total")
        tree.heading("status", text="Status")
        tree.column("id", width=50)
        tree.column("supplier", width=150)
        tree.column("date", width=100)
        tree.column("total", width=100)
        tree.column("status", width=100)

        # Scrollbars
        v_scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=v_scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")

        # Load data
        orders = get_all_purchase_orders()
        for order in orders:
            order_id, supplier_id, customer_id, date, items, total, status = order
            # Get supplier name
            supplier_name = "Unknown"
            for s in self.suppliers:
                if s[0] == supplier_id:
                    supplier_name = s[1]
                    break
            tree.insert("", "end", values=(order_id, supplier_name, date, f"${total:.2f}", status))

        # Bind double-click to show details
        def on_double_click(event):
            selected = tree.selection()
            if selected:
                item = tree.item(selected[0])
                order_id = item['values'][0]
                self.show_purchase_details(order_id, history_window)

        tree.bind("<Double-1>", on_double_click)

    def show_purchase_details(self, order_id, parent_window):
        details_window = ctk.CTkToplevel(parent_window)
        details_window.title(f"Purchase Details - Order {order_id}")
        details_window.geometry("600x400")

        # Get order data
        orders = get_all_purchase_orders()
        order = next((o for o in orders if o[0] == order_id), None)
        if not order:
            messagebox.showerror("Error", "Order not found.")
            return

        order_id, supplier_id, customer_id, date, items_json, total, status = order
        items = json.loads(items_json)

        # Display details
        ctk.CTkLabel(details_window, text=f"Order ID: {order_id}", font=("Arial", 14, "bold")).pack(pady=5)
        ctk.CTkLabel(details_window, text=f"Date: {date}", font=("Arial", 12)).pack(pady=5)
        ctk.CTkLabel(details_window, text=f"Total: ${total:.2f}", font=("Arial", 12)).pack(pady=5)
        ctk.CTkLabel(details_window, text=f"Status: {status}", font=("Arial", 12)).pack(pady=5)

        # Items table
        frame = ctk.CTkFrame(details_window)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("name", "qty", "unit_price", "tax", "total")
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)
        tree.heading("name", text="Name")
        tree.heading("qty", text="Qty")
        tree.heading("unit_price", text="Unit Price")
        tree.heading("tax", text="Tax")
        tree.heading("total", text="Total")
        tree.column("name", width=150)
        tree.column("qty", width=50)
        tree.column("unit_price", width=80)
        tree.column("tax", width=50)
        tree.column("total", width=80)

        for item in items:
            tree.insert("", "end", values=(item["name"], item["qty"], f"${item['unit_price']:.2f}", item["tax"], f"${item['qty'] * item['unit_price'] * (1 + item['tax']):.2f}"))

        tree.pack(fill="both", expand=True)

    def handle_back(self):
        if self.on_back:
            self.destroy()
            self.on_back()

    def new_transaction(self):
        self.cart.clear()
        self.search_var.set("")
        self.refresh_table()
        messagebox.showinfo("New Transaction", "Started a new transaction.")

    def settings(self):
        messagebox.showinfo("Settings", "Settings feature is not implemented yet.")
