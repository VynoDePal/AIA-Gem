from __future__ import annotations

import unittest

from fon_stt_gemini.prompting import build_fon_prompt, build_response_schema


class PromptingTestCase(unittest.TestCase):
    def test_prompt_mentions_fon(self) -> None:
        prompt = build_fon_prompt()
        self.assertIn('Fon', prompt)
        self.assertIn('ISO 639-3: fon', prompt)
        self.assertIn('success', prompt)

    def test_schema_structure(self) -> None:
        schema = build_response_schema()
        required = schema.get('required', [])
        self.assertEqual(required, ['success', 'transcription'])
        properties = schema.get('properties', {})
        self.assertIn('success', properties)
        self.assertIn('transcription', properties)


if __name__ == '__main__':
    unittest.main()
