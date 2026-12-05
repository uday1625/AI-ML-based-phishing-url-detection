"""
Model Training Script for SIH25159 Phishing URL Detection

This script trains multiple ML models on the phishing URL dataset and selects
the best model based on F1-score. The trained model is saved for real-time inference.

Usage:
    python train_model.py
"""

import sys
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

import pandas as pd
import numpy as np
import joblib
import json
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)
import logging

from app.ml.preprocessing import load_and_preprocess_dataset, save_processed_data
from app.config import MODELS_DIR, DATASETS_DIR

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def train_models(X_train, y_train, X_test, y_test):
    """
    Trains multiple models and returns their performance metrics.
    """
    models = {
        'Logistic Regression': LogisticRegression(
            max_iter=1000,
            class_weight='balanced',
            random_state=42
        ),
        'Decision Tree': DecisionTreeClassifier(
            max_depth=20,
            class_weight='balanced',
            random_state=42
        ),
        'Random Forest': RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            class_weight='balanced',
            random_state=42,
            n_jobs=-1  # Use all CPU cores
        )
    }
    
    results = {}
    
    for name, model in models.items():
        logger.info(f"\n{'='*60}")
        logger.info(f"Training {name}...")
        logger.info(f"{'='*60}")
        
        # Train model
        model.fit(X_train, y_train)
        
        # Predictions
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else None
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, zero_division=0)
        recall = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        roc_auc = roc_auc_score(y_test, y_prob) if y_prob is not None else 0.0
        conf_matrix = confusion_matrix(y_test, y_pred).tolist()
        
        # Cross-validation
        cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='f1')
        cv_mean = cv_scores.mean()
        cv_std = cv_scores.std()
        
        results[name] = {
            'model': model,
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'roc_auc': roc_auc,
            'confusion_matrix': conf_matrix,
            'cv_mean': cv_mean,
            'cv_std': cv_std
        }
        
        logger.info(f"\n{name} Results:")
        logger.info(f"  Accuracy:  {accuracy:.4f}")
        logger.info(f"  Precision: {precision:.4f}")
        logger.info(f"  Recall:    {recall:.4f}")
        logger.info(f"  F1-Score:  {f1:.4f}")
        logger.info(f"  ROC-AUC:   {roc_auc:.4f}")
        logger.info(f"  CV F1-Score: {cv_mean:.4f} (+/- {cv_std:.4f})")
        logger.info(f"\nConfusion Matrix:")
        logger.info(f"  {conf_matrix}")
        logger.info(f"\nClassification Report:")
        logger.info(f"\n{classification_report(y_test, y_pred, target_names=['Legitimate', 'Malicious'])}")
    
    return results

def select_best_model(results):
    """
    Selects the best model based on F1-score.
    """
    best_model_name = None
    best_f1_score = -1
    
    for name, metrics in results.items():
        if metrics['f1_score'] > best_f1_score:
            best_f1_score = metrics['f1_score']
            best_model_name = name
    
    logger.info(f"\n{'='*60}")
    logger.info(f"Best Model Selected: {best_model_name}")
    logger.info(f"F1-Score: {best_f1_score:.4f}")
    logger.info(f"{'='*60}")
    
    return best_model_name, results[best_model_name]

def save_model(model, feature_names, metrics, model_name):
    """
    Saves the trained model, feature names, and metrics to disk.
    """
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Save model
    model_path = MODELS_DIR / "phishing_model.pkl"
    joblib.dump(model, model_path)
    logger.info(f"Model saved to: {model_path}")
    
    # Save feature names
    feature_names_path = MODELS_DIR / "feature_names.json"
    with open(feature_names_path, 'w') as f:
        json.dump(feature_names, f, indent=2)
    logger.info(f"Feature names saved to: {feature_names_path}")
    
    # Save metrics
    metrics_path = MODELS_DIR / "model_metrics.json"
    metrics_to_save = {
        'model_name': model_name,
        'accuracy': metrics['accuracy'],
        'precision': metrics['precision'],
        'recall': metrics['recall'],
        'f1_score': metrics['f1_score'],
        'roc_auc': metrics['roc_auc'],
        'confusion_matrix': metrics['confusion_matrix'],
        'cv_mean': metrics['cv_mean'],
        'cv_std': metrics['cv_std']
    }
    
    with open(metrics_path, 'w') as f:
        json.dump(metrics_to_save, f, indent=2)
    logger.info(f"Metrics saved to: {metrics_path}")

def main():
    """
    Main training pipeline.
    """
    logger.info("="*60)
    logger.info("SIH25159 Phishing URL Detection - Model Training")
    logger.info("="*60)
    
    # 1. Load and preprocess dataset
    logger.info("\nStep 1: Loading and preprocessing dataset...")
    X, y = load_and_preprocess_dataset()
    
    # 2. Save processed data for debugging
    logger.info("\nStep 2: Saving processed data...")
    save_processed_data(X, y)
    
    # 3. Split data into train/test sets
    logger.info("\nStep 3: Splitting data into train/test sets...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        stratify=y  # Maintain class distribution
    )
    
    logger.info(f"Training set size: {len(X_train)}")
    logger.info(f"Test set size: {len(X_test)}")
    logger.info(f"Training label distribution:\n{y_train.value_counts()}")
    logger.info(f"Test label distribution:\n{y_test.value_counts()}")
    
    # 4. Scale features (optional for tree-based models, but needed for Logistic Regression)
    logger.info("\nStep 4: Scaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # 5. Train multiple models
    logger.info("\nStep 5: Training models...")
    results = train_models(X_train_scaled, y_train, X_test_scaled, y_test)
    
    # 6. Select best model
    logger.info("\nStep 6: Selecting best model...")
    best_model_name, best_metrics = select_best_model(results)
    best_model = best_metrics['model']
    
    # 7. Save model and metrics
    logger.info("\nStep 7: Saving model and metrics...")
    save_model(best_model, X.columns.tolist(), best_metrics, best_model_name)
    
    # 8. Feature importance (for Random Forest)
    if best_model_name == 'Random Forest':
        logger.info("\nStep 8: Top 10 most important features:")
        feature_importance = pd.DataFrame({
            'feature': X.columns,
            'importance': best_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        logger.info(f"\n{feature_importance.head(10).to_string(index=False)}")
    
    logger.info("\n" + "="*60)
    logger.info("Training complete!")
    logger.info("="*60)
    logger.info("\nNext steps:")
    logger.info("1. Start the backend server: uvicorn app.main:app --reload")
    logger.info("2. Access API docs: http://localhost:8000/docs")
    logger.info("3. Test the API with a URL")

if __name__ == "__main__":
    main()