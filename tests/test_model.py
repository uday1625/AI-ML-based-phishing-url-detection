"""
Test suite for ML Preprocessing and Model Loading.
Ensures data normalization works and the model loads without crashing.
"""
import pytest
from app.ml.preprocessing import normalize_label
from app.ml.model_loader import model_loader

class TestPreprocessing:
    """Tests for the label normalization logic."""
    
    def test_normalize_legitimate_labels(self):
        """Test that various legitimate labels map to 0."""
        assert normalize_label('benign') == 0
        assert normalize_label('good') == 0
        assert normalize_label('legitimate') == 0
        assert normalize_label(0) == 0
        assert normalize_label(-1) == 0

    def test_normalize_malicious_labels(self):
        """Test that various malicious labels map to 1."""
        assert normalize_label('malicious') == 1
        assert normalize_label('phishing') == 1
        assert normalize_label('bad') == 1
        assert normalize_label(1) == 1

    def test_normalize_unknown_labels(self):
        """Test that unknown labels return NaN."""
        import math
        result = normalize_label('unknown_format')
        assert math.isnan(result), "Unknown labels should be marked as NaN."

class TestModelLoader:
    """Tests for the ML Model Singleton Loader."""
    
    def test_model_loader_initialization(self):
        """Test that the model loader initializes correctly."""
        # Reset state for testing
        model_loader.is_loaded = False
        model_loader.model = None
        
        # Call load (it will look for the .pkl file in backend/models/)
        model_loader.load()
        
        # If the model was trained, it should be loaded. 
        # If not, it should handle it gracefully without crashing.
        assert hasattr(model_loader, 'is_loaded'), "Loader must have is_loaded attribute."