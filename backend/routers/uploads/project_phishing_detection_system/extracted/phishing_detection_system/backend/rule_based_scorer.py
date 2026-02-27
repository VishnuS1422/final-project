"""
Rule-Based Scoring System
Expert knowledge-based scoring using URL features
Produces interpretable risk score (0-100) with explanations
"""

from config import MAX_URL_LENGTH, MAX_SUBDOMAINS, MAX_HYPHENS, DOMAIN_AGE_THRESHOLD


class RuleBasedScorer:
    """Applies expert rules to score URL risk"""
    
    def __init__(self):
        self.risk_factors = []  # Store reasons for risk score
    
    def calculate_risk_score(self, features):
        """
        Calculate rule-based risk score from features
        
        Args:
            features: Dictionary of extracted features
            
        Returns:
            Tuple: (risk_score, risk_factors)
                - risk_score: Float between 0-100
                - risk_factors: List of strings explaining the score
        """
        self.risk_factors = []
        total_score = 0
        
        # === URL LENGTH RULES (Max 15 points) ===
        url_len = features.get('url_length', 0)
        if url_len > 100:
            score = 15
            self.risk_factors.append(f"Extremely long URL ({url_len} chars) - often used to hide malicious content")
            total_score += score
        elif url_len > MAX_URL_LENGTH:
            score = 10
            self.risk_factors.append(f"Long URL ({url_len} chars) - potentially suspicious")
            total_score += score
        elif url_len > 50:
            score = 5
            total_score += score
        
        # === HTTPS CHECK (Max 15 points) ===
        if not features.get('has_https', 0):
            score = 15
            self.risk_factors.append("No HTTPS - connection is not encrypted")
            total_score += score
        
        # === IP ADDRESS CHECK (Max 20 points) ===
        if features.get('has_ip_address', 0):
            score = 20
            self.risk_factors.append("Uses IP address instead of domain name - highly suspicious")
            total_score += score
        
        # === DOMAIN AGE CHECK (Max 25 points - most critical) ===
        domain_age = features.get('domain_age_days', -1)
        if domain_age == -1:
            # Unable to determine domain age
            score = 10
            self.risk_factors.append("Domain age unknown - unable to verify legitimacy")
            total_score += score
        elif domain_age < 30:
            score = 25
            self.risk_factors.append(f"Very new domain ({domain_age} days old) - newly created phishing sites are common")
            total_score += score
        elif domain_age < DOMAIN_AGE_THRESHOLD:
            score = 15
            self.risk_factors.append(f"Recently registered domain ({domain_age} days old) - moderate risk")
            total_score += score
        elif domain_age < 365:
            score = 5
            total_score += score
        
        # === SUSPICIOUS KEYWORDS (Max 15 points) ===
        keyword_count = features.get('suspicious_keyword_count', 0)
        if keyword_count >= 3:
            score = 15
            self.risk_factors.append(f"Multiple suspicious keywords detected ({keyword_count}) - typical phishing language")
            total_score += score
        elif keyword_count >= 2:
            score = 10
            self.risk_factors.append(f"Suspicious keywords detected ({keyword_count})")
            total_score += score
        elif keyword_count >= 1:
            score = 5
            total_score += score
        
        # === SUBDOMAIN COUNT (Max 10 points) ===
        subdomain_count = features.get('num_subdomains', 0)
        if subdomain_count > MAX_SUBDOMAINS:
            score = 10
            self.risk_factors.append(f"Too many subdomains ({subdomain_count}) - obfuscation technique")
            total_score += score
        elif subdomain_count > 2:
            score = 5
            total_score += score
        
        # === SPECIAL CHARACTERS (Max 10 points) ===
        num_hyphens = features.get('num_hyphens', 0)
        num_at = features.get('num_at', 0)
        
        if num_at > 0:
            score = 10
            self.risk_factors.append("Contains '@' symbol - possible credential stealing attempt")
            total_score += score
        elif num_hyphens > MAX_HYPHENS:
            score = 5
            self.risk_factors.append(f"Excessive hyphens ({num_hyphens}) - brand impersonation technique")
            total_score += score
        
        # === ENTROPY CHECK (Max 10 points) ===
        entropy = features.get('url_entropy', 0)
        if entropy > 5.0:
            score = 10
            self.risk_factors.append("High randomness in URL - possibly auto-generated malicious link")
            total_score += score
        elif entropy > 4.5:
            score = 5
            total_score += score
        
        # === SUSPICIOUS TLD (Max 10 points) ===
        if features.get('has_suspicious_tld', 0):
            score = 10
            self.risk_factors.append("Suspicious top-level domain - commonly used for phishing")
            total_score += score
        
        # === PORT CHECK (Max 5 points) ===
        if features.get('has_suspicious_port', 0):
            score = 5
            self.risk_factors.append("Non-standard port detected - unusual for legitimate websites")
            total_score += score
        
        # === DIGIT RATIO (Max 5 points) ===
        digit_ratio = features.get('digit_ratio', 0)
        if digit_ratio > 0.3:
            score = 5
            self.risk_factors.append("High proportion of digits - often seen in phishing URLs")
            total_score += score
        
        # Ensure score is within 0-100 range
        final_score = min(100, max(0, total_score))
        
        # If no risk factors found, add safe indicator
        if not self.risk_factors:
            self.risk_factors.append("No significant risk indicators detected")
        
        return final_score, self.risk_factors
    
    def get_risk_level(self, risk_score):
        """
        Convert risk score to categorical level
        
        Args:
            risk_score: Numeric risk score (0-100)
            
        Returns:
            String: 'Low', 'Medium', or 'High'
        """
        if risk_score <= 30:
            return "Low"
        elif risk_score <= 60:
            return "Medium"
        else:
            return "High"
