import yaml
import json
from typing import Dict, List, Any
from pathlib import Path
import logging
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)

class PolicyEngine:
    """Policy engine for security compliance rules"""
    
    def __init__(self):
        self.policies_file = settings.POLICIES_DIR / "security_policies.yaml"
        self.policies = self.load_policies()
        
    def load_policies(self) -> List[Dict]:
        """Load policies from YAML file"""
        default_policies = [
            {
                "id": "block_critical_vuln",
                "name": "Block Critical Vulnerabilities",
                "description": "Prevent deployment if critical vulnerabilities are detected",
                "severity": "Critical",
                "condition": "cvss_score >= 9.0",
                "action": "block_deployment",
                "enabled": True
            },
            {
                "id": "warn_high_vuln",
                "name": "Warn High Vulnerabilities",
                "description": "Generate warning for high severity vulnerabilities",
                "severity": "High",
                "condition": "cvss_score >= 7.0 AND cvss_score < 9.0",
                "action": "generate_warning",
                "enabled": True
            },
            {
                "id": "review_restrictive_license",
                "name": "Review Restrictive Licenses",
                "description": "Require approval for GPL, AGPL licenses",
                "severity": "Medium",
                "condition": "license IN ['GPL-3.0', 'AGPL-3.0', 'LGPL-3.0']",
                "action": "require_approval",
                "enabled": True
            },
            {
                "id": "flag_outdated_deps",
                "name": "Flag Outdated Dependencies",
                "description": "Alert for dependencies older than 2 years",
                "severity": "Medium",
                "condition": "days_since_update > 730",
                "action": "generate_alert",
                "enabled": False
            },
            {
                "id": "detect_supply_chain_risk",
                "name": "Detect Supply Chain Risks",
                "description": "Block packages with known supply chain attacks",
                "severity": "Critical",
                "condition": "supply_chain_risk = true OR suspicious_behavior = true",
                "action": "block_deployment",
                "enabled": True
            }
        ]
        
        try:
            if self.policies_file.exists():
                with open(self.policies_file, 'r') as f:
                    loaded_policies = yaml.safe_load(f) or []
                    # Merge with defaults, keeping user modifications
                    return self.merge_policies(default_policies, loaded_policies)
        except Exception as e:
            logger.error(f"Failed to load policies: {str(e)}")
        
        return default_policies
    
    def merge_policies(self, defaults: List[Dict], custom: List[Dict]) -> List[Dict]:
        """Merge default policies with custom ones"""
        policy_dict = {p["id"]: p for p in defaults}
        
        for custom_policy in custom:
            if custom_policy["id"] in policy_dict:
                # Update existing policy
                policy_dict[custom_policy["id"]].update(custom_policy)
            else:
                # Add new policy
                policy_dict[custom_policy["id"]] = custom_policy
        
        return list(policy_dict.values())
    
    def save_policies(self):
        """Save policies to YAML file"""
        try:
            self.policies_file.parent.mkdir(exist_ok=True)
            with open(self.policies_file, 'w') as f:
                yaml.dump(self.policies, f, default_flow_style=False)
            logger.info(f"Policies saved to {self.policies_file}")
        except Exception as e:
            logger.error(f"Failed to save policies: {str(e)}")
    
    def evaluate_vulnerability(self, vulnerability: Dict, component: Dict = None) -> List[Dict]:
        """Evaluate a vulnerability against all policies"""
        violations = []
        
        for policy in self.policies:
            if not policy.get("enabled", True):
                continue
            
            if self._check_condition(policy["condition"], vulnerability, component):
                violations.append({
                    "policy_id": policy["id"],
                    "policy_name": policy["name"],
                    "severity": policy["severity"],
                    "action": policy["action"],
                    "description": policy["description"],
                    "condition": policy["condition"],
                    "vulnerability_id": vulnerability.get("vulnerability", {}).get("id", ""),
                    "timestamp": datetime.utcnow().isoformat()
                })
        
        return violations
    
    def evaluate_component(self, component: Dict) -> List[Dict]:
        """Evaluate a component against license and other policies"""
        violations = []
        
        # Check license policies
        license_violations = self._evaluate_license_policies(component)
        violations.extend(license_violations)
        
        # Check other component policies
        for policy in self.policies:
            if not policy.get("enabled", True):
                continue
            
            if "license" in policy["condition"].lower():
                continue  # Already handled
                
            if self._check_condition(policy["condition"], {}, component):
                violations.append({
                    "policy_id": policy["id"],
                    "policy_name": policy["name"],
                    "severity": policy["severity"],
                    "action": policy["action"],
                    "description": policy["description"],
                    "component": component.get("name", ""),
                    "timestamp": datetime.utcnow().isoformat()
                })
        
        return violations
    
    def _evaluate_license_policies(self, component: Dict) -> List[Dict]:
        """Evaluate component licenses against policies"""
        violations = []
        
        licenses = component.get("licenses", [])
        component_name = component.get("name", "")
        
        for license_info in licenses:
            license_id = license_info.get("license", {}).get("id", "")
            
            for policy in self.policies:
                if not policy.get("enabled", True):
                    continue
                
                if "license" in policy["condition"].lower():
                    if self._check_condition(policy["condition"], {"license": license_id}, component):
                        violations.append({
                            "policy_id": policy["id"],
                            "policy_name": policy["name"],
                            "severity": policy["severity"],
                            "action": policy["action"],
                            "description": policy["description"],
                            "license": license_id,
                            "component": component_name,
                            "timestamp": datetime.utcnow().isoformat()
                        })
        
        return violations
    
    def _check_condition(self, condition: str, vulnerability: Dict, component: Dict = None) -> bool:
        """Evaluate a condition against vulnerability/component data"""
        try:
            # Extract relevant data
            data = {}
            
            # Vulnerability data
            vuln_info = vulnerability.get("vulnerability", {})
            data["cvss_score"] = self._extract_cvss_score(vuln_info)
            data["severity"] = vuln_info.get("severity", "").lower()
            data["vulnerability_id"] = vuln_info.get("id", "")
            
            # Component data
            if component:
                data["component"] = component.get("name", "")
                data["version"] = component.get("version", "")
                data["type"] = component.get("type", "")
                
                # Extract license
                licenses = component.get("licenses", [])
                if licenses:
                    data["license"] = licenses[0].get("license", {}).get("id", "")
            
            # Simple condition evaluation
            # In a real implementation, you'd use a proper expression evaluator
            condition_lower = condition.lower()
            
            if "cvss_score >= 9.0" in condition_lower:
                return data.get("cvss_score", 0) >= 9.0
            elif "cvss_score >= 7.0" in condition_lower:
                return data.get("cvss_score", 0) >= 7.0
            elif "license in" in condition_lower and "gpl" in condition_lower:
                license = data.get("license", "").lower()
                return any(gpl in license for gpl in ["gpl-3.0", "agpl-3.0", "lgpl-3.0"])
            
            return False
            
        except Exception as e:
            logger.error(f"Condition evaluation failed: {str(e)}")
            return False
    
    def _extract_cvss_score(self, vuln_info: Dict) -> float:
        """Extract CVSS score from vulnerability info"""
        try:
            cvss_list = vuln_info.get("cvss", [])
            if cvss_list:
                for cvss in cvss_list:
                    if cvss.get("version", "").startswith("3"):
                        return cvss.get("metrics", {}).get("baseScore", 0.0)
                return cvss_list[0].get("metrics", {}).get("baseScore", 0.0)
            return 0.0
        except:
            return 0.0
    
    def get_policy_stats(self, violations: List[Dict]) -> Dict:
        """Get statistics about policy violations"""
        stats = {
            "total_violations": len(violations),
            "by_severity": {"Critical": 0, "High": 0, "Medium": 0, "Low": 0},
            "by_action": {},
            "blocking_violations": 0
        }
        
        for violation in violations:
            severity = violation.get("severity", "Medium")
            action = violation.get("action", "")
            
            if severity in stats["by_severity"]:
                stats["by_severity"][severity] += 1
            
            stats["by_action"][action] = stats["by_action"].get(action, 0) + 1
            
            if action == "block_deployment":
                stats["blocking_violations"] += 1
        
        return stats
    
    def create_policy(self, policy_data: Dict) -> str:
        """Create a new policy"""
        policy_id = f"custom_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        policy = {
            "id": policy_id,
            **policy_data,
            "created_at": datetime.utcnow().isoformat(),
            "enabled": True
        }
        
        self.policies.append(policy)
        self.save_policies()
        
        return policy_id
    
    def update_policy(self, policy_id: str, updates: Dict) -> bool:
        """Update an existing policy"""
        for i, policy in enumerate(self.policies):
            if policy["id"] == policy_id:
                self.policies[i].update(updates)
                self.save_policies()
                return True
        return False
    
    def delete_policy(self, policy_id: str) -> bool:
        """Delete a policy"""
        initial_length = len(self.policies)
        self.policies = [p for p in self.policies if p["id"] != policy_id]
        
        if len(self.policies) < initial_length:
            self.save_policies()
            return True
        return False
