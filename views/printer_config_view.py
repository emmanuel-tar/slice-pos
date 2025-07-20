import customtkinter as ctk
from tkinter import messagebox
import logging
from utils.printer_config import printer_config
from utils.printer_utils import get_available_printers

class PrinterConfigView(ctk.CTkToplevel):
    def __init__(self, master=None, on_back=None):
        super().__init__(master)
        self.title("Printer Configuration")
        self.geometry("800x600")
        self.configure(padx=20, pady=20)
        
        self.on_back = on_back
        
        # Center the window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (800 // 2)
        y = (self.winfo_screenheight() // 2) - (600 // 2)
        self.geometry(f"800x600+{x}+{y}")
        
        # Make modal
        self.transient(master)
        self.grab_set()
        
        self.create_widgets()
        self.load_current_config()
        
    def create_widgets(self):
        # Header
        header_frame = ctk.CTkFrame(self)
        header_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(header_frame, text="PRINTER CONFIGURATION", font=("Arial", 24, "bold")).pack(pady=10)
        
        # Main content frame
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True)
        
        # Default Printer Section
        self.create_printer_section(main_frame)
        
        # Company Information Section
        self.create_company_section(main_frame)
        
        # Receipt Settings Section
        self.create_receipt_section(main_frame)
        
        # Buttons
        buttons_frame = ctk.CTkFrame(self)
        buttons_frame.pack(fill="x", pady=20)
        
        ctk.CTkButton(buttons_frame, text="Back", command=self.handle_back, 
                     fg_color="#6c757d", hover_color="#5a6268").pack(side="left", padx=10, pady=10)
        ctk.CTkButton(buttons_frame, text="Save Configuration", command=self.save_configuration,
                     fg_color="#28a745", hover_color="#218838").pack(side="right", padx=10, pady=10)
        ctk.CTkButton(buttons_frame, text="Test Printer", command=self.test_printer,
                     fg_color="#17a2b8", hover_color="#138496").pack(side="right", padx=10, pady=10)
    
    def create_printer_section(self, parent):
        """Create default printer selection section"""
        printer_frame = ctk.CTkFrame(parent)
        printer_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(printer_frame, text="Default Printer", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Get available printers
        printers = get_available_printers()
        
        # Printer selection
        printer_select_frame = ctk.CTkFrame(printer_frame)
        printer_select_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(printer_select_frame, text="Select Default Printer:").pack(anchor="w", padx=10, pady=5)
        
        self.printer_var = ctk.StringVar()
        self.printer_combo = ctk.CTkComboBox(printer_select_frame, values=[p["name"] for p in printers])
        self.printer_combo.pack(fill="x", padx=10, pady=5)
        
        # Receipt format
        format_frame = ctk.CTkFrame(printer_frame)
        format_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(format_frame, text="Receipt Format:").pack(anchor="w", padx=10, pady=5)
        
        self.format_var = ctk.StringVar()
        format_options = ["PDF", "TEXT", "BOTH"]
        for i, option in enumerate(format_options):
            btn = ctk.CTkRadioButton(format_frame, text=option, variable=self.format_var, value=option)
            btn.pack(anchor="w", padx=10, pady=2)
        
        # Auto-open option
        auto_open_frame = ctk.CTkFrame(printer_frame)
        auto_open_frame.pack(fill="x", padx=20, pady=10)
        
        self.auto_open_var = ctk.BooleanVar()
        ctk.CTkCheckBox(auto_open_frame, text="Auto-open receipts after printing", 
                       variable=self.auto_open_var).pack(anchor="w", padx=10, pady=5)
    
    def create_company_section(self, parent):
        """Create company information section"""
        company_frame = ctk.CTkFrame(parent)
        company_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(company_frame, text="Company Information", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Company fields
        fields_frame = ctk.CTkFrame(company_frame)
        fields_frame.pack(fill="x", padx=20, pady=10)
        
        # Company name
        ctk.CTkLabel(fields_frame, text="Company Name:").grid(row=0, column=0, sticky="w", padx=10, pady=5)
        self.company_name_entry = ctk.CTkEntry(fields_frame, width=300)
        self.company_name_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=5)
        
        # Address
        ctk.CTkLabel(fields_frame, text="Address:").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.address_entry = ctk.CTkEntry(fields_frame, width=300)
        self.address_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=5)
        
        # Phone
        ctk.CTkLabel(fields_frame, text="Phone:").grid(row=2, column=0, sticky="w", padx=10, pady=5)
        self.phone_entry = ctk.CTkEntry(fields_frame, width=300)
        self.phone_entry.grid(row=2, column=1, sticky="ew", padx=10, pady=5)
        
        # Email
        ctk.CTkLabel(fields_frame, text="Email:").grid(row=3, column=0, sticky="w", padx=10, pady=5)
        self.email_entry = ctk.CTkEntry(fields_frame, width=300)
        self.email_entry.grid(row=3, column=1, sticky="ew", padx=10, pady=5)
        
        # Website
        ctk.CTkLabel(fields_frame, text="Website:").grid(row=4, column=0, sticky="w", padx=10, pady=5)
        self.website_entry = ctk.CTkEntry(fields_frame, width=300)
        self.website_entry.grid(row=4, column=1, sticky="ew", padx=10, pady=5)
        
        fields_frame.grid_columnconfigure(1, weight=1)
    
    def create_receipt_section(self, parent):
        """Create receipt template settings section"""
        receipt_frame = ctk.CTkFrame(parent)
        receipt_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(receipt_frame, text="Receipt Template Settings", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Template options
        template_frame = ctk.CTkFrame(receipt_frame)
        template_frame.pack(fill="x", padx=20, pady=10)
        
        # Checkboxes for template options
        self.show_logo_var = ctk.BooleanVar()
        ctk.CTkCheckBox(template_frame, text="Show company logo", variable=self.show_logo_var).pack(anchor="w", padx=10, pady=2)
        
        self.show_barcode_var = ctk.BooleanVar()
        ctk.CTkCheckBox(template_frame, text="Show barcode on receipt", variable=self.show_barcode_var).pack(anchor="w", padx=10, pady=2)
        
        self.show_tax_details_var = ctk.BooleanVar()
        ctk.CTkCheckBox(template_frame, text="Show detailed tax breakdown", variable=self.show_tax_details_var).pack(anchor="w", padx=10, pady=2)
        
        self.show_payment_details_var = ctk.BooleanVar()
        ctk.CTkCheckBox(template_frame, text="Show payment details", variable=self.show_payment_details_var).pack(anchor="w", padx=10, pady=2)
        
        # Footer message
        footer_frame = ctk.CTkFrame(receipt_frame)
        footer_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(footer_frame, text="Footer Message:").pack(anchor="w", padx=10, pady=5)
        self.footer_entry = ctk.CTkEntry(footer_frame, placeholder_text="Thank you for your purchase!")
        self.footer_entry.pack(fill="x", padx=10, pady=5)
    
    def load_current_config(self):
        """Load current configuration into the form"""
        try:
            # Load default printer
            default_printer = printer_config.get_default_printer()
            if default_printer:
                self.printer_combo.set(default_printer["name"])
            
            # Load receipt format
            receipt_format = printer_config.get_receipt_format()
            self.format_var.set(receipt_format)
            
            # Load auto-open setting
            auto_open = printer_config.should_auto_open_receipt()
            self.auto_open_var.set(auto_open)
            
            # Load company info
            company_info = printer_config.get_company_info()
            self.company_name_entry.insert(0, company_info.get("name", ""))
            self.address_entry.insert(0, company_info.get("address", ""))
            self.phone_entry.insert(0, company_info.get("phone", ""))
            self.email_entry.insert(0, company_info.get("email", ""))
            self.website_entry.insert(0, company_info.get("website", ""))
            
            # Load template settings
            template = printer_config.get_receipt_template()
            self.show_logo_var.set(template.get("show_logo", True))
            self.show_barcode_var.set(template.get("show_barcode", True))
            self.show_tax_details_var.set(template.get("show_tax_details", True))
            self.show_payment_details_var.set(template.get("show_payment_details", True))
            self.footer_entry.insert(0, template.get("footer_message", "Thank you for your purchase!"))
            
        except Exception as e:
            logging.error(f"Failed to load printer configuration: {e}")
            messagebox.showerror("Error", f"Failed to load configuration: {str(e)}")
    
    def save_configuration(self):
        """Save the configuration"""
        try:
            # Save default printer
            printer_name = self.printer_combo.get()
            printers = get_available_printers()
            selected_printer = next((p for p in printers if p["name"] == printer_name), None)
            if selected_printer:
                printer_config.set_default_printer(
                    selected_printer["name"],
                    selected_printer["type"],
                    selected_printer["description"]
                )
            
            # Save receipt format
            printer_config.set_receipt_format(self.format_var.get())
            
            # Save auto-open setting
            printer_config.set_auto_open_receipt(self.auto_open_var.get())
            
            # Save company info
            company_info = {
                "name": self.company_name_entry.get(),
                "address": self.address_entry.get(),
                "phone": self.phone_entry.get(),
                "email": self.email_entry.get(),
                "website": self.website_entry.get()
            }
            printer_config.set_company_info(company_info)
            
            # Save template settings
            template = {
                "show_logo": self.show_logo_var.get(),
                "show_barcode": self.show_barcode_var.get(),
                "show_tax_details": self.show_tax_details_var.get(),
                "show_payment_details": self.show_payment_details_var.get(),
                "footer_message": self.footer_entry.get()
            }
            printer_config.set_receipt_template(template)
            
            messagebox.showinfo("Success", "Printer configuration saved successfully!")
            logging.info("Printer configuration saved")
            
        except Exception as e:
            logging.error(f"Failed to save printer configuration: {e}")
            messagebox.showerror("Error", f"Failed to save configuration: {str(e)}")
    
    def test_printer(self):
        """Test the current printer configuration"""
        try:
            from utils.printer_utils import print_receipt
            
            # Create test receipt
            test_items = [
                {"name": "Test Item 1", "price": 10.00, "qty": 2},
                {"name": "Test Item 2", "price": 5.50, "qty": 1}
            ]
            
            success = print_receipt(
                cart_items=test_items,
                payment_method="Test Payment",
                subtotal=25.50,
                tax=1.91,
                discount=0.0,
                total=27.41,
                cashier="Test User",
                order_id="TEST001",
                parent=self,
                payment_details={"cash_received": 30.00, "change": 2.59}
            )
            
            if success:
                messagebox.showinfo("Test Success", "Test receipt printed successfully!")
            else:
                messagebox.showwarning("Test Failed", "Test receipt printing failed.")
                
        except Exception as e:
            logging.error(f"Printer test failed: {e}")
            messagebox.showerror("Test Error", f"Printer test failed: {str(e)}")
    
    def handle_back(self):
        """Handle back button"""
        if self.on_back:
            self.on_back()
        self.destroy() 