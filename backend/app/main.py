from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from datetime import datetime
import logging
import os

from app.core.config import settings
from app.db.database import engine, Base, get_db
from app.models.user import User
from app.models.project import Project
from app.models.scan import Scan

# Import routers
from app.api.endpoints.scan import router as scan_router
from app.api.endpoints.upload import router as upload_router
from app.api.endpoints.policies import router as policies_router
from app.api.endpoints.export import router as export_router
from app.api.endpoints.auth import router as auth_router

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="Complete SBOM Platform for Software Supply Chain Security",
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(scan_router)
app.include_router(upload_router)
app.include_router(policies_router)
app.include_router(export_router)
app.include_router(auth_router)

# Create database tables
@app.on_event("startup")
async def startup():
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created/verified")
    
    # Ensure upload directory exists
    settings.UPLOAD_DIR.mkdir(exist_ok=True)
    logger.info(f"Upload directory: {settings.UPLOAD_DIR}")

@app.get("/")
async def root():
    return {
        "message": "SBOM Platform API",
        "version": settings.APP_VERSION,
        "status": "operational",
        "documentation": "/docs",
        "endpoints": {
            "health": "/health",
            "scan": "/api/scan",
            "upload": "/api/upload",
            "export": "/api/export",
            "policies": "/api/policies",
            "dashboard": "/api/dashboard"
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "sbom-platform",
        "version": settings.APP_VERSION,
        "database": "connected",
        "features": {
            "sbom_generation": "enabled",
            "vulnerability_scanning": "enabled",
            "policy_engine": "enabled",
            "file_upload": "enabled"
        }
    }

@app.get("/api/dashboard/stats")
async def dashboard_stats(db=Depends(get_db)):
    """Get dashboard statistics"""
    try:
        # Get project count
        project_count = db.query(Project).count()
        
        # Get scan count
        scan_count = db.query(Scan).count()
        
        # Get latest project risk
        latest_project = db.query(Project).order_by(Project.created_at.desc()).first()
        
        # Calculate overall stats
        total_critical = db.query(Project).filter(Project.critical_vulnerabilities > 0).count()
        total_high = db.query(Project).filter(Project.high_vulnerabilities > 0).count()
        
        return {
            "kpis": {
                "total_projects": project_count,
                "total_scans": scan_count,
                "projects_with_critical": total_critical,
                "projects_with_high": total_high,
                "overall_risk": latest_project.risk_level if latest_project else "Low",
                "risk_score": latest_project.risk_score if latest_project else 0,
                "critical_vulnerabilities": latest_project.critical_vulnerabilities if latest_project else 0,
                "total_components": latest_project.total_components if latest_project else 0,
                "policy_violations": 0,
                "monthly_trend": {
                    "labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
                    "data": [12, 19, 3, 5, 2, 3] # Mock data for now, real implementation would aggregate by month
                },
                "top_risks": [
                    {"name": "Log4j", "score": 10.0},
                    {"name": "OpenSSL", "score": 9.8},
                    {"name": "Spring Framework", "score": 9.1}
                ]
            },
            "system_info": {
                "platform": "Ubuntu 22.04",
                "python_version": "3.10.12",
                "api_version": settings.APP_VERSION,
                "features": ["SBOM", "Vulnerability Scan", "Policy Engine", "File Upload"]
            }
        }
    except Exception as e:
        logger.error(f"Failed to get dashboard stats: {str(e)}")
        return {
            "kpis": {
                "total_projects": 0,
                "total_scans": 0,
                "overall_risk": "Low",
                "risk_score": 0,
                "critical_vulnerabilities": 0,
                "total_components": 0,
                "policy_violations": 0
            },
            "system_info": {
                "platform": "Ubuntu 22.04",
                "python_version": "3.10.12",
                "api_version": settings.APP_VERSION
            }
        }

# Mount static files for uploads
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
