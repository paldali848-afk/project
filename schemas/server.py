from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime

class ServerBase(BaseModel):
    # Pydantic v2 configuration to allow fields starting with "model_"
    model_config = ConfigDict(protected_namespaces=())

    name: str
    hostname: str
    ip_address: str
    type: Optional[str] = None
    status: str = "running"
    process: Optional[str] = None
    sub_process: Optional[str] = None
    os_type: Optional[str] = None
    os_platform: Optional[str] = None
    model_name: Optional[str] = None
    threads: Optional[int] = None
    cpu_cores: Optional[int] = None
    total_ram: Optional[str] = None
    total_storage: Optional[str] = None
    configurations: Optional[str] = None
    serial_number: Optional[str] = None
    vendor: Optional[str] = None
    ownership: Optional[str] = None
    location: Optional[str] = None

# Used for POST (Creating a new server)
class ServerCreate(ServerBase):
    pass

# Used for PUT (Updating an existing server) - THIS WAS MISSING
class ServerUpdate(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    
    name: Optional[str] = None
    hostname: Optional[str] = None
    ip_address: Optional[str] = None
    type: Optional[str] = None
    status: Optional[str] = None
    process: Optional[str] = None
    sub_process: Optional[str] = None
    os_type: Optional[str] = None
    os_platform: Optional[str] = None
    model_name: Optional[str] = None
    threads: Optional[int] = None
    cpu_cores: Optional[int] = None
    total_ram: Optional[str] = None
    total_storage: Optional[str] = None
    configurations: Optional[str] = None
    serial_number: Optional[str] = None
    vendor: Optional[str] = None
    ownership: Optional[str] = None
    location: Optional[str] = None

# Used for API Responses
class ServerResponse(ServerBase):
    id: int
    cpu_usage: float = 0.0
    ram_usage: float = 0.0
    storage_usage: float = 0.0
    uptime: int = 0
    temperature: Optional[float] = None
    network_rx: float = 0.0
    network_tx: float = 0.0
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ServerAction(BaseModel):
    action: str = Field(..., pattern='^(start|stop|restart)$')