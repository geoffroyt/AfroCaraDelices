from .auth import router as auth_router
from .restaurants import router as restaurants_router
from .plats import router as plats_router
from .commandes import router as commandes_router
from .admin import router as admin_router

__all__ = [
    "auth_router",
    "restaurants_router",
    "plats_router",
    "commandes_router",
    "admin_router",
]