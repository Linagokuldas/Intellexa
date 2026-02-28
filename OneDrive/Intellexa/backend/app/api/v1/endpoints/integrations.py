from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.database import get_postgres_session
from app.models.user import User
from app.schemas.integration import IntegrationCreate, IntegrationResponse, IntegrationUpdate
from app.services.integration import IntegrationService

router = APIRouter()


async def get_current_user(
    db: AsyncSession = Depends(get_postgres_session)
) -> User:
    # TODO: Implement JWT token verification
    # For now, return a dummy user
    return User(
        id="dummy-id",
        email="user@example.com",
        name="Test User",
        organization_id="dummy-org-id"
    )


@router.get("/", response_model=List[IntegrationResponse])
async def get_integrations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get all integrations for the organization"""
    integration_service = IntegrationService(db)
    integrations = await integration_service.get_integrations_by_org(current_user.organization_id)
    return integrations


@router.post("/", response_model=IntegrationResponse)
async def create_integration(
    integration_data: IntegrationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Create a new integration"""
    integration_service = IntegrationService(db)
    integration = await integration_service.create_integration(
        integration_data, current_user.organization_id
    )
    return integration


@router.get("/{integration_id}", response_model=IntegrationResponse)
async def get_integration(
    integration_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get a specific integration"""
    integration_service = IntegrationService(db)
    integration = await integration_service.get_integration_by_id(integration_id)
    
    if not integration or integration.organization_id != current_user.organization_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found"
        )
    
    return integration


@router.patch("/{integration_id}", response_model=IntegrationResponse)
async def update_integration(
    integration_id: str,
    integration_update: IntegrationUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Update an integration"""
    integration_service = IntegrationService(db)
    
    # Verify ownership
    existing = await integration_service.get_integration_by_id(integration_id)
    if not existing or existing.organization_id != current_user.organization_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found"
        )
    
    integration = await integration_service.update_integration(integration_id, integration_update)
    return integration


@router.delete("/{integration_id}")
async def delete_integration(
    integration_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Delete an integration"""
    integration_service = IntegrationService(db)
    
    # Verify ownership
    existing = await integration_service.get_integration_by_id(integration_id)
    if not existing or existing.organization_id != current_user.organization_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found"
        )
    
    await integration_service.delete_integration(integration_id)
    return {"message": "Integration deleted successfully"}


@router.post("/{integration_id}/sync")
async def trigger_sync(
    integration_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Trigger manual sync for an integration"""
    integration_service = IntegrationService(db)
    
    # Verify ownership
    existing = await integration_service.get_integration_by_id(integration_id)
    if not existing or existing.organization_id != current_user.organization_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found"
        )
    
    # TODO: Trigger background sync job
    await integration_service.trigger_sync(integration_id)
    
    return {"message": "Sync triggered successfully"}
