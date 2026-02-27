"""
Feature Extraction Module
Extracts 15+ features from URLs for phishing detection
Combines structural, lexical, and domain-based features
"""

import re
import math
from urllib.parse import urlparse
from collections import Counter
from config import SUSPICIOUS_KEYWORDS, MAX_URL_LENGTH, MAX_SUBDOMAINS, MAX_HYPHENS


class FeatureExtractor:
    """Extracts features from URLs for phishing detection"""
    
    def __init__(self):
        self.suspicious_keywords = SUSPICIOUS_KEYWORDS
    
    def extract_all_features(self, url, domain_age_days=None):
        """
        Extract all features from URL
        
        Args:
            url: URL string to analyze
            domain_age_days: Domain age in days (from WHOIS)
            
        Returns:
            Dictionary containing all extracted features
        """
        features = {}
        
        # Parse URL
        try:
            parsed = urlparse(url)
            domain = parsed.netloc
            path = parsed.path
            query = parsed.query
        except:
            # If parsing fails, use safe defaults
            parsed = None
            domain = ""
            path = ""
            query = ""
        
        # === STRUCTURAL FEATURES ===
        
        # 1. URL Length
        features['url_length'] = len(url)
        
        # 2. Domain Length
        features['domain_length'] = len(domain)
        
        # 3. Path Length
        features['path_length'] = len(path)
        
        # 4. Number of dots in URL
        features['num_dots'] = url.count('.')
        
        # 5. Number of hyphens
        features['num_hyphens'] = url.count('-')
        
        # 6. Number of underscores
        features['num_underscores'] = url.count('_')
        
        # 7. Number of slashes
        features['num_slashes'] = url.count('/')
        
        # 8. Number of question marks
        features['num_question_marks'] = url.count('?')
        
        # 9. Number of equal signs
        features['num_equal'] = url.count('=')
        
        # 10. Number of at symbols (@)
        features['num_at'] = url.count('@')
        
        # === PROTOCOL & SECURITY FEATURES ===
        
        # 11. Has HTTPS
        features['has_https'] = 1 if url.startswith('https://') else 0
        
        # 12. Has IP address instead of domain
        features['has_ip_address'] = self._has_ip_address(domain)
        
        # === SUBDOMAIN FEATURES ===
        
        # 13. Number of subdomains
        features['num_subdomains'] = self._count_subdomains(domain)
        
        # === LEXICAL FEATURES ===
        
        # 14. Number of digits in URL
        features['num_digits'] = sum(c.isdigit() for c in url)
        
        # 15. Suspicious keyword count
        features['suspicious_keyword_count'] = self._count_suspicious_keywords(url.lower())
        
        # 16. URL entropy (randomness measure)
        features['url_entropy'] = self._calculate_entropy(url)
        
        # === DOMAIN AGE FEATURE ===
        
        # 17. Domain age (in days) - critical feature
        features['domain_age_days'] = domain_age_days if domain_age_days is not None else -1
        
        # === DERIVED FEATURES ===
        
        # 18. Has suspicious TLD
        features['has_suspicious_tld'] = self._has_suspicious_tld(domain)
        
        # 19. Has suspicious port
        features['has_suspicious_port'] = 1 if re.search(r':\d+', domain) else 0
        
        # 20. Ratio of digits to characters
        total_chars = len(url)
        features['digit_ratio'] = features['num_digits'] / total_chars if total_chars > 0 else 0
        
        return features
    
    def _has_ip_address(self, domain):
        """Check if domain is an IP address"""
        ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        return 1 if re.search(ip_pattern, domain) else 0
    
    def _count_subdomains(self, domain):
        """Count number of subdomains"""
        if not domain:
            return 0
        parts = domain.split('.')
        # Subtract 2 for domain.tld, rest are subdomains
        return max(0, len(parts) - 2)
    
    def _count_suspicious_keywords(self, url):
        """Count suspicious keywords in URL"""
        count = 0
        for keyword in self.suspicious_keywords:
            if keyword in url:
                count += 1
        return count
    
    def _calculate_entropy(self, string):
        """
        Calculate Shannon entropy of string
        Higher entropy = more random/suspicious
        """
        if not string:
            return 0
        
        # Count character frequencies
        counter = Counter(string)
        length = len(string)
        
        # Calculate entropy
        entropy = 0
        for count in counter.values():
            probability = count / length
            entropy -= probability * math.log2(probability)
        
        return round(entropy, 4)
    
    def _has_suspicious_tld(self, domain):
        """Check for suspicious top-level domains"""
        suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', '.loan']
        return 1 if any(domain.endswith(tld) for tld in suspicious_tlds) else 0
    
    def features_to_vector(self, features):
        """
        Convert feature dictionary to vector for ML model
        Returns features in consistent order
        """
        feature_order = [
            'url_length', 'domain_length', 'path_length', 'num_dots',
            'num_hyphens', 'num_underscores', 'num_slashes', 'num_question_marks',
            'num_equal', 'num_at', 'has_https', 'has_ip_address',
            'num_subdomains', 'num_digits', 'suspicious_keyword_count',
            'url_entropy', 'domain_age_days', 'has_suspicious_tld',
            'has_suspicious_port', 'digit_ratio'
        ]
        
        return [features.get(f, 0) for f in feature_order]
