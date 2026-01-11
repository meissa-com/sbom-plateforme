from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import JSONResponse, StreamingResponse
from typing import Optional
import json
import zipfile
from io import BytesIO, StringIO
import logging

from app.services.report_exporter import ReportExporter

router = APIRouter(prefix="/api/export", tags=["export"])
logger = logging.getLogger(__name__)

report_exporter = ReportExporter()

@router.post("/{scan_id}")
async def export_report(
    scan_id: str,
    format: str = "json",
    project_name: Optional[str] = None
):
    """
    Export scan report in specified format.
    
    Formats: json, csv, txt
    """
    try:
        # In a real implementation, you would fetch scan data from database
        # For now, we'll use a mock or require scan data in request body
        # This is a placeholder - you'll need to adapt based on your data flow
        
        # For demo, create mock data
        scan_data = {
            "risk_analysis": {
                "risk_level": "High",
                "overall_score": 7.8
            },
            "vulnerability_analysis": {
                "total_vulnerabilities": 12,
                "by_severity": {
                    "Critical": 2,
                    "High": 4,
                    "Medium": 5,
                    "Low": 1
                },
                "cvss_average": 6.5
            },
            "sbom_metrics": {
                "total_components": 45,
                "component_types": {"library": 40, "container": 5},
                "licenses": {"MIT": 30, "Apache-2.0": 10, "GPL-3.0": 5}
            },
            "heatmap_data": [
                {
                    "id": "CVE-2023-1234",
                    "component": "libssl",
                    "version": "1.1.1f",
                    "severity": "Critical",
                    "cvss_score": 9.8,
                    "risk_level": "Critical",
                    "description": "Buffer overflow vulnerability",
                    "has_fix": True,
                    "policy_violation": "Block Critical CVEs"
                }
            ],
            "top_critical_components": [
                {
                    "name": "libssl",
                    "count": 3,
                    "max_cvss": 9.8,
                    "risk_level": "Critical"
                }
            ],
            "business_impact": {
                "financial": 125.5,
                "reputation": 85.2,
                "total": 210.7
            },
            "policy_violations": [
                {
                    "policy_name": "Block Critical CVEs",
                    "component": "libssl",
                    "cve": "CVE-2023-1234",
                    "severity": "Critical"
                }
            ]
        }
        
        # Export based on format
        if format.lower() == "json":
            result = report_exporter.export_json(scan_data, project_name)
            return Response(
                content=result["content"],
                media_type=result["mime_type"],
                headers={
                    "Content-Disposition": f"attachment; filename={result['filename']}"
                }
            )
        
        elif format.lower() == "csv":
            result = report_exporter.export_csv(scan_data, project_name)
            
            # Create ZIP with multiple CSV files
            zip_buffer = BytesIO()
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                zip_file.writestr("vulnerabilities.csv", result["content"]["vulnerabilities"])
                zip_file.writestr("components.csv", result["content"]["components"])
                zip_file.writestr("summary.csv", result["content"]["summary"])
            
            zip_buffer.seek(0)
            
            return StreamingResponse(
                iter([zip_buffer.getvalue()]),
                media_type=result["mime_type"],
                headers={
                    "Content-Disposition": f"attachment; filename={result['filename']}"
                }
            )
        
        elif format.lower() in ["txt", "text"]:
            result = report_exporter.export_text(scan_data, project_name)
            return Response(
                content=result["content"],
                media_type=result["mime_type"],
                headers={
                    "Content-Disposition": f"attachment; filename={result['filename']}"
                }
            )
        
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported format: {format}")
        
    except Exception as e:
        logger.error(f"Export failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")

@router.get("/formats")
async def get_export_formats():
    """Get available export formats"""
    return {
        "available_formats": [
            {
                "format": "json",
                "description": "Complete report in JSON format",
                "mime_type": "application/json",
                "features": ["Full data", "Machine readable", "Structured"]
            },
            {
                "format": "csv",
                "description": "Multiple CSV files in ZIP archive",
                "mime_type": "application/zip",
                "features": ["Spreadsheet ready", "Multiple sheets", "Excel compatible"]
            },
            {
                "format": "txt",
                "description": "Plain text executive summary",
                "mime_type": "text/plain",
                "features": ["Human readable", "Executive summary", "Quick overview"]
            }
        ],
        "default_format": "json"
    }

@router.post("/custom")
async def export_custom_report(scan_data: dict, format: str = "json"):
    """Export custom report from provided scan data"""
    try:
        if format.lower() == "json":
            result = report_exporter.export_json(scan_data)
            return JSONResponse(content=json.loads(result["content"]))
        
        elif format.lower() == "csv":
            result = report_exporter.export_csv(scan_data)
            return {"csv_files": list(result["content"].keys())}
        
        elif format.lower() == "txt":
            result = report_exporter.export_text(scan_data)
            return {"text_report": result["content"]}
        
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported format: {format}")
        
    except Exception as e:
        logger.error(f"Custom export failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")
