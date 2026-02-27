"""
routes.py — Flask Route Definitions
Sales Growth Trend Analysis System

Auth routes:    POST /register  POST /login  GET /logout
Page routes:    GET /  GET /add-sale  GET /sales-report
API routes:     POST /add-sale
                GET  /get-sales
                PUT  /update-sale/<id>
                DELETE /delete-sale/<id>
                GET  /dashboard-data
                GET  /forecast
"""

import re
import uuid
from datetime import date
from functools import wraps

from flask import (
    Blueprint, render_template, request, redirect,
    url_for, session, jsonify, flash, current_app,
)

from models import UserModel, SaleModel
from services.analytics import AnalyticsService

bp = Blueprint("main", __name__)


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────

def login_required(f):
    """Decorator: redirect to /login if not authenticated."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("main.login"))
        return f(*args, **kwargs)
    return decorated


def api_login_required(f):
    """Decorator for API endpoints: returns JSON 401 if not authenticated."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"success": False, "message": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated


def validate_sale_data(data: dict) -> list[str]:
    """Return list of validation error strings (empty = valid)."""
    errors = []
    required = ["order_id", "order_date", "product_name", "category",
                "region", "sales_amount", "quantity", "profit"]
    for field in required:
        if not data.get(field):
            errors.append(f"{field.replace('_', ' ').title()} is required.")

    if data.get("order_id") and len(data["order_id"]) > 50:
        errors.append("Order ID must be ≤ 50 characters.")

    try:
        amt = float(data.get("sales_amount", 0))
        if amt < 0:
            errors.append("Sales amount cannot be negative.")
    except (TypeError, ValueError):
        errors.append("Sales amount must be a number.")

    try:
        qty = int(data.get("quantity", 0))
        if qty <= 0:
            errors.append("Quantity must be ≥ 1.")
    except (TypeError, ValueError):
        errors.append("Quantity must be an integer.")

    try:
        date.fromisoformat(str(data.get("order_date", "")))
    except ValueError:
        errors.append("Order date must be a valid date (YYYY-MM-DD).")

    return errors


# ─────────────────────────────────────────────────────────────
# Page Routes
# ─────────────────────────────────────────────────────────────

@bp.route("/")
@login_required
def index():
    user = UserModel.find_by_id(session["user_id"])
    return render_template("index.html", user=user)


@bp.route("/sales-report")
@login_required
def sales_report():
    page     = request.args.get("page", 1, type=int)
    per_page = current_app.config.get("ROWS_PER_PAGE", 20)
    sales    = SaleModel.get_all(page=page, per_page=per_page)
    total    = SaleModel.count_total()
    total_pages = (total + per_page - 1) // per_page
    user = UserModel.find_by_id(session["user_id"])
    return render_template(
        "sales_report.html",
        sales=sales,
        page=page,
        total_pages=total_pages,
        total=total,
        user=user,
    )


@bp.route("/add-sale", methods=["GET"])
@login_required
def add_sale_page():
    user = UserModel.find_by_id(session["user_id"])
    return render_template("add_sales.html", user=user)


# ─────────────────────────────────────────────────────────────
# Authentication Routes
# ─────────────────────────────────────────────────────────────

@bp.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("main.index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm  = request.form.get("confirm_password", "")

        errors = []
        if not username or len(username) < 3:
            errors.append("Username must be at least 3 characters.")
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            errors.append("Invalid email address.")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters.")
        if password != confirm:
            errors.append("Passwords do not match.")
        if UserModel.email_exists(email):
            errors.append("Email already registered.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("login.html", mode="register")

        UserModel.create(username, email, password)
        flash("Account created! Please log in.", "success")
        return redirect(url_for("main.login"))

    return render_template("login.html", mode="register")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("main.index"))

    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = UserModel.verify_password(email, password)
        if not user:
            flash("Invalid email or password.", "danger")
            return render_template("login.html", mode="login")

        session.permanent = True
        session["user_id"]  = user["id"]
        session["username"] = user["username"]
        session["email"]    = user["email"]
        return redirect(url_for("main.index"))

    return render_template("login.html", mode="login")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("main.login"))


# ─────────────────────────────────────────────────────────────
# Sales API — CRUD
# ─────────────────────────────────────────────────────────────

@bp.route("/api/add-sale", methods=["POST"])
@api_login_required
def add_sale():
    """POST /api/add-sale — Create a new sales record."""
    data = request.get_json(silent=True) or request.form.to_dict()

    # Auto-generate order_id if blank
    if not data.get("order_id"):
        data["order_id"] = f"ORD-{uuid.uuid4().hex[:8].upper()}"

    errors = validate_sale_data(data)
    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    if SaleModel.order_id_exists(data["order_id"]):
        return jsonify({"success": False, "errors": ["Order ID already exists."]}), 409

    try:
        result = SaleModel.create(data)
        return jsonify({
            "success": True,
            "message": "Sale added successfully.",
            "id": result["lastrowid"],
        }), 201
    except RuntimeError as e:
        return jsonify({"success": False, "message": str(e)}), 500


@bp.route("/api/get-sales", methods=["GET"])
@api_login_required
def get_sales():
    """GET /api/get-sales?page=1&per_page=20 — Paginated sales list."""
    page     = request.args.get("page",     1,  type=int)
    per_page = request.args.get("per_page", 20, type=int)
    sales    = SaleModel.get_all(page=page, per_page=per_page)
    total    = SaleModel.count_total()

    # Serialize dates to strings
    for row in sales:
        if row.get("order_date"):
            row["order_date"] = str(row["order_date"])
        if row.get("created_at"):
            row["created_at"] = str(row["created_at"])
        if row.get("updated_at"):
            row["updated_at"] = str(row["updated_at"])

    return jsonify({
        "success":     True,
        "data":        sales,
        "total":       total,
        "page":        page,
        "per_page":    per_page,
        "total_pages": (total + per_page - 1) // per_page,
    })


@bp.route("/api/get-sale/<int:sale_id>", methods=["GET"])
@api_login_required
def get_sale(sale_id: int):
    """GET /api/get-sale/<id> — Fetch single sale."""
    sale = SaleModel.get_by_id(sale_id)
    if not sale:
        return jsonify({"success": False, "message": "Sale not found."}), 404
    sale["order_date"] = str(sale["order_date"])
    if sale.get("created_at"):
        sale["created_at"] = str(sale["created_at"])
    return jsonify({"success": True, "data": sale})


@bp.route("/api/update-sale/<int:sale_id>", methods=["PUT"])
@api_login_required
def update_sale(sale_id: int):
    """PUT /api/update-sale/<id> — Update a sales record."""
    if not SaleModel.get_by_id(sale_id):
        return jsonify({"success": False, "message": "Sale not found."}), 404

    data = request.get_json(silent=True) or request.form.to_dict()
    errors = validate_sale_data(data)
    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    if SaleModel.order_id_exists(data["order_id"], exclude_id=sale_id):
        return jsonify({"success": False, "errors": ["Order ID already used."]}), 409

    try:
        SaleModel.update(sale_id, data)
        return jsonify({"success": True, "message": "Sale updated successfully."})
    except RuntimeError as e:
        return jsonify({"success": False, "message": str(e)}), 500


@bp.route("/api/delete-sale/<int:sale_id>", methods=["DELETE"])
@api_login_required
def delete_sale(sale_id: int):
    """DELETE /api/delete-sale/<id> — Remove a sales record."""
    if not SaleModel.get_by_id(sale_id):
        return jsonify({"success": False, "message": "Sale not found."}), 404
    try:
        SaleModel.delete(sale_id)
        return jsonify({"success": True, "message": "Sale deleted successfully."})
    except RuntimeError as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ─────────────────────────────────────────────────────────────
# Analytics API
# ─────────────────────────────────────────────────────────────

@bp.route("/api/dashboard-data", methods=["GET"])
@api_login_required
def dashboard_data():
    """GET /api/dashboard-data — Full analytics payload."""
    rows = SaleModel.get_all_raw()
    payload = AnalyticsService.build_dashboard_data(rows)
    return jsonify({"success": True, "data": payload})


@bp.route("/api/forecast", methods=["GET"])
@api_login_required
def forecast():
    """GET /api/forecast — 6-month sales forecast."""
    rows = SaleModel.get_all_raw()
    payload = AnalyticsService.build_forecast(rows)
    return jsonify({"success": True, "data": payload})
