from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index
from sqlalchemy.sql import func
from ..core.database import Base

class Metric(Base):
    __tablename__ = "metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    server_id = Column(Integer, ForeignKey("servers.id"), nullable=False)
    
    # Metrics
    cpu_usage = Column(Float)
    ram_usage = Column(Float)
    storage_usage = Column(Float)
    temperature = Column(Float, nullable=True)
    network_rx = Column(Float)
    network_tx = Column(Float)
    
    timestamp = Column(DateTime, server_default=func.now())
    
    # Index for faster queries
    __table_args__ = (
        Index('ix_metrics_server_timestamp', 'server_id', 'timestamp'),
    )