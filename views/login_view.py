# views/login_view.py

import customtkinter as ctk
from tkinter import messagebox
from controllers.auth_controllers import authenticate_user
from models.user_model import create_default_admin
from views.dashboard import DashboardView


class LoginView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill="both", expand=True)
        self.create_widgets()

    def create_widgets(self):
        self.label = ctk.CTkLabel(self, text="Login", font=("Arial", 20))

class LoginView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill="both", expand=True)
        self.create_widgets()
        create_default_admin()  # Ensure admin account exists

    def create_widgets(self):
        ctk.CTkLabel(self, text="SLICE POS LOGIN", font=("Arial", 20, "bold")).pack(pady=20)

        self.username_entry = ctk.CTkEntry(self, placeholder_text="Username")
        self.username_entry.pack(pady=10)

        self.password_entry = ctk.CTkEntry(self, placeholder_text="Password", show="*")
        self.password_entry.pack(pady=10)

        self.login_button = ctk.CTkButton(self, text="Login", command=self.login)
        self.login_button.pack(pady=15)

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        user = authenticate_user(username, password)
        if user:
        # user is a dict: {"username": "...", "role": "..."} (make sure your controller returns this)
            self.pack_forget()
            self.destroy()
            DashboardView(self.master, user)  # load dashboard in same root window
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    def handle_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        result = authenticate_user(username, password)
        if result:
            self.master.withdraw()
            from views.dashboard import DashboardView
            DashboardView(self.master, )
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")