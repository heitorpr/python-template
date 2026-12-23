"""Public home of the domain's rule violations.

The concrete errors live next to the aggregate they protect, in
``domain.models``; they are re-exported here so callers can import them
from one stable path.
"""

from domain.models.errors import DomainError
from domain.models.hero import HeroAlreadyExistsError, NoHeroFound
from domain.models.team import NoTeamFound, TeamAlreadyExistsError

__all__ = [
    "DomainError",
    "HeroAlreadyExistsError",
    "NoHeroFound",
    "NoTeamFound",
    "TeamAlreadyExistsError",
]
