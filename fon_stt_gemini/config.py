from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from .errors import ConfigError


@dataclass(frozen=True)
class Settings:
    api_key: str
    model: str = 'gemini-3-flash-preview'
    api_base: str = 'https://generativelanguage.googleapis.com'
    request_timeout_sec: int = 120
    max_inline_bytes: int = 18 * 1024 * 1024
    seed: int | None = None

    @classmethod
    def from_env(cls) -> 'Settings':
        cls._load_env_file_if_exists()

        api_key = os.getenv('GEMINI_API_KEY', '').strip()
        if not api_key:
            raise ConfigError(
                'GEMINI_API_KEY est obligatoire dans l\'environnement',
            )

        model = os.getenv('GEMINI_MODEL', 'gemini-3-flash-preview').strip()
        max_inline_raw = os.getenv('GEMINI_MAX_INLINE_BYTES', '').strip()
        timeout_raw = os.getenv('GEMINI_REQUEST_TIMEOUT_SEC', '').strip()
        seed_raw = os.getenv('GEMINI_SEED', '').strip()

        max_inline_bytes = cls._parse_int(
            value=max_inline_raw,
            default=18 * 1024 * 1024,
            env_name='GEMINI_MAX_INLINE_BYTES',
            min_value=1024,
        )
        request_timeout_sec = cls._parse_int(
            value=timeout_raw,
            default=120,
            env_name='GEMINI_REQUEST_TIMEOUT_SEC',
            min_value=10,
        )
        seed = cls._parse_optional_int(
            value=seed_raw,
            env_name='GEMINI_SEED',
            min_value=0,
        )

        return cls(
            api_key=api_key,
            model=model,
            request_timeout_sec=request_timeout_sec,
            max_inline_bytes=max_inline_bytes,
            seed=seed,
        )

    @staticmethod
    def _load_env_file_if_exists() -> None:
        env_path = Path.cwd() / '.env'
        if not env_path.exists() or not env_path.is_file():
            return

        for raw_line in env_path.read_text(encoding='utf-8').splitlines():
            line = raw_line.strip()
            if not line or line.startswith('#'):
                continue

            if '=' not in line:
                continue

            key, value = line.split('=', 1)
            env_key = key.strip()
            env_value = value.strip().strip('"').strip("'")
            if env_key and env_key not in os.environ:
                os.environ[env_key] = env_value

    @staticmethod
    def _parse_int(
        value: str,
        default: int,
        env_name: str,
        min_value: int,
    ) -> int:
        if not value:
            return default

        try:
            parsed = int(value)
        except ValueError as err:
            raise ConfigError(
                f'{env_name} doit être un entier valide',
            ) from err

        if parsed < min_value:
            raise ConfigError(
                f'{env_name} doit être >= {min_value}',
            )

        return parsed

    @staticmethod
    def _parse_optional_int(
        value: str,
        env_name: str,
        min_value: int,
    ) -> int | None:
        if not value:
            return None

        try:
            parsed = int(value)
        except ValueError as err:
            raise ConfigError(
                f'{env_name} doit être un entier valide',
            ) from err

        if parsed < min_value:
            raise ConfigError(
                f'{env_name} doit être >= {min_value}',
            )

        return parsed
