import json
import csv
from io import StringIO, BytesIO
from datetime import datetime
from typing import Dict, List, Any
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class ReportExporter:
    """Service for exporting scan reports in multiple formats"""
    
    def __init__(self):
        self.reports_dir = Path("reports")
        self.reports_dir.mkdir(exist_ok=True)
    
    def export_json(self, scan_data: Dict, project_name: str = None) -> Dict:
        """Export scan results as JSON"""
        try:
            report = {
                "metadata": {
                    "report_type": "SBOM Security Analysis",
                    "generated_at": datetime.utcnow().isoformat(),
                    "platform": "SBOM Platform v1.0.0",
                    "project": project_name or "Unnamed Project"
                },
                "executive_summary": self._generate_executive_summary(scan_data),
                "risk_assessment": self._extract_risk_assessment(scan_data),
                "vulnerability_details": self._extract_vulnerability_details(scan_data),
                "component_analysis": self._extract_component_analysis(scan_data),
                "policy_violations": scan_data.get("policy_violations", []),
                "recommendations": self._generate_recommendations(scan_data)
            }
            
            return {
                "format": "json",
                "content": json.dumps(report, indent=2, ensure_ascii=False),
                "filename": f"sbom_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                "mime_type": "application/json"
            }
            
        except Exception as e:
            logger.error(f"JSON export failed: {str(e)}")
            raise
    
    def export_csv(self, scan_data: Dict, project_name: str = None) -> Dict:
        """Export scan results as CSV (multiple sheets)"""
        try:
            # Create CSV for vulnerabilities
            vuln_buffer = StringIO()
            vuln_writer = csv.writer(vuln_buffer)
            vuln_writer.writerow([
                'CVE_ID', 'Component', 'Version', 'Severity', 'CVSS_Score',
                'Risk_Level', 'Description', 'Fix_Available', 'Policy_Violation'
            ])
            
            for vuln in scan_data.get("heatmap_data", []):
                vuln_writer.writerow([
                    vuln.get('id', ''),
                    vuln.get('component', ''),
                    vuln.get('version', ''),
                    vuln.get('severity', ''),
                    vuln.get('cvss_score', 0),
                    vuln.get('risk_level', ''),
                    vuln.get('description', '')[:100],
                    vuln.get('has_fix', False),
                    vuln.get('policy_violation', '')
                ])
            
            # Create CSV for components
            comp_buffer = StringIO()
            comp_writer = csv.writer(comp_buffer)
            comp_writer.writerow([
                'Component', 'Version', 'Type', 'License', 'Vulnerability_Count',
                'Max_CVSS', 'Risk_Level'
            ])
            
            for comp in scan_data.get("top_critical_components", []):
                comp_writer.writerow([
                    comp.get('name', ''),
                    '',  # Version would need to be extracted
                    'library',
                    '',  # License would need to be extracted
                    comp.get('count', 0),
                    comp.get('max_cvss', 0),
                    comp.get('risk_level', '')
                ])
            
            # Create summary CSV
            summary_buffer = StringIO()
            summary_writer = csv.writer(summary_buffer)
            summary_writer.writerow(['Metric', 'Value'])
            
            summary_data = [
                ['Project Name', project_name or 'Unnamed Project'],
                ['Scan Date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                ['Overall Risk Score', scan_data.get("risk_analysis", {}).get("overall_score", 0)],
                ['Risk Level', scan_data.get("risk_analysis", {}).get("risk_level", "Unknown")],
                ['Total Vulnerabilities', scan_data.get("vulnerability_analysis", {}).get("total_vulnerabilities", 0)],
                ['Critical Vulnerabilities', scan_data.get("vulnerability_analysis", {}).get("by_severity", {}).get("Critical", 0)],
                ['High Vulnerabilities', scan_data.get("vulnerability_analysis", {}).get("by_severity", {}).get("High", 0)],
                ['Medium Vulnerabilities', scan_data.get("vulnerability_analysis", {}).get("by_severity", {}).get("Medium", 0)],
                ['Low Vulnerabilities', scan_data.get("vulnerability_analysis", {}).get("by_severity", {}).get("Low", 0)],
                ['Total Components', scan_data.get("sbom_metrics", {}).get("total_components", 0)],
                ['Financial Impact (€K)', scan_data.get("business_impact", {}).get("financial", 0)],
                ['Reputation Impact (€K)', scan_data.get("business_impact", {}).get("reputation", 0)],
                ['Total Impact (€K)', scan_data.get("business_impact", {}).get("total", 0)]
            ]
            
            for row in summary_data:
                summary_writer.writerow(row)
            
            # Combine all CSV data
            csv_data = {
                "vulnerabilities": vuln_buffer.getvalue(),
                "components": comp_buffer.getvalue(),
                "summary": summary_buffer.getvalue()
            }
            
            return {
                "format": "csv",
                "content": csv_data,
                "filename": f"sbom_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip",
                "mime_type": "application/zip"
            }
            
        except Exception as e:
            logger.error(f"CSV export failed: {str(e)}")
            raise
    
    def export_text(self, scan_data: Dict, project_name: str = None) -> Dict:
        """Export scan results as plain text report"""
        try:
            lines = []
            lines.append("=" * 80)
            lines.append(f"SBOM SECURITY ANALYSIS REPORT")
            lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            lines.append(f"Project: {project_name or 'Unnamed Project'}")
            lines.append("=" * 80)
            lines.append("")
            
            # Executive Summary
            lines.append("EXECUTIVE SUMMARY")
            lines.append("-" * 40)
            risk_level = scan_data.get("risk_analysis", {}).get("risk_level", "Unknown")
            risk_score = scan_data.get("risk_analysis", {}).get("overall_score", 0)
            total_vulns = scan_data.get("vulnerability_analysis", {}).get("total_vulnerabilities", 0)
            
            lines.append(f"Overall Risk Level: {risk_level}")
            lines.append(f"Risk Score: {risk_score}/10")
            lines.append(f"Total Vulnerabilities: {total_vulns}")
            lines.append("")
            
            # Vulnerability Breakdown
            lines.append("VULNERABILITY BREAKDOWN")
            lines.append("-" * 40)
            by_severity = scan_data.get("vulnerability_analysis", {}).get("by_severity", {})
            for severity in ["Critical", "High", "Medium", "Low"]:
                count = by_severity.get(severity, 0)
                lines.append(f"{severity}: {count}")
            lines.append("")
            
            # Top Critical Components
            lines.append("TOP CRITICAL COMPONENTS")
            lines.append("-" * 40)
            top_components = scan_data.get("top_critical_components", [])[:5]
            for i, comp in enumerate(top_components, 1):
                lines.append(f"{i}. {comp.get('name', 'Unknown')} - {comp.get('count', 0)} vulns, CVSS: {comp.get('max_cvss', 0)}")
            lines.append("")
            
            # Business Impact
            lines.append("BUSINESS IMPACT (ISO 27001)")
            lines.append("-" * 40)
            impact = scan_data.get("business_impact", {})
            lines.append(f"Financial Impact: €{impact.get('financial', 0):,.1f}K")
            lines.append(f"Reputation Impact: €{impact.get('reputation', 0):,.1f}K")
            lines.append(f"Total Risk Exposure: €{impact.get('total', 0):,.1f}K")
            lines.append("")
            
            # Recommendations
            lines.append("RECOMMENDATIONS")
            lines.append("-" * 40)
            recommendations = self._generate_recommendations(scan_data)
            for i, rec in enumerate(recommendations, 1):
                lines.append(f"{i}. {rec}")
            lines.append("")
            
            lines.append("=" * 80)
            lines.append("END OF REPORT")
            lines.append("=" * 80)
            
            report_text = "\n".join(lines)
            
            return {
                "format": "txt",
                "content": report_text,
                "filename": f"sbom_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                "mime_type": "text/plain"
            }
            
        except Exception as e:
            logger.error(f"Text export failed: {str(e)}")
            raise
    
    def _generate_executive_summary(self, scan_data: Dict) -> Dict:
        """Generate executive summary for reports"""
        risk_level = scan_data.get("risk_analysis", {}).get("risk_level", "Unknown")
        risk_score = scan_data.get("risk_analysis", {}).get("overall_score", 0)
        total_vulns = scan_data.get("vulnerability_analysis", {}).get("total_vulnerabilities", 0)
        critical_vulns = scan_data.get("vulnerability_analysis", {}).get("by_severity", {}).get("Critical", 0)
        
        summary = {
            "overall_risk_level": risk_level,
            "risk_score": risk_score,
            "total_vulnerabilities": total_vulns,
            "critical_vulnerabilities": critical_vulns,
            "total_components": scan_data.get("sbom_metrics", {}).get("total_components", 0),
            "assessment_date": datetime.now().strftime("%Y-%m-%d"),
            "key_findings": []
        }
        
        # Add key findings based on severity
        if critical_vulns > 0:
            summary["key_findings"].append(f"{critical_vulns} critical vulnerabilities require immediate attention")
        
        if risk_level in ["High", "Critical"]:
            summary["key_findings"].append(f"Overall risk level is {risk_level}, indicating significant security exposure")
        
        return summary
    
    def _extract_risk_assessment(self, scan_data: Dict) -> Dict:
        """Extract risk assessment details"""
        return {
            "iso_27001_compliance": {
                "risk_assessment_performed": True,
                "risk_scoring_methodology": "CVSS v3.1 based",
                "business_impact_assessed": True
            },
            "risk_scores": {
                "overall": scan_data.get("risk_analysis", {}).get("overall_score", 0),
                "cvss_average": scan_data.get("vulnerability_analysis", {}).get("cvss_average", 0),
                "component_risk": self._calculate_component_risk(scan_data)
            },
            "impact_analysis": scan_data.get("business_impact", {})
        }
    
    def _extract_vulnerability_details(self, scan_data: Dict) -> List[Dict]:
        """Extract vulnerability details for report"""
        vulnerabilities = []
        heatmap_data = scan_data.get("heatmap_data", [])
        
        for vuln in heatmap_data[:50]:  # Limit to top 50
            vulnerabilities.append({
                "id": vuln.get("id", ""),
                "component": vuln.get("component", ""),
                "version": vuln.get("version", ""),
                "severity": vuln.get("severity", ""),
                "cvss_score": vuln.get("cvss_score", 0),
                "risk_level": vuln.get("risk_level", ""),
                "has_fix": vuln.get("has_fix", False),
                "policy_violation": vuln.get("policy_violation", "")
            })
        
        return vulnerabilities
    
    def _extract_component_analysis(self, scan_data: Dict) -> Dict:
        """Extract component analysis for report"""
        return {
            "total_components": scan_data.get("sbom_metrics", {}).get("total_components", 0),
            "component_types": scan_data.get("sbom_metrics", {}).get("component_types", {}),
            "top_critical": scan_data.get("top_critical_components", [])[:10],
            "license_distribution": scan_data.get("sbom_metrics", {}).get("licenses", {})
        }
    
    def _calculate_component_risk(self, scan_data: Dict) -> float:
        """Calculate component risk score"""
        top_components = scan_data.get("top_critical_components", [])
        if not top_components:
            return 0.0
        
        total_risk = sum(comp.get("max_cvss", 0) for comp in top_components[:10])
        return total_risk / min(len(top_components), 10)
    
    def _generate_recommendations(self, scan_data: Dict) -> List[str]:
        """Generate security recommendations based on scan results"""
        recommendations = []
        risk_level = scan_data.get("risk_analysis", {}).get("risk_level", "Low")
        critical_vulns = scan_data.get("vulnerability_analysis", {}).get("by_severity", {}).get("Critical", 0)
        high_vulns = scan_data.get("vulnerability_analysis", {}).get("by_severity", {}).get("High", 0)
        
        # General recommendations
        recommendations.append("Implement regular dependency scanning in CI/CD pipeline")
        recommendations.append("Establish patch management process for critical vulnerabilities")
        recommendations.append("Review and update security policies based on ISO 27001")
        
        # Risk-based recommendations
        if risk_level in ["High", "Critical"]:
            recommendations.append("Immediate security review required - consider blocking deployment")
            recommendations.append("Engage security team for emergency vulnerability assessment")
        
        if critical_vulns > 0:
            recommendations.append(f"Prioritize remediation of {critical_vulns} critical vulnerabilities")
        
        if high_vulns > 0:
            recommendations.append(f"Schedule remediation for {high_vulns} high severity vulnerabilities within 30 days")
        
        # Component recommendations
        top_components = scan_data.get("top_critical_components", [])[:3]
        for comp in top_components:
            recommendations.append(f"Review component '{comp.get('name', '')}' for alternative or updated version")
        
        return recommendations
