"""Ports of the domain.

A port is a contract the domain defines and the infrastructure must satisfy.
The domain depends on the port; the composition root wires in the concrete
implementation.
"""

__all__ = ["UnitOfWork"]

from src.domain.ports.unit_of_work import UnitOfWork
