from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class ChatFilters(BaseModel):
    time_range: Optional[Dict[str, str]] = None
    project: Optional[str] = None
    team: Optional[str] = None
    source: Optional[str] = None


class SourceReference(BaseModel):
    id: str
    type: str
    title: str
    url: Optional[str] = None
    snippet: str
    timestamp: datetime
    confidence: float


class ChatMessage(BaseModel):
    id: str
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime
    sources: Optional[List[SourceReference]] = None
    confidence: Optional[float] = None
    filters: Optional[ChatFilters] = None


class ChatRequest(BaseModel):
    message: str
    filters: Optional[ChatFilters] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    message: ChatMessage
    related_entities: Optional[List[Dict[str, Any]]] = None
    suggested_questions: Optional[List[str]] = None
