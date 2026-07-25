from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class MetricBase(BaseModel):
    server_id: int
    cpu_usage: float
    ram_usage: float
    storage_usage: float
    temperature: Optional[float] = None
    network_rx: float
    network_tx: float

class MetricCreate(MetricBase):
    pass

class MetricResponse(MetricBase):
    id: int
    timestamp: datetime
    
    class Config:
        from_attributes = True

class MetricsStats(BaseModel):
    avg_cpu: float
    max_cpu: float
    min_cpu: float
    avg_ram: float
    max_ram: float
    min_ram: float
    avg_storage: float
    max_storage: float
    min_storage: float