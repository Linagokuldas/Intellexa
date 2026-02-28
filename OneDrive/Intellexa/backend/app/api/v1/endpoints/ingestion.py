from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Dict, Any
from datetime import datetime

from app.core.database import get_postgres_session
from app.models.user import User
from app.schemas.ingestion import SyncRequest, SyncResponse, TestConnectionResponse
from app.services.ingestion_manager import ingestion_manager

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


@router.post("/sync/{integration_type}", response_model=SyncResponse)
async def sync_integration(
    integration_type: str,
    sync_request: SyncRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Trigger sync for a specific integration"""
    try:
        # Parse since date if provided
        since = None
        if sync_request.since:
            since = datetime.fromisoformat(sync_request.since)
        
        if sync_request.async_mode:
            # Run sync in background
            background_tasks.add_task(
                ingestion_manager.sync_service,
                current_user.organization_id,
                integration_type,
                since
            )
            
            return SyncResponse(
                success=True,
                message=f"Sync started for {integration_type}",
                items_processed=0
            )
        else:
            # Run sync synchronously
            result = await ingestion_manager.sync_service(
                current_user.organization_id,
                integration_type,
                since
            )
            
            return SyncResponse(
                success=result.get("success", False),
                message=result.get("error", "Sync completed"),
                items_processed=result.get("items_processed", 0),
                last_sync=result.get("last_sync")
            )
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to sync {integration_type}: {str(e)}"
        )


@router.post("/sync-all", response_model=SyncResponse)
async def sync_all_integrations(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Trigger sync for all integrations"""
    try:
        # Run sync in background for all services
        background_tasks.add_task(
            ingestion_manager.sync_all_services,
            current_user.organization_id
        )
        
        return SyncResponse(
            success=True,
            message="Sync started for all integrations",
            items_processed=0
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start sync for all integrations: {str(e)}"
        )


@router.get("/status")
async def get_ingestion_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get status of all ingestion services"""
    try:
        status = ingestion_manager.get_service_status(current_user.organization_id)
        return status
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get ingestion status: {str(e)}"
        )


@router.post("/test/{integration_type}", response_model=TestConnectionResponse)
async def test_integration_connection(
    integration_type: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Test connection to an integration"""
    try:
        result = await ingestion_manager.test_service_connection(
            current_user.organization_id,
            integration_type
        )
        
        return TestConnectionResponse(
            success=result.get("success", False),
            message=result.get("message", result.get("error", "Connection test completed"))
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to test {integration_type} connection: {str(e)}"
        )


@router.post("/cleanup")
async def cleanup_old_data(
    days_to_keep: int = 90,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Clean up old data from knowledge graph"""
    try:
        result = await ingestion_manager.cleanup_old_data(
            current_user.organization_id,
            days_to_keep
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cleanup old data: {str(e)}"
        )
