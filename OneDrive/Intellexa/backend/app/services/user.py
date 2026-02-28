from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.user import User
from app.schemas.auth import UserUpdate


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def update_user(self, user_id: str, user_update: UserUpdate) -> User:
        user = await self.get_user_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        # Update fields
        if user_update.name is not None:
            user.name = user_update.name
        if user_update.avatar_url is not None:
            user.avatar_url = user_update.avatar_url
        
        await self.db.commit()
        await self.db.refresh(user)
        
        return user
    
    async def switch_organization(self, user_id: str, org_id: str) -> bool:
        user = await self.get_user_by_id(user_id)
        if not user:
            return False
        
        # TODO: Verify user has access to the organization
        # For now, just update the organization_id
        user.organization_id = org_id
        await self.db.commit()
        
        return True
