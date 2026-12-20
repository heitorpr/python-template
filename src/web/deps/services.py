"""Compatibility shim; the canonical module is src.core.deps.services."""

from src.core.deps.services import get_hero_service, get_team_service

__all__ = ["get_hero_service", "get_team_service"]
