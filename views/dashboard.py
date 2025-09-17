# views/dashboard_view.py
import customtkinter as ctk
from tkinter import messagebox
from config import APP_NAME
from views.sale_view import SalesScreen
from views.inventory_view import InventoryView
import logging


class DashboardView(ctk.CTkFrame):
    """
    Main application dashboard shown after login.
    Renders a responsive grid of feature tiles:
      Sales | Purchase | Employees | Reports
      Customers | Suppliers | Items/Inventory | Delivery

    Features are shown/hidden by user role.
    """
    def __init__(self, master, user_data: dict):
        super().__init__(master)
        self.master = master
        self.user_data = user_data  # {"username": "...", "role": "admin"|"manager"|"cashier"}
        self._after_jobs = []       # store any after() callbacks to cancel on destroy
        self.pack(fill="both", expand=True)

        logging.info(f"Dashboard shown for user: {self.user_data['username']} ({self.user_data['role']})")
        self._build_layout()
        self._render_tiles_for_role()

        # graceful close handling
        self.master.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------
    # Layout Scaffolding
    # ------------------------------------------------------------------
    def _build_layout(self):
        # Top header bar
        header = ctk.CTkFrame(self, height=60, fg_color=("gray20", "gray20"))
        header.pack(fill="x", side="top")

        title = ctk.CTkLabel(
            header,
            text=f"{APP_NAME} Dashboard",
            font=("Arial", 22, "bold")
        )
        title.pack(side="left", padx=20, pady=10)

        user_lbl = ctk.CTkLabel(
            header,
            text=f"User: {self.user_data['username']} ({self.user_data['role']})",
            font=("Arial", 14)
        )
        user_lbl.pack(side="right", padx=20, pady=10)

        # Main grid container
        self.grid_container = ctk.CTkFrame(self)
        self.grid_container.pack(fill="both", expand=True, padx=20, pady=20)

        # Configure 2 rows x 4 columns
        for r in range(2):
            self.grid_container.grid_rowconfigure(r, weight=1, uniform="row")
        for c in range(4):
            self.grid_container.grid_columnconfigure(c, weight=1, uniform="col")

    # ------------------------------------------------------------------
    # Feature Tile Definitions
    # ------------------------------------------------------------------
    def _feature_defs(self):
        return [
            ("sales",          "Sales",           self.open_sales_screen),
            ("purchase",       "Purchase",        self.open_purchase),
            ("employees",      "Employees",       self.open_employees),
            ("reports",        "Reports",         self.open_reports),
            ("customers",      "Customers",       self.open_customers),
            ("suppliers",      "Suppliers",       self.open_suppliers),
            ("inventory",      "Items / Inventory", self.open_inventory),
            ("delivery",       "Delivery",        self.open_delivery),
            ("printer_config", "Printer Config",  self.open_printer_config),
        ]

    # ------------------------------------------------------------------
    # Role-Based Visibility
    # ------------------------------------------------------------------
    def _allowed_for_role(self):
        role = self.user_data.get("role", "").lower()

        if role == "admin":
            return {f[0] for f in self._feature_defs()}  # all

        if role == "manager":
            return {"sales", "purchase", "reports", "inventory", "employees", "customers", "suppliers", "printer_config", "delivery"}

        if role == "supervisor":
            return {"sales", "purchase", "customers", "suppliers", "inventory", "delivery"}

        if role == "cashier":
            return {"sales", "customers", "delivery"}  # minimal

        # default fallback
        return {"sales"}

    # ------------------------------------------------------------------
    # Render Tiles
    # ------------------------------------------------------------------
    def _render_tiles_for_role(self):
        allowed = self._allowed_for_role()
        features = [f for f in self._feature_defs() if f[0] in allowed]

        # ensure we still fill the 2x4 grid; use blank spacers if fewer tiles
        # Build up to 8 cells
        cells = features[:8]
        while len(cells) < 8:
            cells.append((None, "", None))  # spacer

        idx = 0
        for r in range(2):
            for c in range(4):
                fid, label, cmd = cells[idx]
                idx += 1
                if fid is None:  # spacer
                    spacer = ctk.CTkFrame(self.grid_container, corner_radius=12, fg_color="transparent")
                    spacer.grid(row=r, column=c, padx=10, pady=10, sticky="nsew")
                    continue

                btn = ctk.CTkButton(
                    self.grid_container,
                    text=label,
                    font=("Arial", 18, "bold"),
                    height=120,
                    command=cmd,
                    corner_radius=12
                )
                btn.grid(row=r, column=c, padx=10, pady=10, sticky="nsew")

    # ------------------------------------------------------------------
    # Cleanup
    # ------------------------------------------------------------------
    def _on_close(self):
        # cancel any scheduled jobs
        for job in self._after_jobs:
            try:
                self.after_cancel(job)
            except Exception:
                pass
        self.master.destroy()

    # Example of scheduling (if needed later)
    def _schedule(self, ms, func):
        job = self.after(ms, func)
        self._after_jobs.append(job)
        return job

    # ------------------------------------------------------------------
    # Placeholder Feature Actions
    # ------------------------------------------------------------------
    

# Inside DashboardView
    def open_sales_screen(self):
        self.pack_forget()  # Hide dashboard
        logging.info(f"{self.user_data['username']} opened Sales Screen.")
        def back_to_dashboard():
            for widget in self.master.winfo_children():
                widget.destroy()
            logging.info(f"{self.user_data['username']} returned to Dashboard from Sales Screen.")
            DashboardView(self.master, self.user_data)
        def logout():
            for widget in self.master.winfo_children():
                widget.destroy()
            logging.info(f"{self.user_data['username']} logged out from Sales Screen.")
            self.master.destroy()  # Or replace with login screen logic
        SalesScreen(self.master, on_back=back_to_dashboard, on_logout=logout)


    def open_purchase(self):
        self.pack_forget()
        logging.info(f"{self.user_data['username']} opened Purchase Screen.")
        def back_to_dashboard():
            for widget in self.master.winfo_children():
                widget.destroy()
            logging.info(f"{self.user_data['username']} returned to Dashboard from Purchase Screen.")
            DashboardView(self.master, self.user_data)
        from views.purchase_view import PurchaseView
        PurchaseView(self.master, on_back=back_to_dashboard)

    def open_employees(self):
        self.pack_forget()
        logging.info(f"{self.user_data['username']} opened Employee Management.")
        def back_to_dashboard():
            for widget in self.master.winfo_children():
                widget.destroy()
            logging.info(f"{self.user_data['username']} returned to Dashboard from Employee Management.")
            DashboardView(self.master, self.user_data)
        from views.employee_view import EmployeeView
        EmployeeView(self.master, on_back=back_to_dashboard)

    def open_reports(self):
        messagebox.showinfo("Reports", "Open Reports Dashboard (to build).")

    def open_customers(self):
        self.pack_forget()
        logging.info(f"{self.user_data['username']} opened Customer Management.")
        def back_to_dashboard():
            for widget in self.master.winfo_children():
                widget.destroy()
            logging.info(f"{self.user_data['username']} returned to Dashboard from Customer Management.")
            DashboardView(self.master, self.user_data)
        from views.customer_view import CustomerView
        CustomerView(self.master, on_back=back_to_dashboard)

    def open_suppliers(self):
        self.pack_forget()
        logging.info(f"{self.user_data['username']} opened Supplier Management.")
        def back_to_dashboard():
            for widget in self.master.winfo_children():
                widget.destroy()
            logging.info(f"{self.user_data['username']} returned to Dashboard from Supplier Management.")
            DashboardView(self.master, self.user_data)
        from views.supplier_view import SupplierView
        SupplierView(self.master, on_back=back_to_dashboard)

    def open_printer_config(self):
        """Open printer configuration screen"""
        from views.printer_config_view import PrinterConfigView
        PrinterConfigView(self.master, on_back=None)

    def open_inventory(self):
        def back_to_dashboard():
            for widget in self.master.winfo_children():
                widget.destroy()
            DashboardView(self.master, self.user_data)
        def logout():
            for widget in self.master.winfo_children():
                widget.destroy()
            self.master.destroy()  # Or replace with login screen logic
        for widget in self.master.winfo_children():
            widget.destroy()
        InventoryView(self.master, on_back=back_to_dashboard, on_logout=logout)

    def open_delivery(self):
        messagebox.showinfo("Delivery", "Open Delivery / Fulfilment Module (to build).")
