from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from ..models.backup import BackupStatus, BackupType

class BackupBase(BaseModel):
    database_id: int
    backup_type: BackupType = BackupType.FULL
    storage_location: Optional[str] = None

class BackupCreate(BackupBase):
    pass

class BackupUpdate(BaseModel):
    status: Optional[BackupStatus] = None
    backup_size: Optional[float] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None

class BackupResponse(BackupBase):
    id: int
    backup_file: str
    backup_size: float
    status: BackupStatus
    started_at: datetime
    completed_at: Optional[datetime]
    restored_at: Optional[datetime]
    restored_by: Optional[str]
    error_message: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class BackupRestore(BaseModel):
    target_database_id: Optional[int] = None
    restore_options: Optional[dict] = None

class BackupSchedule(BaseModel):
    id: Optional[int] = None
    database_id: int
    backup_type: BackupType
    schedule: str  # cron expression or interval
    retention_days: int = 30
    enabled: bool = True
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None