from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_postgres_session
from app.schemas.auth import UserResponse, UserUpdate
from app.services.user import UserService
from app.models.user import User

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


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Get current user information"""
    return current_user


@router.patch("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Update current user information"""
    user_service = UserService(db)
    updated_user = await user_service.update_user(current_user.id, user_update)
    return updated_user


@router.post("/switch-organization/{org_id}")
async def switch_organization(
    org_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Switch to a different organization"""
    user_service = UserService(db)
    success = await user_service.switch_organization(current_user.id, org_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot switch to specified organization"
        )
    
    return {"message": "Organization switched successfully"}
