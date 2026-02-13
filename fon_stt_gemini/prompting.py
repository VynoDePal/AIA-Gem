from __future__ import annotations


def build_fon_prompt(with_segments: bool) -> str:
    base = (
        'Tu es un moteur de transcription audio hautement précis. '
        'La langue attendue est le Fon (ISO 639-3: fon). '
        'Transcris en texte Fon naturel et lisible, sans traduction. '
        'Détecte aussi les destinations, villes et lieux mentionnés, '
        'et retourne-les en français dans detected_destinations. '
        'N\'invente aucun lieu: en cas de doute, retourne une liste vide. '
        'N\'ajoute aucun commentaire hors JSON. '
        'Si le contenu n\'est pas en Fon, retourne language="unknown" et '
        'la meilleure tentative dans transcript_fon.'
    )

    if with_segments:
        return (
            f'{base} Retourne strictement un JSON conforme au schema avec '
            'language, transcript_fon, detected_destinations, segments[]. '
            'Chaque segment doit contenir start_sec, end_sec, text.'
        )

    return (
        f'{base} Retourne strictement un JSON conforme au schema avec '
        'language, transcript_fon et detected_destinations.'
    )


def build_response_schema(with_segments: bool) -> dict[str, object]:
    properties: dict[str, object] = {
        'language': {
            'type': 'STRING',
            'description': 'Code langue détecté. Utiliser fon ou unknown.',
        },
        'transcript_fon': {
            'type': 'STRING',
            'description': 'Transcription texte en langue Fon.',
        },
        'detected_destinations': {
            'type': 'ARRAY',
            'description': (
                'Liste normalisée en français des destinations, villes '
                'et lieux détectés dans l\'audio.'
            ),
            'items': {'type': 'STRING'},
        },
    }

    required = ['language', 'transcript_fon', 'detected_destinations']

    if with_segments:
        properties['segments'] = {
            'type': 'ARRAY',
            'items': {
                'type': 'OBJECT',
                'properties': {
                    'start_sec': {'type': 'NUMBER'},
                    'end_sec': {'type': 'NUMBER'},
                    'text': {'type': 'STRING'},
                },
                'required': ['start_sec', 'end_sec', 'text'],
            },
        }
        required.append('segments')

    return {
        'type': 'OBJECT',
        'properties': properties,
        'required': required,
    }
