from __future__ import annotations

import base64
import json
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any

from .audio import validate_audio_file
from .config import Settings
from .errors import GeminiApiError, ResponseFormatError
from .prompting import build_fon_prompt, build_response_schema
from .types import TranscriptionResult, TranscriptionSegment


class FonTranscriber:
    def __init__(
        self,
        settings: Settings,
        max_retries: int = 3,
        retry_backoff_sec: float = 1.5,
    ) -> None:
        self.settings = settings
        self.max_retries = max_retries
        self.retry_backoff_sec = retry_backoff_sec

    def transcribe_audio(
        self,
        audio_path: str,
        with_segments: bool = True,
    ) -> TranscriptionResult:
        path, mime_type, size_bytes = validate_audio_file(audio_path)
        request_id = str(uuid.uuid4())
        prompt = build_fon_prompt(with_segments=with_segments)
        schema = build_response_schema(with_segments=with_segments)

        with path.open('rb') as handle:
            audio_bytes = handle.read()

        used_file_api = size_bytes > self.settings.max_inline_bytes

        if used_file_api:
            response_payload = self._generate_with_file_data(
                file_path=path,
                mime_type=mime_type,
                prompt=prompt,
                response_schema=schema,
            )
        else:
            response_payload = self._generate_with_inline_data(
                audio_bytes=audio_bytes,
                mime_type=mime_type,
                prompt=prompt,
                response_schema=schema,
            )

        parsed = self._extract_json_result(response_payload)
        language = str(parsed.get('language', 'unknown')).strip().lower()
        transcript_fon = str(parsed.get('transcript_fon', '')).strip()
        detected_destinations = self._parse_destinations(
            parsed.get('detected_destinations', []),
        )

        if not language:
            language = 'unknown'

        if not transcript_fon:
            raise ResponseFormatError(
                'Réponse Gemini invalide: transcript_fon manquant',
            )

        segments = []
        if with_segments:
            segments = self._parse_segments(parsed.get('segments', []))

        return TranscriptionResult(
            request_id=request_id,
            language=language,
            transcript_fon=transcript_fon,
            detected_destinations=detected_destinations,
            segments=segments,
            mime_type=mime_type,
            audio_bytes=size_bytes,
            used_file_api=used_file_api,
            raw_response=response_payload,
        )

    def _generate_with_inline_data(
        self,
        audio_bytes: bytes,
        mime_type: str,
        prompt: str,
        response_schema: dict[str, object],
    ) -> dict[str, Any]:
        inline_b64 = base64.b64encode(audio_bytes).decode('ascii')
        payload = {
            'contents': [
                {
                    'parts': [
                        {
                            'inline_data': {
                                'mime_type': mime_type,
                                'data': inline_b64,
                            },
                        },
                        {'text': prompt},
                    ],
                },
            ],
            'generation_config': self._build_generation_config(
                response_schema=response_schema,
            ),
        }
        return self._post_json(
            url=self._generate_content_url(),
            payload=payload,
        )

    def _generate_with_file_data(
        self,
        file_path: Path,
        mime_type: str,
        prompt: str,
        response_schema: dict[str, object],
    ) -> dict[str, Any]:
        file_info = self._upload_file(file_path=file_path, mime_type=mime_type)
        file_uri = (
            file_info
            .get('file', {})
            .get('uri', '')
            .strip()
        )
        file_name = (
            file_info
            .get('file', {})
            .get('name', '')
            .strip()
        )

        if not file_uri:
            raise GeminiApiError('Upload audio échoué: file uri absent')

        payload = {
            'contents': [
                {
                    'parts': [
                        {'text': prompt},
                        {
                            'file_data': {
                                'mime_type': mime_type,
                                'file_uri': file_uri,
                            },
                        },
                    ],
                },
            ],
            'generation_config': self._build_generation_config(
                response_schema=response_schema,
            ),
        }

        try:
            return self._post_json(
                url=self._generate_content_url(),
                payload=payload,
            )
        finally:
            if file_name:
                self._delete_uploaded_file(file_name)

    def _build_generation_config(
        self,
        response_schema: dict[str, object],
    ) -> dict[str, object]:
        config: dict[str, object] = {
            'response_mime_type': 'application/json',
            'response_schema': response_schema,
        }
        if self.settings.seed is not None:
            config['seed'] = self.settings.seed

        return config

    def _upload_file(self, file_path: Path, mime_type: str) -> dict[str, Any]:
        start_url = (
            f'{self.settings.api_base}/upload/v1beta/files'
            f'?key={self.settings.api_key}'
        )
        file_size = file_path.stat().st_size

        metadata = {
            'file': {
                'display_name': file_path.name,
            },
        }

        start_headers = {
            'Content-Type': 'application/json',
            'X-Goog-Upload-Protocol': 'resumable',
            'X-Goog-Upload-Command': 'start',
            'X-Goog-Upload-Header-Content-Length': str(file_size),
            'X-Goog-Upload-Header-Content-Type': mime_type,
        }

        response = self._request(
            url=start_url,
            data=json.dumps(metadata).encode('utf-8'),
            headers=start_headers,
            method='POST',
        )
        upload_url = response.headers.get('X-Goog-Upload-URL', '').strip()

        if not upload_url:
            raise GeminiApiError('Upload URL absente après démarrage resumable')

        with file_path.open('rb') as handle:
            audio_bytes = handle.read()

        upload_headers = {
            'Content-Length': str(file_size),
            'X-Goog-Upload-Offset': '0',
            'X-Goog-Upload-Command': 'upload, finalize',
        }

        uploaded = self._request(
            url=upload_url,
            data=audio_bytes,
            headers=upload_headers,
            method='POST',
        )
        return self._read_json_body(uploaded)

    def _delete_uploaded_file(self, file_name: str) -> None:
        delete_url = (
            f'{self.settings.api_base}/v1beta/{file_name}'
            f'?key={self.settings.api_key}'
        )
        try:
            self._request(
                url=delete_url,
                data=None,
                headers={},
                method='DELETE',
                allow_retry=False,
            )
        except GeminiApiError:
            return

    def _generate_content_url(self) -> str:
        return (
            f'{self.settings.api_base}/v1beta/models/'
            f'{self.settings.model}:generateContent?key={self.settings.api_key}'
        )

    def _post_json(
        self,
        url: str,
        payload: dict[str, object],
    ) -> dict[str, Any]:
        response = self._request(
            url=url,
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
            method='POST',
        )
        return self._read_json_body(response)

    def _request(
        self,
        url: str,
        data: bytes | None,
        headers: dict[str, str],
        method: str,
        allow_retry: bool = True,
    ) -> Any:
        for attempt in range(1, self.max_retries + 1):
            request = urllib.request.Request(
                url=url,
                data=data,
                headers=headers,
                method=method,
            )
            try:
                return urllib.request.urlopen(
                    request,
                    timeout=self.settings.request_timeout_sec,
                )
            except urllib.error.HTTPError as err:
                status = err.code
                should_retry = (
                    allow_retry
                    and attempt < self.max_retries
                    and status in {429, 500, 502, 503, 504}
                )
                if should_retry:
                    self._sleep_retry(attempt)
                    continue

                body = err.read().decode('utf-8', errors='replace')
                raise GeminiApiError(
                    f'Gemini API HTTP {status}: {body}',
                ) from err
            except urllib.error.URLError as err:
                should_retry = allow_retry and attempt < self.max_retries
                if should_retry:
                    self._sleep_retry(attempt)
                    continue

                raise GeminiApiError(
                    f'Erreur réseau Gemini API: {err.reason}',
                ) from err

        raise GeminiApiError('Échec requête Gemini après retries')

    def _sleep_retry(self, attempt: int) -> None:
        delay = self.retry_backoff_sec * (2 ** (attempt - 1))
        time.sleep(delay)

    def _read_json_body(self, response: Any) -> dict[str, Any]:
        raw = response.read().decode('utf-8', errors='replace')
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError as err:
            raise ResponseFormatError(
                'Réponse API non JSON valide',
            ) from err

        if not isinstance(payload, dict):
            raise ResponseFormatError('Réponse API JSON inattendue')
        return payload

    def _extract_json_result(
        self,
        response_payload: dict[str, Any],
    ) -> dict[str, Any]:
        candidates = response_payload.get('candidates')
        if not isinstance(candidates, list) or not candidates:
            raise ResponseFormatError('Réponse Gemini sans candidates')

        first = candidates[0]
        content = first.get('content', {})
        parts = content.get('parts', [])

        if not isinstance(parts, list):
            raise ResponseFormatError('Réponse Gemini parts invalide')

        for part in parts:
            if not isinstance(part, dict):
                continue
            text = part.get('text')
            if isinstance(text, str) and text.strip():
                return self._parse_json_text(text)

        raise ResponseFormatError('Aucun texte JSON trouvé dans la réponse')

    def _parse_json_text(self, text: str) -> dict[str, Any]:
        normalized = text.strip()

        if normalized.startswith('```'):
            normalized = self._strip_markdown_code_block(normalized)

        try:
            parsed = json.loads(normalized)
        except json.JSONDecodeError as err:
            raise ResponseFormatError(
                'JSON modèle invalide',
            ) from err

        if not isinstance(parsed, dict):
            raise ResponseFormatError('JSON modèle doit être un objet')
        return parsed

    def _strip_markdown_code_block(self, text: str) -> str:
        lines = text.splitlines()
        if len(lines) < 3:
            return text

        if lines[0].startswith('```') and lines[-1].strip() == '```':
            return '\n'.join(lines[1:-1]).strip()

        return text

    def _parse_segments(self, raw_segments: Any) -> list[TranscriptionSegment]:
        if not isinstance(raw_segments, list):
            return []

        segments: list[TranscriptionSegment] = []
        for item in raw_segments:
            if not isinstance(item, dict):
                continue

            try:
                start = float(item.get('start_sec', 0.0))
                end = float(item.get('end_sec', 0.0))
            except (TypeError, ValueError):
                continue

            text = str(item.get('text', '')).strip()
            if not text:
                continue

            segments.append(
                TranscriptionSegment(
                    start_sec=start,
                    end_sec=end,
                    text=text,
                ),
            )

        return segments

    def _parse_destinations(self, raw_items: Any) -> list[str]:
        if not isinstance(raw_items, list):
            return []

        destinations: list[str] = []
        seen: set[str] = set()
        for item in raw_items:
            if not isinstance(item, str):
                continue

            value = item.strip()
            if not value:
                continue

            normalized_key = value.casefold()
            if normalized_key in seen:
                continue

            seen.add(normalized_key)
            destinations.append(value)

        return destinations
