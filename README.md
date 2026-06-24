# CustomerHub — Angular + Flask + MySQL

A full-stack **Customer Information Management System** built with Angular 17 (standalone components), Python Flask, and MySQL.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                        Browser                          │
│   ┌─────────────────────────────────────────────────┐  │
│   │          Angular SPA  (port 4200)               │  │
│   │  ┌──────────────────────────────────────────┐  │  │
│   │  │  CustomerFormComponent  (standalone)     │  │  │
│   │  │  - ReactiveFormsModule                   │  │  │
│   │  │  - NotificationComponent                 │  │  │
│   │  └──────────────┬───────────────────────────┘  │  │
│   │                 │  CustomerService               │  │
│   └─────────────────┼───────────────────────────────┘  │
└─────────────────────┼───────────────────────────────────┘
                      │  HTTP / JSON  (CORS enabled)
                      ▼
┌─────────────────────────────────────────────────────────┐
│              Flask API  (port 5000)                     │
│   GET  /api/customer   →  fetch customer record         │
│   POST /api/customer   →  validate + update record      │
│   GET  /api/options    →  dropdown option lists         │
│   GET  /api/health     →  liveness probe                │
└──────────────────────────┬──────────────────────────────┘
                           │  PyMySQL
                           ▼
┌─────────────────────────────────────────────────────────┐
│                  MySQL  (port 3306)                     │
│   Database: customer_db                                 │
│   Table:    customer                                    │
└─────────────────────────────────────────────────────────┘
```

---

## Database Schema

```sql
CREATE DATABASE IF NOT EXISTS customer_db CHARACTER SET utf8mb4;
USE customer_db;

CREATE TABLE IF NOT EXISTS customer (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100)                                    NOT NULL,
    email       VARCHAR(150)                                    NOT NULL UNIQUE,
    status      ENUM('Active','Inactive','Pending')             NOT NULL DEFAULT 'Pending',
    department  ENUM('IT','HR','Finance','Operations')          NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Demo seed
INSERT INTO customer (name, email, status, department)
VALUES ('Jane Smith', 'jane.smith@example.com', 'Active', 'IT');
```

---

## API Documentation

### `GET /api/health`
Liveness check.
```json
{ "status": "ok", "message": "Customer API is running" }
```

### `GET /api/customer`
Returns the customer record.
```json
{
  "success": true,
  "data": {
    "id": 1,
    "name": "Jane Smith",
    "email": "jane.smith@example.com",
    "status": "Active",
    "department": "IT"
  }
}
```
**Errors:** `404` if no record exists · `500` on DB error.

### `POST /api/customer`
Update the customer. Body:
```json
{
  "id": 1,
  "name": "Jane Smith",
  "email": "jane.smith@example.com",
  "status": "Active",
  "department": "Finance"
}
```
**Success `200`:**
```json
{ "success": true, "message": "Customer updated successfully.", "data": { ...updated } }
```
**Validation error `422`:**
```json
{ "error": "Validation failed.", "messages": ["Email format is invalid."] }
```

### `GET /api/options`
Returns dropdown lists.
```json
{
  "statuses": ["Active", "Inactive", "Pending"],
  "departments": ["IT", "HR", "Finance", "Operations"]
}
```

---

## Project Structure

```
customer-mgmt/
├── backend/
│   ├── app.py           # Flask app, routes, validation
│   ├── config.py        # DB config + valid enum lists
│   ├── database.py      # PyMySQL connection + init_db()
│   └── requirements.txt
│
├── frontend/
│   └── src/app/
│       ├── app.component.ts          # Root component
│       ├── app.config.ts             # provideHttpClient
│       ├── models/
│       │   └── customer.model.ts     # TypeScript interfaces
│       ├── services/
│       │   └── customer.service.ts   # HTTP service
│       └── components/
│           ├── customer-form/        # Main edit form
│           │   ├── *.component.ts
│           │   ├── *.component.html
│           │   └── *.component.css
│           └── notification/         # Toast messages
│               └── *.component.ts
│
└── README.md
```

---

## Setup Instructions

### Prerequisites
| Tool | Version |
|------|---------|
| Python | 3.10+ |
| Node.js | 18+ |
| MySQL | 8.0+ |
| Angular CLI | 17 (`npm i -g @angular/cli@17`) |

---

### 1 · MySQL

```sql
-- In MySQL shell
CREATE DATABASE customer_db CHARACTER SET utf8mb4;
CREATE USER 'appuser'@'localhost' IDENTIFIED BY 'securepass';
GRANT ALL ON customer_db.* TO 'appuser'@'localhost';
FLUSH PRIVILEGES;
```

The Flask app creates the table and seeds a demo row automatically on first run.

---

### 2 · Backend

```bash
cd backend

# (Optional) virtual environment
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt

# Set env vars (or edit config.py defaults)
export MYSQL_HOST=localhost
export MYSQL_PORT=3306
export MYSQL_USER=appuser
export MYSQL_PASSWORD=securepass
export MYSQL_DB=customer_db

python app.py        # → http://localhost:5000
```

Quick test:
```bash
curl http://localhost:5000/api/health
curl http://localhost:5000/api/customer
```

---

### 3 · Frontend

```bash
cd frontend
npm install
ng serve            # → http://localhost:4200
```

Open **http://localhost:4200** in your browser.

---

## Application Workflow

```
User opens http://localhost:4200
        │
        ▼
Angular bootstraps → CustomerFormComponent.ngOnInit()
        │
        ▼
CustomerService.getCustomer()  ──GET /api/customer──▶  Flask
                                ◀──  JSON data  ──────  Flask
        │
        ▼
form.patchValue(data)   originalData = {...data}
        │
        ▼
User edits fields  →  [Unsaved changes] badge appears
        │
   ┌────┴──────────────┐
   ▼                   ▼
[Save Changes]      [Cancel]
   │                   │
   ▼                   ▼
Validate form     form.patchValue(originalData)
   │                   │
   ▼                   ▼
POST /api/customer  Info toast: "Changes discarded"
   │
   ▼
Flask validates → UPDATE MySQL → return updated row
   │
   ▼
Angular patches form with server response
Success toast: "Customer information saved successfully."
```

---

## Key Design Decisions

| Concern | Choice | Reason |
|---------|--------|--------|
| Angular forms | Reactive Forms | Fine-grained validation + programmatic control |
| Standalone components | Yes (Angular 17) | No NgModule boilerplate |
| HTTP client | `provideHttpClient(withFetch())` | Modern fetch-based transport |
| MySQL driver | PyMySQL | Pure Python; no native libs needed |
| CORS | flask-cors, all origins | Development convenience |
| Cancel behaviour | `patchValue(originalData)` | Server truth, no re-fetch needed |
| Validation | Both client + server | Defence in depth |
