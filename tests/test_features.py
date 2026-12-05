"""
Test suite for URL Feature Extraction.
Verifies that the extract_features function correctly identifies 
security indicators in both legitimate and malicious URLs.
"""
import pytest
from app.ml.feature_extractor import extract_features

def test_extract_features_returns_35_features():
    """Test that exactly 35 features are extracted for any valid URL."""
    url = "https://www.google.com/search?q=pytest"
    features = extract_features(url)
    assert len(features) == 35, "Feature extractor must return exactly 35 features."

def test_legitimate_url_features():
    """Test feature values for a standard legitimate URL."""
    url = "https://www.github.com"
    features = extract_features(url)
    
    # Structural checks
    assert features['is_https'] == 1, "Legitimate site should use HTTPS."
    assert features['has_ip'] == 0, "Should not contain an IP address."
    assert features['has_at'] == 0, "Should not contain '@' symbol."
    assert features['has_sus_tld'] == 0, "Should not use a suspicious TLD."
    assert features['url_length'] > 0, "URL length should be greater than 0."

def test_malicious_url_features():
    """Test feature values for a known malicious/phishing URL pattern."""
    url = "http://192.168.1.1/login.php?user=admin"
    features = extract_features(url)
    
    # Security indicator checks
    assert features['is_https'] == 0, "Malicious URL often lacks HTTPS."
    assert features['has_ip'] == 1, "Should detect IP address in hostname."
    assert features['has_login_kw'] == 1, "Should detect login keywords."
    assert features['num_params'] >= 1, "Should detect URL parameters."

def test_suspicious_tld_detection():
    """Test detection of frequently abused Top-Level Domains."""
    url = "http://free-money.xyz/claim"
    features = extract_features(url)
    assert features['has_sus_tld'] == 1, "Should flag .xyz as a suspicious TLD."

def test_punycode_detection():
    """Test detection of Punycode encoding (homograph attacks)."""
    url = "https://xn--80ak6aa92e.com/"
    features = extract_features(url)
    assert features['has_punycode'] == 1, "Should detect 'xn--' punycode encoding."