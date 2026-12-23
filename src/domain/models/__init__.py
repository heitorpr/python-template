"""
Only the database representation models should be add on this all file path.
The support models like, create, update, should not be included here.
"""

__all__ = ["Hero", "Team"]

from domain.models.hero import Hero
from domain.models.team import Team
