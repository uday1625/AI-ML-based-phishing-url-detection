from typing import Dict, Any, Tuple

def calculate_risk_score(confidence: float, prediction: str, features: Dict[str, Any]) -> Tuple[float, str]:
    """
    Calculates a 0-100 risk score and a risk level based on ML confidence and heuristic flags.
    Clearly distinguishes ML confidence from heuristic risk scoring.
    """
    base_score = 0.0
    
    # Base score derived from ML prediction and confidence
    if prediction == "Phishing/Malicious":
        base_score = 70.0 + (confidence * 30.0)  # Range: 70 to 100
    elif prediction == "Suspicious":
        base_score = 40.0 + (confidence * 20.0)  # Range: 40 to 60
    else:  # Legitimate
        base_score = 30.0 - (confidence * 30.0)  # Range: 0 to 30
        
    # Heuristic adjustments (additive risk)
    if features.get("has_ip", 0) == 1: base_score += 10
    if features.get("has_at", 0) == 1: base_score += 15
    if features.get("is_https", 0) == 0: base_score += 10
    if features.get("excessive_subdomains", 0) == 1: base_score += 10
    if features.get("has_punycode", 0) == 1: base_score += 15
    
    # Clamp score between 0 and 100
    risk_score = max(0.0, min(100.0, base_score))
    
    # Determine risk level
    if risk_score <= 30:
        risk_level = "Low"
    elif risk_score <= 60:
        risk_level = "Medium"
    elif risk_score <= 80:
        risk_level = "High"
    else:
        risk_level = "Critical"
        
    return round(risk_score, 2), risk_level