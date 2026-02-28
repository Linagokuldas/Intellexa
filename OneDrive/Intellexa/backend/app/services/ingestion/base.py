from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class BaseIngestionService(ABC):
    """Base class for all ingestion services"""
    
    def __init__(self, organization_id: str, config: Dict[str, Any]):
        self.organization_id = organization_id
        self.config = config
        self.last_sync = None
    
    @abstractmethod
    async def authenticate(self) -> bool:
        """Authenticate with the external service"""
        pass
    
    @abstractmethod
    async def fetch_data(self, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Fetch data from the external service"""
        pass
    
    @abstractmethod
    async def process_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process raw data into knowledge graph entities"""
        pass
    
    @abstractmethod
    async def store_data(self, processed_data: List[Dict[str, Any]]) -> bool:
        """Store processed data in the knowledge graph"""
        pass
    
    async def sync(self, since: Optional[datetime] = None) -> Dict[str, Any]:
        """Perform full sync process"""
        try:
            # Authenticate
            if not await self.authenticate():
                raise Exception("Authentication failed")
            
            # Fetch data
            logger.info(f"Fetching data from {self.__class__.__name__}")
            raw_data = await self.fetch_data(since)
            
            # Process data
            logger.info(f"Processing {len(raw_data)} items")
            processed_data = await self.process_data(raw_data)
            
            # Store data
            logger.info(f"Storing {len(processed_data)} processed items")
            success = await self.store_data(processed_data)
            
            self.last_sync = datetime.utcnow()
            
            return {
                "success": success,
                "items_processed": len(processed_data),
                "last_sync": self.last_sync.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Sync failed for {self.__class__.__name__}: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "last_sync": self.last_sync.isoformat() if self.last_sync else None
            }
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test connection to the external service"""
        try:
            auth_success = await self.authenticate()
            return {
                "success": auth_success,
                "message": "Connection successful" if auth_success else "Authentication failed"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
