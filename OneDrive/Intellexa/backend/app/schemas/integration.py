from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class IntegrationBase(BaseModel):
    name: str
    type: str
    configuration: Optional[Dict[str, Any]] = {}


class IntegrationCreate(IntegrationBase):
    pass


class IntegrationUpdate(BaseModel):
    name: Optional[str] = None
    configuration: Optional[Dict[str, Any]] = None
    status: Optional[str] = None
    sync_frequency: Optional[str] = None


class IntegrationResponse(IntegrationBase):
    id: str
    status: str
    last_sync: Optional[datetime] = None
    next_sync: Optional[datetime] = None
    sync_frequency: str
    organization_id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    last_error: Optional[str] = None
    error_count: str
    
    class Config:
        from_attributes = True
