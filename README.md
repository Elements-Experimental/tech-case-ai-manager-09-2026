# BOAMP Opportunity Detector

Détecte et classe les appels d'offres publics BOAMP pour Elements Accelerate.

## Prérequis

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- Node.js 18+
- npm

## Démarrage

### Backend

```bash
cd backend
uv sync
uv run uvicorn src.main:app --reload
```

L'API est disponible sur **http://localhost:8000**  
Documentation Swagger : http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

L'application est disponible sur **http://localhost:5173**

## Analyse IA (optionnel)

L'analyse IA par opportunité nécessite une clé OpenAI. Configurez-la côté backend via une variable d'environnement — ne la placez jamais dans le code source ni dans un fichier commité.

```bash
# Créez backend/.env (listé dans .gitignore)
echo "OPENAI_API_KEY=sk-..." > backend/.env
# Modèle optionnel (défaut : gpt-4.1)
echo "OPENAI_MODEL=gpt-4.1" >> backend/.env
```

Sans clé configurée, toutes les fonctionnalités déterministes restent disponibles.

## Tests, lint et build

```bash
# Tests backend
cd backend
uv run pytest

# Lint frontend
cd frontend
npm run lint

# Build de production frontend
cd frontend
npm run build
```

## Versions installées

- HeroUI : `@heroui/react@3.2.1`, `@heroui/styles@3.2.1`
- Tailwind CSS : `tailwindcss@^4`, `@tailwindcss/vite@^4`

## Documentation HeroUI consultée

- https://heroui.com/react/llms-full.txt
- https://heroui.com/react/llms-components.txt
- https://heroui.com/react/llms-patterns.txt

## Limitations (POC)

- Aucune persistance — les données sont rechargées à chaque démarrage
- L'analyse IA est uniquement déclenchée à la demande, pas en masse
- Le scoring est déterministe et basé sur des mots-clés ; il ne remplace pas une qualification humaine
- Pas de notifications ni de veille automatique
- L'évaluation d'impact est préliminaire — elle n'est pas une évaluation Elements Impact (SWB)
- Pas d'authentification — usage local uniquement
