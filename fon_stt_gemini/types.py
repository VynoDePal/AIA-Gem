from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TranscriptionSegment:
    start_sec: float
    end_sec: float
    text: str


@dataclass(frozen=True)
class TranscriptionResult:
    request_id: str
    language: str
    transcript_fon: str
    detected_destinations: list[str]
    segments: list[TranscriptionSegment]
    mime_type: str
    audio_bytes: int
    used_file_api: bool
    raw_response: dict[str, Any]
