from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.integration import Integration, IntegrationType, IntegrationStatus
from app.schemas.integration import IntegrationCreate, IntegrationUpdate


class IntegrationService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_integrations_by_org(self, org_id: str) -> List[Integration]:
        result = await self.db.execute(
            select(Integration).where(Integration.organization_id == org_id)
        )
        return result.scalars().all()
    
    async def get_integration_by_id(self, integration_id: str) -> Optional[Integration]:
        result = await self.db.execute(
            select(Integration).where(Integration.id == integration_id)
        )
        return result.scalar_one_or_none()
    
    async def create_integration(self, integration_data: IntegrationCreate, org_id: str) -> Integration:
        integration = Integration(
            name=integration_data.name,
            type=IntegrationType(integration_data.type),
            configuration=integration_data.configuration,
            organization_id=org_id
        )
        self.db.add(integration)
        await self.db.commit()
        await self.db.refresh(integration)
        
        return integration
    
    async def update_integration(self, integration_id: str, integration_update: IntegrationUpdate) -> Integration:
        integration = await self.get_integration_by_id(integration_id)
        if not integration:
            raise ValueError("Integration not found")
        
        # Update fields
        if integration_update.name is not None:
            integration.name = integration_update.name
        if integration_update.configuration is not None:
            integration.configuration = integration_update.configuration
        if integration_update.status is not None:
            integration.status = IntegrationStatus(integration_update.status)
        if integration_update.sync_frequency is not None:
            integration.sync_frequency = integration_update.sync_frequency
        
        await self.db.commit()
        await self.db.refresh(integration)
        
        return integration
    
    async def delete_integration(self, integration_id: str) -> bool:
        integration = await self.get_integration_by_id(integration_id)
        if not integration:
            return False
        
        await self.db.delete(integration)
        await self.db.commit()
        
        return True
    
    async def trigger_sync(self, integration_id: str) -> bool:
        integration = await self.get_integration_by_id(integration_id)
        if not integration:
            return False
        
        # TODO: Trigger background sync job
        # For now, just update the status
        integration.status = IntegrationStatus.SYNCING
        await self.db.commit()
        
        return True
