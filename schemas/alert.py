from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from ..models.alert import AlertSeverity, AlertStatus

class AlertBase(BaseModel):
    severity: AlertSeverity
    type: str = Field(..., max_length=50)
    message: str = Field(..., max_length=500)
    server_id: Optional[int] = None
    database_id: Optional[int] = None
    value: Optional[float] = None
    threshold: Optional[float] = None

class AlertCreate(AlertBase):
    pass

class AlertUpdate(BaseModel):
    status: Optional[AlertStatus] = None
    acknowledged_by: Optional[str] = None
    resolved_by: Optional[str] = None
    message: Optional[str] = Field(None, max_length=500)

class AlertResponse(AlertBase):
    id: int
    status: AlertStatus
    acknowledged_by: Optional[str]
    acknowledged_at: Optional[datetime]
    resolved_by: Optional[str]
    resolved_at: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class AlertStats(BaseModel):
    total: int
    critical: int
    warning: int
    info: int
    new: int
    acknowledged: int
    resolved: int

class AlertRule(BaseModel):
    id: Optional[int] = None
    name: str
    metric: str  # cpu, ram, storage, etc.
    condition: str  # gt, lt, eq, gte, lte
    threshold: float
    severity: AlertSeverity
    enabled: bool = True
    notification_channels: list[str] = ["email"]