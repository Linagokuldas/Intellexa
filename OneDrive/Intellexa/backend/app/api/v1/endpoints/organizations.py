from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_postgres_session
from app.models.user import User
from app.services.organization import OrganizationService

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


@router.get("/")
async def get_organization(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get current organization information"""
    org_service = OrganizationService(db)
    organization = await org_service.get_organization_by_id(current_user.organization_id)
    return organization


@router.post("/")
async def create_organization(
    name: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Create a new organization"""
    org_service = OrganizationService(db)
    organization = await org_service.create_organization(name, current_user.id)
    return organization
