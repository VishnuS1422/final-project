"""
app.py — Flask Application Factory
Sales Growth Trend Analysis System
"""

import os
from flask import Flask
from config import config
from models import close_db


def create_app(env: str = "default") -> Flask:
    """Application factory."""
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # ── Load configuration ──────────────────────────────────────
    app.config.from_object(config[env])

    # Make sure SECRET_KEY is set
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY must be set in configuration.")

    # ── Register teardown ───────────────────────────────────────
    app.teardown_appcontext(close_db)

    # ── Register blueprints ─────────────────────────────────────
    from routes import bp
    app.register_blueprint(bp)

    # ── Security headers ────────────────────────────────────────
    @app.after_request
    def set_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"]         = "SAMEORIGIN"
        response.headers["X-XSS-Protection"]        = "1; mode=block"
        response.headers["Referrer-Policy"]          = "strict-origin-when-cross-origin"
        return response

    # ── Error handlers ──────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        from flask import render_template
        return render_template("error.html", code=404, msg="Page not found"), 404

    @app.errorhandler(500)
    def server_error(e):
        from flask import render_template
        return render_template("error.html", code=500, msg="Internal server error"), 500

    return app


# ── Entry point ─────────────────────────────────────────────
if __name__ == "__main__":
    env = os.getenv("FLASK_ENV", "development")
    app = create_app(env)
    app.run(host="0.0.0.0", port=5000, debug=(env == "development"))
