import json
from typing import Dict, List, Tuple
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class RiskCalculator:
    """Calculate ISO 27001 risk scores and business impact"""
    
    def __init__(self):
        self.risk_levels = {
            'Critical': {'score_range': (9.0, 10.0), 'color': '#FF0000'},
            'High': {'score_range': (7.0, 8.9), 'color': '#FF6B35'},
            'Medium': {'score_range': (4.0, 6.9), 'color': '#FFA500'},
            'Low': {'score_range': (0.0, 3.9), 'color': '#4CAF50'}
        }
        
    def calculate_risk_score(self, vulnerabilities: List[Dict]) -> Dict:
        """Calculate overall risk score based on vulnerabilities"""
        
        if not vulnerabilities:
            return {
                'overall_score': 0.0,
                'risk_level': 'Low',
                'risk_color': '#4CAF50',
                'vulnerability_count': 0,
                'by_severity': {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0},
                'business_impact': {'financial': 0, 'reputation': 0, 'total': 0, 'currency': 'EUR', 'unit': 'thousands'},
                'cvss_avg': 0,
                'timestamp': datetime.utcnow().isoformat()
            }
        
        # Count vulnerabilities by severity
        severity_counts = {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0}
        cvss_scores = []
        
        for vuln in vulnerabilities:
            vuln_data = vuln.get('vulnerability', {})
            severity = vuln_data.get('severity', '').capitalize()
            
            if severity in severity_counts:
                severity_counts[severity] += 1
            
            # Extract CVSS score
            cvss = self._extract_cvss_score(vuln_data)
            if cvss:
                cvss_scores.append(cvss)
        
        # Calculate weighted risk score
        weights = {'Critical': 10, 'High': 7, 'Medium': 4, 'Low': 1}
        weighted_sum = sum(severity_counts[level] * weights[level] for level in severity_counts)
        total_vulns = sum(severity_counts.values())
        
        # Calculate overall score (0-10)
        if total_vulns > 0:
            avg_cvss = sum(cvss_scores) / len(cvss_scores) if cvss_scores else 0
            severity_score = weighted_sum / total_vulns if total_vulns > 0 else 0
            overall_score = (avg_cvss * 0.7) + (severity_score * 0.3)
        else:
            overall_score = 0.0
        
        # Determine risk level
        risk_level = self._determine_risk_level(overall_score)
        
        # Calculate business impact
        business_impact = self._calculate_business_impact(severity_counts, overall_score)
        
        return {
            'overall_score': round(overall_score, 2),
            'risk_level': risk_level,
            'risk_color': self.risk_levels[risk_level]['color'],
            'vulnerability_count': total_vulns,
            'by_severity': severity_counts,
            'business_impact': business_impact,
            'cvss_avg': round(sum(cvss_scores) / len(cvss_scores), 2) if cvss_scores else 0,
            'timestamp': datetime.utcnow().isoformat()
        }
    
    def _extract_cvss_score(self, vuln_data: Dict) -> float:
        """Extract CVSS score from vulnerability data"""
        try:
            cvss_list = vuln_data.get('cvss', [])
            if cvss_list:
                # Try to get v3 score first, then v2
                for cvss in cvss_list:
                    if cvss.get('version', '').startswith('3'):
                        return cvss.get('metrics', {}).get('baseScore', 0.0)
                # Fallback to first available
                return cvss_list[0].get('metrics', {}).get('baseScore', 0.0)
            
            # Fallback based on severity
            severity = vuln_data.get('severity', '').lower()
            severity_scores = {
                'critical': 9.0,
                'high': 7.0,
                'medium': 5.0,
                'low': 2.0
            }
            return severity_scores.get(severity, 0.0)
            
        except Exception as e:
            logger.warning(f"Failed to extract CVSS score: {str(e)}")
            return 0.0
    
    def _determine_risk_level(self, score: float) -> str:
        """Determine risk level based on score"""
        if score >= 9.0:
            return 'Critical'
        elif score >= 7.0:
            return 'High'
        elif score >= 4.0:
            return 'Medium'
        else:
            return 'Low'
    
    def _calculate_business_impact(self, severity_counts: Dict, overall_score: float) -> Dict:
        """Calculate business impact in financial and reputation terms"""
        
        # Base impact multipliers (in thousands of €)
        base_financial = {
            'Critical': 100,
            'High': 50,
            'Medium': 20,
            'Low': 5
        }
        
        base_reputation = {
            'Critical': 90,
            'High': 70,
            'Medium': 40,
            'Low': 10
        }
        
        # Calculate total impact
        financial_impact = sum(
            severity_counts[level] * base_financial[level] 
            for level in severity_counts
        )
        
        reputation_impact = sum(
            severity_counts[level] * base_reputation[level] 
            for level in severity_counts
        )
        
        # Adjust by overall score
        multiplier = overall_score / 10.0
        financial_impact *= (1 + multiplier)
        reputation_impact *= (1 + multiplier)
        
        return {
            'financial': round(financial_impact, 2),
            'reputation': round(reputation_impact, 2),
            'total': round(financial_impact + reputation_impact, 2),
            'currency': 'EUR',
            'unit': 'thousands'
        }
    
    def generate_heatmap_data(self, vulnerabilities: List[Dict]) -> List[Dict]:
        """Generate heatmap data for visualization"""
        heatmap_data = []
        
        for vuln in vulnerabilities:
            vuln_data = vuln.get('vulnerability', {})
            artifact = vuln.get('artifact', {})
            
            cvss_score = self._extract_cvss_score(vuln_data)
            severity = vuln_data.get('severity', 'Unknown').capitalize()
            
            heatmap_data.append({
                'id': vuln_data.get('id', ''),
                'component': artifact.get('name', 'Unknown'),
                'version': artifact.get('version', ''),
                'severity': severity,
                'cvss_score': cvss_score,
                'risk_level': self._determine_risk_level(cvss_score),
                'description': vuln_data.get('description', '')[:100] + '...',
                'has_fix': vuln.get('has_fix', False)
            })
        
        # Sort by CVSS score descending
        heatmap_data.sort(key=lambda x: x['cvss_score'], reverse=True)
        
        return heatmap_data
    
    def get_top_critical_components(self, vulnerabilities: List[Dict], limit: int = 10) -> List[Dict]:
        """Get top critical components"""
        component_vulns = {}
        
        for vuln in vulnerabilities:
            artifact = vuln.get('artifact', {})
            component_name = artifact.get('name', 'Unknown')
            cvss_score = self._extract_cvss_score(vuln.get('vulnerability', {}))
            
            if component_name not in component_vulns:
                component_vulns[component_name] = {
                    'name': component_name,
                    'vulnerabilities': [],
                    'max_cvss': 0,
                    'count': 0
                }
            
            component_vulns[component_name]['vulnerabilities'].append({
                'id': vuln.get('vulnerability', {}).get('id', ''),
                'cvss': cvss_score,
                'severity': vuln.get('vulnerability', {}).get('severity', '')
            })
            component_vulns[component_name]['count'] += 1
            component_vulns[component_name]['max_cvss'] = max(
                component_vulns[component_name]['max_cvss'], 
                cvss_score
            )
        
        # Convert to list and sort
        components_list = list(component_vulns.values())
        components_list.sort(key=lambda x: (-x['max_cvss'], -x['count']))
        
        return components_list[:limit]
