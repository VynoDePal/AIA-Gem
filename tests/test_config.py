from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from fon_stt_gemini.config import Settings
from fon_stt_gemini.errors import ConfigError


class SettingsTestCase(unittest.TestCase):
    def test_from_env_ok(self) -> None:
        env = {
            'GEMINI_API_KEY': 'abc123',
            'GEMINI_MODEL': 'gemini-3-flash-preview',
            'GEMINI_MAX_INLINE_BYTES': '102400',
            'GEMINI_REQUEST_TIMEOUT_SEC': '60',
            'GEMINI_SEED': '42',
        }
        with patch.dict(os.environ, env, clear=True):
            settings = Settings.from_env()

        self.assertEqual(settings.api_key, 'abc123')
        self.assertEqual(settings.model, 'gemini-3-flash-preview')
        self.assertEqual(settings.max_inline_bytes, 102400)
        self.assertEqual(settings.request_timeout_sec, 60)
        self.assertEqual(settings.seed, 42)

    def test_missing_api_key_raises(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with patch.object(Settings, '_load_env_file_if_exists'):
                with self.assertRaises(ConfigError):
                    Settings.from_env()

    def test_invalid_timeout_raises(self) -> None:
        env = {
            'GEMINI_API_KEY': 'abc123',
            'GEMINI_REQUEST_TIMEOUT_SEC': 'bad',
        }
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaises(ConfigError):
                Settings.from_env()

    def test_invalid_seed_raises(self) -> None:
        env = {
            'GEMINI_API_KEY': 'abc123',
            'GEMINI_SEED': '-1',
        }
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaises(ConfigError):
                Settings.from_env()


if __name__ == '__main__':
    unittest.main()
