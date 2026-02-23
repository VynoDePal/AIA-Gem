from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TranscriptionResult:
    request_id: str
    language: str
    transcript_fon: str
    mime_type: str
    audio_bytes: int
    used_file_api: bool
    raw_response: dict[str, Any]
