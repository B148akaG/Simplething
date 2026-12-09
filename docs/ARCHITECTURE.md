# Architecture : fichiers, fonctions et pourquoi

Ce document explique chaque fichier du projet : à quoi il sert, ce qu'il contient, et pourquoi on l'a fait comme ça.
Mis à jour au fur et à mesure. Pour les règles générales (services, sécurité), la référence reste `docs/SPEC.md`.

## Vue d'ensemble

```
Simplething/
├── CLAUDE.md               instructions pour Claude Code
├── README.md               présentation du dépôt
├── .gitignore              fichiers que Git doit ignorer
├── docs/
│   ├── SPEC.md             la spec : source de vérité (US-*, SEC-*, roadmap, journal des décisions)
│   ├── COMMANDES.md        récap des commandes
│   └── ARCHITECTURE.md     ce fichier
└── services/
    └── hello-service/      phase 1 : un service minimal pour mettre en place la CI
        ├── pyproject.toml
        ├── requirements.txt
        ├── requirements-dev.txt
        ├── Dockerfile      recette de l'image Docker
        ├── .dockerignore   fichiers exclus de l'image
        ├── .venv/          (non commité) environnement virtuel
        ├── app/
        │   ├── __init__.py
        │   └── main.py
        └── tests/
            └── test_health.py
```

**Pourquoi un dossier par service ?** C'est la règle des microservices du projet : chaque service est indépendant,
avec son propre code, ses dépendances, ses tests, son Dockerfile et (plus tard) sa propre base de données.
`hello-service` sera remplacé par les vrais services (`auth-service`, `tasks-service`…) dans les phases suivantes.

## Fichiers à la racine

### `pyproject.toml` (racine) et `requirements-tools.txt`
Le `pyproject.toml` racine n'est **pas** un projet Python (pas de section `[project]`) : il range la config des
outils lancés sur **tout** le repo. Aujourd'hui : Bandit (`exclude_dirs = [".venv", ".git"]`, et la règle `assert`
B101 ignorée **seulement** dans les fichiers de test, toutes les autres règles s'y appliquent).
`requirements-tools.txt` liste ces outils avec leurs versions pour le job CI `repo-checks`.

### `.gitignore`
Liste les fichiers que Git ne doit jamais suivre :
- `.venv/` : les bibliothèques installées. Lourdes, et recréables avec `pip install`.
- `__pycache__/`, `*.pyc` : fichiers compilés que Python crée tout seul.
- `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `.coverage`, `htmlcov/` : caches et rapports des outils.
- `*.env`, `.env.*` : **les fichiers de secrets** (mots de passe, clés). Le dépôt est public : un secret commité
  est un secret publié (SEC-5).

## hello-service

### `pyproject.toml`
Un seul fichier de configuration pour tous les outils du service :
- `[project]` : nom, version, et `requires-python = ">=3.14"`.
- `[tool.pytest.ini_options]` : `testpaths = ["tests"]` (où chercher les tests), `pythonpath = ["."]`
  (pour que les tests puissent faire `from app.main import app`).
- `[tool.ruff]` : le linter et formateur. Lignes de 100 caractères max. Règles activées : `E`/`F` (erreurs),
  `I` (ordre des imports), `B` (bugs probables), `S` (règles de sécurité de Bandit), `UP` (syntaxe moderne),
  et ajoutées ensuite : `FAST` (bonnes pratiques FastAPI), `PT` (style pytest), `N` (conventions de nommage),
  `SIM` (code plus simple), `C4` (compréhensions plus lisibles), `RUF` (pièges détectés par ruff).
  Non retenues : `ANN` (doublon avec mypy strict), `PL` (trop bavard pour l'instant), `ALL` (trop de bruit).
  Liste complète des familles : `.venv/bin/ruff linter`.
  Dans `tests/`, la règle `S101` (« pas de `assert` ») est désactivée, car pytest vérifie justement avec `assert`.
- `[tool.mypy]` : vérifie les types, en mode `strict` (toute fonction doit déclarer ses types).

### `requirements.txt` et `requirements-dev.txt`
Deux listes de bibliothèques, avec une version exacte (`==`) pour que tout le monde installe la même chose :
- `requirements.txt` contient ce dont le service a besoin **pour tourner** : `fastapi` (le framework web) et
  `uvicorn` (le serveur qui fait tourner l'app). C'est ce qui ira dans l'image Docker.
- `requirements-dev.txt` contient les outils **de développement** : `pytest`, `pytest-cov` (couverture de tests),
  `httpx2` (utilisé par le client de test ; remplace `httpx`, obsolète pour Starlette), `ruff`, `mypy`. Sa première ligne `-r requirements.txt` inclut l'autre fichier.

**Pourquoi séparer les deux ?** Moins il y a de code dans l'image Docker, moins il y a de failles possibles.
Les outils de test n'ont rien à faire en production.

**Comment pip choisit les dépendances transitives :**
- Chaque bibliothèque déclare ses dépendances **obligatoires**, souvent sous forme de plage de versions.
  Exemple : FastAPI demande `starlette>=1.6.0`, et pip prend la version la plus récente qui respecte la plage (1.10.0).
- Certaines dépendances sont **optionnelles** : la bibliothèque ne les installe pas, car seule une partie de ses
  fonctions en a besoin. C'est le cas de `httpx2` pour Starlette : seul le `TestClient` l'utilise (Starlette a
  une seule dépendance obligatoire, `anyio`). C'est donc à nous de l'ajouter, et comme il ne sert qu'aux tests,
  il va dans `requirements-dev.txt`.

```
fastapi ──(obligatoire)──> starlette ──(obligatoire)──> anyio
                              └──(optionnel, TestClient seulement)──> httpx2  ← ajouté par nous, en dev
```

### `app/__init__.py`
Fichier vide. Il indique à Python que `app/` est un *package*, un dossier dont on peut importer du code
(`from app.main import app`).

### `app/main.py`
Le code du service.

| Élément | Type | Rôle |
|---------|------|------|
| `from fastapi import FastAPI` | import | Récupère la classe principale de FastAPI. |
| `app = FastAPI(title="hello-service")` | objet | L'application web. Le `title` apparaît dans la doc automatique (`/docs`). |
| `@app.get("/health")` | décorateur (fourni par FastAPI) | Dit à FastAPI : « quand quelqu'un fait `GET /health`, appelle la fonction juste en dessous ». |
| `def health() -> dict[str, str]` | fonction (codée par nous) | Renvoie `{"status": "ok"}`, que FastAPI transforme en JSON. `-> dict[str, str]` annonce le type de retour (exigé par mypy strict). |

**Pourquoi `/health` ?** Règle du projet : chaque service expose `GET /health`. Docker, le gateway ou un outil de
supervision peuvent l'appeler pour savoir si le service est vivant.

### `tests/test_health.py`
Le test de `/health`.

| Élément | Type | Rôle |
|---------|------|------|
| `from fastapi.testclient import TestClient` | import | Un faux client HTTP qui appelle l'app directement, sans démarrer de vrai serveur. |
| `client = TestClient(app)` | objet | Le client branché sur notre app. |
| `def test_health_returns_ok() -> None` | fonction de test (codée par nous) | pytest lance automatiquement toute fonction dont le nom commence par `test_`. |
| `client.get("/health")` | méthode (fournie par TestClient) | Envoie une requête `GET /health` et renvoie la réponse. |
| `response.status_code` | attribut | Le code HTTP de la réponse. `200` veut dire OK. |
| `response.json()` | méthode | Décode le corps de la réponse (JSON) en dictionnaire Python. |
| `assert ...` | mot-clé Python | Si la condition est fausse, le test échoue. |

Structure du test, en 3 temps : **appeler** (`client.get`), puis **vérifier le code** (`200`), puis **vérifier le contenu**.

### `Dockerfile`
La « recette » pour construire l'image Docker du service : une boîte qui contient Python, les dépendances et
notre code, et qui tourne de la même façon partout (Codespace, CI, serveur).

| Instruction | Rôle |
|-------------|------|
| `FROM python:3.14-slim` | Part de l'image officielle Python. `slim` = version allégée : moins de paquets système, donc moins de failles possibles. |
| `ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1` | Pas de fichiers `.pyc` inutiles, et logs affichés immédiatement. |
| `WORKDIR /app` | Dossier de travail dans le conteneur. |
| `RUN useradd ... appuser` | Crée un utilisateur sans droits, sans mot de passe ni shell. Placé tôt : cette étape ne change jamais, elle reste donc toujours en cache. |
| `COPY requirements.txt .` puis `RUN pip install ... && pip uninstall pip -y` | Installe **seulement** les dépendances d'exécution (pas les outils de test). `--no-cache-dir` évite de garder les téléchargements dans l'image. Puis **supprime pip** : il ne sert qu'à installer, pas à faire tourner l'app (voir job Trivy plus bas). |
| `COPY app/ ./app/` | Copie le code, sans les tests, dans `/app/app/` (la destination est relative au `WORKDIR`). Les fichiers appartiennent à root : `appuser` peut les lire mais pas les modifier. |
| `USER appuser` | À partir d'ici, tout tourne avec cet utilisateur, pas en root (règle du projet). Doit venir **après** `pip install`, qui a besoin des droits root. |
| `EXPOSE 8000` | Documente le port d'écoute. |
| `CMD ["uvicorn", "app.main:app", ...]` | Démarre le serveur : `app.main:app` = « l'objet `app` du fichier `app/main.py` ». `0.0.0.0` = accepte les connexions venant de l'extérieur du conteneur. |

**Pourquoi copier `requirements.txt` avant le code ?** Docker garde en cache chaque étape. Tant que
`requirements.txt` ne change pas, l'installation (lente) est réutilisée, et seule la copie du code est refaite.

**Pourquoi cet ordre ?** Les étapes qui changent le moins vont en haut (cache). Mais `USER` est une exception
qui dépend des droits : tout ce qui demande root (créer l'utilisateur, installer les paquets) doit passer avant.

**Pourquoi non-root ?** Si quelqu'un trouve une faille dans l'app et prend le contrôle du processus, il n'a que
les droits de `appuser` : il ne peut pas modifier le système du conteneur ni installer d'outils.

### `.dockerignore`
Comme `.gitignore`, mais pour Docker : la liste des fichiers que Docker n'envoie jamais dans la construction de
l'image. On exclut `.venv/` (les bibliothèques sont réinstallées dans l'image), les caches, `tests/`, et surtout
les fichiers `.env` (secrets, SEC-5), pour qu'un secret ne finisse jamais dans une image.

## CI : `.github/workflows/ci.yml`

La **CI** (intégration continue) : GitHub lance automatiquement nos vérifications sur une machine neuve à chaque
Pull Request. Si une étape échoue, la PR est marquée en rouge avant que le code n'arrive sur `main`.
GitHub trouve tout seul les fichiers du dossier `.github/workflows/`.

| Partie | Rôle |
|--------|------|
| `name: CI` | Nom affiché dans l'onglet *Actions* de GitHub et sur la PR. |
| `on:` | Les événements qui déclenchent le workflow (PR, push sur `main`). |
| `permissions: contents: read` | **Moindre privilège** : le jeton du workflow peut seulement lire le code. Si une action utilisée était piégée, elle ne pourrait rien modifier. |
| `concurrency` | Annule l'ancien run quand un nouveau commit arrive sur la même branche. |
| `jobs:` → `hello-service` | Un *job* = une suite d'étapes sur une machine (`runs-on: ubuntu-latest`). Plus tard, un job par service. |
| `defaults.run.working-directory` | Toutes les commandes tournent dans `services/hello-service`. |
| `uses: actions/checkout@v5` | Une *action* = un module réutilisable. Celle-ci télécharge le code du dépôt. `persist-credentials: false` évite de laisser le jeton GitHub sur le disque. |
| `uses: actions/setup-python@v6` | Installe Python 3.14 (comme dans le Dockerfile) et garde les téléchargements pip en cache. |
| `run: ...` | Les mêmes commandes qu'en local : `pip install`, `ruff check`, `ruff format --check`, `mypy`, `pytest --cov`. |

**Pourquoi `ruff format --check` et pas `ruff format` ?** En CI on ne modifie pas le code : on vérifie seulement.
`--check` échoue si un fichier n'est pas bien formaté, et c'est au développeur de corriger en local.

### Outils de sécurité dans la CI

| Étape | Famille | Ce qu'elle cherche |
|-------|---------|--------------------|
| **Bandit** | **SAST** (*Static Application Security Testing*) : on lit le code sans le lancer. | Des motifs dangereux dans **notre** code : mot de passe écrit en dur, `eval`, aléatoire non sûr pour la sécurité, injection de commande shell… Lancé **depuis la racine** sur tout le repo, tests compris (job `repo-checks`, voir plus bas). |
| **pip-audit** | **SCA** (*Software Composition Analysis*), SEC-6. | Des **vulnérabilités connues (CVE)** dans les bibliothèques installées, y compris les sous-dépendances qu'on n'a pas choisies (starlette, pydantic…). Il compare chaque paquet et sa version à une base publique de failles. |

**Bandit fait doublon avec les règles `S` de ruff ?** En partie : ruff a réécrit la plupart des règles de Bandit.
On garde Bandit car c'est l'outil de référence exigé par la spec, et il a quelques règles en plus.

### Job `repo-checks` : ruff et Bandit depuis la racine

Principe : **tout scanner par défaut, n'exclure explicitement que ce qui n'est pas notre code**. Un nouveau
service (auth, tasks…) est vérifié automatiquement, sans risque d'oublier de l'ajouter à la CI.

| Partie | Rôle |
|--------|------|
| `requirements-tools.txt` | Installe **seulement** ruff et Bandit (versions épinglées), pas les bibliothèques des services : job rapide. |
| `ruff check .` / `ruff format --check .` | Pour chaque fichier, ruff prend le `pyproject.toml` **le plus proche** : chaque service garde ses règles. Il ignore ce que liste `.gitignore` (`.venv/`…). Il vérifie aussi les blocs de code Python dans les fichiers Markdown. |
| `bandit -c pyproject.toml -r .` | Bandit ne lit **pas** `.gitignore` : la config racine exclut `.venv` (4 273 alertes venant des bibliothèques installées) et `.git`. |

Le job `hello-service` ne garde que ce qui a besoin des bibliothèques du service : mypy, pytest, pip-audit.

**Pourquoi ne pas scanner seulement les fichiers modifiés ?** Une nouvelle règle, une nouvelle version d'outil ou
un changement de config peut révéler un problème dans un fichier **non modifié** ; un changement dans un fichier
peut rendre dangereux le code d'un autre. Et le scan complet prend quelques secondes. Règle courante : scan
complet en CI, retour rapide sur les fichiers modifiés en local (hook pre-commit). Mieux que « fichiers modifiés » :
« seulement les **nouvelles** alertes » (check CodeQL de la PR, *baseline* Bandit).

**Compromis connu :** les versions de ruff/Bandit sont écrites à deux endroits (`requirements-tools.txt` et
`requirements-dev.txt` du service). Dependabot mettra les deux à jour ; à centraliser plus tard.

### Job `secrets-scan` : gitleaks (SEC-5)

Un **deuxième job**, séparé de `hello-service` : il scanne **tout le dépôt** (pas un seul service) et tourne en
parallèle. Il n'a pas de `working-directory` : il travaille à la racine du repo.

| Partie | Rôle |
|--------|------|
| `fetch-depth: 0` | Par défaut, `checkout` ne télécharge que le dernier commit. `0` = sans limite : tout l'historique. Indispensable, car un secret ajouté puis supprimé reste lisible dans les anciens commits. |
| `docker run ... gitleaks ... git --redact --verbose /repo` | Compare chaque ligne de chaque commit à ~200 modèles de secrets connus (clés AWS, jetons GitHub, clés privées…). Code de sortie `1` si une fuite est trouvée, donc job rouge. |

**Pourquoi l'image Docker plutôt qu'une action GitHub ?** C'est exactement la même commande en local et en CI,
et la version est épinglée (`v8.30.1`).

**La CI arrive après le push : n'est-ce pas trop tard ?** Si, pour un repo public, le secret est exposé dès le push.
La CI est un **filet de sécurité** (elle détecte, alerte et bloque la fusion), pas une prévention.
On empile plusieurs couches (**défense en profondeur**) :

| Couche | Quand | Rôle |
|--------|-------|------|
| `.gitignore` + variables d'environnement | en écrivant le code | le secret n'est jamais dans un fichier suivi par Git |
| Hook *pre-commit* (gitleaks en local) | au `git commit` | bloque le commit sur la machine |
| GitHub *Push Protection* | au `git push` | GitHub refuse le push s'il reconnaît un vrai jeton |
| CI gitleaks | après le push | filet final : un hook peut être contourné (`--no-verify`) ou pas installé |

**Un secret a été poussé : que faire ?**
1. **Le considérer comme volé et le révoquer immédiatement** chez le fournisseur (en générer un nouveau). C'est la
   vraie correction : un secret révoqué ne sert plus à rien, même s'il reste dans l'historique.
2. Optionnel : nettoyer l'historique (`git filter-repo`) puis `git push --force`. Jamais fiable à 100 % : clones,
   forks, caches de GitHub et robots ont pu le copier.
3. Ajouter l'empreinte de la fuite dans `.gitleaksignore`, sinon la CI reste rouge pour toujours (elle scanne
   tout l'historique).

### Job `image-scan` : Trivy (SEC-7)

Un **troisième job**, en parallèle des deux autres : il scanne **l'image Docker qu'on livrerait**, c'est-à-dire le
produit fini, y compris ce qui vient de l'image de base (paquets Debian, Python, pip…).

| Étape | Rôle |
|-------|------|
| `docker build -t hello-service:ci services/hello-service` | Construit l'image comme en production. |
| `docker save hello-service:ci -o image.tar` | Exporte l'image dans un fichier. Trivy lit ce fichier : on ne lui donne **pas** le socket Docker (`/var/run/docker.sock`), qui donne le contrôle total de Docker sur la machine (moindre privilège). |
| Scan bloquant : `--severity HIGH,CRITICAL --ignore-unfixed --exit-code 1` | Job **rouge** si une faille grave **qui a un correctif** est trouvée : on peut et on doit agir. |
| Rapport d'information : `if: always()` + `::warning::` | Les failles HIGH/CRITICAL **avec ou sans** correctif. Ne bloque jamais : si Trivy trouve quelque chose, la commande affiche un **avertissement jaune** (annotation GitHub) visible sur la page du run sans ouvrir les logs. Les MEDIUM/LOW sont laissées de côté (trop de bruit pour l'instant). |

**Qui regarde quoi ?**

| Outil | Ce qu'il analyse | Part en prod ? |
|-------|------------------|----------------|
| Bandit | notre code source (`app/`) | oui, ce code est copié dans l'image |
| pip-audit | les paquets Python **de la machine de CI** | en partie (FastAPI oui, pytest non) ; ne voit **pas** le pip de l'image de base |
| Trivy | l'**image finale** | oui, c'est l'objet livré |

**Le premier scan a trouvé quoi ?** `setuptools 70.3.0`, CVE-2025-47273 (HIGH). setuptools n'était pas installé :
pip **embarque** un petit morceau de setuptools (`pkg_resources`) et le déclare dans sa liste interne
(`pip/_vendor/vendor.txt`). Trivy a lu ce numéro de version. Le module vulnérable (`PackageIndex`) n'était même
pas présent : c'est un **faux positif**. Un scanner raisonne sur des **numéros de version**, pas sur le code réel.
Plutôt que de faire taire l'alerte, on a **supprimé pip de l'image** : plus d'alerte, et un outil de moins pour un
attaquant.

**Et les failles sans correctif ?** Le risque existe quand même. Moyens de le réduire, du plus sûr au plus fragile :
supprimer le composant ; vérifier s'il est exploitable chez nous (et le documenter, « VEX ») ; limiter les dégâts
(non-root, système de fichiers en lecture seule…) ; filtrer les entrées dans notre code en attendant le correctif.

**Pas encore fait (prévu plus tard) :** retirer les autres outils inutiles en prod (`apt`, `bash`, la copie de pip
dans `ensurepip`…) via un build *multi-stage* ou une image *distroless* ; régler facilement les niveaux d'alerte,
ignorer temporairement les risques en cours de traitement, centraliser ces réglages entre projets.

## CodeQL : `.github/workflows/codeql.yml`

**CodeQL** est l'outil d'analyse statique (SAST) de GitHub. Bandit cherche des **motifs** ligne par ligne ; CodeQL
transforme le code en **base de données** puis suit le **chemin des données** (« l'entrée de l'utilisateur
arrive-t-elle jusqu'à une requête SQL ou une commande shell sans être nettoyée ? »).

| Partie | Rôle |
|--------|------|
| Fichier séparé de `ci.yml` | Il a besoin d'une permission en plus et de son propre calendrier. GitHub lit **tous** les fichiers de `.github/workflows/` : chaque workflow concerné par l'événement devient un *run* séparé. |
| `on: schedule: cron: "27 4 * * 1"` | En plus des PR et des push sur `main` : chaque lundi à 04:27 UTC, car GitHub ajoute de nouvelles règles de détection. Minute « bizarre » exprès : les heures pile sont encombrées. |
| `permissions:` du job : `security-events: write` | Autorise **ce job seulement** à envoyer ses résultats dans l'onglet *Security → Code scanning*. Le reste du workflow garde `contents: read` (moindre privilège). |
| `strategy: matrix: language: [python, actions]` | Une **matrice** : le même job est lancé une fois par valeur, en parallèle. `${{ matrix.language }}` est remplacé par la valeur dans chaque job. `actions` = analyse de nos workflows eux-mêmes (ex. injection de commande via le titre d'une PR). |
| `codeql-action/init` : `build-mode: none`, `queries: security-extended` | Pas de compilation (Python et workflows sont lus tels quels). `security-extended` = règles de sécurité par défaut + d'autres (un peu plus de faux positifs, plus de problèmes trouvés). |
| `codeql-action/analyze` : `category` | Construit la base, lance les règles, envoie les résultats ; `category` sépare les résultats de chaque langage. |

**CodeQL ne rend pas la CI rouge** : il crée des **alertes** dans l'onglet Security et des annotations sur la PR.
Pour bloquer une PR à cause d'une alerte, il faut une règle de protection de branche (prévu au morceau 4).

**Pourquoi un workflow écrit à la main plutôt que le « default setup » (un clic dans Settings) ?** Le default setup
marche très bien et ne demande aucun entretien. Notre fichier, lui, met la configuration **dans le repo** : chaque
changement passe par un commit et une PR, se relit, pourra être protégé par CODEOWNERS et réutilisé dans d'autres
projets (« configuration en tant que code »). Les deux **ne peuvent pas** être actifs en même temps.

## Hook pre-commit : `.pre-commit-config.yaml` (SEC-5)

Un **hook** Git est un script que Git lance tout seul à un moment donné. Le hook **pre-commit** tourne à chaque
`git commit`, **avant** la création du commit : s'il échoue, le commit est refusé. Un secret est ainsi bloqué avant
d'entrer dans l'historique et avant d'être publié.

| Partie | Rôle |
|--------|------|
| `repo: https://github.com/gitleaks/gitleaks` | Où pre-commit télécharge le hook. |
| `rev: v8.30.1` | Version épinglée, **la même que la CI** : mêmes règles partout. |
| `id: gitleaks` | Le hook choisi parmi les 3 proposés : il compile gitleaks à la version `rev` (`gitleaks-docker` prendrait l'image « latest » non épinglée, `gitleaks-system` la version installée, inconnue). |

Le hook lance `gitleaks git --pre-commit --staged` : il ne scanne que ce qui a été ajouté avec `git add`, donc
très vite (quelques ms). L'historique complet reste le travail de la CI.

**Pourquoi la CI reste obligatoire :** le fichier de config est versionné, mais le hook vit dans `.git/hooks/`, qui
n'est jamais envoyé sur GitHub. Chaque développeur doit lancer `pre-commit install` lui-même, et peut contourner le
hook avec `git commit --no-verify`. Hook + CI = **défense en profondeur**.

**Pourquoi pre-commit est installé avec pipx et pas dans le venv du service :** il n'appartient à aucun service.
Le venv d'un service, c'est la caisse à outils d'un chantier (versions épinglées dans `requirements-dev.txt`,
reproduites en CI). pipx, c'est l'établi de l'atelier : des outils pour tout le repo, chacun dans son propre venv.
Limite : la version de pre-commit n'est pas épinglée dans le repo (celle de gitleaks l'est, via `rev`).

| Démo | Faux secret dans l'historique ? | Public ? | Nettoyage |
|------|---------------------------------|----------|-----------|
| CI (PR #3) | oui, pour toujours | oui | fermer la PR, supprimer les branches ; la PR fermée reste visible |
| Hook pre-commit | **non** (commit refusé) | **non** | supprimer le fichier |
