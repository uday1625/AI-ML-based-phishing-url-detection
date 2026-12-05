from typing import Dict, Any, List

def generate_explanations(features: Dict[str, Any], prediction: str, confidence: float) -> List[str]:
    """
    Generates human-readable, rule-based explanations for the prediction.
    No LLM API is used; this is purely deterministic based on extracted features.
    """
    reasons = []
    
    if features.get("has_ip", 0) == 1:
        reasons.append("URL contains an IP address instead of a normal domain name.")
    if features.get("has_at", 0) == 1:
        reasons.append("URL contains an '@' symbol, often used to deceive users about the true domain.")
    if features.get("is_https", 0) == 0:
        reasons.append("URL does not use HTTPS, making data transmission insecure.")
    if features.get("has_sus_tld", 0) == 1:
        reasons.append("URL uses a suspicious or frequently abused Top-Level Domain (TLD).")
    if features.get("has_punycode", 0) == 1:
        reasons.append("URL contains Punycode encoding, often used in homograph attacks.")
    if features.get("has_hex", 0) == 1:
        reasons.append("URL contains hexadecimal encoding, which can be used to obfuscate malicious paths.")
    if features.get("excessive_subdomains", 0) == 1:
        reasons.append("URL has an unusually high number of subdomains, a common phishing tactic.")
    if features.get("has_login_kw", 0) == 1 or features.get("has_verify_kw", 0) == 1:
        reasons.append("URL contains login, verify, or account-related keywords, often used in credential harvesting.")
    if features.get("hostname_length", 0) > 50:
        reasons.append("Hostname is unusually long, which can be a sign of a generated or malicious domain.")
    if features.get("num_dots", 0) > 5:
        reasons.append("URL contains an excessive number of dots, which is atypical for legitimate sites.")
    if features.get("has_brand_kw", 0) == 1 and features.get("has_sus_tld", 0) == 1:
        reasons.append("URL mimics a well-known brand but uses a suspicious domain extension.")
        
    # Add confidence-based context
    if prediction == "Phishing/Malicious" and confidence < 0.7:
        reasons.append("Note: The model is moderately confident. Manual verification is recommended.")
    elif prediction == "Legitimate" and confidence < 0.7:
        reasons.append("Note: The model is moderately confident. While likely safe, exercise normal caution.")
        
    if not reasons:
        reasons.append("No specific suspicious indicators were detected based on standard URL patterns.")
        
    return reasons