import logging
import datetime
import os
from typing import List, Dict, Optional
import tkinter as tk
from tkinter import messagebox
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.printer_config import printer_config

class PrinterError(Exception):
    """Custom exception for printer-related errors"""
    pass

class PrinterManager:
    """Manages different printing methods with fallback options"""
    
    def __init__(self):
        self.usb_printer = None
        self.printer_available = False
        self._initialize_printer()
    
    def _initialize_printer(self):
        """Initialize USB printer with error handling"""
        try:
            from escpos.printer import Usb
            # Common thermal printer vendor/product IDs
            printer_configs = [
                (0x04b8, 0x0e15),  # Epson TM-T20
                (0x04b8, 0x0202),  # Epson TM-T88
                (0x0483, 0x5740),  # STMicroelectronics
                (0x0525, 0xa4a7),  # NetChip Technology
                (0x0416, 0x5011),  # WinChipHead
            ]
            
            for vendor_id, product_id in printer_configs:
                try:
                    self.usb_printer = Usb(vendor_id, product_id)
                    self.printer_available = True
                    logging.info(f"USB printer initialized: {vendor_id:04x}:{product_id:04x}")
                    break
                except Exception as e:
                    logging.debug(f"Failed to initialize printer {vendor_id:04x}:{product_id:04x}: {e}")
                    continue
                    
        except ImportError:
            logging.warning("escpos library not available. USB printing disabled.")
        except Exception as e:
            logging.error(f"USB printer initialization failed: {e}")
    
    def get_available_printers(self) -> List[Dict[str, str]]:
        """Get list of available printers including Windows printers"""
        printers = []
        
        # Add USB printer if available
        if self.printer_available:
            printers.append({
                "name": "USB Thermal Printer",
                "type": "USB",
                "description": "Connected thermal printer"
            })
        
        # Add Windows printers
        try:
            import win32print
            printer_list = win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS)
            for printer in printer_list:
                printers.append({
                    "name": printer[2],
                    "type": "Windows",
                    "description": f"Windows printer: {printer[2]}"
                })
        except ImportError:
            logging.debug("win32print not available")
        except Exception as e:
            logging.debug(f"Failed to enumerate Windows printers: {e}")
        
        # Add PDF printer option
        printers.append({
            "name": "PDF Printer",
            "type": "PDF",
            "description": "Save receipt as PDF file"
        })
        
        # Add file printer option
        printers.append({
            "name": "Save to File",
            "type": "File",
            "description": "Save receipt as text file"
        })
        
        return printers
    
    def select_printer_dialog(self, parent=None) -> Optional[Dict[str, str]]:
        """Show printer selection dialog"""
        if parent is None:
            root = tk.Tk()
            root.withdraw()  # Hide the main window
        else:
            root = parent
        
        printers = self.get_available_printers()
        
        if not printers:
            messagebox.showwarning("No Printers", "No printers available. Receipt will be saved to file.")
            return {"name": "Save to File", "type": "File", "description": "Save receipt as text file"}
        
        # Create selection dialog
        dialog = tk.Toplevel(root)
        dialog.title("Select Printer")
        dialog.geometry("400x300")
        dialog.transient(root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (300 // 2)
        dialog.geometry(f"400x300+{x}+{y}")
        
        # Dialog content
        tk.Label(dialog, text="Select a printer for receipt:", font=("Arial", 12, "bold")).pack(pady=10)
        
        selected_printer = tk.StringVar()
        
        # Create radio buttons for each printer
        for i, printer in enumerate(printers):
            frame = tk.Frame(dialog)
            frame.pack(fill="x", padx=20, pady=5)
            
            radio = tk.Radiobutton(frame, text=printer["name"], variable=selected_printer, 
                                 value=str(i), font=("Arial", 10))
            radio.pack(anchor="w")
            
            desc = tk.Label(frame, text=printer["description"], font=("Arial", 8), fg="gray")
            desc.pack(anchor="w", padx=(20, 0))
        
        # Set default selection based on config
        default_printer = printer_config.get_default_printer()
        if default_printer:
            for i, printer in enumerate(printers):
                if printer["name"] == default_printer["name"]:
                    selected_printer.set(str(i))
                    break
            else:
                selected_printer.set("0")
        else:
            selected_printer.set("0")
        
        # Buttons
        button_frame = tk.Frame(dialog)
        button_frame.pack(side="bottom", fill="x", padx=20, pady=20)
        
        result = [None]
        
        def on_ok():
            try:
                idx = int(selected_printer.get())
                result[0] = printers[idx]
            except (ValueError, IndexError):
                result[0] = printers[0] if printers else None
            dialog.destroy()
        
        def on_cancel():
            dialog.destroy()
        
        tk.Button(button_frame, text="Print", command=on_ok, width=10).pack(side="right", padx=(5, 0))
        tk.Button(button_frame, text="Cancel", command=on_cancel, width=10).pack(side="right")
        
        # Wait for dialog to close
        dialog.wait_window()
        
        if parent is None:
            root.destroy()
        
        return result[0]
    
    def print_receipt(self, cart_items: List[Dict], payment_method: str, 
                     subtotal: float, tax: float, discount: float, total: float,
                     cashier: str = "Admin", order_id: str = None, parent=None,
                     payment_details: Dict = None) -> bool:
        """
        Print receipt using available printing method
        
        Returns:
            bool: True if printing was successful, False otherwise
        """
        try:
            # Show printer selection dialog
            selected_printer = self.select_printer_dialog(parent)
            
            if not selected_printer:
                logging.info("No printer selected")
                return False
            
            printer_type = selected_printer["type"]
            printer_name = selected_printer["name"]
            
            logging.info(f"Selected printer: {printer_name} ({printer_type})")
            
            if printer_type == "USB":
                return self._print_usb_receipt(cart_items, payment_method, 
                                             subtotal, tax, discount, total, 
                                             cashier, order_id, payment_details)
            elif printer_type == "Windows":
                return self._print_windows_receipt(cart_items, payment_method,
                                                 subtotal, tax, discount, total,
                                                 cashier, order_id, printer_name, payment_details)
            elif printer_type == "PDF":
                return self._print_pdf_receipt(cart_items, payment_method,
                                             subtotal, tax, discount, total,
                                             cashier, order_id, payment_details)
            else:  # File
                return self._print_file_receipt(cart_items, payment_method,
                                              subtotal, tax, discount, total,
                                              cashier, order_id, payment_details)
        except Exception as e:
            logging.error(f"Printing failed: {e}")
            return False
    
    def _print_pdf_receipt(self, cart_items: List[Dict], payment_method: str,
                          subtotal: float, tax: float, discount: float, total: float,
                          cashier: str, order_id: str, payment_details: Dict = None) -> bool:
        """Print receipt as PDF"""
        try:
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            import subprocess
            
            # Create receipts directory
            receipt_folder = printer_config.get_receipt_folder()
            os.makedirs(receipt_folder, exist_ok=True)
            
            # Generate filename
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{receipt_folder}/receipt_{timestamp}.pdf"
            
            # Create PDF document
            doc = SimpleDocTemplate(filename, pagesize=A4, rightMargin=72, leftMargin=72, 
                                  topMargin=72, bottomMargin=72)
            
            # Get styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            
            # Build story (content)
            story = []
            
            # Company info
            company_info = printer_config.get_company_info()
            story.append(Paragraph(company_info.get("name", "SLICE POS"), title_style))
            story.append(Paragraph(company_info.get("address", ""), styles["Normal"]))
            story.append(Paragraph(company_info.get("phone", ""), styles["Normal"]))
            story.append(Spacer(1, 20))
            
            # Receipt header
            story.append(Paragraph(f"RECEIPT", styles["Heading2"]))
            story.append(Paragraph(f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["Normal"]))
            if order_id:
                story.append(Paragraph(f"Order ID: {order_id}", styles["Normal"]))
            story.append(Paragraph(f"Cashier: {cashier}", styles["Normal"]))
            story.append(Spacer(1, 20))
            
            # Items table
            table_data = [["Item", "Qty", "Price", "Total"]]
            for item in cart_items:
                table_data.append([
                    item["name"],
                    str(item["qty"]),
                    f"${item['price']:.2f}",
                    f"${item['qty']*item['price']:.2f}"
                ])
            
            # Create table
            table = Table(table_data, colWidths=[3*inch, 0.8*inch, 1*inch, 1*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(table)
            story.append(Spacer(1, 20))
            
            # Totals
            story.append(Paragraph(f"Subtotal: ${subtotal:.2f}", styles["Normal"]))
            if discount > 0:
                story.append(Paragraph(f"Discount: ${discount:.2f}", styles["Normal"]))
            story.append(Paragraph(f"Tax: ${tax:.2f}", styles["Normal"]))
            story.append(Paragraph(f"<b>TOTAL: ${total:.2f}</b>", styles["Normal"]))
            story.append(Spacer(1, 10))
            
            # Payment details
            story.append(Paragraph(f"Payment Method: {payment_method}", styles["Normal"]))
            if payment_details and payment_details.get("cash_received"):
                story.append(Paragraph(f"Cash Received: ${payment_details['cash_received']:.2f}", styles["Normal"]))
                story.append(Paragraph(f"Change: ${payment_details['change']:.2f}", styles["Normal"]))
            
            story.append(Spacer(1, 20))
            
            # Footer
            template = printer_config.get_receipt_template()
            footer_message = template.get("footer_message", "Thank you for your purchase!")
            story.append(Paragraph(footer_message, styles["Normal"]))
            
            # Build PDF
            doc.build(story)
            
            logging.info(f"PDF receipt created: {filename}")
            
            # Auto-open if configured
            if printer_config.should_auto_open_receipt():
                try:
                    os.startfile(filename)
                except:
                    # Try alternative method
                    subprocess.run(["start", filename], shell=True)
            
            messagebox.showinfo("Receipt Created", f"PDF receipt saved to:\n{filename}")
            return True
            
        except ImportError:
            messagebox.showwarning("PDF Generation", "ReportLab not available. Saving as text file instead.")
            return self._print_file_receipt(cart_items, payment_method,
                                          subtotal, tax, discount, total,
                                          cashier, order_id, payment_details)
        except Exception as e:
            logging.error(f"PDF printing failed: {e}")
            messagebox.showerror("PDF Error", f"Failed to create PDF: {str(e)}")
            return False
    
    def _print_windows_receipt(self, cart_items: List[Dict], payment_method: str,
                              subtotal: float, tax: float, discount: float, total: float,
                              cashier: str, order_id: str, printer_name: str, payment_details: Dict = None) -> bool:
        """Print receipt using Windows printer"""
        try:
            import win32print
            import tempfile
            
            # Create temporary file with receipt content
            receipt_content = self._generate_receipt_text(cart_items, payment_method,
                                                        subtotal, tax, discount, total,
                                                        cashier, order_id, payment_details)
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
                f.write(receipt_content)
                temp_file = f.name
            
            try:
                # Print using Windows printer
                win32print.SetDefaultPrinter(printer_name)
                os.startfile(temp_file, "print")
                
                # Wait a bit for printing to start
                import time
                time.sleep(2)
                
                logging.info(f"Receipt sent to Windows printer: {printer_name}")
                return True
                
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_file)
                except:
                    pass
                    
        except ImportError:
            messagebox.showwarning("Printing Error", "Windows printing not available. Saving to file instead.")
            return self._print_file_receipt(cart_items, payment_method,
                                          subtotal, tax, discount, total,
                                          cashier, order_id, payment_details)
        except Exception as e:
            logging.error(f"Windows printing failed: {e}")
            messagebox.showerror("Printing Error", f"Failed to print: {str(e)}")
            return False
    
    def _generate_receipt_text(self, cart_items: List[Dict], payment_method: str,
                              subtotal: float, tax: float, discount: float, total: float,
                              cashier: str, order_id: str, payment_details: Dict = None) -> str:
        """Generate receipt text content"""
        company_info = printer_config.get_company_info()
        template = printer_config.get_receipt_template()
        
        lines = []
        lines.append("=" * 50)
        lines.append(f"           {company_info.get('name', 'SLICE POS')}")
        lines.append("=" * 50)
        lines.append(f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        if order_id:
            lines.append(f"Order ID: {order_id}")
        lines.append(f"Cashier: {cashier}")
        lines.append("-" * 50)
        lines.append("Item                     Qty  Price    Total")
        lines.append("-" * 50)
        
        for item in cart_items:
            name = item['name'][:20].ljust(20)
            qty = str(item['qty']).rjust(3)
            price = f"{item['price']:.2f}".rjust(8)
            subtotal_item = f"{item['qty']*item['price']:.2f}".rjust(10)
            lines.append(f"{name}{qty}{price}{subtotal_item}")
        
        lines.append("-" * 50)
        lines.append(f"Subtotal:                ${subtotal:.2f}")
        if discount > 0:
            lines.append(f"Discount:                ${discount:.2f}")
        lines.append(f"Tax:                     ${tax:.2f}")
        lines.append(f"TOTAL:                   ${total:.2f}")
        lines.append("-" * 50)
        lines.append(f"Payment Method: {payment_method}")
        
        if payment_details and payment_details.get("cash_received"):
            lines.append(f"Cash Received:           ${payment_details['cash_received']:.2f}")
            lines.append(f"Change:                  ${payment_details['change']:.2f}")
        
        lines.append("-" * 50)
        lines.append(template.get("footer_message", "Thank you for your purchase!"))
        lines.append("=" * 50)
        
        return "\n".join(lines)
    
    def _print_usb_receipt(self, cart_items: List[Dict], payment_method: str,
                          subtotal: float, tax: float, discount: float, total: float,
                          cashier: str, order_id: str, payment_details: Dict = None) -> bool:
        """Print receipt using USB thermal printer"""
        try:
            p = self.usb_printer
            
            # Header
            p.set(align='center', font='a', width=2, height=2)
            p.text("SLICE POS\n")
            p.set(align='center', font='a', width=1, height=1)
            p.text(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n")
            p.text("-------------------------------\n")
            
            # Order info
            if order_id:
                p.text(f"Order ID: {order_id}\n")
            p.text(f"Cashier: {cashier}\n")
            p.text("-------------------------------\n")
            
            # Items
            p.set(align='left')
            p.text("Item         Qty  Price  Subtotal\n")
            p.text("-------------------------------\n")
            
            for item in cart_items:
                name = item['name'][:10].ljust(10)
                qty = str(item['qty']).rjust(3)
                price = f"{item['price']:.2f}".rjust(6)
                subtotal_item = f"{item['qty']*item['price']:.2f}".rjust(8)
                p.text(f"{name}{qty}{price}{subtotal_item}\n")
            
            p.text("-------------------------------\n")
            
            # Totals
            p.text(f"Subtotal:   ${subtotal:.2f}\n")
            if discount > 0:
                p.text(f"Discount:   ${discount:.2f}\n")
            p.text(f"Tax:        ${tax:.2f}\n")
            p.text(f"Total:      ${total:.2f}\n")
            p.text(f"Payment:    {payment_method}\n")
            
            if payment_details and payment_details.get("cash_received"):
                p.text(f"Cash:       ${payment_details['cash_received']:.2f}\n")
                p.text(f"Change:     ${payment_details['change']:.2f}\n")
            
            p.text("-------------------------------\n")
            
            # Footer
            p.set(align='center')
            p.text("Thank you for your purchase!\n")
            p.cut()
            
            logging.info("USB receipt printed successfully")
            return True
            
        except Exception as e:
            logging.error(f"USB printing failed: {e}")
            return False
    
    def _print_file_receipt(self, cart_items: List[Dict], payment_method: str,
                           subtotal: float, tax: float, discount: float, total: float,
                           cashier: str, order_id: str, payment_details: Dict = None) -> bool:
        """Print receipt to file as fallback"""
        try:
            # Create receipts directory if it doesn't exist
            receipt_folder = printer_config.get_receipt_folder()
            os.makedirs(receipt_folder, exist_ok=True)
            
            # Generate filename with timestamp
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{receipt_folder}/receipt_{timestamp}.txt"
            
            receipt_content = self._generate_receipt_text(cart_items, payment_method,
                                                        subtotal, tax, discount, total,
                                                        cashier, order_id, payment_details)
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(receipt_content)
            
            logging.info(f"Receipt saved to file: {filename}")
            messagebox.showinfo("Receipt Saved", f"Receipt saved to:\n{filename}")
            return True
            
        except Exception as e:
            logging.error(f"File printing failed: {e}")
            return False
    
    def get_printer_status(self) -> Dict[str, any]:
        """Get current printer status"""
        return {
            "usb_available": self.printer_available,
            "printer_type": "USB Thermal" if self.printer_available else "File",
            "status": "Ready" if self.printer_available else "File mode only"
        }

# Global printer instance
printer_manager = PrinterManager()

def get_available_printers() -> List[Dict[str, str]]:
    """Get list of available printers including Windows printers"""
    return printer_manager.get_available_printers()

def print_receipt(cart_items: List[Dict], payment_method: str, 
                 subtotal: float, tax: float, discount: float, total: float,
                 cashier: str = "Admin", order_id: str = None, parent=None,
                 payment_details: Dict = None) -> bool:
    """
    Convenience function to print receipt using the global printer manager
    
    Args:
        cart_items: List of items in cart
        payment_method: Payment method used
        subtotal: Subtotal amount
        tax: Tax amount
        discount: Discount amount
        total: Total amount
        cashier: Cashier name
        order_id: Optional order ID
        parent: Parent window for dialog
        payment_details: Additional payment details (cash received, change, etc.)
    
    Returns:
        bool: True if printing was successful
    """
    return printer_manager.print_receipt(cart_items, payment_method, 
                                       subtotal, tax, discount, total,
                                       cashier, order_id, parent, payment_details)

def get_printer_status() -> Dict[str, any]:
    """Get current printer status"""
    return printer_manager.get_printer_status()
