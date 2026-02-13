from __future__ import annotations

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(
        default='ok',
        description='Statut du service',
    )


class TranscriptionSegmentResponse(BaseModel):
    start_sec: float = Field(description='Début du segment en secondes')
    end_sec: float = Field(description='Fin du segment en secondes')
    text: str = Field(description='Texte du segment en Fon')


class TranscriptionResponse(BaseModel):
    request_id: str = Field(description='Identifiant unique de requête')
    language: str = Field(description='Langue détectée, ex: fon ou unknown')
    transcript_fon: str = Field(description='Transcription complète en Fon')
    detected_destinations: list[str] = Field(
        description=(
            'Destinations, villes et lieux détectés, normalisés en français'
        ),
    )
    segments: list[TranscriptionSegmentResponse] = Field(
        description='Segments temporels de transcription',
    )
    mime_type: str = Field(description='Type MIME normalisé du fichier audio')
    audio_bytes: int = Field(description='Taille du fichier audio en octets')
    used_file_api: bool = Field(
        description='Indique si la Files API Gemini a été utilisée',
    )


class ErrorContent(BaseModel):
    code: str = Field(description='Code d’erreur applicatif')
    message: str = Field(description='Message d’erreur lisible')
    details: dict[str, object] | None = Field(
        default=None,
        description='Détails complémentaires optionnels',
    )


class ErrorResponse(BaseModel):
    error: ErrorContent
