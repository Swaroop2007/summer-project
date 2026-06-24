from flask import Flask, jsonify, request
from flask_cors import CORS
from config import Config
from database import get_connection, init_db
import re

app = Flask(__name__)
app.config.from_object(Config)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')

def validate_customer(data):
    errors = []
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip()
    status = data.get('status', '')
    department = data.get('department', '')

    if not name:
        errors.append('Name is required.')
    elif len(name) > 100:
        errors.append('Name must be 100 characters or fewer.')

    if not email:
        errors.append('Email is required.')
    elif not EMAIL_RE.match(email):
        errors.append('Email format is invalid.')
    elif len(email) > 150:
        errors.append('Email must be 150 characters or fewer.')

    if status not in Config.VALID_STATUSES:
        errors.append(f'Status must be one of: {", ".join(Config.VALID_STATUSES)}.')

    if department not in Config.VALID_DEPARTMENTS:
        errors.append(f'Department must be one of: {", ".join(Config.VALID_DEPARTMENTS)}.')

    return errors


# ─────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'message': 'Customer API is running'}), 200


@app.route('/api/customer', methods=['GET'])
def get_customer():
    """Return the first customer record (demo: single-customer view)."""
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, name, email, status, department FROM customer ORDER BY id LIMIT 1;"
        )
        row = cur.fetchone()
        conn.close()

        if not row:
            return jsonify({'error': 'No customer record found.'}), 404

        # Normalize row to plain dict for JSON serialization
        if isinstance(row, dict):
            data = row
        else:
            try:
                data = dict(row)
            except Exception:
                data = row

        return jsonify({'success': True, 'data': data}), 200

    except Exception as exc:
        return jsonify({'error': 'Database error.', 'detail': str(exc)}), 500


@app.route('/api/customer', methods=['POST'])
def update_customer():
    """Update the customer record identified by the posted id."""
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({'error': 'Invalid or missing JSON body.'}), 400

    errors = validate_customer(payload)
    if errors:
        return jsonify({'error': 'Validation failed.', 'messages': errors}), 422

    customer_id = payload.get('id')
    if not customer_id:
        return jsonify({'error': '`id` is required.'}), 400

    try:
        conn = get_connection()
        cur = conn.cursor()

        # Check existence (DB param style differs between MySQL and SQLite)
        if hasattr(cur, 'execute'):
            # For MySQL (PyMySQL) using %s placeholders
            try:
                cur.execute("SELECT id FROM customer WHERE id = %s;", (customer_id,))
            except Exception:
                # Fallback for SQLite (?) use ? placeholder
                cur.execute("SELECT id FROM customer WHERE id = ?;", (customer_id,))

        row = cur.fetchone()
        if not row:
            conn.close()
            return jsonify({'error': 'Customer not found.'}), 404

        # Perform update (try MySQL paramstyle first, fallback to SQLite)
        try:
            cur.execute(
                """UPDATE customer
                   SET name=%s, email=%s, status=%s, department=%s
                   WHERE id=%s;""",
                (
                    payload['name'].strip(),
                    payload['email'].strip(),
                    payload['status'],
                    payload['department'],
                    customer_id,
                ),
            )
        except Exception:
            cur.execute(
                """UPDATE customer
                   SET name=?, email=?, status=?, department=?
                   WHERE id=?;""",
                (
                    payload['name'].strip(),
                    payload['email'].strip(),
                    payload['status'],
                    payload['department'],
                    customer_id,
                ),
            )

        conn.commit()

        # Fetch updated row
        try:
            cur.execute(
                "SELECT id, name, email, status, department FROM customer WHERE id=%s;",
                (customer_id,),
            )
        except Exception:
            cur.execute(
                "SELECT id, name, email, status, department FROM customer WHERE id=?;",
                (customer_id,),
            )

        updated = cur.fetchone()
        conn.close()

        if isinstance(updated, dict):
            updated_data = updated
        else:
            try:
                updated_data = dict(updated)
            except Exception:
                updated_data = updated

        return jsonify({'success': True, 'message': 'Customer updated successfully.', 'data': updated_data}), 200

    except Exception as exc:
        return jsonify({'error': 'Database error.', 'detail': str(exc)}), 500


@app.route('/api/options', methods=['GET'])
def get_options():
    """Return valid dropdown options."""
    return jsonify({
        'statuses': Config.VALID_STATUSES,
        'departments': Config.VALID_DEPARTMENTS,
    }), 200


@app.route('/api/customers', methods=['GET'])
def list_customers():
    """Return a list of customers. Optional query params: ?limit=&offset="""
    try:
        limit = request.args.get('limit')
        offset = request.args.get('offset')

        conn = get_connection()
        cur = conn.cursor()

        # Build query with optional limit/offset
        query = "SELECT id, name, email, status, department FROM customer ORDER BY id"
        params = ()
        if limit is not None and offset is not None:
            try:
                il = int(limit)
                io = int(offset)
                # Try MySQL paramstyle first
                try:
                    cur.execute(query + " LIMIT %s OFFSET %s;", (il, io))
                except Exception:
                    cur.execute(query + " LIMIT ? OFFSET ?;", (il, io))
            except ValueError:
                pass
        else:
            cur.execute(query + ";")

        rows = cur.fetchall()
        conn.close()

        # Normalize rows
        result = []
        for r in rows:
            if isinstance(r, dict):
                result.append(r)
            else:
                try:
                    result.append(dict(r))
                except Exception:
                    result.append(r)

        return jsonify({'success': True, 'data': result}), 200

    except Exception as exc:
        return jsonify({'error': 'Database error.', 'detail': str(exc)}), 500


@app.route('/api/customers', methods=['POST'])
def create_customers():
    """Create multiple customers. Expects a JSON array of customer objects."""
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({'error': 'Invalid or missing JSON body.'}), 400

    if not isinstance(payload, list):
        return jsonify({'error': 'Expected a JSON array of customers.'}), 400

    created = []
    errors = []

    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        for idx, item in enumerate(payload, start=1):
            err = validate_customer(item)
            if err:
                errors.append({'index': idx, 'errors': err})
                continue

            name = item['name'].strip()
            email = item['email'].strip()
            status = item['status']
            department = item['department']

            # Try MySQL paramstyle then SQLite
            try:
                cur.execute(
                    "INSERT INTO customer (name, email, status, department) VALUES (%s, %s, %s, %s);",
                    (name, email, status, department),
                )
            except Exception:
                try:
                    cur.execute(
                        "INSERT INTO customer (name, email, status, department) VALUES (?, ?, ?, ?);",
                        (name, email, status, department),
                    )
                except Exception as ie:
                    # Record error for this item
                    errors.append({'index': idx, 'errors': [str(ie)]})
                    continue

            # Fetch inserted row id and row
            try:
                last_id = None
                try:
                    # PyMySQL cursor may have lastrowid
                    last_id = cur.lastrowid
                except Exception:
                    pass

                conn.commit()

                if last_id:
                    try:
                        cur.execute("SELECT id, name, email, status, department FROM customer WHERE id=%s;", (last_id,))
                    except Exception:
                        cur.execute("SELECT id, name, email, status, department FROM customer WHERE id=?;", (last_id,))
                    row = cur.fetchone()
                else:
                    # Fallback: query by email
                    try:
                        cur.execute("SELECT id, name, email, status, department FROM customer WHERE email=%s;", (email,))
                    except Exception:
                        cur.execute("SELECT id, name, email, status, department FROM customer WHERE email=?;", (email,))
                    row = cur.fetchone()

                if isinstance(row, dict):
                    created.append(row)
                else:
                    try:
                        created.append(dict(row))
                    except Exception:
                        created.append(row)

            except Exception as fetch_exc:
                errors.append({'index': idx, 'errors': [str(fetch_exc)]})

        if conn:
            conn.commit()
            conn.close()

        return jsonify({'success': True, 'created': created, 'errors': errors}), 200

    except Exception as exc:
        if conn:
            conn.close()
        return jsonify({'error': 'Database error.', 'detail': str(exc)}), 500


# ─────────────────────────────────────────────
# Bootstrap
# ─────────────────────────────────────────────

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
