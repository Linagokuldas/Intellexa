from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import logging
import asyncio

from .base import BaseIngestionService

logger = logging.getLogger(__name__)


class NotionIngestionService(BaseIngestionService):
    """Notion ingestion service for pages, databases, and blocks"""
    
    def __init__(self, organization_id: str, config: Dict[str, Any]):
        super().__init__(organization_id, config)
        self.client = None
        self.token = config.get("token")
        self.databases = config.get("databases", [])
        self.pages = config.get("pages", [])
    
    async def authenticate(self) -> bool:
        """Authenticate with Notion API"""
        try:
            # TODO: Implement actual Notion client initialization
            # from notion_client import Client
            # 
            # self.client = Client(auth=self.token)
            # 
            # # Test authentication
            # self.client.users.me()
            
            # Mock authentication for now
            await asyncio.sleep(0.1)
            return True
            
        except Exception as e:
            logger.error(f"Notion authentication failed: {str(e)}")
            return False
    
    async def fetch_data(self, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Fetch pages and databases from Notion"""
        try:
            all_data = []
            
            # Fetch from databases
            for database_id in self.databases:
                pages = await self._fetch_database_pages(database_id, since)
                all_data.extend(pages)
            
            # Fetch individual pages
            for page_id in self.pages:
                page = await self._fetch_page(page_id)
                if page:
                    all_data.append(page)
            
            return all_data
            
        except Exception as e:
            logger.error(f"Failed to fetch Notion data: {str(e)}")
            raise
    
    async def _fetch_database_pages(self, database_id: str, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Fetch pages from a Notion database"""
        try:
            # TODO: Implement actual Notion API calls
            # pages = []
            # cursor = None
            # 
            # while True:
            #     query_params = {
            #         "database_id": database_id,
            #         "filter": {
            #             "timestamp": "last_edited_time",
            #             "last_edited_time": {
            #                 "on_or_after": since.isoformat() if since else "1970-01-01"
            #             }
            #         } if since else None
            #     }
            #     
            #     if cursor:
            #         query_params["start_cursor"] = cursor
            #     
            #     response = self.client.database.query(**query_params)
            #     pages.extend(response.get("results", []))
            #     
            #     if not response.get("has_more"):
            #         break
            #     
            #     cursor = response["next_cursor"]
            
            # Mock data for now
            mock_pages = [
                {
                    "type": "database_page",
                    "id": "page-123",
                    "properties": {
                        "Name": {
                            "title": [
                                {
                                    "text": {
                                        "content": "Authentication System Requirements"
                                    }
                                }
                            ]
                        },
                        "Status": {
                            "select": {
                                "name": "In Progress"
                            }
                        },
                        "Priority": {
                            "select": {
                                "name": "High"
                            }
                        },
                        "Assignee": {
                            "people": [
                                {
                                    "name": "John Doe",
                                    "email": "john@company.com"
                                }
                            ]
                        }
                    },
                    "created_time": "2024-02-15T10:00:00.000Z",
                    "last_edited_time": "2024-02-20T14:30:00.000Z",
                    "database_id": database_id,
                    "url": "https://notion.so/page-123"
                }
            ]
            
            return mock_pages
            
        except Exception as e:
            logger.error(f"Failed to fetch database pages from {database_id}: {str(e)}")
            return []
    
    async def _fetch_page(self, page_id: str) -> Optional[Dict[str, Any]]:
        """Fetch a specific Notion page"""
        try:
            # TODO: Implement actual Notion API call
            # page = self.client.pages.retrieve(page_id=page_id)
            # 
            # # Get page content blocks
            # blocks = self.client.blocks.children.list(block_id=page_id)
            # page["blocks"] = blocks.get("results", [])
            
            # Mock data for now
            mock_page = {
                "type": "page",
                "id": page_id,
                "properties": {
                    "title": {
                        "title": [
                            {
                                "text": {
                                    "content": "Security Audit Results"
                                }
                            }
                        ]
                    }
                },
                "created_time": "2024-02-18T09:00:00.000Z",
                "last_edited_time": "2024-02-19T16:45:00.000Z",
                "url": f"https://notion.so/{page_id}",
                "blocks": [
                    {
                        "type": "paragraph",
                        "paragraph": {
                            "text": [
                                {
                                    "text": {
                                        "content": "Security audit completed for the OAuth 2.0 implementation. All critical requirements have been met."
                                    }
                                }
                            ]
                        }
                    }
                ]
            }
            
            return mock_page
            
        except Exception as e:
            logger.error(f"Failed to fetch page {page_id}: {str(e)}")
            return None
    
    async def process_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process Notion data into knowledge graph entities"""
        processed_items = []
        
        for item in raw_data:
            try:
                if item.get("type") == "database_page":
                    # Process database page as task/document
                    entity = {
                        "type": "task",
                        "properties": {
                            "title": self._extract_title(item["properties"]),
                            "description": self._extract_description(item),
                            "status": self._extract_property(item["properties"], "Status"),
                            "priority": self._extract_property(item["properties"], "Priority"),
                            "assignee": self._extract_people(item["properties"], "Assignee"),
                            "created_date": self._parse_notion_date(item["created_time"]),
                            "updated_date": self._parse_notion_date(item["last_edited_time"]),
                            "database_id": item["database_id"],
                            "url": item["url"],
                            "source_type": "notion_database"
                        },
                        "source": "notion",
                        "source_id": item["id"],
                        "confidence": 0.9
                    }
                    processed_items.append(entity)
                    
                elif item.get("type") == "page":
                    # Process page as document
                    entity = {
                        "type": "document",
                        "properties": {
                            "title": self._extract_title(item["properties"]),
                            "content": self._extract_blocks_content(item.get("blocks", [])),
                            "created_date": self._parse_notion_date(item["created_time"]),
                            "updated_date": self._parse_notion_date(item["last_edited_time"]),
                            "url": item["url"],
                            "source_type": "notion_page"
                        },
                        "source": "notion",
                        "source_id": item["id"],
                        "confidence": 0.9
                    }
                    processed_items.append(entity)
                
                # Extract entities from content
                entities = await self._extract_entities_from_item(item)
                processed_items.extend(entities)
                
                # Create relationships
                relationships = await self._create_relationships_from_item(item)
                processed_items.extend(relationships)
                
            except Exception as e:
                logger.error(f"Failed to process Notion item {item.get('id')}: {str(e)}")
                continue
        
        return processed_items
    
    def _extract_title(self, properties: Dict[str, Any]) -> str:
        """Extract title from Notion properties"""
        for prop_name, prop_data in properties.items():
            if prop_data.get("title"):
                title_parts = prop_data["title"]
                if title_parts:
                    return title_parts[0]["text"]["content"]
        return "Untitled"
    
    def _extract_description(self, item: Dict[str, Any]) -> str:
        """Extract description from Notion item"""
        # Try to find a description property
        properties = item.get("properties", {})
        for prop_name, prop_data in properties.items():
            if "description" in prop_name.lower() and prop_data.get("rich_text"):
                return "".join([text["text"]["content"] for text in prop_data["rich_text"]])
        
        # Try to extract from blocks if available
        blocks = item.get("blocks", [])
        if blocks:
            return self._extract_blocks_content(blocks)
        
        return ""
    
    def _extract_property(self, properties: Dict[str, Any], property_name: str) -> Optional[str]:
        """Extract a specific property from Notion properties"""
        for prop_name, prop_data in properties.items():
            if property_name.lower() in prop_name.lower():
                if prop_data.get("select"):
                    return prop_data["select"]["name"]
                elif prop_data.get("rich_text"):
                    return "".join([text["text"]["content"] for text in prop_data["rich_text"]])
                elif prop_data.get("date"):
                    return prop_data["date"]["start"]
        return None
    
    def _extract_people(self, properties: Dict[str, Any], property_name: str) -> List[str]:
        """Extract people from a Notion property"""
        for prop_name, prop_data in properties.items():
            if property_name.lower() in prop_name.lower():
                if prop_data.get("people"):
                    return [person["name"] for person in prop_data["people"]]
        return []
    
    def _extract_blocks_content(self, blocks: List[Dict[str, Any]]) -> str:
        """Extract text content from Notion blocks"""
        content_parts = []
        
        for block in blocks:
            block_type = block.get("type")
            if block_type and block_type in block:
                block_data = block[block_type]
                if "text" in block_data:
                    for text_item in block_data["text"]:
                        if "text" in text_item:
                            content_parts.append(text_item["text"]["content"])
        
        return " ".join(content_parts)
    
    async def _extract_entities_from_item(self, item: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract entities from Notion item content"""
        entities = []
        content = ""
        
        # Extract content from properties and blocks
        if item.get("properties"):
            for prop_name, prop_data in item["properties"].items():
                if prop_data.get("title"):
                    for title_part in prop_data["title"]:
                        content += title_part["text"]["content"] + " "
                elif prop_data.get("rich_text"):
                    for text_part in prop_data["rich_text"]:
                        content += text_part["text"]["content"] + " "
        
        if item.get("blocks"):
            content += self._extract_blocks_content(item["blocks"])
        
        content = content.lower()
        
        # Extract people
        if "john" in content:
            entities.append({
                "type": "person",
                "properties": {
                    "name": "John Doe",
                    "role": "Team Member"
                },
                "source": "notion",
                "source_id": f"person_john_{item['id']}",
                "confidence": 0.7
            })
        
        # Extract systems/projects
        if "oauth" in content or "authentication" in content:
            entities.append({
                "type": "system",
                "properties": {
                    "name": "Authentication System",
                    "type": "OAuth 2.0"
                },
                "source": "notion",
                "source_id": f"system_auth_{item['id']}",
                "confidence": 0.8
            })
        
        return entities
    
    async def _create_relationships_from_item(self, item: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create relationships from Notion item"""
        relationships = []
        
        # Creation relationship
        relationships.append({
            "type": "CREATED",
            "properties": {
                "creation_date": self._parse_notion_date(item["created_time"]),
                "creation_context": "Notion page creation"
            },
            "source": "notion",
            "source_id": f"rel_creator_{item['id']}",
            "confidence": 0.9
        })
        
        # Update relationship
        if item["last_edited_time"] != item["created_time"]:
            relationships.append({
                "type": "UPDATED",
                "properties": {
                    "update_date": self._parse_notion_date(item["last_edited_time"]),
                    "update_type": "content_modification"
                },
                "source": "notion",
                "source_id": f"rel_updater_{item['id']}",
                "confidence": 0.9
            })
        
        return relationships
    
    def _parse_notion_date(self, date_str: str) -> str:
        """Parse Notion date format to ISO format"""
        try:
            # Notion format: 2024-02-20T14:30:00.000Z
            return datetime.fromisoformat(date_str.replace('Z', '+00:00')).isoformat()
        except:
            return date_str
    
    async def store_data(self, processed_data: List[Dict[str, Any]]) -> bool:
        """Store processed data in Neo4j knowledge graph"""
        try:
            # TODO: Implement actual Neo4j storage
            logger.info(f"Storing {len(processed_data)} Notion items in knowledge graph")
            await asyncio.sleep(0.1)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to store Notion data: {str(e)}")
            return False
