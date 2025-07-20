import customtkinter as ctk
from tkinter import messagebox
import logging
import datetime
from typing import List, Dict, Callable

class PaymentScreen(ctk.CTkToplevel):
    def __init__(self, master=None, cart_items: List[Dict] = None, 
                 subtotal: float = 0.0, tax: float = 0.0, discount: float = 0.0, 
                 total: float = 0.0, cashier: str = "Admin", on_complete: Callable = None):
        super().__init__(master)
        self.title("Payment Screen")
        self.geometry("500x600")  # Reduced size
        self.configure(padx=15, pady=15)  # Reduced padding
        
        self.cart_items = cart_items or []
        self.subtotal = subtotal
        self.tax = tax
        self.discount = discount
        self.total = total
        self.cashier = cashier
        self.on_complete = on_complete
        
        # Payment method
        self.payment_method = "Cash"
        self.cash_received = 0.0
        self.change_amount = 0.0
        
        self.create_widgets()
        self.update_change()
        
        # Center the window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.winfo_screenheight() // 2) - (600 // 2)
        self.geometry(f"500x600+{x}+{y}")
        
        # Make modal
        self.transient(master)
        self.grab_set()
        
    def create_widgets(self):
        # Main scrollable frame
        main_scroll = ctk.CTkScrollableFrame(self, height=550)
        main_scroll.pack(fill="both", expand=True)
        
        # Header
        header_frame = ctk.CTkFrame(main_scroll)
        header_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(header_frame, text="PAYMENT", font=("Arial", 20, "bold")).pack(pady=8)
        
        # Order Summary (compact)
        summary_frame = ctk.CTkFrame(main_scroll)
        summary_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(summary_frame, text="Order Summary", font=("Arial", 14, "bold")).pack(pady=8)
        
        # Compact items list
        items_frame = ctk.CTkScrollableFrame(summary_frame, height=120)  # Reduced height
        items_frame.pack(fill="x", padx=15, pady=(0, 10))
        
        # Header for items (compact)
        header_items = ctk.CTkFrame(items_frame)
        header_items.pack(fill="x")
        ctk.CTkLabel(header_items, text="Item", font=("Arial", 10, "bold"), width=150).pack(side="left", padx=3)
        ctk.CTkLabel(header_items, text="Qty", font=("Arial", 10, "bold"), width=40).pack(side="left", padx=3)
        ctk.CTkLabel(header_items, text="Price", font=("Arial", 10, "bold"), width=60).pack(side="left", padx=3)
        ctk.CTkLabel(header_items, text="Total", font=("Arial", 10, "bold"), width=60).pack(side="left", padx=3)
        
        # Items (compact)
        for item in self.cart_items:
            item_frame = ctk.CTkFrame(items_frame)
            item_frame.pack(fill="x", pady=1)
            ctk.CTkLabel(item_frame, text=item["name"][:15], width=150, font=("Arial", 9)).pack(side="left", padx=3)
            ctk.CTkLabel(item_frame, text=str(item["qty"]), width=40, font=("Arial", 9)).pack(side="left", padx=3)
            ctk.CTkLabel(item_frame, text=f"${item['price']:.2f}", width=60, font=("Arial", 9)).pack(side="left", padx=3)
            ctk.CTkLabel(item_frame, text=f"${item['qty']*item['price']:.2f}", width=60, font=("Arial", 9)).pack(side="left", padx=3)
        
        # Totals (compact)
        totals_frame = ctk.CTkFrame(summary_frame)
        totals_frame.pack(fill="x", padx=15, pady=8)
        
        ctk.CTkLabel(totals_frame, text=f"Subtotal: ${self.subtotal:.2f}", font=("Arial", 12)).pack(anchor="w", padx=8, pady=1)
        if self.discount > 0:
            ctk.CTkLabel(totals_frame, text=f"Discount: ${self.discount:.2f}", font=("Arial", 12)).pack(anchor="w", padx=8, pady=1)
        ctk.CTkLabel(totals_frame, text=f"Tax: ${self.tax:.2f}", font=("Arial", 12)).pack(anchor="w", padx=8, pady=1)
        ctk.CTkLabel(totals_frame, text=f"TOTAL: ${self.total:.2f}", font=("Arial", 16, "bold")).pack(anchor="w", padx=8, pady=5)
        
        # Payment Method Selection (compact)
        payment_frame = ctk.CTkFrame(main_scroll)
        payment_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(payment_frame, text="Payment Method", font=("Arial", 14, "bold")).pack(pady=8)
        
        # Payment method buttons (compact grid)
        methods_frame = ctk.CTkFrame(payment_frame)
        methods_frame.pack(fill="x", padx=15, pady=(0, 8))
        
        self.payment_var = ctk.StringVar(value="Cash")
        
        methods = [
            ("Cash", "Cash"),
            ("Card", "Card"),
            ("Mobile Money", "Mobile Money"),
            ("Bank Transfer", "Bank Transfer")
        ]
        
        for i, (text, value) in enumerate(methods):
            btn = ctk.CTkRadioButton(methods_frame, text=text, variable=self.payment_var, 
                                   value=value, command=self.on_payment_method_change, font=("Arial", 11))
            btn.grid(row=i//2, column=i%2, padx=8, pady=3, sticky="w")
        
        # Cash handling (only show for cash payments)
        self.cash_frame = ctk.CTkFrame(payment_frame)
        self.cash_frame.pack(fill="x", padx=15, pady=8)
        
        ctk.CTkLabel(self.cash_frame, text="Cash Received:", font=("Arial", 12)).pack(anchor="w", padx=8, pady=3)
        self.cash_entry = ctk.CTkEntry(self.cash_frame, placeholder_text="Enter amount received", height=30)
        self.cash_entry.pack(fill="x", padx=8, pady=3)
        self.cash_entry.bind("<KeyRelease>", self.on_cash_amount_change)
        
        self.change_label = ctk.CTkLabel(self.cash_frame, text="Change: $0.00", font=("Arial", 12, "bold"))
        self.change_label.pack(anchor="w", padx=8, pady=3)
        
        # Quick cash buttons (compact)
        quick_cash_frame = ctk.CTkFrame(self.cash_frame)
        quick_cash_frame.pack(fill="x", padx=8, pady=3)
        
        quick_amounts = [5, 10, 20, 50, 100]
        for amount in quick_amounts:
            btn = ctk.CTkButton(quick_cash_frame, text=f"${amount}", width=50, height=25,
                              command=lambda a=amount: self.set_cash_amount(a), font=("Arial", 10))
            btn.pack(side="left", padx=1)
        
        # Action buttons (at the bottom, outside scrollable frame)
        buttons_frame = ctk.CTkFrame(self)
        buttons_frame.pack(fill="x", side="bottom", pady=(10, 0))
        
        # Three buttons: Cancel, Print Receipt, Complete Payment
        ctk.CTkButton(buttons_frame, text="Cancel", command=self.cancel_payment, 
                     fg_color="#dc3545", hover_color="#c82333", width=100, height=35).pack(side="left", padx=5, pady=8)
        
        ctk.CTkButton(buttons_frame, text="Print Receipt", command=self.print_receipt_only,
                     fg_color="#17a2b8", hover_color="#138496", width=120, height=35).pack(side="left", padx=5, pady=8)
        
        ctk.CTkButton(buttons_frame, text="Complete Payment", command=self.complete_payment,
                     fg_color="#28a745", hover_color="#218838", width=140, height=35).pack(side="right", padx=5, pady=8)
        
        # Initially hide cash frame for non-cash payments
        self.on_payment_method_change()
    
    def on_payment_method_change(self):
        """Handle payment method change"""
        self.payment_method = self.payment_var.get()
        if self.payment_method == "Cash":
            self.cash_frame.pack(fill="x", padx=15, pady=8)
            self.cash_entry.focus_set()
        else:
            self.cash_frame.pack_forget()
    
    def on_cash_amount_change(self, event=None):
        """Handle cash amount change"""
        try:
            self.cash_received = float(self.cash_entry.get() or 0)
            self.update_change()
        except ValueError:
            self.cash_received = 0
            self.update_change()
    
    def set_cash_amount(self, amount):
        """Set cash amount from quick buttons"""
        self.cash_entry.delete(0, "end")
        self.cash_entry.insert(0, str(amount))
        self.on_cash_amount_change()
    
    def update_change(self):
        """Update change amount"""
        self.change_amount = max(0, self.cash_received - self.total)
        self.change_label.configure(text=f"Change: ${self.change_amount:.2f}")
    
    def validate_payment(self):
        """Validate payment before completion"""
        if self.payment_method == "Cash":
            if self.cash_received < self.total:
                messagebox.showerror("Insufficient Payment", 
                                   f"Cash received (${self.cash_received:.2f}) is less than total (${self.total:.2f})")
                return False
        
        return True
    
    def print_receipt_only(self):
        """Print receipt without completing payment"""
        if not self.validate_payment():
            return
        
        # Generate order ID
        order_id = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        
        # Payment details
        payment_details = {
            "method": self.payment_method,
            "cash_received": self.cash_received,
            "change": self.change_amount,
            "order_id": order_id,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Print receipt
        try:
            from utils.printer_utils import print_receipt
            success = print_receipt(
                cart_items=self.cart_items,
                payment_method=self.payment_method,
                subtotal=self.subtotal,
                tax=self.tax,
                discount=self.discount,
                total=self.total,
                cashier=self.cashier,
                order_id=order_id,
                parent=self,
                payment_details=payment_details
            )
            
            if success:
                logging.info(f"Receipt printed successfully. Order ID: {order_id}")
                messagebox.showinfo("Receipt Printed", 
                                  f"Receipt printed successfully!\nOrder ID: {order_id}")
            else:
                logging.warning("Receipt printing failed")
                messagebox.showwarning("Printing Failed", "Receipt printing failed.")
                
        except Exception as e:
            logging.error(f"Receipt printing failed: {e}")
            messagebox.showerror("Error", f"Receipt printing failed: {str(e)}")
    
    def complete_payment(self):
        """Complete the payment and print receipt"""
        if not self.validate_payment():
            return
        
        # Generate order ID
        order_id = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        
        # Payment details
        payment_details = {
            "method": self.payment_method,
            "cash_received": self.cash_received,
            "change": self.change_amount,
            "order_id": order_id,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Print receipt
        try:
            from utils.printer_utils import print_receipt
            success = print_receipt(
                cart_items=self.cart_items,
                payment_method=self.payment_method,
                subtotal=self.subtotal,
                tax=self.tax,
                discount=self.discount,
                total=self.total,
                cashier=self.cashier,
                order_id=order_id,
                parent=self,
                payment_details=payment_details
            )
            
            if success:
                logging.info(f"Payment completed successfully. Order ID: {order_id}")
                messagebox.showinfo("Payment Complete", 
                                  f"Payment completed successfully!\nOrder ID: {order_id}\nChange: ${self.change_amount:.2f}")
            else:
                logging.warning("Receipt printing failed")
                messagebox.showwarning("Printing Failed", "Payment completed but receipt printing failed.")
                
        except Exception as e:
            logging.error(f"Payment completion failed: {e}")
            messagebox.showerror("Error", f"Payment completion failed: {str(e)}")
            return
        
        # Call completion callback
        if self.on_complete:
            self.on_complete(payment_details)
        
        # Close payment window
        self.destroy()
    
    def cancel_payment(self):
        """Cancel payment and close window"""
        if messagebox.askyesno("Cancel Payment", "Are you sure you want to cancel this payment?"):
            self.destroy() 