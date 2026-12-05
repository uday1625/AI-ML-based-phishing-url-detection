import re
import math
from urllib.parse import urlparse, parse_qs
from typing import Dict, Any

def extract_features(url: str) -> Dict[str, Any]:
    """
    Extracts 35 cybersecurity-related features from a URL string.
    This logic is strictly deterministic and identical for training and inference.
    """
    try:
        parsed = urlparse(url)
    except Exception:
        parsed = urlparse("http://invalid-url")
        
    hostname = parsed.hostname or ""
    path = parsed.path or ""
    query = parsed.query or ""
    
    # 1-4: Lengths
    url_len = len(url)
    hostname_len = len(hostname)
    path_len = len(path)
    query_len = len(query)
    
    # 5-14: Character Counts
    dots = url.count('.')
    hyphens = url.count('-')
    underscores = url.count('_')
    slashes = url.count('/')
    q_marks = url.count('?')
    equals = url.count('=')
    ampersands = url.count('&')
    percents = url.count('%')
    digits = sum(c.isdigit() for c in url)
    special_chars = sum(not c.isalnum() for c in url)
    
    # 15: Subdomains count
    subdomains = max(0, hostname.count('.'))
    
    # 16: IP address presence
    has_ip = 1 if re.search(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', hostname) else 0
    
    # 17: @ symbol presence
    has_at = 1 if '@' in url else 0
    
    # 18: Suspicious keywords
    suspicious_kw = ['login', 'signin', 'verify', 'update', 'account', 'secure', 'banking', 'confirm']
    has_suspicious = 1 if any(kw in url.lower() for kw in suspicious_kw) else 0
    
    # 19: HTTPS usage
    is_https = 1 if url.lower().startswith('https') else 0
    
    # 20: URL parameters count
    try:
        num_params = len(parse_qs(query))
    except Exception:
        num_params = 0
        
    # 21-22: Entropy calculation
    def entropy(s: str) -> float:
        if not s: return 0.0
        prob = [float(s.count(c)) / len(s) for c in set(s)]
        return -sum(p * math.log2(p) for p in prob if p > 0)
    
    hostname_entropy = entropy(hostname)
    url_entropy = entropy(url)
    
    # 23: Suspicious TLD indicator
    suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', '.zip', '.mov']
    has_sus_tld = 1 if any(hostname.lower().endswith(tld) for tld in suspicious_tlds) else 0
    
    # 24: Punycode indicator
    has_punycode = 1 if 'xn--' in url.lower() else 0
    
    # 25: Shortened URL indicator
    shorteners = ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'is.gd', 'short.link', 'ow.ly']
    is_shortened = 1 if any(s in hostname.lower() for s in shorteners) else 0
    
    # 26: Hexadecimal encoding indicator
    has_hex = 1 if re.search(r'%[0-9a-fA-F]{2}', url) else 0
    
    # 27: Excessive subdomain indicator
    excessive_subdomains = 1 if subdomains > 3 else 0
    
    # 28: Suspicious port indicator
    has_sus_port = 1 if re.search(r':(8080|8000|8001|21|22|23|25|3389)\b', url) else 0
    
    # 29: Domain length (without TLD)
    parts = hostname.split('.')
    domain_len = len(parts[0]) if len(parts) > 1 else len(hostname)
    
    # 30: Executable extension in path
    has_exec = 1 if re.search(r'\.(exe|zip|rar|bat|sh|js|php|scr)$', path.lower()) else 0
    
    # 31: Brand-like keywords in domain
    brands = ['paypal', 'amazon', 'microsoft', 'apple', 'netflix', 'google', 'facebook', 'meta', 'wellsfargo', 'chase']
    has_brand = 1 if any(b in hostname.lower() for b in brands) else 0
    
    # 32-35: Specific keyword categories
    has_login = 1 if any(kw in url.lower() for kw in ['login', 'signin', 'logon']) else 0
    has_account = 1 if any(kw in url.lower() for kw in ['account', 'profile', 'user']) else 0
    has_verify = 1 if any(kw in url.lower() for kw in ['verify', 'validate', 'confirm', 'update']) else 0
    has_payment = 1 if any(kw in url.lower() for kw in ['payment', 'billing', 'invoice', 'bank', 'card', 'crypto']) else 0
    
    return {
        'url_length': url_len, 'hostname_length': hostname_len, 'path_length': path_len, 'query_length': query_len,
        'num_dots': dots, 'num_hyphens': hyphens, 'num_underscores': underscores, 'num_slashes': slashes,
        'num_q_marks': q_marks, 'num_equals': equals, 'num_ampersands': ampersands, 'num_percents': percents,
        'num_digits': digits, 'num_special_chars': special_chars, 'num_subdomains': subdomains, 'has_ip': has_ip,
        'has_at': has_at, 'has_suspicious_kw': has_suspicious, 'is_https': is_https, 'num_params': num_params,
        'hostname_entropy': hostname_entropy, 'url_entropy': url_entropy, 'has_sus_tld': has_sus_tld,
        'has_punycode': has_punycode, 'is_shortened': is_shortened, 'has_hex': has_hex,
        'excessive_subdomains': excessive_subdomains, 'has_sus_port': has_sus_port, 'domain_length': domain_len,
        'has_exec_ext': has_exec, 'has_brand_kw': has_brand, 'has_login_kw': has_login, 'has_account_kw': has_account,
        'has_verify_kw': has_verify, 'has_payment_kw': has_payment
    }