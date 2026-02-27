"""
models.py — Database Models & Connection Layer
Sales Growth Trend Analysis System

Provides:
  - get_db()        : returns a mysql.connector connection
  - execute_query() : parameterized query helper (prevents SQL injection)
  - UserModel       : user CRUD operations
  - SaleModel       : sales CRUD operations
"""

import mysql.connector
from mysql.connector import Error
from flask import current_app, g
from werkzeug.security import generate_password_hash, check_password_hash


# ─────────────────────────────────────────────────────────────
# Connection helpers
# ─────────────────────────────────────────────────────────────

def get_db():
    """Return a shared DB connection for the current request (stored in Flask g)."""
    if "db" not in g:
        cfg = current_app.config
        g.db = mysql.connector.connect(
            host     = cfg["DB_HOST"],
            port     = cfg["DB_PORT"],
            user     = cfg["DB_USER"],
            password = cfg["DB_PASSWORD"],
            database = cfg["DB_NAME"],
            charset  = "utf8mb4",
        )
    return g.db


def close_db(e=None):
    """Close DB connection at end of request."""
    db = g.pop("db", None)
    if db is not None and db.is_connected():
        db.close()


def execute_query(query: str, params: tuple = (), fetchone: bool = False,
                  fetchall: bool = False, commit: bool = False):
    """
    Centralised parameterized query executor.

    Args:
        query    : SQL string with %s placeholders
        params   : tuple of values to bind
        fetchone : return single row dict
        fetchall : return list of row dicts
        commit   : commit after execution (INSERT/UPDATE/DELETE)

    Returns dict | list[dict] | {"lastrowid": int} | None
    """
    db = get_db()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(query, params)
        if commit:
            db.commit()
            return {"lastrowid": cursor.lastrowid, "rowcount": cursor.rowcount}
        if fetchone:
            return cursor.fetchone()
        if fetchall:
            return cursor.fetchall()
        return None
    except Error as e:
        db.rollback()
        raise RuntimeError(f"DB Error: {e}") from e
    finally:
        cursor.close()


# ─────────────────────────────────────────────────────────────
# User Model
# ─────────────────────────────────────────────────────────────

class UserModel:
    """CRUD operations for the `users` table."""

    @staticmethod
    def create(username: str, email: str, password: str) -> dict:
        """Register a new user with a hashed password."""
        hashed = generate_password_hash(password)
        return execute_query(
            "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
            (username, email, hashed),
            commit=True,
        )

    @staticmethod
    def find_by_email(email: str) -> dict | None:
        """Fetch user row by email."""
        return execute_query(
            "SELECT * FROM users WHERE email = %s LIMIT 1",
            (email,),
            fetchone=True,
        )

    @staticmethod
    def find_by_id(user_id: int) -> dict | None:
        return execute_query(
            "SELECT id, username, email, created_at FROM users WHERE id = %s LIMIT 1",
            (user_id,),
            fetchone=True,
        )

    @staticmethod
    def verify_password(email: str, raw_password: str) -> dict | None:
        """Return user dict if credentials match, else None."""
        user = UserModel.find_by_email(email)
        if user and check_password_hash(user["password"], raw_password):
            return user
        return None

    @staticmethod
    def email_exists(email: str) -> bool:
        result = execute_query(
            "SELECT COUNT(*) as cnt FROM users WHERE email = %s",
            (email,),
            fetchone=True,
        )
        return result["cnt"] > 0


# ─────────────────────────────────────────────────────────────
# Sale Model
# ─────────────────────────────────────────────────────────────

class SaleModel:
    """CRUD operations for the `sales` table."""

    @staticmethod
    def create(data: dict) -> dict:
        return execute_query(
            """INSERT INTO sales
               (order_id, order_date, product_name, category, region,
                sales_amount, quantity, profit)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (
                data["order_id"], data["order_date"], data["product_name"],
                data["category"], data["region"], data["sales_amount"],
                data["quantity"], data["profit"],
            ),
            commit=True,
        )

    @staticmethod
    def get_all(page: int = 1, per_page: int = 20) -> list:
        offset = (page - 1) * per_page
        return execute_query(
            """SELECT * FROM sales
               ORDER BY order_date DESC
               LIMIT %s OFFSET %s""",
            (per_page, offset),
            fetchall=True,
        )

    @staticmethod
    def get_all_raw() -> list:
        """Fetch all rows (for analytics, no pagination)."""
        return execute_query(
            "SELECT * FROM sales ORDER BY order_date ASC",
            fetchall=True,
        )

    @staticmethod
    def get_by_id(sale_id: int) -> dict | None:
        return execute_query(
            "SELECT * FROM sales WHERE id = %s LIMIT 1",
            (sale_id,),
            fetchone=True,
        )

    @staticmethod
    def update(sale_id: int, data: dict) -> dict:
        return execute_query(
            """UPDATE sales SET
               order_id=%s, order_date=%s, product_name=%s,
               category=%s, region=%s, sales_amount=%s,
               quantity=%s, profit=%s
               WHERE id=%s""",
            (
                data["order_id"], data["order_date"], data["product_name"],
                data["category"], data["region"], data["sales_amount"],
                data["quantity"], data["profit"], sale_id,
            ),
            commit=True,
        )

    @staticmethod
    def delete(sale_id: int) -> dict:
        return execute_query(
            "DELETE FROM sales WHERE id = %s",
            (sale_id,),
            commit=True,
        )

    @staticmethod
    def count_total() -> int:
        result = execute_query(
            "SELECT COUNT(*) as cnt FROM sales",
            fetchone=True,
        )
        return result["cnt"] if result else 0

    @staticmethod
    def order_id_exists(order_id: str, exclude_id: int = None) -> bool:
        if exclude_id:
            result = execute_query(
                "SELECT COUNT(*) as cnt FROM sales WHERE order_id=%s AND id!=%s",
                (order_id, exclude_id), fetchone=True,
            )
        else:
            result = execute_query(
                "SELECT COUNT(*) as cnt FROM sales WHERE order_id=%s",
                (order_id,), fetchone=True,
            )
        return result["cnt"] > 0
