"""
Machine Learning Model Module
Uses Random Forest Classifier for phishing detection
Provides probability scores and model persistence
"""

import os
import pickle
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from config import MODEL_PATH, SCALER_PATH


class PhishingMLModel:
    """Machine Learning model for phishing detection"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.is_trained = False
        self.load_model()
    
    def train_model(self, X_train, y_train):
        """
        Train Random Forest model on labeled data
        
        Args:
            X_train: Training feature vectors
            y_train: Training labels (0=legitimate, 1=phishing)
        """
        # Initialize scaler
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        # Initialize Random Forest with optimal parameters
        self.model = RandomForestClassifier(
            n_estimators=100,           # Number of trees
            max_depth=15,               # Maximum tree depth
            min_samples_split=5,        # Minimum samples to split node
            min_samples_leaf=2,         # Minimum samples in leaf
            max_features='sqrt',        # Number of features for best split
            random_state=42,            # Reproducibility
            n_jobs=-1,                  # Use all CPU cores
            class_weight='balanced'     # Handle imbalanced data
        )
        
        # Train model
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Save model
        self.save_model()
    
    def predict_probability(self, features_vector):
        """
        Predict phishing probability for a URL
        
        Args:
            features_vector: List of feature values
            
        Returns:
            Float: Probability of being phishing (0-1)
        """
        if not self.is_trained:
            # If model not trained, return neutral probability
            return 0.5
        
        try:
            # Reshape for single prediction
            features_array = np.array(features_vector).reshape(1, -1)
            
            # Scale features
            features_scaled = self.scaler.transform(features_array)
            
            # Get probability (probability of class 1 = phishing)
            probabilities = self.model.predict_proba(features_scaled)
            phishing_probability = probabilities[0][1]
            
            return round(phishing_probability, 4)
            
        except Exception as e:
            # If prediction fails, return neutral probability
            return 0.5
    
    def get_feature_importance(self):
        """
        Get feature importance scores from trained model
        
        Returns:
            Dictionary: Feature names and their importance scores
        """
        if not self.is_trained:
            return {}
        
        feature_names = [
            'url_length', 'domain_length', 'path_length', 'num_dots',
            'num_hyphens', 'num_underscores', 'num_slashes', 'num_question_marks',
            'num_equal', 'num_at', 'has_https', 'has_ip_address',
            'num_subdomains', 'num_digits', 'suspicious_keyword_count',
            'url_entropy', 'domain_age_days', 'has_suspicious_tld',
            'has_suspicious_port', 'digit_ratio'
        ]
        
        importance_scores = self.model.feature_importances_
        
        return {name: round(score, 4) 
                for name, score in zip(feature_names, importance_scores)}
    
    def save_model(self):
        """Save trained model and scaler to disk"""
        if not self.is_trained:
            return
        
        # Ensure models directory exists
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        
        # Save model
        with open(MODEL_PATH, 'wb') as f:
            pickle.dump(self.model, f)
        
        # Save scaler
        with open(SCALER_PATH, 'wb') as f:
            pickle.dump(self.scaler, f)
    
    def load_model(self):
        """Load trained model and scaler from disk"""
        try:
            if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
                # Load model
                with open(MODEL_PATH, 'rb') as f:
                    self.model = pickle.load(f)
                
                # Load scaler
                with open(SCALER_PATH, 'rb') as f:
                    self.scaler = pickle.load(f)
                
                self.is_trained = True
                return True
            
            return False
            
        except Exception as e:
            self.is_trained = False
            return False
    
    def create_synthetic_training_data(self):
        """
        Create synthetic training data for initial model
        This is used when no real dataset is available
        Generates realistic phishing and legitimate URL patterns
        """
        from feature_extractor import FeatureExtractor
        
        extractor = FeatureExtractor()
        
        # Legitimate URLs (label = 0)
        legitimate_urls = [
            "https://www.google.com",
            "https://www.amazon.com",
            "https://www.microsoft.com",
            "https://www.apple.com",
            "https://www.github.com",
            "https://www.wikipedia.org",
            "https://www.linkedin.com",
            "https://www.stackoverflow.com",
            "https://www.netflix.com",
            "https://www.facebook.com",
            "https://docs.python.org/3/tutorial/",
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://www.reddit.com/r/programming/",
            "https://mail.google.com",
            "https://drive.google.com",
        ]
        
        # Phishing URLs (label = 1)
        phishing_urls = [
            "http://paypal-verify-account.tk/login.php",
            "https://amazon-update-payment.xyz/signin",
            "http://192.168.1.1/secure/login.html",
            "http://apple-id-verify.ml/confirm-account",
            "https://microsoft-365-renewal.ga/update",
            "http://secure-banking-login.cf/verify",
            "https://wallet-bitcoin-secure.top/restore",
            "http://verify-account-now.loan/urgent",
            "https://click-here-suspended-account.tk/restore",
            "http://confirm-your-password.ml/update-credentials",
            "https://www.paypa1.com/signin",
            "http://amaz0n-customer-support.com/login",
            "https://secure-update-account-verify.xyz/login.php",
            "http://urgent-account-verification-required.ml/",
            "https://restore-suspended-account-now.ga/verify",
        ]
        
        X = []
        y = []
        
        # Process legitimate URLs
        for url in legitimate_urls:
            features = extractor.extract_all_features(url, domain_age_days=3650)  # Old domains
            feature_vector = extractor.features_to_vector(features)
            X.append(feature_vector)
            y.append(0)
        
        # Process phishing URLs
        for url in phishing_urls:
            features = extractor.extract_all_features(url, domain_age_days=15)  # New domains
            feature_vector = extractor.features_to_vector(features)
            X.append(feature_vector)
            y.append(1)
        
        return np.array(X), np.array(y)
