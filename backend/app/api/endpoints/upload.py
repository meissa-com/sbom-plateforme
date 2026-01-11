from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import tempfile
import shutil
import os
from pathlib import Path
import logging

from app.services.sbom_generator import SBOMGenerator
from app.services.vulnerability_scanner import VulnerabilityScanner
from app.services.risk_calculator import RiskCalculator

router = APIRouter(prefix="/api/upload", tags=["upload"])
logger = logging.getLogger(__name__)

sbom_gen = SBOMGenerator()
vuln_scanner = VulnerabilityScanner()
risk_calc = RiskCalculator()

@router.post("/directory")
async def upload_directory(files: list[UploadFile] = File(...)):
    """Upload and analyze a directory of files"""
    
    temp_dir = tempfile.mkdtemp(prefix="sbom_upload_")
    logger.info(f"Created temp directory: {temp_dir}")
    
    try:
        # Save uploaded files
        for file in files:
            file_path = Path(temp_dir) / file.filename
            
            # Create subdirectories if needed
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write file content
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
        
        # Analyze the directory
        sbom_data = sbom_gen.generate_sbom(temp_dir, "directory")
        
        if not sbom_data:
            raise HTTPException(status_code=500, detail="Failed to generate SBOM from uploaded files")
        
        # Scan for vulnerabilities
        vulnerabilities = vuln_scanner.scan_vulnerabilities(temp_dir)
        
        # Calculate risk
        risk_analysis = risk_calc.calculate_risk_score(vulnerabilities)
        
        # Extract component metrics
        sbom_metrics = sbom_gen.analyze_sbom(sbom_data)
        
        # Generate heatmap data
        heatmap_data = risk_calc.generate_heatmap_data(vulnerabilities)
        
        # Get top critical components
        top_components = risk_calc.get_top_critical_components(vulnerabilities)
        
        return {
            "scan_summary": {
                "target": f"Uploaded directory ({len(files)} files)",
                "target_type": "directory",
                "timestamp": risk_analysis['timestamp']
            },
            "sbom_metrics": sbom_metrics,
            "vulnerability_analysis": {
                "total_vulnerabilities": risk_analysis['vulnerability_count'],
                "by_severity": risk_analysis['by_severity']
            },
            "risk_analysis": {
                "overall_score": risk_analysis['overall_score'],
                "risk_level": risk_analysis['risk_level']
            },
            "heatmap_data": heatmap_data,
            "top_critical_components": top_components,
            "uploaded_files": [f.filename for f in files],
            "temp_directory": temp_dir
        }
        
    except Exception as e:
        logger.error(f"Directory upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
    
    finally:
        # Cleanup temp directory after some time or keep for debugging
        pass

@router.post("/file")
async def upload_single_file(file: UploadFile = File(...)):
    """Upload and analyze a single dependency file"""
    
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix)
    
    try:
        # Save uploaded file
        with open(temp_file.name, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Determine file type and analysis method
        file_ext = Path(file.filename).suffix.lower()
        
        if file_ext in ['.json', '.lock']:
            # Package.json, package-lock.json, etc.
            analysis_type = "npm"
        elif file_ext == '.txt':
            # requirements.txt
            analysis_type = "python"
        elif file_ext == '.xml':
            # pom.xml
            analysis_type = "maven"
        elif file_ext == '.mod':
            # go.mod
            analysis_type = "go"
        else:
            analysis_type = "generic"
        
        # For now, treat as directory analysis
        sbom_data = sbom_gen.generate_sbom(temp_file.name, "file")
        
        if not sbom_data:
            raise HTTPException(status_code=500, detail="Failed to analyze uploaded file")
        
        return {
            "filename": file.filename,
            "analysis_type": analysis_type,
            "sbom_generated": len(sbom_data) > 0,
            "components_count": len(sbom_data.get('components', []))
        }
        
    except Exception as e:
        logger.error(f"File upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"File analysis failed: {str(e)}")
    
    finally:
        # Cleanup temp file
        try:
            os.unlink(temp_file.name)
        except:
            pass
