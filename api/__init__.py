# API routes initialization
from .auth import router as auth_router
from .servers import router as servers_router
from .databases import router as databases_router
from .alerts import router as alerts_router
from .backup import router as backup_router
from .monitoring import router as monitoring_router

__all__ = [
    'auth_router',
    'servers_router',
    'databases_router',
    'alerts_router',
    'backup_router',
    'monitoring_router'
]