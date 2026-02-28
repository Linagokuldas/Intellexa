from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class DashboardMetrics(BaseModel):
    connected_sources: int
    knowledge_nodes: int
    recent_changes: int
    risk_signals: int
    active_projects: int
    team_members: int


class ActivityItem(BaseModel):
    id: str
    type: str  # "requirement_changed", "deadline_updated", "task_created", "decision_made"
    description: str
    project_name: str
    timestamp: datetime
    severity: str  # "low", "medium", "high"
    user_id: Optional[str] = None


class Insight(BaseModel):
    id: str
    type: str  # "bottleneck", "risk", "opportunity", "trend"
    title: str
    description: str
    severity: str  # "low", "medium", "high"
    entities: List[str]
    recommendations: List[str]
    generated_at: datetime
    confidence: Optional[float] = None


class RiskSignal(BaseModel):
    id: str
    type: str
    title: str
    description: str
    severity: str
    entities: List[str]
    detected_at: datetime
    impact_score: float


class WeeklySummary(BaseModel):
    week_start: datetime
    week_end: datetime
    key_highlights: List[str]
    risk_alerts: List[str]
    project_updates: List[Dict[str, Any]]
    team_productivity: Dict[str, float]
    recommendations: List[str]


class Bottleneck(BaseModel):
    id: str
    type: str
    description: str
    affected_entities: List[str]
    impact_level: str
    suggested_actions: List[str]
    detected_at: datetime
