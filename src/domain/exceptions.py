"""Domain rule violations.

These exceptions carry the domain meaning of a failure. They know nothing
about HTTP; the transport layer maps them to status codes and responses.
"""


class DomainError(Exception):
    """Base class for domain rule violations."""


class HeroAlreadyExistsError(DomainError):
    def __init__(self) -> None:
        super().__init__("Hero already exists")


class TeamAlreadyExistsError(DomainError):
    def __init__(self) -> None:
        super().__init__("Team already exists")
