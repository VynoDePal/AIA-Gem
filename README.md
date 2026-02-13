# Module Speech-to-Text Fon avec Gemini 3 Flash

Ce projet fournit un module Python pour transcrire un audio en langue Fon
vers du texte Fon en utilisant l'API Gemini (`gemini-3-flash-preview`).

## Prérequis

- Python 3.10+
- Conda avec environnement `base`
- Clé API Gemini (`GEMINI_API_KEY`)

## Installation

```bash
conda activate base
pip install -r requirements.txt
```

## Configuration

Copier `.env.example` vers `.env` et renseigner votre clé:

```bash
cp .env.example .env
```

Variables principales:

- `GEMINI_API_KEY`: clé API Gemini (obligatoire)
- `GEMINI_MODEL`: modèle Gemini (défaut: `gemini-3-flash-preview`)
- `GEMINI_MAX_INLINE_BYTES`: seuil inline (défaut: 18874368)
- `GEMINI_REQUEST_TIMEOUT_SEC`: timeout HTTP en secondes (défaut: 120)
- `GEMINI_SEED`: seed optionnel pour améliorer la reproductibilité

## Utilisation CLI

```bash
conda activate base
python -m fon_stt_gemini --audio /chemin/audio-fon.wav
```

Sortie JSON complète:

```bash
python -m fon_stt_gemini --audio /chemin/audio-fon.wav --json
```

Forcer un seed (recommandé pour comparer les sorties):

```bash
python -m fon_stt_gemini --audio /chemin/audio-fon.wav --json --seed 42
```

Note: le seed améliore la reproductibilité, sans garantir un déterminisme
absolu pour tous les modèles et toutes les versions.

Le JSON retourné inclut aussi `detected_destinations` (liste des villes/
lieux détectés et normalisés en français).

## Utilisation API HTTP (FastAPI + Swagger)

Lancer l'API localement:

```bash
conda activate base
uvicorn fon_stt_gemini.api:app --host 0.0.0.0 --port 8000
```

Tu peux aussi utiliser le script Python packaging:

```bash
fon-stt-api
```

Documentation interactive:

- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
- ReDoc: `http://127.0.0.1:8000/redoc`

Exemple de requête transcription:

```bash
curl -X POST 'http://127.0.0.1:8000/transcriptions?with_segments=true&seed=42' \
  -F 'file=@data/fon-audios/clips/fon_clip_01.mp3'
```

La réponse API inclut également `detected_destinations`.

Exemple avec un audio déjà téléchargé dans ce repo:

```bash
python -m fon_stt_gemini \
  --audio data/fon-audios/clips/fon_clip_01.mp3 \
  --json
```

## Jeu d'audios Fon (10 clips)

Un jeu de 10 audios Fon (20 secondes chacun) est disponible pour les tests:

- Clips: `data/fon-audios/clips/fon_clip_01.mp3` ... `fon_clip_10.mp3`
- Sources brutes: `data/fon-audios/raw/`
- Manifeste (sources URL + mapping local): `data/fon-audios/manifest.csv`

Tu peux lancer rapidement un test sur les 10 fichiers:

```bash
for f in data/fon-audios/clips/*.mp3; do
  echo "=== $f ==="
  python -m fon_stt_gemini --audio "$f"
done
```

## Jeu d'audios Fon déjà transcrits (5 clips)

Pour évaluer la qualité du modèle avec une référence texte, un jeu de 5 audios
Fon transcrits est disponible (durées entre 10 et 30 secondes).

- Audios: `data/fon-audios-transcribed/selected/audio/`
- Transcriptions de référence: `data/fon-audios-transcribed/selected/transcripts/`
- Manifeste complet: `data/fon-audios-transcribed/selected/manifest.csv`
- Source dataset: `https://zenodo.org/records/6604637`

Exemple d'évaluation sur 1 fichier:

```bash
python -m fon_stt_gemini \
  --audio data/fon-audios-transcribed/selected/audio/fon_transcribed_01.wav \
  --json

cat data/fon-audios-transcribed/selected/transcripts/fon_transcribed_01.txt
```

Boucle rapide sur les 5 fichiers:

```bash
for f in data/fon-audios-transcribed/selected/audio/*.wav; do
  echo "=== $f ==="
  python -m fon_stt_gemini --audio "$f"
done
```

## Jeu d'audios Fon orienté destinations (5 clips)

Pour évaluer la détection de destinations/noms de villes en français,
un jeu de 5 clips transcrits a été extrait de FFSTC-2:

- Audios: `data/fon-destinations-transcribed/selected/audio/`
- Transcriptions de référence: `data/fon-destinations-transcribed/selected/transcripts/`
- Manifeste: `data/fon-destinations-transcribed/selected/manifest.csv`
- Source web: `https://huggingface.co/datasets/GbeBenin/FFSTC-2`
- Endpoint data utilisé: `https://datasets-server.huggingface.co/rows?dataset=GbeBenin/FFSTC-2&config=default&split=train&offset=0&length=100`

Exemple d'évaluation ciblée:

```bash
python -m fon_stt_gemini \
  --audio data/fon-destinations-transcribed/selected/audio/fon_destination_01.wav \
  --json

cat data/fon-destinations-transcribed/selected/transcripts/fon_destination_01.txt
```

## Utilisation Python

```python
from fon_stt_gemini import FonTranscriber, Settings

settings = Settings.from_env()
transcriber = FonTranscriber(settings)
result = transcriber.transcribe_audio('/tmp/fon-audio.wav')

print(result.transcript_fon)
```

## Tests

```bash
conda activate base
python -m unittest discover -s tests -v
```
