import pandas as pd
from app.ml.model_loader import model_loader
from typing import Dict, Any, Tuple

def predict_url(features: Dict[str, Any]) -> Tuple[str, float]:
    """
    Predicts the URL class and returns the prediction label and confidence score.
    """
    if not model_loader.is_loaded:
        model_loader.load()
        
    if model_loader.model is None:
        # Graceful fallback if model is not yet trained (prevents API crash on first run)
        return "Suspicious", 0.5

    # Convert features to DataFrame with correct column order
    df = pd.DataFrame([features])
    
    # Ensure all expected features are present, fill missing with 0
    for col in model_loader.feature_names:
        if col not in df.columns:
            df[col] = 0
            
    df = df[model_loader.feature_names]
    
    # Predict probabilities and class
    prediction_prob = model_loader.model.predict_proba(df)[0]
    prediction_class = model_loader.model.predict(df)[0]
    
    # Class 1 is Malicious/Phishing, Class 0 is Legitimate
    confidence = float(prediction_prob[1]) if prediction_class == 1 else float(prediction_prob[0])
    
    # Determine human-readable label based on class and confidence
    if prediction_class == 1:
        prediction_label = "Phishing/Malicious" if confidence > 0.7 else "Suspicious"
    else:
        prediction_label = "Legitimate" if confidence > 0.7 else "Suspicious"
        
    return prediction_label, confidence