import pandas as pd
import numpy as np
from typing import Tuple
from app.ml.feature_extractor import extract_features
from app.config import DATASETS_DIR
import logging

logger = logging.getLogger(__name__)

def load_and_preprocess_dataset(dataset_path: str = None) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Loads the dataset, cleans URLs, normalizes labels, and extracts features.
    
    Args:
        dataset_path: Path to the CSV file. If None, uses default path.
    
    Returns:
        Tuple of (features DataFrame, labels Series)
    """
    if dataset_path is None:
        dataset_path = DATASETS_DIR / "raw" / "PhiUSIIL_cleaned.csv"
    
    logger.info(f"Loading dataset from: {dataset_path}")
    
    # Load dataset
    df = pd.read_csv(dataset_path, low_memory=False)
    
    # Detect URL and label columns
    url_col = None
    label_col = None
    
    for col in df.columns:
        if col.lower() in ['url', 'link', 'website']:
            url_col = col
        if col.lower() in ['label', 'target', 'class', 'type']:
            label_col = col
    
    if url_col is None:
        # Assume first column is URL
        url_col = df.columns[0]
        logger.warning(f"URL column not detected. Using first column: {url_col}")
    
    if label_col is None:
        # Assume last column is label
        label_col = df.columns[-1]
        logger.warning(f"Label column not detected. Using last column: {label_col}")
    
    logger.info(f"Detected URL column: {url_col}, Label column: {label_col}")
    
    # Extract only URL and label columns
    df = df[[url_col, label_col]].copy()
    
    # Remove duplicates
    initial_count = len(df)
    df = df.drop_duplicates(subset=[url_col])
    logger.info(f"Removed {initial_count - len(df)} duplicate URLs")
    
    # Handle missing values
    df = df.dropna(subset=[url_col, label_col])
    logger.info(f"Removed {initial_count - len(df)} rows with missing values")
    
    # Normalize labels to 0 (Legitimate) and 1 (Malicious)
    df[label_col] = df[label_col].apply(normalize_label)
    
    # Remove any rows with invalid labels (NaN after normalization)
    df = df.dropna(subset=[label_col])
    df[label_col] = df[label_col].astype(int)
    
    logger.info(f"Final dataset size: {len(df)} URLs")
    logger.info(f"Label distribution:\n{df[label_col].value_counts()}")
    
    # Extract features from URLs
    logger.info("Extracting features from URLs...")
    features_list = []
    
    for idx, url in enumerate(df[url_col]):
        try:
            features = extract_features(str(url))
            features_list.append(features)
        except Exception as e:
            logger.error(f"Error extracting features for URL: {url}. Error: {e}")
            # Add default features with all zeros
            features_list.append({k: 0 for k in extract_features("http://example.com").keys()})
        
        # Progress indicator
        if (idx + 1) % 10000 == 0:
            logger.info(f"Processed {idx + 1}/{len(df)} URLs")
    
    # Convert to DataFrame
    X = pd.DataFrame(features_list)
    y = df[label_col]
    
    logger.info(f"Feature extraction complete. Shape: {X.shape}")
    
    return X, y

def normalize_label(label) -> int:
    """
    Normalizes various label formats to 0 (Legitimate) or 1 (Malicious).
    
    Supported formats:
    - 0, -1, 'benign', 'good', 'legitimate', 'safe' -> 0
    - 1, 'malicious', 'phishing', 'bad', 'dangerous' -> 1
    """
    if pd.isna(label):
        return np.nan
    
    label_str = str(label).lower().strip()
    
    # Legitimate labels
    if label_str in ['0', '-1', 'benign', 'good', 'legitimate', 'safe', 'normal']:
        return 0
    
    # Malicious labels
    if label_str in ['1', 'malicious', 'phishing', 'bad', 'dangerous', 'attack']:
        return 1
    
    # Try to convert to integer
    try:
        label_int = int(label)
        if label_int == 0 or label_int == -1:
            return 0
        elif label_int == 1:
            return 1
    except (ValueError, TypeError):
        pass
    
    logger.warning(f"Unknown label format: {label}. Marking as NaN.")
    return np.nan

def save_processed_data(X: pd.DataFrame, y: pd.Series, output_dir: str = None):
    """
    Saves processed features and labels to CSV files for debugging/analysis.
    """
    if output_dir is None:
        output_dir = DATASETS_DIR / "processed"
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    X_path = output_dir / "features.csv"
    y_path = output_dir / "labels.csv"
    
    X.to_csv(X_path, index=False)
    y.to_csv(y_path, index=False)
    
    logger.info(f"Saved processed features to: {X_path}")
    logger.info(f"Saved processed labels to: {y_path}")