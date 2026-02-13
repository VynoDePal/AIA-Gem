from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace

from .client import FonTranscriber
from .config import Settings
from .errors import FonSttError
from .serialization import transcription_result_to_dict


def non_negative_int(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as err:
        raise argparse.ArgumentTypeError(
            'Le seed doit être un entier valide',
        ) from err

    if parsed < 0:
        raise argparse.ArgumentTypeError('Le seed doit être >= 0')

    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description='Transcription audio Fon -> texte Fon avec Gemini',
    )
    parser.add_argument(
        '--audio',
        required=True,
        help='Chemin du fichier audio à transcrire',
    )
    parser.add_argument(
        '--no-segments',
        action='store_true',
        help='Désactive la sortie segmentée',
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='Affiche la sortie JSON complète',
    )
    parser.add_argument(
        '--seed',
        type=non_negative_int,
        help='Seed de génération Gemini pour améliorer la reproductibilité',
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        settings = Settings.from_env()
        if args.seed is not None:
            settings = replace(settings, seed=args.seed)

        transcriber = FonTranscriber(settings)
        result = transcriber.transcribe_audio(
            audio_path=args.audio,
            with_segments=not args.no_segments,
        )
    except FonSttError as err:
        print(f'Erreur: {err}', file=sys.stderr)
        return 1

    if args.json:
        payload = transcription_result_to_dict(result)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(result.transcript_fon)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
