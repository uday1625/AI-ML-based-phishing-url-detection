from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import json

from app.api.schemas import URLRequest, AnalysisResponse, ScanHistoryResponse, StatisticsResponse, ModelInfoResponse
from app.database.database import get_db
from app.database.models import ScanHistory
from app.services.url_analyzer import analyze_url
from app.ml.model_loader import model_loader

router = APIRouter()

@router.get("/")
def read_root():
    return {"message": "SIH25159 Phishing URL Detection API is running", "status": "healthy"}

@router.get("/health")
def health_check():
    return {"status": "healthy"}

@router.post("/api/v1/analyze", response_model=AnalysisResponse)
def analyze_url_endpoint(request: URLRequest, db: Session = Depends(get_db)):
    try:
        # FIX: Use '_' instead of 'status' to avoid shadowing the fastapi.status module
        result, _ = analyze_url(request.url)
        
        # 2. Save to local SQLite database
        db_record = ScanHistory(
            url=result["url"],
            prediction=result["prediction"],
            risk_score=result["risk_score"],
            confidence=result["confidence"],
            risk_level=result["risk_level"],
            reasons=json.dumps(result["reasons"])
        )
        db.add(db_record)
        db.commit()
        db.refresh(db_record)
        
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Analysis failed: {str(e)}")

@router.get("/api/v1/history", response_model=List[ScanHistoryResponse])
def get_history(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return db.query(ScanHistory).order_by(ScanHistory.scan_time.desc()).offset(skip).limit(limit).all()

@router.delete("/api/v1/history", status_code=status.HTTP_204_NO_CONTENT)
def clear_history(db: Session = Depends(get_db)):
    db.query(ScanHistory).delete()
    db.commit()
    return None

@router.get("/api/v1/statistics", response_model=StatisticsResponse)
def get_statistics(db: Session = Depends(get_db)):
    total = db.query(ScanHistory).count()
    if total == 0:
        return StatisticsResponse(total_scans=0, safe_urls=0, suspicious_urls=0, malicious_urls=0, average_risk_score=0.0)
    
    safe = db.query(ScanHistory).filter(ScanHistory.prediction == "Legitimate").count()
    suspicious = db.query(ScanHistory).filter(ScanHistory.prediction == "Suspicious").count()
    malicious = db.query(ScanHistory).filter(ScanHistory.prediction == "Phishing/Malicious").count()
    
    avg_risk = db.query(ScanHistory).with_entities(func.avg(ScanHistory.risk_score)).scalar() or 0.0
    
    return StatisticsResponse(
        total_scans=total,
        safe_urls=safe,
        suspicious_urls=suspicious,
        malicious_urls=malicious,
        average_risk_score=round(float(avg_risk), 2)
    )

@router.get("/api/v1/model-info", response_model=ModelInfoResponse)
def get_model_info():
    if not model_loader.is_loaded:
        model_loader.load()
        
    if not model_loader.metrics:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="Model metrics not found. Please run 'python train_model.py' first."
        )
        
    return ModelInfoResponse(
        model_name="Random Forest Classifier",
        accuracy=model_loader.metrics.get("accuracy", 0.0),
        precision=model_loader.metrics.get("precision", 0.0),
        recall=model_loader.metrics.get("recall", 0.0),
        f1_score=model_loader.metrics.get("f1_score", 0.0),
        roc_auc=model_loader.metrics.get("roc_auc", 0.0),
        confusion_matrix=model_loader.metrics.get("confusion_matrix", [[0, 0], [0, 0]])
    )