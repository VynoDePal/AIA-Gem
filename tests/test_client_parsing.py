from __future__ import annotations

import unittest

from fon_stt_gemini.client import FonTranscriber
from fon_stt_gemini.config import Settings


class ClientParsingTestCase(unittest.TestCase):
    def setUp(self) -> None:
        settings = Settings(api_key='test-key')
        self.transcriber = FonTranscriber(settings=settings)

    def test_parse_json_text_plain(self) -> None:
        payload = self.transcriber._parse_json_text(
            (
                '{"language":"fon","transcript_fon":"mido",'
                '"detected_destinations":["Cotonou"]}'
            ),
        )
        self.assertEqual(payload['language'], 'fon')

    def test_parse_json_text_markdown(self) -> None:
        raw = '```json\n{"language":"fon","transcript_fon":"mido"}\n```'
        payload = self.transcriber._parse_json_text(raw)
        self.assertEqual(payload['transcript_fon'], 'mido')

    def test_build_generation_config_without_seed(self) -> None:
        config = self.transcriber._build_generation_config(
            response_schema={'type': 'OBJECT'},
        )
        self.assertNotIn('seed', config)

    def test_build_generation_config_with_seed(self) -> None:
        transcriber = FonTranscriber(
            settings=Settings(api_key='test-key', seed=123),
        )
        config = transcriber._build_generation_config(
            response_schema={'type': 'OBJECT'},
        )
        self.assertEqual(config['seed'], 123)

    def test_parse_destinations_deduplicates(self) -> None:
        parsed = self.transcriber._parse_destinations(
            ['Cotonou', 'cotonou', ' Porto-Novo ', '', None],
        )
        self.assertEqual(parsed, ['Cotonou', 'Porto-Novo'])


if __name__ == '__main__':
    unittest.main()
