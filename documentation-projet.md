# Documentation du projet Fon STT Gemini

## Informations générales
- **Nom du projet**: `fon-stt-gemini`
- **Version**: `0.1.0`
- **Langage principal**: Python 3.10+
- **Objectif global**: Transcrire des audios en langue Fon et extraire,
  en complément, les destinations/villes/lieux mentionnés en français.

---

## I. Introduction

### 1.1 Contexte
Ce composant s’inscrit dans une chaîne de traitement orientée parole pour la
langue Fon. Il répond à un besoin de transcription automatique d’audios
(Fon -> texte Fon), avec une contrainte métier additionnelle: détecter les
noms de destinations prononcés dans l’audio et les retourner de façon
normalisée en français.

Le projet utilise l’API Gemini (modèle `gemini-3-flash-preview`) avec sortie
JSON structurée pour garantir un format stable côté CLI et API HTTP.

### 1.2 Objectif de la tâche
Le rôle de ce composant dans la chaîne du projet est de:
1. **Valider** le fichier audio d’entrée (format, taille, existence).
2. **Transcrire** le contenu en Fon.
3. **Extraire** les destinations/lieux (`detected_destinations`) en français.
4. **Exposer** le service via:
   - une interface CLI,
   - une API HTTP FastAPI documentée (Swagger/OpenAPI).
5. **Fournir** une base d’évaluation avec des audios annotés contenant des
   destinations.

---

## II. Analyse de la tâche

### 2.1 Définition du problème

#### Nature technique de la tâche
La tâche combine plusieurs sous-problèmes:
- **ASR/STT** (Automatic Speech Recognition / Speech-to-Text) pour la langue
  Fon.
- **Structuration JSON** de la sortie modèle.
- **Extraction d’entités de type lieu/destination** (proche NER orienté
  toponymes), contrainte à une normalisation en français.

#### Contraintes identifiées
- **Dépendance externe**: appel à l’API Gemini (nécessite `GEMINI_API_KEY`).
- **Latence réseau / disponibilité upstream**: gestion d’erreurs HTTP et retry.
- **Formats audio supportés**: wav, mp3, aiff, aac, ogg, flac, etc.
- **Double mode d’envoi audio**:
  - inline base64 pour petits fichiers,
  - Files API pour fichiers volumineux.
- **Sortie strictement structurée**: le parser attend un JSON conforme avec
  `language`, `transcript_fon`, `detected_destinations` et, si demandé,
  `segments`.
- **Reproductibilité partielle**: `seed` configurable, mais sans garantie de
  déterminisme absolu selon les versions modèle.

### 2.2 État de l’art
Approches courantes sur des tâches de transcription et compréhension audio:

1. **Modèles end-to-end supervisés multilingues** (ex: Whisper)  
   Whisper met en avant la robustesse multi-accents et multi-langues grâce à
   un grand volume de données supervisées web.

2. **Pré-entraînement auto-supervisé puis fine-tuning ASR**
   (ex: wav2vec 2.0)  
   Cette famille réduit le besoin en données annotées en exploitant de grandes
   quantités d’audio non annoté.

3. **LLM multimodaux avec sorties structurées** (ex: Gemini API)  
   Adaptés aux cas où l’on veut une transcription + extraction
   d’informations métier dans une même réponse JSON.

**Références externes consultées**:
- Gemini audio understanding: https://ai.google.dev/gemini-api/docs/audio
- Whisper (OpenAI): https://openai.com/index/whisper/
- wav2vec 2.0 (arXiv): https://arxiv.org/abs/2006.11477

---

## III. Choix de l’architecture et de l’approche

### 3.1 Modèle retenu
- **Modèle**: `gemini-3-flash-preview`
- **Type d’architecture appliqué dans le projet**:
  - service applicatif Python,
  - couche de prompt + schéma JSON,
  - client Gemini (requêtes HTTP, retry, parsing),
  - exposition CLI + API FastAPI.

### 3.2 Justification du choix
Pourquoi ce choix pour cette tâche:
1. **Unification des besoins**: transcription + extraction de destinations dans
   une même inférence.
2. **Structured output**: format JSON piloté par schéma, utile pour fiabiliser
   l’intégration applicative.
3. **Simplicité d’intégration**: API HTTP standard, compatible avec un backend
   léger Python (sans stack ML d’entraînement local).
4. **Évolutivité**: la logique métier (prompt/schéma/parsing) reste modulaire.

Avantages par rapport à des alternatives:
- vs pipeline multi-modèles local (ASR + NER séparé): moins de complexité
  opérationnelle immédiate.
- vs modèle ASR pur: ajout natif d’une extraction métier dans la sortie.

### 3.3 Méthodologie d’entraînement
Aucun entraînement ou fine-tuning n’a été réalisé dans ce projet.

La stratégie retenue est:
- **prompt engineering** ciblé Fon + destinations,
- **response schema** explicite,
- **post-traitement applicatif** (validation, parsing, déduplication,
  sérialisation).

#### Données d’évaluation utilisées
Le projet s’appuie sur plusieurs jeux de données locaux, dont:
- `data/fon-audios/clips/` (jeu de clips Fon),
- `data/fon-audios-transcribed/selected/` (audios + transcriptions de
  référence),
- `data/fon-destinations-transcribed/selected/` (5 clips orientés destinations
  avec manifeste CSV).

Le manifeste destinations contient notamment des exemples avec
**Paris, Angoulême, Vendeuvre-sur-Barse, Étain, Montpellier**.

---

## IV. Présentation API

### 4.1 Description de l’endpoint

#### Endpoint principal
- **Méthode**: `POST`
- **URL locale**: `http://127.0.0.1:8000/transcriptions`
- **Description**: Transcrit un fichier audio et retourne la transcription Fon
  + destinations détectées.

#### Endpoint de santé
- **Méthode**: `GET`
- **URL locale**: `http://127.0.0.1:8000/health`

#### Documentation interactive
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
- ReDoc: `http://127.0.0.1:8000/redoc`

#### Exemple d’appel API
```bash
curl -X POST 'http://127.0.0.1:8000/transcriptions?with_segments=true&seed=42' \
  -F 'file=@data/fon-destinations-transcribed/selected/audio/fon_destination_01.wav'
```

### 4.2 Format des requêtes et réponses

#### Format d’entrée attendu
- **Content-Type**: `multipart/form-data`
- **Champ fichier**: `file`
- **Query params optionnels**:
  - `with_segments` (`true`/`false`, défaut `true`)
  - `seed` (entier >= 0)

#### Format de sortie produit
Exemple de réponse réussie:

```json
{
  "request_id": "req-uuid",
  "language": "fon",
  "transcript_fon": "...",
  "detected_destinations": [
    "Paris",
    "Cotonou"
  ],
  "segments": [
    {
      "start_sec": 0.0,
      "end_sec": 2.1,
      "text": "..."
    }
  ],
  "mime_type": "audio/wav",
  "audio_bytes": 101114,
  "used_file_api": false
}
```

#### Gestion des erreurs
Le service normalise les erreurs en JSON:

```json
{
  "error": {
    "code": "bad_request",
    "message": "...",
    "details": {
      "path": "/transcriptions"
    }
  }
}
```

Codes principaux:
- `400` -> entrée invalide / erreur de validation (`bad_request`)
- `502` -> erreur upstream Gemini / format de réponse invalide (`upstream_error`)
- `500` -> erreur interne inattendue (`internal_error`)
- `422` -> validation FastAPI des paramètres (ex: `seed` négatif)

---

## Annexes techniques

### A. Structure logicielle (résumé)
- `fon_stt_gemini/config.py`: configuration environnement.
- `fon_stt_gemini/audio.py`: validation des fichiers audio.
- `fon_stt_gemini/prompting.py`: prompt + schéma de réponse.
- `fon_stt_gemini/client.py`: client Gemini, retry, parsing.
- `fon_stt_gemini/serialization.py`: sérialisation de sortie.
- `fon_stt_gemini/cli.py`: interface ligne de commande.
- `fon_stt_gemini/api.py`: API FastAPI.
- `fon_stt_gemini/api_schemas.py`: schémas OpenAPI.
- `tests/`: tests unitaires et API.

### B. Commandes utiles
Installation:
```bash
pip install -e .
```

CLI:
```bash
python -m fon_stt_gemini --audio /chemin/audio.wav --json --seed 42
```

API:
```bash
uvicorn fon_stt_gemini.api:app --host 0.0.0.0 --port 8000
```

Tests:
```bash
python -m unittest discover -s tests -v
```

### C. Limites actuelles
- Le temps réel n’est pas couvert dans cette implémentation.
- La qualité dépend du bruit audio, de la diction et du mélange de langues.
- La détection des destinations repose sur le modèle + prompt et peut nécessiter
  un enrichissement futur (post-règles lexicales ou évaluation plus large).

### D. Perspectives
- Ajouter un script d’évaluation automatique (precision/recall) sur
  `detected_destinations`.
- Étendre les jeux d’évaluation multi-accents Fon + toponymes.
- Ajouter des métriques de confiance par destination détectée.
