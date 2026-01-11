from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    target_type = Column(String(50))  # docker, git, file
    target = Column(String(500))  # image name, git url, file path
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by = Column(Integer, ForeignKey("users.id"))
    
    # Risk metrics
    risk_score = Column(Float, default=0.0)
    risk_level = Column(String(20), default="Low")  # Low, Medium, High, Critical
    total_vulnerabilities = Column(Integer, default=0)
    critical_vulnerabilities = Column(Integer, default=0)
    high_vulnerabilities = Column(Integer, default=0)
    medium_vulnerabilities = Column(Integer, default=0)
    low_vulnerabilities = Column(Integer, default=0)
    
    # Components
    total_components = Column(Integer, default=0)
    problematic_licenses = Column(Integer, default=0)
    
    # Business impact
    financial_impact = Column(Float, default=0.0)
    reputation_impact = Column(Float, default=0.0)
    
    # Relationships
    scans = relationship("Scan", back_populates="project", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Project(id={self.id}, name='{self.name}', risk={self.risk_level})>"
