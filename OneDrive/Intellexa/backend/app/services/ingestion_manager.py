from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
import asyncio

from .ingestion import BaseIngestionService, SlackIngestionService, JiraIngestionService, ConfluenceIngestionService, GitHubIngestionService, GoogleDriveIngestionService, NotionIngestionService

logger = logging.getLogger(__name__)


class IngestionManager:
    """Manages all data ingestion services"""
    
    def __init__(self):
        self.services: Dict[str, BaseIngestionService] = {}
        self.service_registry = {
            "slack": SlackIngestionService,
            "jira": JiraIngestionService,
            "confluence": ConfluenceIngestionService,
            "github": GitHubIngestionService,
            "google_drive": GoogleDriveIngestionService,
            "notion": NotionIngestionService,
            # Add more services as needed
        }
    
    def register_service(self, integration_type: str, organization_id: str, config: Dict[str, Any]) -> bool:
        """Register an ingestion service"""
        try:
            if integration_type not in self.service_registry:
                logger.error(f"Unsupported integration type: {integration_type}")
                return False
            
            service_class = self.service_registry[integration_type]
            service = service_class(organization_id, config)
            
            service_key = f"{organization_id}_{integration_type}"
            self.services[service_key] = service
            
            logger.info(f"Registered {integration_type} service for organization {organization_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to register {integration_type} service: {str(e)}")
            return False
    
    def unregister_service(self, organization_id: str, integration_type: str) -> bool:
        """Unregister an ingestion service"""
        try:
            service_key = f"{organization_id}_{integration_type}"
            if service_key in self.services:
                del self.services[service_key]
                logger.info(f"Unregistered {integration_type} service for organization {organization_id}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Failed to unregister {integration_type} service: {str(e)}")
            return False
    
    async def sync_service(self, organization_id: str, integration_type: str, since: Optional[datetime] = None) -> Dict[str, Any]:
        """Sync a specific service"""
        try:
            service_key = f"{organization_id}_{integration_type}"
            if service_key not in self.services:
                return {
                    "success": False,
                    "error": f"Service {integration_type} not found for organization {organization_id}"
                }
            
            service = self.services[service_key]
            result = await service.sync(since)
            
            logger.info(f"Sync completed for {integration_type} service: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to sync {integration_type} service: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def sync_all_services(self, organization_id: str, since: Optional[datetime] = None) -> Dict[str, Any]:
        """Sync all services for an organization"""
        try:
            results = {}
            total_items_processed = 0
            successful_syncs = 0
            failed_syncs = 0
            
            # Find all services for this organization
            org_services = {
                key.split('_', 1)[1]: service
                for key, service in self.services.items()
                if key.startswith(f"{organization_id}_")
            }
            
            # Run syncs concurrently
            tasks = []
            for integration_type, service in org_services.items():
                task = self._sync_service_with_error_handling(integration_type, service, since)
                tasks.append(task)
            
            if tasks:
                sync_results = await asyncio.gather(*tasks, return_exceptions=True)
                
                for i, result in enumerate(sync_results):
                    integration_type = list(org_services.keys())[i]
                    
                    if isinstance(result, Exception):
                        results[integration_type] = {
                            "success": False,
                            "error": str(result)
                        }
                        failed_syncs += 1
                    else:
                        results[integration_type] = result
                        if result.get("success"):
                            successful_syncs += 1
                            total_items_processed += result.get("items_processed", 0)
                        else:
                            failed_syncs += 1
            
            return {
                "success": failed_syncs == 0,
                "results": results,
                "summary": {
                    "total_services": len(org_services),
                    "successful_syncs": successful_syncs,
                    "failed_syncs": failed_syncs,
                    "total_items_processed": total_items_processed
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to sync all services for organization {organization_id}: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _sync_service_with_error_handling(self, integration_type: str, service: BaseIngestionService, since: Optional[datetime] = None):
        """Helper method to handle sync errors gracefully"""
        try:
            return await service.sync(since)
        except Exception as e:
            logger.error(f"Sync error for {integration_type}: {str(e)}")
            return e
    
    async def test_service_connection(self, organization_id: str, integration_type: str) -> Dict[str, Any]:
        """Test connection to a specific service"""
        try:
            service_key = f"{organization_id}_{integration_type}"
            if service_key not in self.services:
                return {
                    "success": False,
                    "error": f"Service {integration_type} not found for organization {organization_id}"
                }
            
            service = self.services[service_key]
            result = await service.test_connection()
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to test {integration_type} service connection: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_service_status(self, organization_id: str) -> Dict[str, Any]:
        """Get status of all services for an organization"""
        try:
            org_services = {}
            for key, service in self.services.items():
                if key.startswith(f"{organization_id}_"):
                    integration_type = key.split('_', 1)[1]
                    org_services[integration_type] = {
                        "registered": True,
                        "last_sync": service.last_sync.isoformat() if service.last_sync else None
                    }
            
            return {
                "success": True,
                "services": org_services
            }
            
        except Exception as e:
            logger.error(f"Failed to get service status: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def cleanup_old_data(self, organization_id: str, days_to_keep: int = 90) -> Dict[str, Any]:
        """Clean up old data from knowledge graph"""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days_to_keep)
            
            # TODO: Implement actual cleanup logic
            # This would involve:
            # 1. Finding nodes older than cutoff date
            # 2. Checking if they have any recent relationships
            # 3. Safely removing old, unused nodes
            # 4. Updating statistics
            
            logger.info(f"Cleaning up data older than {cutoff_date} for organization {organization_id}")
            await asyncio.sleep(0.1)  # Mock cleanup
            
            return {
                "success": True,
                "cutoff_date": cutoff_date.isoformat(),
                "message": "Cleanup completed successfully"
            }
            
        except Exception as e:
            logger.error(f"Failed to cleanup old data: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }


# Global ingestion manager instance
ingestion_manager = IngestionManager()
