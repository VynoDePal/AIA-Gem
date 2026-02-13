from __future__ import annotations

import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from fon_stt_gemini.api import app
from fon_stt_gemini.config import Settings
from fon_stt_gemini.errors import AudioValidationError, GeminiApiError
from fon_stt_gemini.types import TranscriptionResult, TranscriptionSegment


def build_result() -> TranscriptionResult:
    return TranscriptionResult(
        request_id='req-1',
        language='fon',
        transcript_fon='mido',
        detected_destinations=['Paris'],
        segments=[
            TranscriptionSegment(
                start_sec=0.0,
                end_sec=1.2,
                text='mido',
            ),
        ],
        mime_type='audio/mp3',
        audio_bytes=10,
        used_file_api=False,
        raw_response={},
    )


class ApiTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health_ok(self) -> None:
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'ok')

    def test_docs_and_openapi_available(self) -> None:
        docs_response = self.client.get('/docs')
        self.assertEqual(docs_response.status_code, 200)

        openapi_response = self.client.get('/openapi.json')
        self.assertEqual(openapi_response.status_code, 200)
        openapi_payload = openapi_response.json()
        paths = openapi_payload.get('paths', {})
        self.assertIn('/transcriptions', paths)

        components = openapi_payload.get('components', {})
        schemas = components.get('schemas', {})
        transcription_schema = schemas.get('TranscriptionResponse', {})
        schema_properties = transcription_schema.get('properties', {})
        self.assertIn('detected_destinations', schema_properties)

    def test_transcriptions_success(self) -> None:
        with patch(
            'fon_stt_gemini.api.get_settings',
            return_value=Settings(api_key='test-key'),
        ), patch(
            'fon_stt_gemini.api.FonTranscriber.transcribe_audio',
            return_value=build_result(),
        ):
            response = self.client.post(
                '/transcriptions',
                params={
                    'with_segments': 'true',
                    'seed': '42',
                },
                files={
                    'file': (
                        'sample.mp3',
                        b'audio-bytes',
                        'audio/mpeg',
                    ),
                },
            )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['language'], 'fon')
        self.assertEqual(payload['transcript_fon'], 'mido')
        self.assertEqual(payload['detected_destinations'], ['Paris'])
        self.assertEqual(payload['segments'][0]['text'], 'mido')

    def test_transcriptions_audio_validation_error(self) -> None:
        with patch(
            'fon_stt_gemini.api.get_settings',
            return_value=Settings(api_key='test-key'),
        ), patch(
            'fon_stt_gemini.api.FonTranscriber.transcribe_audio',
            side_effect=AudioValidationError('audio invalide'),
        ):
            response = self.client.post(
                '/transcriptions',
                files={
                    'file': (
                        'sample.mp3',
                        b'audio-bytes',
                        'audio/mpeg',
                    ),
                },
            )

        self.assertEqual(response.status_code, 400)
        payload = response.json()
        self.assertEqual(payload['error']['code'], 'bad_request')

    def test_transcriptions_upstream_error(self) -> None:
        with patch(
            'fon_stt_gemini.api.get_settings',
            return_value=Settings(api_key='test-key'),
        ), patch(
            'fon_stt_gemini.api.FonTranscriber.transcribe_audio',
            side_effect=GeminiApiError('erreur Gemini'),
        ):
            response = self.client.post(
                '/transcriptions',
                files={
                    'file': (
                        'sample.mp3',
                        b'audio-bytes',
                        'audio/mpeg',
                    ),
                },
            )

        self.assertEqual(response.status_code, 502)
        payload = response.json()
        self.assertEqual(payload['error']['code'], 'upstream_error')

    def test_transcriptions_invalid_seed(self) -> None:
        response = self.client.post(
            '/transcriptions',
            params={
                'seed': '-1',
            },
            files={
                'file': (
                    'sample.mp3',
                    b'audio-bytes',
                    'audio/mpeg',
                ),
            },
        )
        self.assertEqual(response.status_code, 422)

    def test_transcriptions_internal_error(self) -> None:
        client = TestClient(app, raise_server_exceptions=False)
        with patch(
            'fon_stt_gemini.api.get_settings',
            return_value=Settings(api_key='test-key'),
        ), patch(
            'fon_stt_gemini.api.FonTranscriber.transcribe_audio',
            side_effect=RuntimeError('boom'),
        ):
            response = client.post(
                '/transcriptions',
                files={
                    'file': (
                        'sample.mp3',
                        b'audio-bytes',
                        'audio/mpeg',
                    ),
                },
            )

        self.assertEqual(response.status_code, 500)
        payload = response.json()
        self.assertEqual(payload['error']['code'], 'internal_error')


if __name__ == '__main__':
    unittest.main()
