from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from ..core.database import get_db
from ..core.security import get_current_user
from ..models.user import User
from ..models.server import Server
from ..models.metric import Metric
from ..models.alert import Alert  # <--- FIXED: Added missing import
from ..schemas.metric import MetricResponse, MetricsStats

router = APIRouter()

@router.get("/metrics/{server_id}")
async def get_server_metrics(
    server_id: int,
    metric_type: str = Query(..., pattern="^(cpu|ram|storage|temperature|network_rx|network_tx)$"),
    hours: int = Query(24, ge=1, le=168),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get historical metrics for a server."""
    # Check if server exists
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Server not found"
        )
    
    # Get metrics from the last N hours
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    
    metrics = db.query(Metric).filter(
        Metric.server_id == server_id,
        Metric.timestamp >= cutoff_time
    ).order_by(Metric.timestamp).all()
    
    # Prepare data based on metric type
    data = []
    for metric in metrics:
        value = getattr(metric, metric_type, 0)
        data.append({
            "timestamp": metric.timestamp.isoformat(),
            "value": value
        })
    
    return {
        "server_id": server_id,
        "server_name": server.name,
        "metric_type": metric_type,
        "data": data,
        "total_points": len(data)
    }

@router.get("/dashboard")
async def get_dashboard_data(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get dashboard summary data."""
    try:
        # Get server stats
        total_servers = db.query(Server).count()
        running_servers = db.query(Server).filter(Server.status == "running").count()
        error_servers = db.query(Server).filter(Server.status == "error").count()
        
        # Get overall metrics
        all_servers = db.query(Server).all()
        avg_cpu = sum(s.cpu_usage for s in all_servers) / len(all_servers) if all_servers else 0
        avg_ram = sum(s.ram_usage for s in all_servers) / len(all_servers) if all_servers else 0
        
        # Get recent alerts (last 24 hours)
        cutoff = datetime.utcnow() - timedelta(hours=24)
        recent_alerts = db.query(Alert).filter(Alert.created_at >= cutoff).count()
        
        # Get server list with current status
        servers = []
        for s in all_servers:
            # Handle potential Enum or String for status
            current_status = s.status.value if hasattr(s.status, 'value') else s.status
            servers.append({
                "id": s.id,
                "name": s.name,
                "cpu_usage": s.cpu_usage or 0,
                "ram_usage": s.ram_usage or 0,
                "storage_usage": s.storage_usage or 0,
                "status": current_status,
                "uptime": s.uptime or 0
            })
        
        return {
            "server_stats": {
                "total": total_servers,
                "running": running_servers,
                "error": error_servers
            },
            "average_metrics": {
                "cpu_usage": round(avg_cpu, 2),
                "ram_usage": round(avg_ram, 2)
            },
            "recent_alerts": recent_alerts,
            "servers": servers,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        # Log error to terminal to help debugging
        print(f"CRITICAL ERROR in Dashboard Data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

@router.get("/stats/{server_id}", response_model=MetricsStats)
async def get_server_stats(
    server_id: int,
    hours: int = Query(24, ge=1, le=168),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get statistical summary for a server."""
    # Check if server exists
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Server not found"
        )
    
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    metrics = db.query(Metric).filter(
        Metric.server_id == server_id,
        Metric.timestamp >= cutoff
    ).all()
    
    if not metrics:
        return MetricsStats(
            avg_cpu=0, max_cpu=0, min_cpu=0,
            avg_ram=0, max_ram=0, min_ram=0,
            avg_storage=0, max_storage=0, min_storage=0
        )
    
    cpu_values = [m.cpu_usage for m in metrics if m.cpu_usage is not None]
    ram_values = [m.ram_usage for m in metrics if m.ram_usage is not None]
    storage_values = [m.storage_usage for m in metrics if m.storage_usage is not None]
    
    # Helper to prevent div by zero
    def safe_avg(lst): return sum(lst) / len(lst) if lst else 0
    def safe_max(lst): return max(lst) if lst else 0
    def safe_min(lst): return min(lst) if lst else 0

    return MetricsStats(
        avg_cpu=safe_avg(cpu_values),
        max_cpu=safe_max(cpu_values),
        min_cpu=safe_min(cpu_values),
        avg_ram=safe_avg(ram_values),
        max_ram=safe_max(ram_values),
        min_ram=safe_min(ram_values),
        avg_storage=safe_avg(storage_values),
        max_storage=safe_max(storage_values),
        min_storage=safe_min(storage_values)
    )