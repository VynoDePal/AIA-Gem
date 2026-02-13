class FonSttError(Exception):
    """Base exception for the Fon STT module."""


class ConfigError(FonSttError):
    """Raised when environment configuration is invalid."""


class AudioValidationError(FonSttError):
    """Raised when an audio input does not pass validation."""


class GeminiApiError(FonSttError):
    """Raised for non-recoverable Gemini API failures."""


class ResponseFormatError(FonSttError):
    """Raised when model output cannot be parsed."""
