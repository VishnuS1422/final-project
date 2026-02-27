"""
Configuration file for Phishing Detection System
Contains all system parameters and thresholds
"""

import os

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database configuration
DATABASE_PATH = os.path.join(BASE_DIR, '../data/phishing_detection.db')

# Model configuration
MODEL_PATH = os.path.join(BASE_DIR, '../models/phishing_model.pkl')
SCALER_PATH = os.path.join(BASE_DIR, '../models/scaler.pkl')

# Risk scoring thresholds
RISK_THRESHOLDS = {
    'low': 30,      # 0-30: Low risk
    'medium': 60,   # 31-60: Medium risk
    'high': 100     # 61-100: High risk
}

# Hybrid scoring weights
RULE_BASED_WEIGHT = 0.40
ML_WEIGHT = 0.60

# Feature extraction parameters
SUSPICIOUS_KEYWORDS = [
    'login', 'verify', 'account', 'update', 'secure', 'banking',
    'confirm', 'suspend', 'restore', 'click', 'urgent', 'password',
    'credential', 'signin', 'ebay', 'paypal', 'amazon', 'apple',
    'microsoft', 'verify', 'wallet', 'bitcoin', 'crypto'
]

# Domain age thresholds (in days)
DOMAIN_AGE_THRESHOLD = 180  # Domains younger than 6 months are suspicious

# URL feature thresholds
MAX_URL_LENGTH = 75
MAX_SUBDOMAINS = 3
MAX_HYPHENS = 2

# Flask configuration
DEBUG = True
HOST = '0.0.0.0'
PORT = 5000
