"""Compatibility shim; the canonical module is src.core.api.signing."""

from src.core.api.signing import generate_signature, signing

__all__ = ["generate_signature", "signing"]
