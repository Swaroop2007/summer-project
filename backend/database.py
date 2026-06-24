import pymysql
import sqlite3
from config import Config


def get_connection():
    """Return a DB connection. Uses SQLite when `Config.USE_SQLITE` is true, otherwise PyMySQL."""
    if Config.USE_SQLITE:
        # sqlite3 connection; use Row factory for dict-like access
        conn = sqlite3.connect(Config.SQLITE_PATH, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    return pymysql.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        db=Config.MYSQL_DB,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )


def init_db():
    """Initialize the database: create table and seed demo data if needed.

    Supports both MySQL and SQLite for quick local development.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        if Config.USE_SQLITE:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS customer (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    status TEXT NOT NULL DEFAULT 'Pending',
                    department TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("SELECT COUNT(*) AS cnt FROM customer;")
            row = cur.fetchone()
            cnt = None
            if isinstance(row, sqlite3.Row):
                cnt = row['cnt']
            else:
                # row may be a tuple
                cnt = row[0]

            if cnt == 0:
                cur.execute("""
                    INSERT INTO customer (name, email, status, department)
                    VALUES ('Jane Smith', 'jane.smith@example.com', 'Active', 'IT');
                """)
        else:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS customer (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(150) NOT NULL UNIQUE,
                    status ENUM('Active','Inactive','Pending') NOT NULL DEFAULT 'Pending',
                    department ENUM('IT','HR','Finance','Operations') NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
            cur.execute("SELECT COUNT(*) AS cnt FROM customer;")
            row = cur.fetchone()
            if row and row.get('cnt', 0) == 0:
                cur.execute("""
                    INSERT INTO customer (name, email, status, department)
                    VALUES ('Jane Smith', 'jane.smith@example.com', 'Active', 'IT');
                """)

        conn.commit()
    finally:
        conn.close()
