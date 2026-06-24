-- ============================================================
-- CustomerHub Database Initialisation Script
-- Run this once against your MySQL server, OR let Flask's
-- init_db() create the table automatically on first startup.
-- ============================================================

CREATE DATABASE IF NOT EXISTS customer_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE customer_db;

-- ── Customer table ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS customer (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100)                                    NOT NULL,
    email       VARCHAR(150)                                    NOT NULL UNIQUE,
    status      ENUM('Active','Inactive','Pending')             NOT NULL DEFAULT 'Pending',
    department  ENUM('IT','HR','Finance','Operations')          NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── Seed demo record ────────────────────────────────────────
INSERT IGNORE INTO customer (name, email, status, department)
VALUES ('Jane Smith', 'jane.smith@example.com', 'Active', 'IT');

-- ── Optional: create a dedicated app user ───────────────────
-- CREATE USER IF NOT EXISTS 'appuser'@'localhost' IDENTIFIED BY 'securepass';
-- GRANT SELECT, INSERT, UPDATE ON customer_db.* TO 'appuser'@'localhost';
-- FLUSH PRIVILEGES;
