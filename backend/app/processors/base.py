from abc import ABC, abstractmethod
from pathlib import Path


class ProcessorNotConfigured(RuntimeError):
    """Raised when no approved image processor is configured."""


class ImageProcessor(ABC):
    """Contract for a separately licensed, consent-based image processor.

    Implementations must not impersonate people or create deceptive material.
    They must preserve provenance metadata and return an output path inside
    the job's private output directory.
    """

    name: str
    version: str
    license_id: str

    @abstractmethod
    async def process(self, source: Path, target: Path, output_dir: Path) -> Path:
        """Process authorized images and return the generated image path."""
        raise NotImplementedError
