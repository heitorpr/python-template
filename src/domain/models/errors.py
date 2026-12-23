"""Base class of the domain's rule violations.

It lives in a dedicated module so each aggregate module can define its
concrete errors next to the model they protect without importing the other.
"""


class DomainError(Exception):
    """Base class for domain rule violations."""
