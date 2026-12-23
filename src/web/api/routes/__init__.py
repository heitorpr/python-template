__all__ = ["app_router", "hero_router", "team_router"]

from src.web.api.routes.app import router as app_router
from src.web.api.routes.hero import router as hero_router
from src.web.api.routes.team import router as team_router
