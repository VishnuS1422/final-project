"""
Database module for storing and retrieving threat profiles
Handles SQLite operations for detected phishing websites
"""

import sqlite3
import os
from datetime import datetime
from config import DATABASE_PATH


class ThreatDatabase:
    """Manages database operations for threat profiling"""
    
    def __init__(self):
        """Initialize database connection and create tables if needed"""
        # Ensure data directory exists
        os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
        self.conn = None
        self.create_tables()
    
    def get_connection(self):
        """Get database connection"""
        if self.conn is None:
            self.conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
        return self.conn
    
    def create_tables(self):
        """Create database schema for threat profiling"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Main threat detection table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS detected_threats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                url_risk_score REAL NOT NULL,
                domain_age_days INTEGER,
                ml_probability REAL NOT NULL,
                final_risk_score REAL NOT NULL,
                risk_level TEXT NOT NULL,
                detection_reason TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                
                -- Additional metadata
                url_length INTEGER,
                has_https INTEGER,
                has_ip_address INTEGER,
                suspicious_keyword_count INTEGER,
                subdomain_count INTEGER,
                special_char_count INTEGER
            )
        ''')
        
        # Index for faster queries
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_risk_level 
            ON detected_threats(risk_level)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_timestamp 
            ON detected_threats(timestamp)
        ''')
        
        conn.commit()
    
    def save_threat_profile(self, threat_data):
        """
        Save detected threat profile to database
        
        Args:
            threat_data: Dictionary containing threat information
            
        Returns:
            Integer: ID of inserted record
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO detected_threats (
                url, url_risk_score, domain_age_days, ml_probability,
                final_risk_score, risk_level, detection_reason,
                url_length, has_https, has_ip_address,
                suspicious_keyword_count, subdomain_count, special_char_count
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            threat_data['url'],
            threat_data['url_risk_score'],
            threat_data.get('domain_age_days'),
            threat_data['ml_probability'],
            threat_data['final_risk_score'],
            threat_data['risk_level'],
            threat_data['detection_reason'],
            threat_data.get('url_length', 0),
            threat_data.get('has_https', 0),
            threat_data.get('has_ip_address', 0),
            threat_data.get('suspicious_keyword_count', 0),
            threat_data.get('subdomain_count', 0),
            threat_data.get('special_char_count', 0)
        ))
        
        conn.commit()
        return cursor.lastrowid
    
    def get_recent_threats(self, limit=10):
        """Get recent detected threats"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM detected_threats
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def get_threat_statistics(self):
        """Get statistics about detected threats"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        stats = {}
        
        # Total threats detected
        cursor.execute('SELECT COUNT(*) as total FROM detected_threats')
        stats['total_threats'] = cursor.fetchone()['total']
        
        # Threats by risk level
        cursor.execute('''
            SELECT risk_level, COUNT(*) as count 
            FROM detected_threats 
            GROUP BY risk_level
        ''')
        stats['by_risk_level'] = {row['risk_level']: row['count'] 
                                   for row in cursor.fetchall()}
        
        return stats
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            self.conn = None
