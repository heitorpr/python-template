"""Not-found errors of the repositories.

The errors are defined next to their aggregate, in ``src.domain.models``;
they are re-exported here so callers can import them from one stable path.
"""

from src.domain.models.hero import NoHeroFound
from src.domain.models.team import NoTeamFound

__all__ = ["NoHeroFound", "NoTeamFound"]
