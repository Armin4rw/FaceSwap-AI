import os

from .base import ImageProcessor, ProcessorNotConfigured


def get_processor() -> ImageProcessor:
    """Return only the explicitly reviewed built-in processor."""
    configured = os.getenv("FACE_PROCESSOR", "mediapipe-opencv").strip()
    if configured != "mediapipe-opencv":
        raise ProcessorNotConfigured(
            f"Processor '{configured}' is not in the reviewed adapter allowlist"
        )
    from .mediapipe_opencv import MediaPipeOpenCVProcessor
    return MediaPipeOpenCVProcessor()
