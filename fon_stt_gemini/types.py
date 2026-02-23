from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TranscriptionResult:
    success: bool
    transcription: str
    raw_response: dict[str, Any]
