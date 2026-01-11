from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.core import security
# We are skipping User DB model usage for simplicity and adhering to "hardcoded admin" request initially, 
# but making it extensible.
# from app.models.user import User 

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/login/access-token")
async def login_access_token(form_data: OAuth2PasswordRequestForm = Depends()) -> Any:
    """
    OAuth2 compatible token login, get an access_token for future requests
    """
    # Hardcoded admin check as requested/simulated
    user = None
    if form_data.username == "admin" and form_data.password == "admin":
        user = {"id": 1, "username": "admin", "full_name": "Admin User"}
    
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    access_token_expires = timedelta(minutes=60 * 24 * 8) # 8 days
    return {
        "access_token": security.create_access_token(
            user["id"], expires_delta=access_token_expires
        ),
        "token_type": "bearer",
    }

@router.get("/me")
async def read_users_me(token: str = Depends(OAuth2PasswordRequestForm)):
    # Placeholder for user info
    return {"username": "admin", "full_name": "Admin User", "is_superuser": True}
