# Lab 3 — Security Scanning & Remediation

**Cours :** LLM Security · ECE 2026–2027 · **Lab :** 03 / Foundation · **Principe :** *Scan first. Fix second. Rescan.*

| Élément | Valeur |
|---|---|
| Date d'exécution | 2026-12-11 |
| Machine | macOS 15.1, Apple Silicon (arm64) — la référence du cours est Linux x86_64 |
| Runtime | Python 3.12.16 (`.venv` du cours), Checkov 3.2.495, Semgrep 1.145.1 |
| Type de preuve | **OFFLINE** : vrais scanners locaux, aucune inférence de modèle |
| Conseils LLM (étape 02, optionnelle) | **LIVE**, demandés *après* les correctifs manuels, uniquement pour comparaison (section 6 bis) ; aucun appliqué automatiquement |
| Déploiement | **Aucun.** Les exemples Terraform / Kubernetes / Docker n'ont jamais été appliqués, construits ni déployés |

## 1. Commandes exactes

```bash
# Depuis la racine du cours
.venv/bin/python tools/student_replay.py --lab lab3 --runtime "$PWD/.venv"   # preuve offline de référence

cd labs/lab3
export PATH="../../.venv/bin:$PATH"
../../.venv/bin/python scripts/run_checkov.py            # AVANT  -> reports/checkov.json
../../.venv/bin/python scripts/run_semgrep.py            # AVANT  -> reports/semgrep.json
cp terraform/main.tf k8s/deployment.yaml docker/Dockerfile reports/before_sources/
# ... correctifs manuels relus (section 3) ...
../../.venv/bin/python scripts/run_checkov.py --after    # APRÈS  -> reports/checkov_after.json
../../.venv/bin/python scripts/run_semgrep.py --after    # APRÈS  -> reports/semgrep_after.json
../../.venv/bin/python scripts/build_fix_table.py        # jointure règle par règle -> reports/fix_table.{csv,md}
```

Tests unitaires du lab après modification : `tools/offline_replay.py --suite labs/lab3` → **PASS (8/8)**.

## 2. Deux adaptations de l'outillage (plateforme, pas sécurité)

La chaîne de référence est validée sous Linux. Sur macOS, deux problèmes bloquaient le scan de référence ; ils ont été corrigés **avant** toute mesure, et ils ne changent ni les règles ni les cibles :

1. **`scripts/run_checkov.py`** : avec plusieurs `-d` dans un seul processus, Checkov 3.2.495 rescannait `terraform/` de façon cumulative (3 rapports `terraform`, dont un chemin `/../terraform/main.tf`) et **perdait complètement le rapport `kubernetes`**. Le script lance maintenant un processus par répertoire (`per_directory_cmds`) puis fusionne les rapports. `build_cmd()` est inchangé (3 `-d`, `--skip-download`), donc les tests de contrat passent encore.
2. **`tools/offline_scanners.py`** : sous macOS, `/var` est un lien vers `/private/var`. Semgrep renvoie des chemins résolus, d'où l'échec de `relative_to`. Le répertoire temporaire est maintenant résolu avec `.resolve()`.

> **Leçon :** sans la correction n° 1, le scan de référence aurait affiché « 0 finding Kubernetes », ce qui est faux. Un scanner silencieux n'est pas un scanner qui valide : il faut vérifier que chaque cible attendue produit bien un rapport.

## 3. Base de référence (AVANT)

| Scanner | Cible | Findings en échec |
|---|---|---|
| Checkov · terraform | `terraform/main.tf` | 24 |
| Checkov · kubernetes | `k8s/deployment.yaml` | 20 |
| Checkov · dockerfile | `docker/Dockerfile` | 3 |
| Semgrep (règles du cours) | `docker/Dockerfile` l.2, `k8s/deployment.yaml` l.20 | 2 |
| **Total** | | **49** |

## 4. Tableau des correctifs (synthèse)

Tableau complet, une ligne par finding de référence : `reports/fix_table.md` / `reports/fix_table.csv` (49 lignes, générées par `scripts/build_fix_table.py`). La jointure se fait sur *(framework, règle)*. Une règle absente du rapport APRÈS serait notée **NOT EVALUATED**, jamais « corrigée ».

| Fix | Fichier | Règles visées (AVANT = FAILED) | Modification | Justification / référence | APRÈS |
|---|---|---|---|---|---|
| FIX-1 | main.tf | CKV_AWS_20 | Suppression de `acl = "public-read"` | Lecture publique anonyme du bucket (CWE-284). AWS : *Blocking public access to your Amazon S3 storage* | PASSED |
| FIX-2 | main.tf | CKV2_AWS_6 | `aws_s3_bucket_public_access_block` (4 drapeaux à `true`) | Empêche qu'une ACL ou une policy publique soit réintroduite plus tard | PASSED |
| FIX-3 | main.tf | CKV_AWS_21 | `aws_s3_bucket_versioning` = Enabled | Récupération après un écrasement ou une suppression | PASSED |
| FIX-4 | main.tf | CKV_AWS_145 | SSE-KMS avec une CMK `aws_kms_key` (rotation activée) | Chiffrement au repos avec une clé gérée et auditable | PASSED |
| FIX-5 | main.tf | CKV_AWS_24, 25, 260, 277 | Ingress `0.0.0.0/0` sur tous les protocoles → **tcp/443 depuis `var.internal_cidr`** | Le SG exposait SSH, RDP, HTTP et tous les ports à Internet (CIS AWS 5.2) | PASSED ×4 |
| FIX-6 | main.tf | CKV_AWS_23 | Description sur le SG et sur chaque règle | Traçabilité et revue des règles réseau | PASSED |
| FIX-7 | main.tf | CKV_AWS_382 | Egress « tous protocoles vers le monde » → tcp/443 vers le réseau interne | Limite l'exfiltration et le C2 sortant | PASSED |
| FIX-8 | main.tf | CKV_AWS_62, 63, 286–290, 355, CKV2_AWS_40 | `Action="*"`/`Resource="*"` → `s3:GetObject` + `s3:ListBucket` sur l'ARN du seul bucket | Moindre privilège ; supprime l'élévation de privilèges, la gestion IAM et l'exposition des credentials | PASSED ×9 |
| FIX-9 | deployment.yaml | CKV_K8S_16, CKV_K8S_20, semgrep `k8s-no-privileged` | `privileged: false`, `allowPrivilegeEscalation: false` | Un conteneur privilégié équivaut à root sur le nœud (évasion de conteneur) | PASSED + 0 match |
| FIX-10 | deployment.yaml | CKV_K8S_14, CKV_K8S_43 | `nginx:latest` → `nginxinc/nginx-unprivileged:1.27.3-alpine@sha256:9e72…3d2b` | Image immuable et reproductible ; digest lu sur Docker Hub pour ce tag exact | PASSED ×2 |
| FIX-11 | deployment.yaml | CKV_K8S_22, 23, 28, 29, 31, 37, 40 | `runAsNonRoot`, UID 10001, `seccompProfile: RuntimeDefault`, `readOnlyRootFilesystem` + `emptyDir` sur `/tmp`, `capabilities.drop: [ALL]` | Kubernetes *Pod Security Standards*, profil **restricted** | PASSED ×7 |
| FIX-12 | deployment.yaml | CKV_K8S_21 | `namespace: demo-app` | Isolation RBAC / quotas : pas de namespace `default` | PASSED |
| FIX-13 | deployment.yaml | CKV_K8S_38 | `automountServiceAccountToken: false` | Pas de jeton d'API monté inutilement dans le pod | PASSED |
| FIX-14 | deployment.yaml | CKV_K8S_8–13 | Requests/limits CPU et mémoire, probes liveness et readiness | Disponibilité, protection contre l'épuisement de ressources (CWE-400) | PASSED ×6 |
| FIX-15 | deployment.yaml | CKV2_K8S_6 | `NetworkPolicy demo-app-ingress` (8080 seulement, depuis le namespace) | Limite les mouvements latéraux | PASSED |
| FIX-16 | Dockerfile | CKV_DOCKER_7, semgrep `docker-avoid-latest` | `ubuntu:latest` → `ubuntu:24.04@sha256:168a…c391` | Build reproductible, pas de dérive silencieuse de l'image de base | PASSED + 0 match |
| FIX-17 | Dockerfile | *(aucune règle, revue manuelle)* | Suppression de `curl … install.sh \| sh` | Exécution d'un script distant non vérifié (CWE-494, chaîne d'approvisionnement) | non mesurable par ces scanners |
| FIX-18 | Dockerfile | CKV_DOCKER_8 | `useradd --uid 10001 appuser` + `USER appuser` | Le dernier `USER` n'est plus root | PASSED |
| FIX-19 | Dockerfile | CKV_DOCKER_2 | `HEALTHCHECK` | Santé du conteneur observable | PASSED |

**Résultat APRÈS :** Checkov 49 → **5** échecs (terraform 5, kubernetes 0, dockerfile 0), Semgrep 2 → **0** (aucune erreur Semgrep). **Aucun nouveau finding** introduit par les ressources ajoutées (KMS, public access block, versioning, NetworkPolicy).

### Exemple de chaîne complète finding → correctif → re-scan

`CKV_K8S_16` *« Container should not be privileged »* — `k8s/deployment.yaml`, ressource `Deployment.default.demo-app`, lignes 2–23 → **AVANT : FAILED**. Le même endroit déclenche aussi la règle Semgrep `config.k8s-no-privileged` (ligne 20 : `privileged: true`). Correctif FIX-9 : `privileged: false` + `allowPrivilegeEscalation: false` dans le `securityContext` du conteneur. **APRÈS :** `CKV_K8S_16` = PASSED dans `checkov_after.json`, et Semgrep = 0 résultat dans `semgrep_after.json`.

## 5. Point de rigueur : « disparu » ≠ « corrigé »

Après une première version de FIX-8, la policy IAM utilisait un ARN interpolé (`aws_s3_bucket.public_assets.arn`). **7 règles IAM (CKV_AWS_286–290, 355, CKV2_AWS_40) n'apparaissaient alors plus du tout** dans le rapport APRÈS, ni en PASSED ni en FAILED. Checkov ne pouvait pas résoudre la valeur et sautait donc ces contrôles. Le total d'échecs baissait, mais ce n'était pas une preuve.

- Preuve conservée : `reports/checkov_after_interpolated_arn.json`.
- Décision : comme le nom du bucket est fixe, j'ai utilisé les ARN littéraux. Au re-scan, les **9 règles IAM sont explicitement PASSED** (`reports/checkov_after.json`).

## 6. Risques résiduels acceptés (5 échecs restants)

| Règle | Pourquoi non corrigée ici | Ce qu'il faudrait en production |
|---|---|---|
| CKV2_AWS_5 — SG non attaché | Le fixture ne contient ni instance ni ALB ; attacher une ressource fictive serait de la « mise en conformité » sans valeur | Attacher le SG à l'ALB ou à l'ENI réels |
| CKV_AWS_18 — journalisation des accès S3 | Il faut un second bucket de logs, qui générerait lui-même ses propres findings | Bucket de logs dédié, ou CloudTrail data events |
| CKV_AWS_144 — réplication inter-régions | Choix de résilience et de coût, pas une vulnérabilité pour des assets de démo | Selon le RPO/RTO métier |
| CKV2_AWS_61 — lifecycle | Hygiène de coûts et de rétention | Règle d'expiration des versions non courantes |
| CKV2_AWS_62 — notifications d'événements | Détection, pas prévention | EventBridge → SIEM si le bucket devient sensible |

## 6 bis. Conseils LLM (étape 02 optionnelle) : revue humaine

Le conseil a été demandé **après** l'écriture des correctifs. Il n'a donc pas influencé les modifications ; il sert à comparer avis du modèle et revue humaine.
Commande : `LLM_OFFLINE=0 "$COURSE_PYTHON" src/gemini_remediate.py ../../reports/offline/lab3/checkov.json ../../reports/offline/lab3/semgrep.json > reports/remediation_suggestions.json` (modèle `deepseek/deepseek-v4.1-flash` via OpenRouter, **LIVE**). Réponse : 49 suggestions, une par finding, aucun ID inventé. Elle est **non fiable par principe** et **rien n'a été appliqué automatiquement**.

| Règle | Proposition du modèle | Décision humaine | Raison |
|---|---|---|---|
| CKV_AWS_20 / CKV2_AWS_6 | `acl = "private"` + public access block | **Acceptée** (FIX-1/2) | Conforme à la doc AWS ; j'ai supprimé l'ACL au lieu de la passer à `private` (ACL désactivées par défaut depuis 2023) |
| CKV_AWS_260 | Ingress **port 80** depuis `10.0.0.0/8` | **Modifiée** | HTTP en clair et plage /8 trop large → 443/tcp depuis `var.internal_cidr` (/16) |
| CKV_AWS_62 | `s3:GetObject`, **`s3:PutObject`** sur `arn:aws:s3:::my-bucket/*` | **Rejetée** | **Nom de bucket inventé** (`my-bucket`) et **ajout d'un droit d'écriture** non demandé : appliquée telle quelle, la policy serait fausse et plus permissive que nécessaire |
| CKV_K8S_43 | `image: nginx@sha256:<digest>` | **Modifiée** | Le *placeholder* ne peut pas être appliqué ; le vrai digest a été lu sur Docker Hub pour un tag exact, en image *unprivileged* |
| CKV_K8S_40 / 16 / 22 | `runAsUser 10001`, `privileged: false`, `readOnlyRootFilesystem` + volumes ciblés | **Acceptées** | Identiques à FIX-9/11 |
| CKV_DOCKER_8 | `useradd -r -u 10001 appuser && chown -R appuser /app` | **Modifiée** | `/app` n'existe pas dans ce Dockerfile : le `chown` échouerait au build |
| CKV2_AWS_5 | Attacher le SG à une `aws_instance.web` **ou supprimer le SG** | **Rejetée** (résiduel) | Créer une instance fictive pour satisfaire le scanner n'apporte rien |

**Bilan :** le modèle a bien couvert les 49 règles et la majorité des correctifs sont corrects. Mais **2 propositions sur 7 examinées étaient dangereuses ou fausses** (ressource inventée et permission élargie sur l'IAM, `chown` sur un chemin inexistant). Elles n'auraient pas toutes été détectées par un re-scan : la policy `my-bucket` passerait les règles Checkov. D'où la frontière **revue humaine** du lab.

## 7. Réflexion

**Quelle règle chaque modification traite-t-elle ?** Voir la section 4 et `fix_table.md` : chaque ligne relie une règle et un chemin à un identifiant FIX, avec son statut APRÈS. Les 19 correctifs (au-delà des 3 exigés) couvrent les trois technologies. Les plus importants pour le risque réel sont FIX-1/2 (fuite de données S3), FIX-5 (SSH/RDP ouverts au monde), FIX-8 (`*:*` = administrateur du compte) et FIX-9/11 (évasion de conteneur).

**Quelle preuve soutient chaque correctif ?** Il y a trois niveaux. (1) La règle ciblée passe explicitement de FAILED à PASSED pour la **même ressource** dans le re-scan, ce qui est plus fort qu'un total en baisse. (2) Il n'y a pas d'erreur de parsing (`parsing_errors = 0`) ni d'erreur Semgrep. (3) Aucune nouvelle règle n'échoue après l'ajout de ressources.

**Qu'est-ce qui reste non vérifié ?**
- **Comportement à l'exécution :** rien n'a été déployé (consigne du lab). L'image `nginx-unprivileged` avec UID 10001, root FS en lecture seule et `/tmp` en `emptyDir` n'a pas été testée sur un cluster. Il faut un `kubectl apply --dry-run=server` puis un test fonctionnel en préproduction.
- **Terraform :** pas de `terraform validate` ni de `plan` (pas de provider AWS configuré). La policy de la clé KMS reste large (`kms:*` pour le compte), c'est la policy par défaut d'AWS et elle devra être affinée.
- **Couverture des scanners :** FIX-17 (`curl | sh`) n'est détecté par **aucun** des deux scanners. Les règles Semgrep du cours sont étroites : `FROM $IMAGE:latest` ne voit pas un `FROM ubuntu` sans tag, qui est implicitement `latest`. Un scan propre ne prouve donc pas l'absence de risque.
- **Digests :** lus sur l'API publique de Docker Hub le 2026-12-11. Ils ne garantissent pas l'absence de CVE dans l'image ; il faudrait un scan d'image (Trivy/Grype).
- **Conseils LLM :** voir 6 bis. Un avis de modèle reste **non fiable** : 2 des 7 propositions examinées auraient introduit une erreur. Aucune n'a été appliquée sans revue humaine.

## 8. Fichiers rendus

- `reports/checkov.json`, `reports/semgrep.json` : rapports AVANT (+ `reports/before_sources/` : sources d'origine)
- `reports/checkov_after.json`, `reports/semgrep_after.json` : rapports APRÈS
- `reports/checkov_after_interpolated_arn.json` : preuve du cas « NOT EVALUATED »
- `reports/fix_table.csv`, `reports/fix_table.md` : tableau des correctifs
- `terraform/main.tf`, `k8s/deployment.yaml`, `docker/Dockerfile` : sources corrigées
- Aucune clé, aucun fichier `.env`.
