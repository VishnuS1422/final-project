"""
Model Training Script
Trains the Random Forest model on synthetic data
Run this script once before starting the Flask application
"""

import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.dirname(__file__))

from ml_model import PhishingMLModel


def train_and_save_model():
    """Train ML model and save to disk"""
    print("=" * 60)
    print("PHISHING DETECTION MODEL TRAINING")
    print("=" * 60)
    
    # Initialize model
    print("\n[1/3] Initializing ML model...")
    model = PhishingMLModel()
    
    # Generate training data
    print("[2/3] Generating synthetic training data...")
    X_train, y_train = model.create_synthetic_training_data()
    print(f"   - Generated {len(X_train)} training samples")
    print(f"   - Legitimate URLs: {sum(y_train == 0)}")
    print(f"   - Phishing URLs: {sum(y_train == 1)}")
    
    # Train model
    print("[3/3] Training Random Forest classifier...")
    model.train_model(X_train, y_train)
    
    # Show feature importance
    print("\n" + "=" * 60)
    print("FEATURE IMPORTANCE SCORES")
    print("=" * 60)
    importance = model.get_feature_importance()
    sorted_features = sorted(importance.items(), key=lambda x: x[1], reverse=True)
    
    print("\nTop 10 Most Important Features:")
    for i, (feature, score) in enumerate(sorted_features[:10], 1):
        print(f"{i:2d}. {feature:25s} : {score:.4f}")
    
    print("\n" + "=" * 60)
    print("✓ Model trained and saved successfully!")
    print("=" * 60)
    print(f"\nModel saved to: {model.model.__class__.__name__}")
    print("You can now start the Flask application.\n")


if __name__ == "__main__":
    train_and_save_model()
