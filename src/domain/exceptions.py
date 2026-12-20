"""Public home of the domain's rule violations.

The concrete errors live next to the aggregate they protect, in
``src.domain.models``; they are re-exported here so callers can import them
from one stable path.
"""

from src.domain.models.errors import DomainError
from src.domain.models.hero import HeroAlreadyExistsError, NoHeroFound
from src.domain.models.team import NoTeamFound, TeamAlreadyExistsError

__all__ = [
    "DomainError",
    "HeroAlreadyExistsError",
    "NoHeroFound",
    "NoTeamFound",
    "TeamAlreadyExistsError",
]
