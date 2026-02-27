"""
WHOIS Domain Age Checker
Retrieves domain registration date and calculates age
Critical feature for detecting newly created phishing domains
"""

import socket
from datetime import datetime
from urllib.parse import urlparse


class WHOISChecker:
    """Checks domain age using WHOIS protocol"""
    
    def __init__(self):
        self.whois_servers = {
            'com': 'whois.verisign-grs.com',
            'net': 'whois.verisign-grs.com',
            'org': 'whois.pir.org',
            'info': 'whois.afilias.net',
            'biz': 'whois.biz',
            'us': 'whois.nic.us',
            'uk': 'whois.nic.uk',
            'ca': 'whois.cira.ca',
            'de': 'whois.denic.de',
            'fr': 'whois.afnic.fr',
            'au': 'whois.aunic.net',
            'in': 'whois.registry.in',
            'io': 'whois.nic.io',
            'co': 'whois.nic.co',
        }
    
    def get_domain_age(self, url):
        """
        Get domain age in days
        
        Args:
            url: Full URL string
            
        Returns:
            Integer: Domain age in days, or None if unable to determine
        """
        try:
            # Extract domain from URL
            parsed = urlparse(url)
            domain = parsed.netloc
            
            if not domain:
                return None
            
            # Remove port if present
            domain = domain.split(':')[0]
            
            # Remove www. prefix
            if domain.startswith('www.'):
                domain = domain[4:]
            
            # Get TLD
            tld = domain.split('.')[-1]
            
            # Get appropriate WHOIS server
            whois_server = self.whois_servers.get(tld, 'whois.iana.org')
            
            # Query WHOIS
            creation_date = self._query_whois(domain, whois_server)
            
            if creation_date:
                # Calculate age in days
                age = (datetime.now() - creation_date).days
                return max(0, age)  # Ensure non-negative
            
            return None
            
        except Exception as e:
            # If WHOIS fails, return None (will be handled by rule-based system)
            return None
    
    def _query_whois(self, domain, whois_server, port=43, timeout=5):
        """
        Query WHOIS server for domain information
        
        Args:
            domain: Domain name to query
            whois_server: WHOIS server address
            port: WHOIS port (default 43)
            timeout: Socket timeout in seconds
            
        Returns:
            datetime: Creation date or None
        """
        try:
            # Create socket connection
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(timeout)
                s.connect((whois_server, port))
                
                # Send query
                s.send(f"{domain}\r\n".encode())
                
                # Receive response
                response = b""
                while True:
                    data = s.recv(4096)
                    if not data:
                        break
                    response += data
                
                # Parse response
                response_text = response.decode('utf-8', errors='ignore')
                return self._parse_creation_date(response_text)
                
        except Exception as e:
            return None
    
    def _parse_creation_date(self, whois_text):
        """
        Parse creation date from WHOIS response
        
        Args:
            whois_text: Raw WHOIS response text
            
        Returns:
            datetime: Parsed creation date or None
        """
        # Common creation date field names
        date_patterns = [
            r'Creation Date:\s*(.+)',
            r'Created Date:\s*(.+)',
            r'Created On:\s*(.+)',
            r'Domain Registration Date:\s*(.+)',
            r'created:\s*(.+)',
            r'Created:\s*(.+)',
            r'Registration Time:\s*(.+)',
        ]
        
        import re
        
        for pattern in date_patterns:
            match = re.search(pattern, whois_text, re.IGNORECASE)
            if match:
                date_str = match.group(1).strip()
                
                # Try to parse date
                parsed_date = self._try_parse_date(date_str)
                if parsed_date:
                    return parsed_date
        
        return None
    
    def _try_parse_date(self, date_str):
        """
        Try multiple date formats to parse creation date
        
        Args:
            date_str: Date string from WHOIS
            
        Returns:
            datetime: Parsed date or None
        """
        # Common date formats
        formats = [
            '%Y-%m-%dT%H:%M:%SZ',      # ISO format
            '%Y-%m-%d %H:%M:%S',       # Standard format
            '%Y-%m-%d',                # Date only
            '%d-%b-%Y',                # Day-Month-Year
            '%d/%m/%Y',                # DD/MM/YYYY
            '%m/%d/%Y',                # MM/DD/YYYY
            '%Y.%m.%d',                # YYYY.MM.DD
            '%d.%m.%Y',                # DD.MM.YYYY
        ]
        
        # Clean the date string
        date_str = date_str.split('(')[0].strip()  # Remove timezone info in parentheses
        date_str = date_str.split('[')[0].strip()
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except:
                continue
        
        return None
    
    def get_domain_age_category(self, age_days):
        """
        Categorize domain age for risk assessment
        
        Args:
            age_days: Domain age in days
            
        Returns:
            String: Age category
        """
        if age_days is None:
            return "Unknown"
        elif age_days < 30:
            return "Very New (< 1 month)"
        elif age_days < 180:
            return "New (< 6 months)"
        elif age_days < 365:
            return "Recent (< 1 year)"
        elif age_days < 730:
            return "Moderate (1-2 years)"
        else:
            return "Established (> 2 years)"
