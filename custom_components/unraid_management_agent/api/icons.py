"""
Resource icon validation shared by the client and its consumers.

The agent serves local Docker and VM icons from ``/{docker,vm}/{id}/icon``
(raster only, at most 2 MiB). Consumers re-serve those bytes on their own
origin, so every payload is checked again here: the declared type must be on
the raster allowlist and the leading bytes must match it. SVG is never
accepted, because it can carry script.
"""

from __future__ import annotations

import re
from typing import Final

from .exceptions import UnraidAPIError

MAX_RESOURCE_ICON_BYTES: Final = 2 * 1024 * 1024
# An icon hash (and the agent's unquoted ETag): lowercase hex digest prefix
ICON_HASH_PATTERN: Final = re.compile(r"[0-9a-f]{1,64}")

# Declared content type -> accepted leading bytes
_RASTER_SIGNATURES: Final[dict[str, tuple[bytes, ...]]] = {
    "image/png": (b"\x89PNG\r\n\x1a\n",),
    "image/jpeg": (b"\xff\xd8\xff",),
    "image/gif": (b"GIF87a", b"GIF89a"),
    "image/webp": (b"RIFF",),
    # The agent sniffs types with Go http.DetectContentType, which names ICO
    # only image/x-icon (never image/vnd.microsoft.icon)
    "image/x-icon": (b"\x00\x00\x01\x00",),
}
RESOURCE_ICON_CONTENT_TYPES: Final = frozenset(_RASTER_SIGNATURES)

INVALID_ICON: Final = "INVALID_ICON"


def _matches_signature(content_type: str, content: bytes) -> bool:
    if not content.startswith(_RASTER_SIGNATURES[content_type]):
        return False
    # RIFF is a container format; only the WEBP form is an image we accept
    return content_type != "image/webp" or content[8:12] == b"WEBP"


def validate_resource_icon(content_type: str | None, content: bytes) -> str:
    """
    Return the normalised content type of a valid raster icon.

    Args:
        content_type: Declared ``Content-Type`` (parameters are ignored)
        content: Icon bytes

    Raises:
        UnraidAPIError: With error code ``INVALID_ICON`` when the payload is
            empty, too large, not on the raster allowlist, or its bytes do not
            match the declared type

    """
    normalised = (content_type or "").split(";", 1)[0].strip().lower()
    if normalised not in RESOURCE_ICON_CONTENT_TYPES:
        msg = "Icon content type is not an allowed raster type"
        raise UnraidAPIError(msg, error_code=INVALID_ICON)
    if not content or len(content) > MAX_RESOURCE_ICON_BYTES:
        msg = "Icon size is out of bounds"
        raise UnraidAPIError(msg, error_code=INVALID_ICON)
    if not _matches_signature(normalised, content):
        msg = "Icon bytes do not match the declared type"
        raise UnraidAPIError(msg, error_code=INVALID_ICON)
    return normalised


def valid_icon_hash(value: object) -> str | None:
    """Return ``value`` if it is a well-formed icon hash, else None."""
    if isinstance(value, str) and ICON_HASH_PATTERN.fullmatch(value):
        return value
    return None
