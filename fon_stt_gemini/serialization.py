from __future__ import annotations

from .types import TranscriptionResult


def transcription_result_to_dict(
    result: TranscriptionResult,
) -> dict[str, object]:
    return {
        'request_id': result.request_id,
        'language': result.language,
        'transcript_fon': result.transcript_fon,
        'detected_destinations': result.detected_destinations,
        'segments': [
            {
                'start_sec': segment.start_sec,
                'end_sec': segment.end_sec,
                'text': segment.text,
            }
            for segment in result.segments
        ],
        'mime_type': result.mime_type,
        'audio_bytes': result.audio_bytes,
        'used_file_api': result.used_file_api,
    }
