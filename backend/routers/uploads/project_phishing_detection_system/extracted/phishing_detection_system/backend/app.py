"""
Main Flask Application
Hybrid Phishing & Fake Website Detection System
Combines rule-based scoring, ML prediction, and WHOIS checking
"""

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.dirname(__file__))

from feature_extractor import FeatureExtractor
from whois_checker import WHOISChecker
from rule_based_scorer import RuleBasedScorer
from ml_model import PhishingMLModel
from database import ThreatDatabase
from config import DEBUG, HOST, PORT, RULE_BASED_WEIGHT, ML_WEIGHT, RISK_THRESHOLDS

# Initialize Flask app
app = Flask(__name__, 
            template_folder='../frontend/templates',
            static_folder='../frontend/static')
CORS(app)

# Initialize components
feature_extractor = FeatureExtractor()
whois_checker = WHOISChecker()
rule_scorer = RuleBasedScorer()
ml_model = PhishingMLModel()
db = ThreatDatabase()


@app.route('/')
def index():
    """Serve main page"""
    return render_template('index.html')


@app.route('/api/analyze', methods=['POST'])
def analyze_url():
    """
    Main endpoint for URL analysis
    
    Request JSON:
        {
            "url": "https://example.com"
        }
    
    Response JSON:
        {
            "success": True,
            "url": "https://example.com",
            "risk_score": 65.5,
            "risk_level": "High",
            "ml_probability": 0.78,
            "rule_based_score": 45,
            "domain_age_days": 15,
            "domain_age_category": "Very New (< 1 month)",
            "risk_factors": [...],
            "saved_to_database": True,
            "features": {...}
        }
    """
    try:
        # Get URL from request
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({
                'success': False,
                'error': 'URL is required'
            }), 400
        
        # Validate URL format
        if not url.startswith('http://') and not url.startswith('https://'):
            url = 'http://' + url
        
        # ===== STEP 1: CHECK DOMAIN AGE =====
        print(f"\n[ANALYZING] {url}")
        print("[STEP 1] Checking domain age via WHOIS...")
        
        domain_age_days = whois_checker.get_domain_age(url)
        domain_age_category = whois_checker.get_domain_age_category(domain_age_days)
        
        print(f"   Domain age: {domain_age_days} days ({domain_age_category})")
        
        # ===== STEP 2: EXTRACT FEATURES =====
        print("[STEP 2] Extracting URL features...")
        
        features = feature_extractor.extract_all_features(url, domain_age_days)
        print(f"   Extracted {len(features)} features")
        
        # ===== STEP 3: RULE-BASED SCORING =====
        print("[STEP 3] Calculating rule-based risk score...")
        
        rule_based_score, risk_factors = rule_scorer.calculate_risk_score(features)
        print(f"   Rule-based score: {rule_based_score}/100")
        print(f"   Risk factors identified: {len(risk_factors)}")
        
        # ===== STEP 4: ML PREDICTION =====
        print("[STEP 4] Running ML model prediction...")
        
        feature_vector = feature_extractor.features_to_vector(features)
        ml_probability = ml_model.predict_probability(feature_vector)
        print(f"   ML phishing probability: {ml_probability:.4f}")
        
        # ===== STEP 5: HYBRID RISK CALCULATION =====
        print("[STEP 5] Computing hybrid risk score...")
        
        # Convert ML probability (0-1) to score (0-100)
        ml_score = ml_probability * 100
        
        # Weighted combination
        hybrid_risk_score = (RULE_BASED_WEIGHT * rule_based_score + 
                            ML_WEIGHT * ml_score)
        
        hybrid_risk_score = round(hybrid_risk_score, 2)
        
        print(f"   Hybrid risk score: {hybrid_risk_score}/100")
        print(f"   (Rule: {rule_based_score} × {RULE_BASED_WEIGHT} + ML: {ml_score:.1f} × {ML_WEIGHT})")
        
        # ===== STEP 6: RISK CLASSIFICATION =====
        risk_level = rule_scorer.get_risk_level(hybrid_risk_score)
        print(f"   Risk level: {risk_level}")
        
        # ===== STEP 7: SAVE TO DATABASE IF MEDIUM/HIGH RISK =====
        saved_to_database = False
        
        if risk_level in ['Medium', 'High']:
            print("[STEP 6] Saving threat profile to database...")
            
            threat_data = {
                'url': url,
                'url_risk_score': rule_based_score,
                'domain_age_days': domain_age_days,
                'ml_probability': ml_probability,
                'final_risk_score': hybrid_risk_score,
                'risk_level': risk_level,
                'detection_reason': '; '.join(risk_factors[:3]),  # Top 3 reasons
                'url_length': features.get('url_length', 0),
                'has_https': features.get('has_https', 0),
                'has_ip_address': features.get('has_ip_address', 0),
                'suspicious_keyword_count': features.get('suspicious_keyword_count', 0),
                'subdomain_count': features.get('num_subdomains', 0),
                'special_char_count': features.get('num_hyphens', 0) + features.get('num_at', 0)
            }
            
            db.save_threat_profile(threat_data)
            saved_to_database = True
            print("   ✓ Threat profile saved")
        
        # ===== PREPARE RESPONSE =====
        print("[COMPLETE] Analysis finished\n")
        
        response = {
            'success': True,
            'url': url,
            'risk_score': hybrid_risk_score,
            'risk_level': risk_level,
            'ml_probability': round(ml_probability, 4),
            'rule_based_score': rule_based_score,
            'domain_age_days': domain_age_days,
            'domain_age_category': domain_age_category,
            'risk_factors': risk_factors,
            'saved_to_database': saved_to_database,
            'features': {
                'url_length': features.get('url_length', 0),
                'has_https': bool(features.get('has_https', 0)),
                'has_ip_address': bool(features.get('has_ip_address', 0)),
                'suspicious_keywords': features.get('suspicious_keyword_count', 0),
                'subdomains': features.get('num_subdomains', 0),
                'entropy': features.get('url_entropy', 0)
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get threat detection statistics"""
    try:
        stats = db.get_threat_statistics()
        recent_threats = db.get_recent_threats(limit=5)
        
        return jsonify({
            'success': True,
            'statistics': stats,
            'recent_threats': recent_threats
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'status': 'healthy',
        'ml_model_loaded': ml_model.is_trained,
        'database_connected': True
    })


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("HYBRID PHISHING DETECTION SYSTEM")
    print("=" * 60)
    print(f"ML Model Status: {'Loaded ✓' if ml_model.is_trained else 'Not Trained ✗'}")
    
    if not ml_model.is_trained:
        print("\n⚠ WARNING: ML model not trained!")
        print("Run 'python train_model.py' first to train the model.\n")
    
    print(f"\nStarting Flask server on http://{HOST}:{PORT}")
    print("=" * 60 + "\n")
    
    app.run(debug=DEBUG, host=HOST, port=PORT)
