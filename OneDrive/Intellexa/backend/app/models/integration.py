from sqlalchemy import Column, String, DateTime, Boolean, Text, Enum, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from app.core.database import Base


class IntegrationType(enum.Enum):
    SLACK = "slack"
    JIRA = "jira"
    CONFLUENCE = "confluence"
    GITHUB = "github"
    GOOGLE_DRIVE = "google_drive"
    NOTION = "notion"


class IntegrationStatus(enum.Enum):
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    ERROR = "error"
    SYNCING = "syncing"


class Integration(Base):
    __tablename__ = "integrations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    type = Column(Enum(IntegrationType), nullable=False)
    status = Column(Enum(IntegrationStatus), default=IntegrationStatus.DISCONNECTED, nullable=False)
    
    # Configuration (encrypted)
    configuration = Column(JSON, nullable=False, default=dict)
    
    # Sync information
    last_sync = Column(DateTime, nullable=True)
    next_sync = Column(DateTime, nullable=True)
    sync_frequency = Column(String(50), default="hourly", nullable=False)
    
    # Organization relationship
    organization_id = Column(UUID(as_uuid=True), nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Error information
    last_error = Column(Text, nullable=True)
    error_count = Column(String(50), default="0", nullable=False)
    
    # Relationships
    organization = relationship("Organization", back_populates="integrations")
    
    def __repr__(self):
        return f"<Integration(id={self.id}, type={self.type}, status={self.status})>"
