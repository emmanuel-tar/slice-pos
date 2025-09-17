import customtkinter as ctk
from tkinter import messagebox, ttk
from models.user_model import get_all_users, create_user, update_user, delete_user, get_user_permissions, update_user_permissions
import logging

class EmployeeView(ctk.CTkScrollableFrame):
    def __init__(self, master=None, on_back=None):
        super().__init__(master)
        self.pack(fill="both", expand=True)
        self.on_back = on_back

        self.users = []
        self.selected_user = None

        self._build_ui()
        self.load_users()

    def _build_ui(self):
        top_bar = ctk.CTkFrame(self)
        top_bar.pack(fill="x", pady=10, padx=10)

        back_btn = ctk.CTkButton(top_bar, text="Back", command=self.handle_back, width=100)
        back_btn.pack(side="left", padx=(0, 10))

        new_btn = ctk.CTkButton(top_bar, text="New Employee", command=self.new_user, width=120)
        new_btn.pack(side="left", padx=(0, 10))

        edit_btn = ctk.CTkButton(top_bar, text="Edit Employee", command=self.edit_user, width=120)
        edit_btn.pack(side="left", padx=(0, 10))

        delete_btn = ctk.CTkButton(top_bar, text="Delete Employee", command=self.delete_user, width=120)
        delete_btn.pack(side="left", padx=(0, 10))

        access_control_btn = ctk.CTkButton(top_bar, text="Access Control", command=self.open_access_control, width=140)
        access_control_btn.pack(side="left", padx=(0, 10))

        self.tree = ttk.Treeview(self, columns=("username", "role"), show="headings")
        self.tree.heading("username", text="Username")
        self.tree.heading("role", text="Role")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def load_users(self):
        self.users = get_all_users()
        for row in self.tree.get_children():
            self.tree.delete(row)
        for user in self.users:
            self.tree.insert("", "end", iid=user[0], values=(user[1], user[2]))

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            user_id = int(selected[0])
            self.selected_user = next((u for u in self.users if u[0] == user_id), None)
        else:
            self.selected_user = None

    def new_user(self):
        UserForm(self.master, on_save=self.load_users)

    def edit_user(self):
        if not self.selected_user:
            messagebox.showerror("Error", "Please select an employee to edit.")
            return
        UserForm(self.master, user=self.selected_user, on_save=self.load_users)

    def delete_user(self):
        if not self.selected_user:
            messagebox.showerror("Error", "Please select an employee to delete.")
            return
        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete user '{self.selected_user[1]}'?")
        if confirm:
            delete_user(self.selected_user[0])
            logging.info(f"Deleted user {self.selected_user[1]}")
            self.load_users()

    def handle_back(self):
        if self.on_back:
            self.destroy()
            self.on_back()

class UserForm(ctk.CTkToplevel):
    def __init__(self, master, user=None, on_save=None):
        super().__init__(master)
        self.user = user
        self.on_save = on_save
        self.title("User Form")
        self.geometry("300x250")
        self._build_ui()
        if user:
            self._populate_fields()

    def _build_ui(self):
        ctk.CTkLabel(self, text="Username:").pack(pady=5)
        self.username_entry = ctk.CTkEntry(self)
        self.username_entry.pack(pady=5)

        ctk.CTkLabel(self, text="Password:").pack(pady=5)
        self.password_entry = ctk.CTkEntry(self, show="*")
        self.password_entry.pack(pady=5)

        ctk.CTkLabel(self, text="Role:").pack(pady=5)
        self.role_combobox = ctk.CTkComboBox(self, values=["admin", "manager", "cashier", "supervisor"])
        self.role_combobox.pack(pady=5)

        save_btn = ctk.CTkButton(self, text="Save", command=self.save_user)
        save_btn.pack(pady=10)

    def _populate_fields(self):
        self.username_entry.insert(0, self.user[1])
        self.role_combobox.set(self.user[2])

    def save_user(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.role_combobox.get()

        if not username or not role:
            messagebox.showerror("Error", "Username and role are required.")
            return

        if self.user:
            update_user(self.user[0], username, password, role)
        else:
            create_user(username, password, role)

        if self.on_save:
            self.on_save()
        self.destroy()

class PermissionConfigDialog(ctk.CTkToplevel):
    def __init__(self, master, user, on_save=None):
        super().__init__(master)
        self.user = user
        self.on_save = on_save
        self.title(f"Access Control for {user[1]}")
        self.geometry("400x400")
        self.permissions = {}  # function_name -> ctk.CTkCheckBox
        self._build_ui()
        self.load_permissions()

    def _build_ui(self):
        ctk.CTkLabel(self, text="Access Control - Configure User Permissions").pack(pady=10)

        self.checkbox_frame = ctk.CTkScrollableFrame(self)
        self.checkbox_frame.pack(fill="both", expand=True, padx=10, pady=10)

        save_btn = ctk.CTkButton(self, text="Save Changes", command=self.save_permissions)
        save_btn.pack(pady=10)

    def load_permissions(self):
        # Extended list of functions to control access to
        functions = [
            "create_user",
            "edit_user",
            "delete_user",
            "view_reports",
            "manage_inventory",
            "process_sales",
            "configure_settings",
            "approve_discounts",
            "manage_employees",
            "access_financial_data",
            "configure_printers",
            "manage_suppliers",
            "process_refunds"
        ]
        user_perms = get_user_permissions(self.user[0])
        for func in functions:
            allowed = user_perms.get(func, False)
            var = ctk.BooleanVar(value=allowed)
            cb = ctk.CTkCheckBox(self.checkbox_frame, text=func, variable=var)
            cb.pack(anchor="w", pady=2)
            self.permissions[func] = var

    def save_permissions(self):
        permissions = {func: var.get() for func, var in self.permissions.items()}
        update_user_permissions(self.user[0], permissions)
        messagebox.showinfo("Success", f"Permissions updated for user {self.user[1]}")
        if self.on_save:
            self.on_save()
        self.destroy()

def open_access_control(self):
    if not self.selected_user:
        messagebox.showerror("Error", "Please select an employee to configure access control.")
        return
    PermissionConfigDialog(self.master, self.selected_user, on_save=self.load_users)

EmployeeView.open_access_control = open_access_control
