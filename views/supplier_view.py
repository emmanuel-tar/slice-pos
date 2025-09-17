import customtkinter as ctk
from tkinter import messagebox
from models.supplier_model import get_all_suppliers, create_supplier, update_supplier, delete_supplier
import logging

class SupplierView(ctk.CTkFrame):
    def __init__(self, master=None, on_back=None):
        super().__init__(master)
        self.pack(fill="both", expand=True)
        self.on_back = on_back
        self.suppliers = []
        self._build_ui()
        self.load_suppliers()

    def _build_ui(self):
        # Top bar
        top_bar = ctk.CTkFrame(self)
        top_bar.pack(fill="x", pady=10, padx=10)
        back_btn = ctk.CTkButton(top_bar, text="Back", command=self.handle_back, width=100)
        back_btn.pack(side="left")
        ctk.CTkLabel(top_bar, text="Supplier Management", font=("Arial", 18, "bold")).pack(side="left", padx=20)

        # Add new supplier button
        add_btn = ctk.CTkButton(top_bar, text="Add New Supplier", command=self.add_new_supplier)
        add_btn.pack(side="right")

        # Suppliers list
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def load_suppliers(self):
        self.suppliers = get_all_suppliers()
        self.refresh_list()

    def refresh_list(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        for supplier in self.suppliers:
            frame = ctk.CTkFrame(self.list_frame)
            frame.pack(fill="x", pady=5, padx=5)
            info = f"ID: {supplier[0]} | Name: {supplier[1]} | Contact: {supplier[2]} | Phone: {supplier[4]}"
            ctk.CTkLabel(frame, text=info, font=("Arial", 12)).pack(side="left", padx=10)
            edit_btn = ctk.CTkButton(frame, text="Edit", width=80, command=lambda s=supplier: self.edit_supplier(s))
            edit_btn.pack(side="right", padx=5)
            delete_btn = ctk.CTkButton(frame, text="Delete", width=80, fg_color="red", command=lambda s=supplier: self.delete_supplier(s))
            delete_btn.pack(side="right", padx=5)

    def add_new_supplier(self):
        self.open_supplier_dialog()

    def edit_supplier(self, supplier):
        self.open_supplier_dialog(supplier)

    def open_supplier_dialog(self, supplier=None):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Supplier Details")
        dialog.geometry("400x400")

        ctk.CTkLabel(dialog, text="Name:").pack(pady=5)
        name_entry = ctk.CTkEntry(dialog)
        name_entry.pack(pady=5)

        ctk.CTkLabel(dialog, text="Contact:").pack(pady=5)
        contact_entry = ctk.CTkEntry(dialog)
        contact_entry.pack(pady=5)

        ctk.CTkLabel(dialog, text="Address:").pack(pady=5)
        address_entry = ctk.CTkEntry(dialog)
        address_entry.pack(pady=5)

        ctk.CTkLabel(dialog, text="Phone:").pack(pady=5)
        phone_entry = ctk.CTkEntry(dialog)
        phone_entry.pack(pady=5)

        ctk.CTkLabel(dialog, text="Email:").pack(pady=5)
        email_entry = ctk.CTkEntry(dialog)
        email_entry.pack(pady=5)

        if supplier:
            name_entry.insert(0, supplier[1])
            contact_entry.insert(0, supplier[2])
            address_entry.insert(0, supplier[3])
            phone_entry.insert(0, supplier[4])
            email_entry.insert(0, supplier[5])

        def save():
            data = {
                "name": name_entry.get(),
                "contact": contact_entry.get(),
                "address": address_entry.get(),
                "phone": phone_entry.get(),
                "email": email_entry.get()
            }
            if supplier:
                update_supplier(supplier[0], data)
                messagebox.showinfo("Success", "Supplier updated.")
            else:
                create_supplier(data)
                messagebox.showinfo("Success", "Supplier added.")
            dialog.destroy()
            self.load_suppliers()

        save_btn = ctk.CTkButton(dialog, text="Save", command=save)
        save_btn.pack(pady=20)

    def delete_supplier(self, supplier):
        if messagebox.askyesno("Delete", f"Delete supplier {supplier[1]}?"):
            delete_supplier(supplier[0])
            messagebox.showinfo("Success", "Supplier deleted.")
            self.load_suppliers()

    def handle_back(self):
        if self.on_back:
            self.destroy()
            self.on_back()
