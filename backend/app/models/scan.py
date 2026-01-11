from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base

class Scan(Base):
    __tablename__ = "scans"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    scan_date = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(20), default="pending")  # pending, running, completed, failed
    scan_type = Column(String(50))  # sbom, vulnerability, full
    
    # Results
    sbom_data = Column(JSON)  # Raw SBOM in CycloneDX format
    vulnerability_data = Column(JSON)  # Raw vulnerability scan results
    
    # Execution info
    duration_seconds = Column(Float)
    tools_used = Column(JSON)  # List of tools used
    
    # Relationships
    project = relationship("Project", back_populates="scans")
    
    def __repr__(self):
        return f"<Scan(id={self.id}, project_id={self.project_id}, status='{self.status}')>"
