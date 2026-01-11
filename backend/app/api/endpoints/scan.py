from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from fastapi.responses import JSONResponse
from typing import Optional, List
import tempfile
import os
import logging

from app.services.sbom_generator import SBOMGenerator
from app.services.vulnerability_scanner import VulnerabilityScanner
from app.services.risk_calculator import RiskCalculator
from app.db.database import get_db
from sqlalchemy.orm import Session
from app.models.scan import Scan
from app.models.project import Project

router = APIRouter(prefix="/api/scan", tags=["scan"])
logger = logging.getLogger(__name__)

sbom_gen = SBOMGenerator()
vuln_scanner = VulnerabilityScanner()
risk_calc = RiskCalculator()

@router.post("/")
async def scan_target(
    target: str = Form(...),
    target_type: str = Form("docker"),
    project_name: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Scan a target (Docker image, Git repo, or file)"""
    
    logger.info(f"Starting scan for {target} (type: {target_type})")
    
    try:
        # Generate SBOM
        sbom_data = sbom_gen.generate_sbom(target, target_type)
        
        if not sbom_data:
            raise HTTPException(status_code=500, detail="Failed to generate SBOM")
        
        # Scan for vulnerabilities
        vulnerabilities = vuln_scanner.scan_vulnerabilities(target)
        
        # Calculate risk
        risk_analysis = risk_calc.calculate_risk_score(vulnerabilities)
        
        # Extract component metrics
        sbom_metrics = sbom_gen.analyze_sbom(sbom_data)
        
        # Generate heatmap data
        heatmap_data = risk_calc.generate_heatmap_data(vulnerabilities)
        
        # Get top critical components
        top_components = risk_calc.get_top_critical_components(vulnerabilities)
        
        # Prepare response
        response = {
            "scan_summary": {
                "target": target,
                "target_type": target_type,
                "timestamp": risk_analysis['timestamp'],
                "status": "completed"
            },
            "sbom_metrics": sbom_metrics,
            "vulnerability_analysis": {
                "total_vulnerabilities": risk_analysis['vulnerability_count'],
                "by_severity": risk_analysis['by_severity'],
                "cvss_average": risk_analysis['cvss_avg']
            },
            "risk_analysis": {
                "overall_score": risk_analysis['overall_score'],
                "risk_level": risk_analysis['risk_level'],
                "risk_color": risk_analysis['risk_color']
            },
            "business_impact": risk_analysis['business_impact'],
            "heatmap_data": heatmap_data,
            "top_critical_components": top_components,
            "sample_vulnerabilities": vulnerabilities[:3] if vulnerabilities else [],
            "sample_components": sbom_data.get('components', [])[:5] if 'components' in sbom_data else []
        }
        
        # Save to database if project name provided
        if project_name:
            project = Project(
                name=project_name,
                target_type=target_type,
                target=target,
                risk_score=risk_analysis['overall_score'],
                risk_level=risk_analysis['risk_level'],
                total_vulnerabilities=risk_analysis['vulnerability_count'],
                critical_vulnerabilities=risk_analysis['by_severity'].get('Critical', 0),
                high_vulnerabilities=risk_analysis['by_severity'].get('High', 0),
                medium_vulnerabilities=risk_analysis['by_severity'].get('Medium', 0),
                low_vulnerabilities=risk_analysis['by_severity'].get('Low', 0),
                total_components=sbom_metrics['total_components'],
                financial_impact=risk_analysis['business_impact']['financial'],
                reputation_impact=risk_analysis['business_impact']['reputation']
            )
            db.add(project)
            db.commit()
            db.refresh(project)
            
            scan_record = Scan(
                project_id=project.id,
                status="completed",
                scan_type="full",
                sbom_data=sbom_data,
                vulnerability_data=vulnerabilities
            )
            db.add(scan_record)
            db.commit()
            
            response['project_id'] = project.id
            response['scan_id'] = scan_record.id
        
        return JSONResponse(content=response)
        
    except Exception as e:
        logger.error(f"Scan failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")

@router.get("/history")
async def get_scan_history(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get scan history"""
    scans = db.query(Scan).order_by(Scan.scan_date.desc()).limit(limit).all()
    
    return [
        {
            "id": scan.id,
            "project_id": scan.project_id,
            "scan_date": scan.scan_date.isoformat(),
            "status": scan.status,
            "project_name": scan.project.name if scan.project else "Unknown"
        }
        for scan in scans
    ]

@router.get("/{scan_id}")
async def get_scan_details(
    scan_id: int,
    db: Session = Depends(get_db)
):
    """Get detailed scan result by ID"""
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    # Re-calculate metrics for display if needed or return stored data
    # Assuming sbom_data and vulnerability_data are stored as JSON/Dict in DB model (SQLAlchemy JSON type)
    
    # To provide the same structure as the live scan:
    risk_calc = RiskCalculator()
    sbom_gen = SBOMGenerator()
    
    vulnerabilities = scan.vulnerability_data
    sbom_data = scan.sbom_data
    
    # Recalculate or use stored?
    # For speed, we will recalculate transient display data
    risk_analysis = risk_calc.calculate_risk_score(vulnerabilities)
    sbom_metrics = sbom_gen.analyze_sbom(sbom_data)
    heatmap_data = risk_calc.generate_heatmap_data(vulnerabilities)
    top_components = risk_calc.get_top_critical_components(vulnerabilities)
    
    return {
        "scan_summary": {
            "id": scan.id,
            "target": scan.project.target if scan.project else "Unknown",
            "target_type": scan.project.target_type if scan.project else "Unknown",
            "timestamp": scan.scan_date,
            "status": scan.status
        },
        "sbom_metrics": sbom_metrics,
        "vulnerability_analysis": {
            "total_vulnerabilities": risk_analysis['vulnerability_count'],
            "by_severity": risk_analysis['by_severity'],
            "cvss_average": risk_analysis['cvss_avg']
        },
        "risk_analysis": {
            "overall_score": risk_analysis['overall_score'],
            "risk_level": risk_analysis['risk_level'],
            "risk_color": risk_analysis['risk_color']
        },
        "business_impact": risk_analysis['business_impact'],
        "heatmap_data": heatmap_data,
        "top_critical_components": top_components,
        "vulnerabilities": vulnerabilities, # Full list
        "components": sbom_data.get('components', []) # Full list
    }
