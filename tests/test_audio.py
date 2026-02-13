from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from fon_stt_gemini.audio import validate_audio_file
from fon_stt_gemini.errors import AudioValidationError


class AudioValidationTestCase(unittest.TestCase):
    def test_missing_file_raises(self) -> None:
        with self.assertRaises(AudioValidationError):
            validate_audio_file('/tmp/does-not-exist.wav')

    def test_empty_file_raises(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            empty_path = Path(temp_dir) / 'empty.wav'
            empty_path.write_bytes(b'')
            with self.assertRaises(AudioValidationError):
                validate_audio_file(empty_path.as_posix())

    def test_valid_wav_ok(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            wav_path = Path(temp_dir) / 'sample.wav'
            wav_path.write_bytes(b'RIFF0000WAVEfmt ')
            path, mime, size = validate_audio_file(wav_path.as_posix())

        self.assertEqual(path.name, 'sample.wav')
        self.assertEqual(mime, 'audio/wav')
        self.assertGreater(size, 0)


if __name__ == '__main__':
    unittest.main()
