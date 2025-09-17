import customtkinter as ctk
from tkinter import messagebox
from models.customer_model import get_all_customers, create_customer, update_customer, delete_customer
import logging

class CustomerView(ctk.CTkFrame):
    def __init__(self, master=None, on_back=None):
        super().__init__(master)
        self.pack(fill="both", expand=True)
        self.on_back = on_back
        self.customers = []
        self._build_ui()
        self.load_customers()

    def _build_ui(self):
        # Top bar
        top_bar = ctk.CTkFrame(self)
        top_bar.pack(fill="x", pady=10, padx=10)
        back_btn = ctk.CTkButton(top_bar, text="Back", command=self.handle_back, width=100)
        back_btn.pack(side="left")
        ctk.CTkLabel(top_bar, text="Customer Management", font=("Arial", 18, "bold")).pack(side="left", padx=20)

        # Add new customer button
        add_btn = ctk.CTkButton(top_bar, text="Add New Customer", command=self.add_new_customer)
        add_btn.pack(side="right")

        # Customers list
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def load_customers(self):
        self.customers = get_all_customers()
        self.refresh_list()

    def refresh_list(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        for customer in self.customers:
            frame = ctk.CTkFrame(self.list_frame)
            frame.pack(fill="x", pady=5, padx=5)
            info = f"ID: {customer[0]} | Name: {customer[1]} | Contact: {customer[2]} | Phone: {customer[4]}"
            ctk.CTkLabel(frame, text=info, font=("Arial", 12)).pack(side="left", padx=10)
            edit_btn = ctk.CTkButton(frame, text="Edit", width=80, command=lambda c=customer: self.edit_customer(c))
            edit_btn.pack(side="right", padx=5)
            delete_btn = ctk.CTkButton(frame, text="Delete", width=80, fg_color="red", command=lambda c=customer: self.delete_customer(c))
            delete_btn.pack(side="right", padx=5)

    def add_new_customer(self):
        self.open_customer_dialog()

    def edit_customer(self, customer):
        self.open_customer_dialog(customer)

    def open_customer_dialog(self, customer=None):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Customer Details")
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

        if customer:
            name_entry.insert(0, customer[1])
            contact_entry.insert(0, customer[2])
            address_entry.insert(0, customer[3])
            phone_entry.insert(0, customer[4])
            email_entry.insert(0, customer[5])

        def save():
            data = {
                "name": name_entry.get(),
                "contact": contact_entry.get(),
                "address": address_entry.get(),
                "phone": phone_entry.get(),
                "email": email_entry.get()
            }
            if customer:
                update_customer(customer[0], data)
                messagebox.showinfo("Success", "Customer updated.")
            else:
                create_customer(data)
                messagebox.showinfo("Success", "Customer added.")
            dialog.destroy()
            self.load_customers()

        save_btn = ctk.CTkButton(dialog, text="Save", command=save)
        save_btn.pack(pady=20)

    def delete_customer(self, customer):
        if messagebox.askyesno("Delete", f"Delete customer {customer[1]}?"):
            delete_customer(customer[0])
            messagebox.showinfo("Success", "Customer deleted.")
            self.load_customers()

    def handle_back(self):
        if self.on_back:
            self.destroy()
            self.on_back()
