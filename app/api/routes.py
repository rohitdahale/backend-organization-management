from fastapi import APIRouter, HTTPException, Depends, status
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
    OrganizationDelete,
    AdminLogin,
    Token
)
from app.services.organization_service import OrganizationService
from app.api.dependencies import get_current_user
from app.utils.security import SecurityUtils
from datetime import timedelta
from app.core.config import settings

router = APIRouter()
org_service = OrganizationService()
security_utils = SecurityUtils()

@router.post("/org/create", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(org_data: OrganizationCreate):
    """Create a new organization"""
    try:
        result = await org_service.create_organization(
            organization_name=org_data.organization_name,
            email=org_data.email,
            password=org_data.password
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred: {str(e)}"
        )

@router.get("/org/get", response_model=OrganizationResponse)
async def get_organization(organization_name: str):
    """Get organization by name"""
    result = await org_service.get_organization(organization_name)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization '{organization_name}' not found"
        )
    
    return result

@router.put("/org/update", response_model=OrganizationResponse)
async def update_organization(
    old_organization_name: str,
    org_data: OrganizationUpdate
):
    """Update organization details"""
    try:
        result = await org_service.update_organization(
            old_org_name=old_organization_name,
            new_org_name=org_data.organization_name,
            email=org_data.email,
            password=org_data.password
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred: {str(e)}"
        )

@router.delete("/org/delete", status_code=status.HTTP_200_OK)
async def delete_organization(
    organization_name: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete organization (only by authenticated admin)"""
    try:
        await org_service.delete_organization(
            organization_name=organization_name,
            requesting_email=current_user["email"]
        )
        return {"message": "Organization deleted successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred: {str(e)}"
        )

@router.post("/admin/login", response_model=Token)
async def admin_login(login_data: AdminLogin):
    """Admin login endpoint"""
    # Authenticate admin
    org_data = await org_service.authenticate_admin(
        email=login_data.email,
        password=login_data.password
    )
    
    if not org_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security_utils.create_access_token(
        data={
            "email": org_data["admin_email"],
            "organization_id": org_data["id"],
            "organization_name": org_data["organization_name"]
        },
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }