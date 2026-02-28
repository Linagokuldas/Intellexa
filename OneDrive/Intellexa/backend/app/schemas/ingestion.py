from pydantic import BaseModel
from typing import Optional


class SyncRequest(BaseModel):
    since: Optional[str] = None  # ISO format datetime string
    async_mode: bool = True


class SyncResponse(BaseModel):
    success: bool
    message: str
    items_processed: int
    last_sync: Optional[str] = None


class TestConnectionResponse(BaseModel):
    success: bool
    message: str
