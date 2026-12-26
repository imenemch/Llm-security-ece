# LLM Security — ECE 2026-2027

Six labs et un projet final sur la sécurité des applications LLM. Le code de départ, les outils et les consignes proviennent du module.

| Dossier | Contenu |
|---|---|
| `labs/lab1` à `labs/lab6` | Code, configurations et rapport de chaque lab (`LABx_REPORT.md`) |
| `rapport/` | Rapport des labs (PDF et LaTeX) |
| `project/` | Projet final Secure RAG : code, campagne de tests, résultats |
| `project/rapport/` | Rapport du projet et vidéo de démonstration |
| `reports/` | Résultats hors ligne et journaux des exécutions réelles |
| `course_llm/`, `tools/`, `runtime/`, `tests/` | Outils du cours nécessaires à l'exécution |

## Lancer les tests du projet, sans clé API

Avec Python 3.12, depuis la racine :

    python -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    ./project/run_project.sh test

## Appels réels au modèle

Installer aussi Node et promptfoo (`docs/RUNTIME_REPLAY.md`), puis créer à la racine un fichier `.env`, jamais versionné :

    LLM_PROVIDER=openrouter
    MODEL_ID=deepseek/deepseek-v4.1-flash
    OPENROUTER_API_KEY=...

Voir `project/README.md` pour les campagnes de test du projet.
