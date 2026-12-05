import joblib
import json
from pathlib import Path
from app.config import MODEL_PATH, FEATURE_NAMES_PATH, METRICS_PATH
import logging

logger = logging.getLogger(__name__)

class ModelLoader:
    """Singleton class to load and hold the ML model in memory."""
    def __init__(self):
        self.model = None
        self.feature_names = []
        self.metrics = {}
        self.is_loaded = False

    def load(self):
        if self.is_loaded:
            return
        
        try:
            if not MODEL_PATH.exists():
                logger.warning("Model file not found. Please run 'python train_model.py' first.")
                self.is_loaded = True # Prevent repeated warnings, but model remains None
                return

            self.model = joblib.load(MODEL_PATH)
            
            with open(FEATURE_NAMES_PATH, 'r') as f:
                self.feature_names = json.load(f)
                
            with open(METRICS_PATH, 'r') as f:
                self.metrics = json.load(f)
                
            self.is_loaded = True
            logger.info("ML Model and metrics loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load ML model: {e}")
            raise

# Global singleton instance
model_loader = ModelLoader()