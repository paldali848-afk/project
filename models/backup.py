from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base
import enum

class BackupStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RESTORED = "restored"

class BackupType(str, enum.Enum):
    FULL = "full"
    DIFFERENTIAL = "differential"
    INCREMENTAL = "incremental"

class Backup(Base):
    __tablename__ = "backups"
    
    id = Column(Integer, primary_key=True, index=True)
    database_id = Column(Integer, ForeignKey("database_instances.id"), nullable=False)
    
    backup_type = Column(Enum(BackupType), default=BackupType.FULL)
    backup_file = Column(String(500), nullable=False)
    backup_size = Column(Float, default=0.0)  # MB
    storage_location = Column(String(500))
    
    status = Column(Enum(BackupStatus), default=BackupStatus.PENDING)
    
    started_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime, nullable=True)
    
    restored_at = Column(DateTime, nullable=True)
    restored_by = Column(String(100), nullable=True)
    
    error_message = Column(Text, nullable=True)
    
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    database = relationship("DatabaseInstance", back_populates="backups")
    
    def __repr__(self):
        return f"<Backup {self.id}: {self.database_id}>"