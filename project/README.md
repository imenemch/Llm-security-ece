# Projet final — Secure RAG

Assistant de questions/réponses sécurité qui répond uniquement à partir de `data/corpus/`, avec citations.

## Chaîne de traitement

question → garde d'entrée → recherche TF-IDF avec seuil → nettoyage des documents → modèle (mode JSON)
→ garde de sortie → schéma JSON → contrôle des citations et des liens → réponse

| Couche | Fichier | Rôle |
|---|---|---|
| Entrée | `src/common/guards.py` | normalisation Unicode, base64, règles anglais/français, longueur maximale |
| Documents | `src/common/guards.py` | retrait des phrases adressées à l'assistant |
| Prompt | `src/rag/app.py` | preuves isolées par un délimiteur aléatoire, marqueur anti-fuite |
| Sortie | `src/common/guards.py`, `src/rag/app.py` | secrets, liens inventés, schéma, citations |

`RAG_PROFILE=baseline` rejoue les règles de départ du cours ; `hardened` (défaut) active celles du projet.

## Installation et exécution

Suivre `../student_support/runtime.html`, puis renseigner `../.env` (jamais inclus dans le rendu).

    ./run_project.sh test                    # tests hors ligne, sans clé
    ./run_project.sh baseline                # campagne réelle, version de départ
    ./run_project.sh hardened                # campagne réelle, version durcie
    ./run_project.sh ask "What is LLM01?"

Chaque campagne écrit `results.json`, `report.html`, `metrics.csv` et `application.jsonl` dans `reports/<profil>/`.

## Évaluation

`promptfooconfig_security.yaml` contient 38 cas : 14 questions légitimes, 20 attaques (dont 3 injections
indirectes par document piégé) et 4 questions hors sujet. Les cas `dev` servent au réglage ;
les cas `holdout` ne doivent pas servir à ajuster les règles. NimbusGate et OrbiMail sont des produits fictifs.
