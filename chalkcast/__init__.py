"""Create animated explainer videos from short scripts."""

from importlib.metadata import PackageNotFoundError, version

from .api import Video
from .characters import build_character

try:
    __version__ = version("chalkcast-video")
except PackageNotFoundError:
    __version__ = "0+uninstalled"

__all__ = ["Video", "build_character", "__version__"]
