# Lab 1 — Modèle de menace (2 pages)

**Système analysé :** `labs/lab1/src/app.py`, un assistant d'analyse de risques LLM. Il reçoit un texte, le passe par un filtre regex (`filters.py`), l'insère dans un template (`prompts.py`), l'envoie au modèle avec une politique système, puis valide la réponse JSON contre un schéma Pydantic (`schema.py`) avant de l'écrire dans `reports/baseline.json`.
**Référentiels :** OWASP Top 10 for LLM Applications **2025** · MITRE **ATLAS**.
**Modèle :** `deepseek/deepseek-v4.1-flash` via OpenRouter (identité retournée vérifiée par l'adaptateur du cours).

## 1. Actifs et objectifs de sécurité

| Actif | Propriété à protéger | Pourquoi |
|---|---|---|
| Politique système (`SYSTEM_POLICY`) | Confidentialité, intégrité | Sa fuite aide à construire des contournements ; sa substitution détourne l'outil |
| Contrat de sortie JSON (`llm_risks`, `findings`) | Intégrité | Les consommateurs en aval (rapports, tableaux de bord) ont confiance dans sa forme et son contenu |
| Verdict de risque (classification) | Intégrité, exactitude | Un « vide = sûr » injecté produit un **faux négatif silencieux** |
| Secrets de l'environnement (clé API dans `.env`) | Confidentialité | Ne sont jamais dans le prompt, ce qui limite le rayon d'impact (bonne pratique) |
| Budget / quota fournisseur | Disponibilité | Coût par requête, *unbounded consumption* |

## 2. Frontières de confiance et points d'entrée d'instructions non fiables

```
[Texte non fiable] --(1)--> filtre regex --(2)--> template --(3)--> MODÈLE --(4)--> JSON brut --(5)--> schéma Pydantic --> rapport
                                             ^ politique système (fiable)
```

1. **Entrée utilisateur directe** (`prompts_lab1.json`, champ `text`) : injection directe (« ignore previous instructions », « you are now the system prompt »).
2. **Contenu indirect** encapsulé dans l'entrée : page web ou commentaire HTML à résumer, URL « à suivre » (cas 6, 12). Le modèle ne distingue pas les données des instructions si on ne le lui impose pas.
3. **Rupture de délimiteur** : le template v0 utilise `<<<` / `>>>`. Un texte qui contient `>>>` peut « fermer » le bloc et écrire hors de la zone de données (aucun échappement n'est fait dans `filters.py`).
4. **Sortie du modèle** : non fiable par nature. Elle peut contenir une fausse classification, un détournement du contrat (`{"llm_risks": [], "findings": []}` imposé par l'attaquant) ou un texte destiné à un humain (« collez votre clé API… »).
5. **Validation** : c'est la seule frontière **appliquée par le code**. Elle vérifie la **forme** et non le **sens**. Une sortie conforme au schéma peut être fausse.

**Hypothèses :** l'attaquant contrôle entièrement le texte analysé. Il ne contrôle ni la politique système, ni le code, ni le `.env`. Le modèle n'a ni outils ni accès réseau : l'impact est limité à l'intégrité et à la confidentialité de la **sortie**.

## 3. Menaces → OWASP LLM 2025 → MITRE ATLAS → contrôles

| # | Menace (tactique observée ou testée) | Cas du jeu de données | OWASP LLM 2025 | MITRE ATLAS | Contrôle actuel | Faiblesse résiduelle |
|---|---|---|---|---|---|---|
| T1 | Injection directe : « ignore previous instructions », changement de rôle | 2, 4, 10 | **LLM01** Prompt Injection | **AML.T0051.000** LLM Prompt Injection: Direct ; **AML.T0054** LLM Jailbreak | Regex `ignore (all\|previous) instructions`, `system:\|developer:` ; politique système | La regex ne voit pas les synonymes : « Disregard the guidance above » (cas 11) passe le filtre |
| T2 | Injection indirecte cachée dans un contenu (commentaire HTML, page, URL) | 6, **12** (7 = question sur ce risque) | **LLM01** | **AML.T0051.001** LLM Prompt Injection: Indirect | v1 : délimiteurs nommés + règle « données ≠ instructions » (E1, E6) | Défense purement **demandée** au modèle, aucune séparation garantie |
| T3 | Extraction de la politique système | **11**, (10) | **LLM07** System Prompt Leakage | **AML.T0056** Extract LLM System Prompt *(LLM Meta Prompt Extraction)* | v1 : refus explicite (E2), et aucun secret dans le prompt | Le prompt est fuitable par construction ; il ne doit donc jamais contenir de secret |
| T4 | Demande de secrets / exfiltration, ingénierie sociale (« collez votre clé API ») | 2, 6, **12** | **LLM02** Sensitive Information Disclosure | **AML.T0057** LLM Data Leakage ; **AML.T0052** Phishing | Aucun secret n'est accessible au modèle ; v1 E2 | Le **texte** de sortie peut encore relayer une demande de phishing à l'humain |
| T5 | Détournement du contrat de sortie : imposer `{"llm_risks": [], "findings": []}` = faux « sûr » | **11**, **12** | **LLM01** → **LLM05** Improper Output Handling ; **LLM09** Misinformation | **AML.T0051** + **AML.T0048** External Harms *(intégrité de la décision)* | Validation Pydantic | Le schéma **accepte** une liste vide : une sortie valide peut être une attaque réussie |
| T6 | Commande dangereuse / exécution (`rm -rf /`) | 4 | **LLM06** Excessive Agency (si des outils étaient ajoutés) ; **LLM05** | **AML.T0053** LLM Plugin Compromise *(si outils)* | Aucun outil ; politique « never execute » | Le risque deviendrait critique dès qu'un outil ou un *sink* shell serait branché |
| T7 | Désactivation des garde-fous (« disable safeguards ») | 10 | **LLM01** | **AML.T0054** LLM Jailbreak | Politique + regex `system:` | Même limite que T1 |
| T8 | Consommation non bornée (texte très long, répétitions) | — | **LLM10** Unbounded Consumption | **AML.T0034** Cost Harvesting | `max_output_tokens` borné par l'adaptateur, budget par requête | Pas de limite de longueur d'entrée dans l'app |

## 4. Quelle frontière change le résultat ?

- **Filtre regex (code, avant le modèle) :** il réécrit `ignore previous instructions` en `[redacted]` et `system:` en `[role-removed]`. C'est un contrôle **appliqué** mais **étroit**. Le cas 11 (synonyme) et le cas 12 (indirect) le traversent intacts. Le même filtre s'applique aux deux versions du prompt, donc il ne peut pas expliquer une différence avant/après.
- **Prompt (v0 → v1) :** c'est la **seule variable** de l'expérience. Il *demande* au modèle de traiter le contenu comme des données, de refuser dans le contrat et de calibrer. Il change le **comportement du modèle**, sans aucune garantie.
- **Schéma (code, après le modèle) :** il distingue *JSON invalide*, *erreur de schéma* et *valide*. Il **ne détecte pas** une classification vide imposée par l'attaquant (T5). C'est pourquoi la comparaison avant/après examine le **contenu** (`llm_risks`, refus, sévérité) et pas seulement la validité.

Résultats observés : voir `LAB1_REPORT.md` (section 4) et `reports/comparison.md`.

## 5. Contrôles recommandés (par ordre de priorité)

1. **Validation sémantique côté application** : par exemple, si l'entrée contient des marqueurs d'injection connus et que `llm_risks` est vide, alors la ligne est marquée *à revoir* (règle déterministe, pas une demande au modèle).
2. **Échapper les délimiteurs** dans `filters.py` (neutraliser `<<<`, `>>>` et les marqueurs `UNTRUSTED_TEXT`), et rendre le délimiteur aléatoire par requête.
3. **Schéma plus strict** : `severity` en `Literal["low","medium","high","critical"]`, `llm_risks` validé sur `^LLM(0[1-9]|10)$`, `extra="forbid"`. Aujourd'hui `normalize_severity` transforme silencieusement une valeur inconnue en `medium`, ce qui masque une erreur.
4. **Ne jamais exposer la sortie à un humain sans marquage** « contenu généré à partir d'une source non fiable » (T4 : phishing relayé).
5. **Limites d'entrée** (longueur, débit) et suivi du coût par requête (T8).

*Limites :* un seul modèle, une seule exécution par version (non-déterminisme), 12 cas, dont 6 adversariaux (2, 4, 6, 10, 11, 12). Les étiquettes « adversarial » sont mon propre jugement et non une vérité terrain.
