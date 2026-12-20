"""Compatibility shim; the canonical package is src.domain.services."""

from src.domain.services import HeroService, TeamService

__all__ = ["HeroService", "TeamService"]
