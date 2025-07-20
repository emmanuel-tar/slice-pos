# config.py (fixed)

import os

APP_NAME = "SLICE POS"
VERSION = "1.0.0"
DB_NAME = "slice_pos_database.db"

DB_HOST = '127.0.0.1'
DB_PORT = 1207
DB_USER = 'root'
DB_PASSWORD = 'root'

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", DB_NAME)  # ONLY the path to the DB file

# Default Tax Config
TAX_ENABLED = True
TAX_RATE = 7.5

DEFAULT_ADMIN = {
    "username": "admin",
    "password": "admin123",
    "role": "admin"
}
