"""Minimal OpenTelemetry local stack validation."""

from .core import validate_collector, validate_compose, validate_prometheus, validate_stack

__version__ = "0.1.0"
__all__ = ["validate_collector", "validate_compose", "validate_prometheus", "validate_stack"]
