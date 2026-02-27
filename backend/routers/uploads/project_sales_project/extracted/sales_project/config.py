"""
config.py — Application Configuration
Sales Growth Trend Analysis System
"""

import os
from dotenv import load_dotenv

load_dotenv()  # Load from .env file if present

class Config:
    """Base configuration."""

    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production-use-long-random-string")
    DEBUG      = False
    TESTING    = False

    # MySQL database
    DB_HOST     = os.getenv("DB_HOST",     "localhost")
    DB_PORT     = int(os.getenv("DB_PORT", 3306))
    DB_USER     = os.getenv("DB_USER",     "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME     = os.getenv("DB_NAME",     "sales_analysis")

    # Session
    SESSION_TYPE            = "filesystem"
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour

    # Pagination
    ROWS_PER_PAGE = 20

    # Forecasting
    FORECAST_MONTHS = 6


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


# Active config
config = {
    "development": DevelopmentConfig,
    "production":  ProductionConfig,
    "default":     DevelopmentConfig,
}
