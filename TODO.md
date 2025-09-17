- [x] Replace the current table implementation in purchase_view.py with a ttk.Treeview for proper table with vertical and horizontal scrollbars.
- [x] Ensure no sliders (scrollbars) are shown when the table is empty.
- [x] Ensure the form defaults to the first tabular design (table layout).
- [x] Confirm only two sliders (vertical and horizontal) for the page.

**Purchasing Module Design Implementation:**
- [x] Update database schema: Alter purchase_orders table, add purchase_order_items and purchase_payments tables.
- [x] Extend models/purchase_model.py with new fields and methods for order items and payments.
- [x] Create controllers/purchase_controller.py with order lifecycle methods.
- [ ] Enhance views/purchase_view.py for advanced order creation (bulk add, discounts, taxes).
- [ ] Create views/purchase_fulfillment_view.py for receiving goods and inventory updates.
- [ ] Create views/purchase_payment_view.py for recording payments.
- [ ] Enhance supplier_view.py with advanced search, ratings, contracts.
- [ ] Add reporting features: Purchase reports by date/supplier/status, inventory impact, payment history.
- [ ] Integrate with inventory_controller for stock updates.
- [ ] Implement business rules: Stock validation, supplier credit limits, approval workflows.
- [ ] Test integrations with existing sales and inventory modules.
