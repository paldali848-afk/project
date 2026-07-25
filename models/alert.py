from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base
import enum

class AlertSeverity(str, enum.Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"

class AlertStatus(str, enum.Enum):
    NEW = "new"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    severity = Column(Enum(AlertSeverity), nullable=False)
    type = Column(String(50), nullable=False)
    message = Column(Text, nullable=False)
    
    server_id = Column(Integer, ForeignKey("servers.id"), nullable=True)
    database_id = Column(Integer, ForeignKey("database_instances.id"), nullable=True)
    
    status = Column(Enum(AlertStatus), default=AlertStatus.NEW)
    acknowledged_by = Column(String(100), nullable=True)
    acknowledged_at = Column(DateTime, nullable=True)
    resolved_by = Column(String(100), nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    
    value = Column(Float, nullable=True)
    threshold = Column(Float, nullable=True)
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    
    # Relationships
    server = relationship("Server")
    database = relationship("DatabaseInstance")
    
    def __repr__(self):
        return f"<Alert {self.id}: {self.severity}>"