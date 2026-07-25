from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, Text
from sqlalchemy.sql import func
from ..core.database import Base
import enum

class ServerStatus(str, enum.Enum):
    RUNNING = "running"
    STOPPED = "stopped"
    ERROR = "error"
    UNKNOWN = "unknown"

class Server(Base):
    __tablename__ = "servers"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Identification
    type = Column(String(50))             # Added: Physical / Virtual
    name = Column(String(100), nullable=False)
    hostname = Column(String(255), nullable=False)
    ip_address = Column(String(45), nullable=False)
    
    # Business Logic
    process = Column(String(100))         # Added
    sub_process = Column(String(100))     # Added
    
    # OS & Platform
    os_type = Column(String(50))          # SERVER OS
    os_platform = Column(String(50))      # Added: e.g. x64
    model_name = Column(String(100))      # Added
    
    # Hardware Specs
    threads = Column(Integer)             # Added
    cpu_cores = Column(Integer)
    total_ram = Column(String(50))        # Changed to String to match your "GB/MB" UI
    total_storage = Column(String(50))    # Changed to String to match your "Storage" UI
    configurations = Column(Text)         # Added: Notes field
    
    # Inventory
    serial_number = Column(String(100))   # Added
    vendor = Column(String(100))          # Added
    ownership = Column(String(100))       # Added
    location = Column(String(100))        # Added

    # Current metrics
    cpu_usage = Column(Float, default=0.0)
    ram_usage = Column(Float, default=0.0)
    storage_usage = Column(Float, default=0.0)
    temperature = Column(Float, nullable=True)
    network_rx = Column(Float, default=0.0)
    network_tx = Column(Float, default=0.0)
    
    status = Column(String(20), default="running") # Simplified to String to avoid Enum import loops
    uptime = Column(Integer, default=0)
    last_heartbeat = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    def __repr__(self):
        return f"<Server {self.name}>"