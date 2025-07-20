import customtkinter as ctk
import logging
from models.item_model import create_item, get_all_items, search_items, get_categories, update_item, delete_item
import tkinter.messagebox

class InventoryView(ctk.CTkFrame):
    def __init__(self, master=None, on_back=None, on_logout=None):
        super().__init__(master)
        self.master = master
        self.on_back = on_back
        self.on_logout = on_logout
        self.pack(fill="both", expand=True)
        self.grid_columnconfigure(0, weight=1, uniform="col")
        self.grid_columnconfigure(1, weight=2, uniform="col")
        self.build_left_panel()
        self.build_form()
        self.refresh_item_list()
        self.editing_item_id = None  # Track if editing

    def build_left_panel(self):
        # Left panel: search bar and item list
        left_panel = ctk.CTkFrame(self)
        left_panel.grid(row=0, column=0, rowspan=2, sticky="nswe", padx=(10, 5), pady=10)
        left_panel.grid_rowconfigure(1, weight=1)
        # Search bar
        search_frame = ctk.CTkFrame(left_panel)
        search_frame.grid(row=0, column=0, pady=(0, 5), padx=5, sticky="ew")
        search_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(search_frame, text="Search:").grid(row=0, column=0, padx=5)
        self.search_entry = ctk.CTkEntry(search_frame, width=180)
        self.search_entry.grid(row=0, column=1, padx=5, sticky="ew")
        ctk.CTkButton(search_frame, text="Go", command=self.search_items, width=40).grid(row=0, column=2, padx=5)
        ctk.CTkButton(search_frame, text="Show All", command=self.refresh_item_list, width=70).grid(row=0, column=3, padx=5)
        # Item list
        self.list_frame = ctk.CTkScrollableFrame(left_panel, height=500, width=350)
        self.list_frame.grid(row=1, column=0, sticky="nswe", padx=5, pady=5)

    def build_form(self):
        # Navigation Buttons
        nav_frame = ctk.CTkFrame(self)
        nav_frame.grid(row=0, column=1, sticky="ew", pady=(10, 10))
        nav_frame.grid_columnconfigure((0, 1, 2), weight=1)
        back_btn = ctk.CTkButton(nav_frame, text="Back", command=self.handle_back, width=100)
        back_btn.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        logout_btn = ctk.CTkButton(nav_frame, text="Logout", command=self.handle_logout, width=100)
        logout_btn.grid(row=0, column=2, padx=10, pady=10, sticky="e")

        # Centered form frame
        self.form_frame = ctk.CTkFrame(self)
        self.form_frame.grid(row=1, column=1, pady=10, padx=10, sticky="n")
        self.form_frame.grid_columnconfigure(0, weight=1)
        self.form_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self.form_frame, text="Add New Inventory Item", font=("Arial", 20, "bold")).grid(row=0, column=0, columnspan=2, pady=20)

        # Item Name
        ctk.CTkLabel(self.form_frame, text="Item Name:").grid(row=1, column=0, sticky="e", padx=10, pady=5)
        self.name_entry = ctk.CTkEntry(self.form_frame, width=250)
        self.name_entry.grid(row=1, column=1, sticky="w", padx=10, pady=5)

        # Barcode
        ctk.CTkLabel(self.form_frame, text="Barcode:").grid(row=2, column=0, sticky="e", padx=10, pady=5)
        self.barcode_entry = ctk.CTkEntry(self.form_frame, width=250)
        self.barcode_entry.grid(row=2, column=1, sticky="w", padx=10, pady=5)

        # Category (ComboBox)
        ctk.CTkLabel(self.form_frame, text="Category:").grid(row=3, column=0, sticky="e", padx=10, pady=5)
        categories = get_categories() or ["General", "Food", "Beverage", "Other"]
        self.category_combo = ctk.CTkComboBox(self.form_frame, values=categories, width=250)
        self.category_combo.grid(row=3, column=1, sticky="w", padx=10, pady=5)
        if categories:
            self.category_combo.set(categories[0])

        # Minimum Quantity
        ctk.CTkLabel(self.form_frame, text="Minimum Quantity:").grid(row=4, column=0, sticky="e", padx=10, pady=5)
        self.min_qty_entry = ctk.CTkEntry(self.form_frame, width=250)
        self.min_qty_entry.grid(row=4, column=1, sticky="w", padx=10, pady=5)

        # Maximum Quantity
        ctk.CTkLabel(self.form_frame, text="Maximum Quantity:").grid(row=5, column=0, sticky="e", padx=10, pady=5)
        self.max_qty_entry = ctk.CTkEntry(self.form_frame, width=250)
        self.max_qty_entry.grid(row=5, column=1, sticky="w", padx=10, pady=5)

        # Cost Price
        ctk.CTkLabel(self.form_frame, text="Cost Price:").grid(row=6, column=0, sticky="e", padx=10, pady=5)
        self.cost_price_entry = ctk.CTkEntry(self.form_frame, width=250)
        self.cost_price_entry.grid(row=6, column=1, sticky="w", padx=10, pady=5)

        # Selling Price
        ctk.CTkLabel(self.form_frame, text="Selling Price:").grid(row=7, column=0, sticky="e", padx=10, pady=5)
        self.selling_price_entry = ctk.CTkEntry(self.form_frame, width=250)
        self.selling_price_entry.grid(row=7, column=1, sticky="w", padx=10, pady=5)

        # Alternative Item
        ctk.CTkLabel(self.form_frame, text="Alternative Item:").grid(row=8, column=0, sticky="e", padx=10, pady=5)
        self.alt_item_entry = ctk.CTkEntry(self.form_frame, width=250)
        self.alt_item_entry.grid(row=8, column=1, sticky="w", padx=10, pady=5)

        # Description
        ctk.CTkLabel(self.form_frame, text="Description:").grid(row=9, column=0, sticky="e", padx=10, pady=5)
        self.desc_entry = ctk.CTkEntry(self.form_frame, width=250)
        self.desc_entry.grid(row=9, column=1, sticky="w", padx=10, pady=5)

        # Active/Inactive
        self.active_var = ctk.BooleanVar(value=True)
        self.active_check = ctk.CTkCheckBox(self.form_frame, text="Active", variable=self.active_var)
        self.active_check.grid(row=10, column=1, sticky="w", padx=10, pady=5)

        # Save and Clear Buttons
        btn_frame = ctk.CTkFrame(self.form_frame)
        btn_frame.grid(row=11, column=0, columnspan=2, pady=20)
        ctk.CTkButton(btn_frame, text="Save", command=self.save_item, width=120).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Clear", command=self.clear_form, width=120).pack(side="left", padx=10)

    def refresh_item_list(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        items = get_all_items()
        self.display_items(items)

    def search_items(self):
        query = self.search_entry.get().strip()
        if not query:
            self.refresh_item_list()
            return
        items = search_items(query)
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        self.display_items(items)

    def display_items(self, items):
        # Header
        header = ctk.CTkFrame(self.list_frame)
        header.pack(fill="x")
        for i, col in enumerate(["ID", "Name", "Barcode", "Category", "Price", "Stock", "Actions"]):
            ctk.CTkLabel(header, text=col, font=("Arial", 12, "bold"), width=12).grid(row=0, column=i, padx=2, pady=2)
        # Items
        for row, item in enumerate(items, start=1):
            row_frame = ctk.CTkFrame(self.list_frame)
            row_frame.pack(fill="x")
            for i, val in enumerate(item):
                ctk.CTkLabel(row_frame, text=str(val), width=12).grid(row=0, column=i, padx=2, pady=2)
            ctk.CTkButton(row_frame, text="Edit", width=40, command=lambda it=item: self.edit_item(it)).grid(row=0, column=6, padx=2)
            ctk.CTkButton(row_frame, text="Delete", width=50, command=lambda it=item: self.delete_item(it[0])).grid(row=0, column=7, padx=2)

    def edit_item(self, item):
        # item: (id, name, barcode, category, price, stock)
        self.editing_item_id = item[0]
        self.name_entry.delete(0, "end"); self.name_entry.insert(0, item[1])
        self.barcode_entry.delete(0, "end"); self.barcode_entry.insert(0, item[2])
        self.category_combo.set(item[3])
        self.min_qty_entry.delete(0, "end")
        self.max_qty_entry.delete(0, "end"); self.max_qty_entry.insert(0, str(item[5]))
        self.cost_price_entry.delete(0, "end")
        self.selling_price_entry.delete(0, "end"); self.selling_price_entry.insert(0, str(item[4]))
        self.alt_item_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.active_var.set(True)

    def delete_item(self, item_id):
        if tkinter.messagebox.askyesno("Delete Item", "Are you sure you want to delete this item?"):
            delete_item(item_id)
            self.refresh_item_list()
            tkinter.messagebox.showinfo("Deleted", "Item deleted successfully.")

    def handle_back(self):
        if self.on_back:
            self.destroy()
            self.on_back()

    def handle_logout(self):
        if self.on_logout:
            self.destroy()
            self.on_logout()

    def save_item(self):
        # Validate required fields
        name = self.name_entry.get().strip()
        barcode = self.barcode_entry.get().strip()
        category = self.category_combo.get().strip()
        min_qty = self.min_qty_entry.get().strip()
        max_qty = self.max_qty_entry.get().strip()
        cost_price = self.cost_price_entry.get().strip()
        selling_price = self.selling_price_entry.get().strip()
        alt_item = self.alt_item_entry.get().strip()
        desc = self.desc_entry.get().strip()
        active = self.active_var.get()

        errors = []
        if not name:
            errors.append("Item Name is required.")
        if not barcode:
            errors.append("Barcode is required.")
        if not min_qty.isdigit():
            errors.append("Minimum Quantity must be a number.")
        if not max_qty.isdigit():
            errors.append("Maximum Quantity must be a number.")
        try:
            float(cost_price)
        except ValueError:
            errors.append("Cost Price must be a number.")
        try:
            float(selling_price)
        except ValueError:
            errors.append("Selling Price must be a number.")

        if errors:
            tkinter.messagebox.showwarning("Validation Error", "\n".join(errors))
            return

        item_data = {
            "name": name,
            "barcode": barcode,
            "category": category,
            "min_qty": int(min_qty),
            "max_qty": int(max_qty),
            "cost_price": float(cost_price),
            "selling_price": float(selling_price),
            "alt_item": alt_item,
            "desc": desc,
            "active": active
        }
        if self.editing_item_id:
            update_item(self.editing_item_id, item_data)
            tkinter.messagebox.showinfo("Updated", "Item updated successfully!")
            self.editing_item_id = None
        else:
            create_item(item_data)
            tkinter.messagebox.showinfo("Success", "Item saved successfully!")
        logging.info(f"Inventory item created/updated: {item_data}")
        self.clear_form()
        self.refresh_item_list()

    def clear_form(self):
        self.name_entry.delete(0, "end")
        self.barcode_entry.delete(0, "end")
        self.category_combo.set("")
        self.min_qty_entry.delete(0, "end")
        self.max_qty_entry.delete(0, "end")
        self.cost_price_entry.delete(0, "end")
        self.selling_price_entry.delete(0, "end")
        self.alt_item_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.active_var.set(True)

if __name__ == "__main__":
    root = ctk.CTk()
    root.title("Inventory Management")
    InventoryView(root)
    root.mainloop()
