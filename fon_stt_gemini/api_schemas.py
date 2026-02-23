from __future__ import annotations

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(
        default='ok',
        description='Statut du service',
    )


class TranscriptionResponse(BaseModel):
    success: bool = Field(description='True si transcription réussie, false sinon')
    transcription: str = Field(description='Transcription complète en Fon')


class ErrorContent(BaseModel):
    code: str = Field(description='Code d’erreur applicatif')
    message: str = Field(description='Message d’erreur lisible')
    details: dict[str, object] | None = Field(
        default=None,
        description='Détails complémentaires optionnels',
    )


class ErrorResponse(BaseModel):
    error: ErrorContent
