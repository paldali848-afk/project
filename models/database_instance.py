from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base
import enum

class DatabaseType(str, enum.Enum):
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    MONGODB = "mongodb"
    REDIS = "redis"
    ORACLE = "oracle"
    MSSQL = "mssql"

class DatabaseInstance(Base):
    __tablename__ = "database_instances"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    db_type = Column(Enum(DatabaseType), nullable=False)
    host = Column(String(255), nullable=False)
    port = Column(Integer, nullable=False)
    username = Column(String(100))
    password = Column(String(255))
    database_name = Column(String(100))
    
    # Metrics
    active_connections = Column(Integer, default=0)
    max_connections = Column(Integer, default=100)
    query_latency = Column(Float, default=0.0)  # ms
    qps = Column(Float, default=0.0)  # Queries per second
    cache_hit_ratio = Column(Float, default=0.0)  # percentage
    storage_used = Column(Float, default=0.0)  # MB
    storage_total = Column(Float, default=0.0)  # MB
    
    status = Column(String(20), default="running")
    version = Column(String(20))
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    
    # Relationships
    backups = relationship("Backup", back_populates="database")
    
    def __repr__(self):
        return f"<Database {self.name}>"