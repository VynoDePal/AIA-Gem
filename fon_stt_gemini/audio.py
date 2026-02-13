from __future__ import annotations

import mimetypes
from pathlib import Path

from .errors import AudioValidationError

SUPPORTED_MIME_TYPES = {
    'audio/wav',
    'audio/mp3',
    'audio/aiff',
    'audio/aac',
    'audio/ogg',
    'audio/flac',
    'audio/mpeg',
    'audio/x-wav',
}

MIME_NORMALIZATION = {
    'audio/mpeg': 'audio/mp3',
    'audio/x-wav': 'audio/wav',
}


def validate_audio_file(audio_path: str) -> tuple[Path, str, int]:
    path = Path(audio_path)
    if not path.exists() or not path.is_file():
        raise AudioValidationError(
            f'Fichier audio introuvable: {audio_path}',
        )

    size_bytes = path.stat().st_size
    if size_bytes <= 0:
        raise AudioValidationError('Le fichier audio est vide')

    guessed_mime, _ = mimetypes.guess_type(path.as_posix())
    mime_type = (guessed_mime or '').lower()

    if not mime_type:
        raise AudioValidationError(
            'Impossible de déduire le type MIME du fichier audio',
        )

    if mime_type not in SUPPORTED_MIME_TYPES:
        allowed = ', '.join(sorted(SUPPORTED_MIME_TYPES))
        raise AudioValidationError(
            f'Type MIME non supporté: {mime_type}. Autorisés: {allowed}',
        )

    normalized = MIME_NORMALIZATION.get(mime_type, mime_type)
    return path, normalized, size_bytes
