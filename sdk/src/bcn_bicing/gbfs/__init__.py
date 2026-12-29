"""Bicing's feeds in the open GBFS standard, as ``client.gbfs``."""

from . import v1, v2, v3
from ._async_section import AsyncGbfs
from ._inputs import Language
from ._section import Gbfs

__all__ = ["AsyncGbfs", "Gbfs", "Language", "v1", "v2", "v3"]
