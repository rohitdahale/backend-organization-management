from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.utils.security import SecurityUtils
from typing import Optional

security_scheme = HTTPBearer()
security_utils = SecurityUtils()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme)
) -> dict:
    """Validate JWT token and return user data"""
    token = credentials.credentials
    
    payload = security_utils.decode_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    email: str = payload.get("email")
    organization_id: str = payload.get("organization_id")
    
    if email is None or organization_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return {
        "email": email,
        "organization_id": organization_id,
        "organization_name": payload.get("organization_name")
    }