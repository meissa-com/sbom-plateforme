from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict
import logging

from app.services.policy_engine import PolicyEngine

router = APIRouter(prefix="/api/policies", tags=["policies"])
logger = logging.getLogger(__name__)

policy_engine = PolicyEngine()

@router.get("/")
async def get_policies():
    """Get all security policies"""
    return {
        "policies": policy_engine.policies,
        "count": len(policy_engine.policies),
        "enabled_count": sum(1 for p in policy_engine.policies if p.get("enabled", True))
    }

@router.get("/{policy_id}")
async def get_policy(policy_id: str):
    """Get a specific policy by ID"""
    for policy in policy_engine.policies:
        if policy["id"] == policy_id:
            return policy
    
    raise HTTPException(status_code=404, detail=f"Policy {policy_id} not found")

@router.post("/")
async def create_policy(policy_data: Dict):
    """Create a new security policy"""
    try:
        required_fields = ["name", "description", "severity", "condition", "action"]
        for field in required_fields:
            if field not in policy_data:
                raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
        
        policy_id = policy_engine.create_policy(policy_data)
        
        return {
            "message": "Policy created successfully",
            "policy_id": policy_id,
            "policy": policy_data
        }
        
    except Exception as e:
        logger.error(f"Failed to create policy: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create policy: {str(e)}")

@router.put("/{policy_id}")
async def update_policy(policy_id: str, updates: Dict):
    """Update an existing policy"""
    try:
        success = policy_engine.update_policy(policy_id, updates)
        
        if not success:
            raise HTTPException(status_code=404, detail=f"Policy {policy_id} not found")
        
        return {
            "message": "Policy updated successfully",
            "policy_id": policy_id,
            "updates": updates
        }
        
    except Exception as e:
        logger.error(f"Failed to update policy: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update policy: {str(e)}")

@router.delete("/{policy_id}")
async def delete_policy(policy_id: str):
    """Delete a policy"""
    try:
        success = policy_engine.delete_policy(policy_id)
        
        if not success:
            raise HTTPException(status_code=404, detail=f"Policy {policy_id} not found")
        
        return {
            "message": "Policy deleted successfully",
            "policy_id": policy_id
        }
        
    except Exception as e:
        logger.error(f"Failed to delete policy: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete policy: {str(e)}")

@router.post("/evaluate")
async def evaluate_policies(data: Dict):
    """Evaluate data against all policies"""
    try:
        violations = []
        
        # Evaluate vulnerabilities
        vulnerabilities = data.get("vulnerabilities", [])
        components = data.get("components", [])
        
        for vuln in vulnerabilities:
            vuln_violations = policy_engine.evaluate_vulnerability(vuln)
            violations.extend(vuln_violations)
        
        # Evaluate components
        for comp in components:
            comp_violations = policy_engine.evaluate_component(comp)
            violations.extend(comp_violations)
        
        # Get statistics
        stats = policy_engine.get_policy_stats(violations)
        
        return {
            "violations": violations,
            "stats": stats,
            "total_violations": len(violations),
            "has_blocking_violations": stats["blocking_violations"] > 0
        }
        
    except Exception as e:
        logger.error(f"Policy evaluation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Policy evaluation failed: {str(e)}")
