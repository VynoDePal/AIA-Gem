from __future__ import annotations

import shutil
import tempfile
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

import uvicorn
from fastapi import FastAPI, File, Query, Request, UploadFile
from fastapi.responses import JSONResponse

from .api_schemas import ErrorResponse, HealthResponse, TranscriptionResponse
from .client import FonTranscriber
from .config import Settings
from .errors import (
    AudioValidationError,
    ConfigError,
    FonSttError,
    GeminiApiError,
    ResponseFormatError,
)
from .serialization import transcription_result_to_dict


app = FastAPI(
    title='Fon STT Gemini API',
    version='1.0.0',
    description=(
        'API HTTP pour transcrire un audio en langue Fon vers du texte Fon '
        'avec Gemini 3 Flash.'
    ),
    openapi_tags=[
        {
            'name': 'health',
            'description': 'Vérification de disponibilité du service',
        },
        {
            'name': 'transcriptions',
            'description': 'Transcription audio Fon',
        },
    ],
)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings.from_env()


def _build_error_response(
    code: str,
    message: str,
    details: dict[str, object] | None = None,
) -> dict[str, object]:
    payload: dict[str, object] = {
        'error': {
            'code': code,
            'message': message,
        },
    }
    if details is not None:
        payload['error']['details'] = details

    return payload


def _map_fon_error(exc: FonSttError) -> tuple[int, str]:
    if isinstance(exc, (AudioValidationError, ConfigError)):
        return 400, 'bad_request'
    if isinstance(exc, (GeminiApiError, ResponseFormatError)):
        return 502, 'upstream_error'

    return 400, 'fon_stt_error'


@app.exception_handler(FonSttError)
async def fon_stt_error_handler(
    request: Request,
    exc: FonSttError,
) -> JSONResponse:
    status_code, error_code = _map_fon_error(exc)
    return JSONResponse(
        status_code=status_code,
        content=_build_error_response(
            code=error_code,
            message=str(exc),
            details={
                'path': request.url.path,
            },
        ),
    )


@app.exception_handler(Exception)
async def internal_error_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content=_build_error_response(
            code='internal_error',
            message='Erreur interne inattendue',
            details={
                'path': request.url.path,
            },
        ),
    )


@app.get('/health', tags=['health'], response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status='ok')


@app.post(
    '/transcriptions',
    tags=['transcriptions'],
    response_model=TranscriptionResponse,
    responses={
        400: {'model': ErrorResponse},
        500: {'model': ErrorResponse},
        502: {'model': ErrorResponse},
    },
)
async def create_transcription(
    file: UploadFile = File(
        description='Fichier audio à transcrire (wav, mp3, aac, ogg, flac, ...)',
    ),
    with_segments: bool = Query(
        default=True,
        description='Retourne les segments temporels si true',
    ),
    seed: int | None = Query(
        default=None,
        ge=0,
        description='Seed optionnel pour améliorer la reproductibilité',
    ),
) -> dict[str, object]:
    suffix = Path(file.filename or '').suffix or '.bin'
    temp_path: Path | None = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            await file.seek(0)
            shutil.copyfileobj(file.file, temp_file)
            temp_path = Path(temp_file.name)

        settings = get_settings()
        if seed is not None:
            settings = replace(settings, seed=seed)

        transcriber = FonTranscriber(settings=settings)
        result = transcriber.transcribe_audio(
            audio_path=temp_path.as_posix(),
            with_segments=with_segments,
        )
        return transcription_result_to_dict(result)
    finally:
        await file.close()
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def main() -> None:
    uvicorn.run('fon_stt_gemini.api:app', host='0.0.0.0', port=8000)


if __name__ == '__main__':
    main()
