from typing import Dict, Any, Tuple
import re
from app.ml.feature_extractor import extract_features
from app.ml.predictor import predict_url
from app.services.explanation import generate_explanations
from app.services.risk_engine import calculate_risk_score

def is_valid_url(url: str) -> bool:
    """Basic regex validation to prevent malformed input from reaching the ML model."""
    regex = re.compile(
        r'^(?:http|ftp)s?://' 
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|' 
        r'localhost|' 
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})' 
        r'(?::\d+)?' 
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return re.match(regex, url) is not None

def analyze_url(url: str) -> Tuple[Dict[str, Any], str]:
    """Orchestrates the entire analysis pipeline: Validation -> Extraction -> Prediction -> Risk -> Explanation."""
    if not is_valid_url(url):
        raise ValueError("Invalid or malformed URL provided.")
    
    # 1. Extract Features
    features = extract_features(url)
    
    # 2. Predict using ML Model
    prediction, confidence = predict_url(features)
    
    # 3. Calculate Heuristic Risk Score
    risk_score, risk_level = calculate_risk_score(confidence, prediction, features)
    
    # 4. Generate Human-Readable Explanations
    reasons = generate_explanations(features, prediction, confidence)
    
    result = {
        "url": url,
        "prediction": prediction,
        "risk_score": risk_score,
        "confidence": round(confidence, 4),
        "risk_level": risk_level,
        "features": features,
        "reasons": reasons
    }
    
    return result, "Success"