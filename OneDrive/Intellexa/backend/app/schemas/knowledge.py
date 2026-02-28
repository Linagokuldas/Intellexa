from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class KnowledgeNode(BaseModel):
    id: str
    type: str
    properties: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    source: str
    confidence: float


class KnowledgeEdge(BaseModel):
    id: str
    source_id: str
    target_id: str
    type: str
    properties: Dict[str, Any]
    created_at: datetime
    valid_from: datetime
    valid_to: Optional[datetime] = None
    source: str
    confidence: float


class GraphNode(BaseModel):
    id: str
    label: str
    type: str
    size: Optional[int] = None
    color: Optional[str] = None
    x: Optional[float] = None
    y: Optional[float] = None
    properties: Optional[Dict[str, Any]] = None


class GraphEdge(BaseModel):
    id: str
    source: str
    target: str
    type: str
    label: Optional[str] = None
    width: Optional[int] = None
    color: Optional[str] = None
    properties: Optional[Dict[str, Any]] = None


class GraphData(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    total_nodes: int
    total_edges: int


class GraphQueryRequest(BaseModel):
    node_types: Optional[List[str]] = None
    edge_types: Optional[List[str]] = None
    center_node_id: Optional[str] = None
    depth: int = 2
    limit: int = 100
    time_range: Optional[Dict[str, str]] = None
    filters: Optional[Dict[str, Any]] = None


class TimelineEvent(BaseModel):
    id: str
    timestamp: datetime
    type: str
    description: str
    entities: List[str]
    impact: str  # "low", "medium", "high"
    sources: List[Dict[str, Any]]
