from __future__ import annotations

import unittest

from fon_stt_gemini.prompting import build_fon_prompt, build_response_schema


class PromptingTestCase(unittest.TestCase):
    def test_prompt_mentions_fon(self) -> None:
        prompt = build_fon_prompt(with_segments=False)
        self.assertIn('Fon', prompt)
        self.assertIn('ISO 639-3: fon', prompt)
        self.assertIn('detected_destinations', prompt)
        self.assertIn('en français', prompt)

    def test_schema_without_segments(self) -> None:
        schema = build_response_schema(with_segments=False)
        required = schema.get('required', [])
        self.assertEqual(
            required,
            ['language', 'transcript_fon', 'detected_destinations'],
        )

    def test_schema_with_segments(self) -> None:
        schema = build_response_schema(with_segments=True)
        required = schema.get('required', [])
        self.assertIn('segments', required)


if __name__ == '__main__':
    unittest.main()
