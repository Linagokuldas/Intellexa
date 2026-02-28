from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.organization import Organization, PlanType


class OrganizationService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_organization_by_id(self, org_id: str) -> Optional[Organization]:
        result = await self.db.execute(
            select(Organization).where(Organization.id == org_id)
        )
        return result.scalar_one_or_none()
    
    async def create_organization(self, name: str, creator_id: str) -> Organization:
        organization = Organization(
            name=name,
            plan=PlanType.FREE
        )
        self.db.add(organization)
        await self.db.commit()
        await self.db.refresh(organization)
        
        return organization
