from __future__ import annotations


def build_fon_prompt() -> str:
    return (
        'Tu es un moteur de transcription audio hautement précis. '
        'La langue attendue est le Fon (ISO 639-3: fon). '
        'Transcris en texte Fon naturel et lisible, sans traduction. '
        'Détecte aussi les destinations, villes et lieux mentionnés, '
        'et retourne-les en français'
        'N\'invente aucun lieu: en cas de doute, retourne une liste vide. '
        'N\'ajoute aucun commentaire hors JSON. '
        'Si le contenu n\'est pas en Fon, retourne language="unknown" et '
        'la meilleure tentative dans transcript_fon.'
        ' Retourne strictement un JSON conforme au schema avec '
        'language et transcript_fon.'
    )


def build_response_schema() -> dict[str, object]:
    properties: dict[str, object] = {
        'language': {
            'type': 'STRING',
            'description': 'Code langue détecté. Utiliser fon ou unknown.',
        },
        'transcript_fon': {
            'type': 'STRING',
            'description': 'Transcription texte en langue Fon.',
        },
    }

    required = ['language', 'transcript_fon']

    return {
        'type': 'OBJECT',
        'properties': properties,
        'required': required,
    }
