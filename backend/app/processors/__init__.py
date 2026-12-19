"""Processor adapters for FaceSwap AI.

No image-manipulation engine is bundled or enabled by default.
"""
from .base import ImageProcessor, ProcessorNotConfigured
from .registry import get_processor

__all__ = ["ImageProcessor", "ProcessorNotConfigured", "get_processor"]
