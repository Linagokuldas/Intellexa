from sqlalchemy import Column, String, DateTime, Boolean, Text, Enum, Integer
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.core.database import Base


class PlanType(enum.Enum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class Organization(Base):
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    domain = Column(String(255), nullable=True, unique=True)
    logo_url = Column(String(500), nullable=True)
    
    # Plan
    plan = Column(Enum(PlanType), default=PlanType.FREE, nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    users = relationship("User", back_populates="organization")
    integrations = relationship("Integration", back_populates="organization")
    
    def __repr__(self):
        return f"<Organization(id={self.id}, name={self.name}, plan={self.plan})>"
