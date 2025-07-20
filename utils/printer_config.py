import json
import os
import logging
from typing import Dict, List, Optional

class PrinterConfig:
    """Manages printer configuration settings"""
    
    def __init__(self, config_file: str = "config/printer_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self) -> Dict:
        """Load printer configuration from file"""
        default_config = {
            "default_printer": {
                "name": "PDF Printer",
                "type": "PDF",
                "description": "Save receipts as PDF files"
            },
            "receipt_format": "PDF",  # PDF, TEXT, or BOTH
            "auto_open_receipt": True,
            "receipt_folder": "receipts",
            "company_info": {
                "name": "SLICE POS",
                "address": "123 Business Street",
                "phone": "+1-555-0123",
                "email": "info@slicepos.com",
                "website": "www.slicepos.com"
            },
            "receipt_template": {
                "show_logo": True,
                "show_barcode": True,
                "show_tax_details": True,
                "show_payment_details": True,
                "footer_message": "Thank you for your purchase!"
            }
        }
        
        try:
            # Ensure config directory exists
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # Merge with default config to ensure all keys exist
                    for key, value in default_config.items():
                        if key not in config:
                            config[key] = value
                    return config
            else:
                # Create default config file
                self.save_config(default_config)
                return default_config
                
        except Exception as e:
            logging.error(f"Failed to load printer config: {e}")
            return default_config
    
    def save_config(self, config: Dict = None) -> bool:
        """Save printer configuration to file"""
        try:
            if config is None:
                config = self.config
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            self.config = config
            logging.info("Printer configuration saved successfully")
            return True
            
        except Exception as e:
            logging.error(f"Failed to save printer config: {e}")
            return False
    
    def get_default_printer(self) -> Dict:
        """Get default printer settings"""
        return self.config.get("default_printer", {})
    
    def set_default_printer(self, printer_name: str, printer_type: str, description: str = "") -> bool:
        """Set default printer"""
        self.config["default_printer"] = {
            "name": printer_name,
            "type": printer_type,
            "description": description
        }
        return self.save_config()
    
    def get_receipt_format(self) -> str:
        """Get receipt format preference"""
        return self.config.get("receipt_format", "PDF")
    
    def set_receipt_format(self, format_type: str) -> bool:
        """Set receipt format (PDF, TEXT, or BOTH)"""
        if format_type in ["PDF", "TEXT", "BOTH"]:
            self.config["receipt_format"] = format_type
            return self.save_config()
        return False
    
    def get_company_info(self) -> Dict:
        """Get company information"""
        return self.config.get("company_info", {})
    
    def set_company_info(self, company_info: Dict) -> bool:
        """Set company information"""
        self.config["company_info"] = company_info
        return self.save_config()
    
    def get_receipt_template(self) -> Dict:
        """Get receipt template settings"""
        return self.config.get("receipt_template", {})
    
    def set_receipt_template(self, template: Dict) -> bool:
        """Set receipt template settings"""
        self.config["receipt_template"] = template
        return self.save_config()
    
    def get_receipt_folder(self) -> str:
        """Get receipt folder path"""
        return self.config.get("receipt_folder", "receipts")
    
    def set_receipt_folder(self, folder_path: str) -> bool:
        """Set receipt folder path"""
        self.config["receipt_folder"] = folder_path
        return self.save_config()
    
    def should_auto_open_receipt(self) -> bool:
        """Check if receipts should be auto-opened"""
        return self.config.get("auto_open_receipt", True)
    
    def set_auto_open_receipt(self, auto_open: bool) -> bool:
        """Set auto-open receipt preference"""
        self.config["auto_open_receipt"] = auto_open
        return self.save_config()

# Global printer config instance
printer_config = PrinterConfig() 