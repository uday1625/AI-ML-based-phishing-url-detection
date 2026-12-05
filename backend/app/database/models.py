from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from app.database.database import Base

class ScanHistory(Base):
    """ORM Model for storing URL scan history locally."""
    __tablename__ = "scan_history"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, index=True, nullable=False)
    prediction = Column(String, nullable=False)  # Legitimate, Suspicious, Phishing/Malicious
    risk_score = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)  # Low, Medium, High, Critical
    scan_time = Column(DateTime(timezone=True), server_default=func.now())
    reasons = Column(Text, nullable=True)  # Stored as JSON string