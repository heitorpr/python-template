__all__ = ["app_router", "hero_router", "team_router"]

from src.core.api.routes.app import router as app_router
from src.core.api.routes.hero import router as hero_router
from src.core.api.routes.team import router as team_router
