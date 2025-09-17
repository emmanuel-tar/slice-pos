import unittest
import threading
import time
import tkinter as tk
from views.purchase_view import PurchaseView
import customtkinter as ctk

class TestPurchaseViewManual(unittest.TestCase):
    def setUp(self):
        self.root = ctk.CTk()
        self.purchase_view = PurchaseView(master=self.root)
        self.purchase_view.pack(fill="both", expand=True)

    def tearDown(self):
        self.purchase_view.destroy()
        self.root.destroy()

    def test_manual_interaction(self):
        # Run the tkinter mainloop in a separate thread to allow manual interaction
        def run_app():
            self.root.mainloop()

        t = threading.Thread(target=run_app)
        t.start()

        print("Manual testing started. Please interact with the PurchaseView window.")
        print("Verify layout, date picker, search, table editing, buttons, and placing order.")
        print("Close the window to end the test.")

        # Wait for the window to be closed manually
        while t.is_alive():
            time.sleep(1)

if __name__ == "__main__":
    unittest.main()
