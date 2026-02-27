"""API routes package."""

from .claims import router as claims_router
from .fraud import router as fraud_router

__all__ = ["claims_router", "fraud_router"]
