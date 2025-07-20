# SLICE POS

A modern, role-based Point of Sale (POS) desktop application built with Python and CustomTkinter.

## Features
- **User Authentication**: Secure login with role-based access (Admin, Manager, Cashier)
- **Dashboard**: Responsive, role-aware dashboard with quick access tiles:
  - Sales
  - Purchase
  - Employees
  - Reports
  - Customers
  - Suppliers
  - Items/Inventory
  - Delivery
- **Database**: Uses SQLite for local data storage (users, items, transactions)
- **Default Admin**: Auto-creates a default admin account on first run (`admin` / `admin123`)
- **Extensible**: Modular codebase for easy feature expansion

## Getting Started

### Prerequisites
- Python 3.8+

### Installation
1. **Clone the repository:**
   ```bash
   git clone <repo-url>
   cd Slice-pos
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Running the App
```bash
python app.py
```
- The app window will open. Login with:
  - **Username:** `admin`
  - **Password:** `admin123`

## Project Structure
```
Slice-pos/
  app.py                # Main entry point
  config.py             # App configuration
  controllers/          # Business logic (auth, inventory, sales)
  database/             # SQLite DB and connection logic
  models/               # Data models (user, item, transaction)
  views/                # UI components (login, dashboard, etc.)
  utils/                # Utility functions
  static/               # Styles/themes
  resources/            # Images, icons, logo
  requirements.txt      # Python dependencies
```

## Dependencies
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)
- SQLite (via Python's `sqlite3`)
- See `requirements.txt` for full list

## Customization
- **Roles & Permissions:** Easily adjust dashboard tiles per role in `views/dashboard.py`
- **Database:** Edit or extend tables in `database/db_connection.py`
- **Default Admin:** Change credentials in `config.py`

## Notes
- Most feature modules (Sales, Inventory, etc.) are placeholders for future development.
- The app is designed for local/offline use.

## License
MIT (or specify your license) 