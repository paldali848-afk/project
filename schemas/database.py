from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from ..models.database_instance import DatabaseType

class DatabaseBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    db_type: DatabaseType
    host: str = Field(..., min_length=1, max_length=255)
    port: int = Field(..., ge=1, le=65535)
    username: Optional[str] = None
    password: Optional[str] = None
    database_name: Optional[str] = None

class DatabaseCreate(DatabaseBase):
    pass

class DatabaseUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    host: Optional[str] = Field(None, min_length=1, max_length=255)
    port: Optional[int] = Field(None, ge=1, le=65535)
    username: Optional[str] = None
    password: Optional[str] = None
    database_name: Optional[str] = None

class DatabaseResponse(DatabaseBase):
    id: int
    active_connections: int
    max_connections: int
    query_latency: float
    qps: float
    cache_hit_ratio: float
    storage_used: float
    storage_total: float
    status: str
    version: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True