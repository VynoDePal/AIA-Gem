from __future__ import annotations

from .types import TranscriptionResult


def transcription_result_to_dict(
    result: TranscriptionResult,
) -> dict[str, object]:
    return {
        'success': result.success,
        'transcription': result.transcription,
    }
