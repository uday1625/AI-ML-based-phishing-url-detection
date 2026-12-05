from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any, Optional
from datetime import datetime

class URLRequest(BaseModel):
    url: str = Field(..., description="The URL to analyze", min_length=5)

class AnalysisResponse(BaseModel):
    url: str
    prediction: str  # Legitimate, Suspicious, Phishing/Malicious
    risk_score: float
    confidence: float
    risk_level: str  # Low, Medium, High, Critical
    features: Dict[str, Any]
    reasons: List[str]

class ScanHistoryResponse(BaseModel):
    id: int
    url: str
    prediction: str
    risk_score: float
    confidence: float
    risk_level: str
    scan_time: datetime
    reasons: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)  # Allows SQLAlchemy ORM to Pydantic conversion

class StatisticsResponse(BaseModel):
    total_scans: int
    safe_urls: int
    suspicious_urls: int
    malicious_urls: int
    average_risk_score: float

class ModelInfoResponse(BaseModel):
    model_name: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: Optional[float] = None
    confusion_matrix: List[List[int]]
    
    # Suppress Pydantic V2 warning for 'model_' prefix
    model_config = ConfigDict(protected_namespaces=())