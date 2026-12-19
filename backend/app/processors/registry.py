import os
from .base import ImageProcessor, ProcessorNotConfigured


def get_processor() -> ImageProcessor:
    """Fail closed until an explicitly reviewed adapter is installed.

    FACE_PROCESSOR is intentionally not dynamically imported from arbitrary
    module paths. Add a reviewed adapter here after its code and model-weight
    licenses, privacy terms, and safety behavior have been checked.
    """
    configured = os.getenv("FACE_PROCESSOR", "").strip()
    if not configured:
        raise ProcessorNotConfigured("No approved processor is configured")
    raise ProcessorNotConfigured(
        f"Processor '{configured}' is not in the reviewed adapter allowlist"
    )
