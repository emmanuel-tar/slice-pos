# app.py
import customtkinter as ctk
from views.login_view import LoginView
from database.db_connection import create_tables
import os
import logging

# Setup logging
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/app.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

def main():
    """Main application entry point"""
    try:
        # Initialize database
        create_tables()
        logging.info("Database tables created/verified successfully")
        
        # Initialize printer (this will handle USB backend errors gracefully)
        from utils.printer_utils import get_printer_status
        printer_status = get_printer_status()
        logging.info(f"Printer status: {printer_status}")
        
        # Create and run the application
        app = ctk.CTk()
        app.title("Slice POS")
        app.geometry("800x500")
        
        # Start with login view
        LoginView(app)
        
        logging.info("SLICE POS application started successfully")
        app.mainloop()
        
    except Exception as e:
        logging.error(f"Application startup failed: {e}")
        raise

if __name__ == "__main__":
    main()
