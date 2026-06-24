import os

class Config:
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'password')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'customer_db')
    # Optional: run using a local SQLite DB for quick dev without MySQL
    USE_SQLITE = os.environ.get('USE_SQLITE', '0').lower() in ('1', 'true', 'yes')
    SQLITE_PATH = os.environ.get('SQLITE_PATH', 'customer.db')
    VALID_STATUSES = ['Active', 'Inactive', 'Pending']
    VALID_DEPARTMENTS = ['IT', 'HR', 'Finance', 'Operations']
