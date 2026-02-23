from __future__ import annotations

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(
        default='ok',
        description='Statut du service',
    )


class TranscriptionResponse(BaseModel):
    request_id: str = Field(description='Identifiant unique de requête')
    language: str = Field(description='Langue détectée, ex: fon ou unknown')
    transcript_fon: str = Field(description='Transcription complète en Fon')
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
