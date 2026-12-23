"""Not-found errors of the repositories.

The errors are defined next to their aggregate, in ``domain.models``;
they are re-exported here so callers can import them from one stable path.
"""

from domain.models.hero import NoHeroFound
from domain.models.team import NoTeamFound

__all__ = ["NoHeroFound", "NoTeamFound"]
