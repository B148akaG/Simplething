# Architecture : fichiers, fonctions et pourquoi

Ce document explique chaque fichier du projet : à quoi il sert, ce qu'il contient, et pourquoi on l'a fait comme ça.
Mis à jour au fur et à mesure. Pour les règles générales (services, sécurité), la référence reste `docs/SPEC.md`.

## Vue d'ensemble

```
Simplething/
├── CLAUDE.md               instructions pour Claude Code
├── README.md               présentation du dépôt
├── .gitignore              fichiers que Git doit ignorer
├── .devcontainer/          la recette du Codespace
│   ├── devcontainer.json   image de base, outils, utilisateur
│   ├── devcontainer-lock.json   empreintes des features (généré)
│   ├── requirements.in / .txt   pre-commit et pip-tools (liste / verrouillage)
│   └── setup.sh            prépare le projet (venvs, outils, hook)
├── .github/
│   ├── dependabot.yml      mises à jour automatiques des dépendances
│   └── workflows/          la CI (ci.yml, codeql.yml)
├── requirements-tools.in / .txt   outils lancés sur tout le repo
├── docs/
│   ├── SPEC.md             la spec : source de vérité (US-*, SEC-*, roadmap, journal des décisions)
│   ├── COMMANDES.md        récap des commandes
│   ├── RESSOURCES.md       liens pour se former
│   └── ARCHITECTURE.md     ce fichier
└── services/
    ├── auth-service/       phase 2 : inscription et connexion (US-1, US-2), voir sa section plus bas
    │   ├── app/            config.py, db.py, models.py, schemas.py, security.py, main.py
    │   └── tests/          conftest.py, test_health.py, test_register.py
    └── hello-service/      phase 1 : un service minimal pour mettre en place la CI
        ├── pyproject.toml
        ├── requirements.in / .txt       dépendances de production (liste / verrouillage)
        ├── requirements-dev.in / .txt   outils de développement (liste / verrouillage)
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

### `pyproject.toml` (racine) et `requirements-tools.in` / `.txt`
Le `pyproject.toml` racine n'est **pas** un projet Python (pas de section `[project]`) : il range la config des
outils lancés sur **tout** le repo. Aujourd'hui : Bandit (`exclude_dirs = [".venv", ".git"]`, et la règle `assert`
B101 ignorée **seulement** dans les fichiers de test, toutes les autres règles s'y appliquent).
`requirements-tools.in` liste ces outils pour le job CI `repo-checks` ; `requirements-tools.txt` en est la version
verrouillée (voir « Verrouiller les dépendances » plus bas).

### `.gitignore`
Liste les fichiers que Git ne doit jamais suivre :
- `.venv/` : les bibliothèques installées. Lourdes, et recréables avec `pip install`.
- `__pycache__/`, `*.pyc` : fichiers compilés que Python crée tout seul.
- `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `.coverage`, `htmlcov/` : caches et rapports des outils.
- `*.env`, `.env.*` : **les fichiers de secrets** (mots de passe, clés). Le dépôt est public : un secret commité
  est un secret publié (SEC-5).

## Le Codespace : `.devcontainer/`

GitHub lit ce dossier pour construire chaque nouveau Codespace. Sans lui, il utilise son image par défaut, et il faut
réinstaller à la main Claude Code, le venv et le hook (c'est arrivé après la suppression d'un Codespace).

| Fichier | Rôle |
|---------|------|
| `devcontainer.json` | La recette : image de base, *features*, utilisateur, script à lancer. Du JSON avec commentaires `//`. |
| `devcontainer-lock.json` | Les empreintes SHA-256 des features. Généré, ne pas modifier à la main (même idée que `requirements.txt`). |
| `requirements.in` / `.txt` | Les outils du Codespace, `pre-commit` et `pip-tools` : liste écrite à la main / verrouillage généré, avec empreintes. |
| `setup.sh` | Lancé une fois à la création (`postCreateCommand`) : venv de chaque service (boucle sur `services/*/`), venv des outils (`.devcontainer/.venv`), hook gitleaks. Peut être relancé sans risque. |

Une **feature** est un bloc d'installation prêt à l'emploi, ajouté par-dessus l'image. Elles viennent de `ghcr.io`
(*GitHub Container Registry*), un entrepôt public comme Docker Hub, géré par GitHub.

| Feature | Pourquoi |
|---------|----------|
| `docker-in-docker` | L'image de base, plus légère que celle par défaut, ne contient pas Docker. `moby: false` = paquets officiels Docker CE. |
| `github-cli` | La commande `gh` (PR, résultats de CI). |
| `node` | Fournit `npm`, nécessaire pour installer Claude Code. Sans elle, la construction échoue : le Node.js de Debian vient sans `npm`. |
| `claude-code` | Claude Code. `1.0.5` est la version de l'**installateur** ; Claude Code est installé dans sa dernière version. |

**Pourquoi `vscode` et pas root ?** Pour limiter les dégâts d'une erreur. Mais `vscode` peut utiliser `sudo` sans mot
de passe : la protection est plus faible que celle d'`appuser` dans l'image de `hello-service`.

**Ce qui est épinglé :** l'image (digest), les features (version + empreinte), `pre-commit` et `pip-tools` (version + empreinte,
dépendances comprises, dans `requirements.txt`). **Ce qui ne l'est pas :** Claude Code, Docker et `gh`, installés dans leur dernière version, et Node.js,
dont seule la version majeure (24) est fixée.

**Entretien :** Dependabot surveille les features (écosystème `devcontainers`) et `requirements.txt` (écosystème `pip`).
Il ne met pas à jour l'image de base (`image`) : vérifier sa version et son digest à la main.

**Pourquoi les versions des outils ne sont pas dans `setup.sh` ?** Dependabot ne lit que les formats qu'il connaît, pas un
script. Le fichier `requirements.txt` permet aussi de vérifier les empreintes (SEC-6).

**Ce qui n'est pas automatique, et pourquoi :** la connexion à Claude Code. Un jeton enregistré dans les secrets Codespaces
l'éviterait, mais il serait valable longtemps et lisible par tout programme du Codespace.

**Ce qui disparaît avec un Codespace :** les modifications non poussées, les conversations et la mémoire de Claude Code.
Un *rebuild* garde les fichiers du dépôt, mais efface aussi la connexion, les conversations et la mémoire.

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

### `requirements.in` et `requirements-dev.in`
Deux listes de bibliothèques **écrites à la main**, avec une version exacte (`==`). Chacune a son fichier `.txt`
**généré** (section suivante) :
- `requirements.in` contient ce dont le service a besoin **pour tourner** : `fastapi` (le framework web) et
  `uvicorn` (le serveur qui fait tourner l'app). C'est ce qui ira dans l'image Docker.
- `requirements-dev.in` contient les outils **de développement** : `pytest`, `pytest-cov` (couverture de tests),
  `httpx2` (utilisé par le client de test ; remplace `httpx`, obsolète pour Starlette), `ruff`, `mypy`,
  `bandit`, `pip-audit`. `-r requirements.in` inclut l'autre liste, et `-c requirements.txt` impose les **mêmes
  versions** qu'en production (*constraint* = contrainte).

**Pourquoi séparer les deux ?** Moins il y a de code dans l'image Docker, moins il y a de failles possibles.
Les outils de test n'ont rien à faire en production.

**Comment pip choisit les dépendances transitives :**
- Chaque bibliothèque déclare ses dépendances **obligatoires**, souvent sous forme de plage de versions.
  Exemple : FastAPI demande `starlette>=1.6.0`, et pip prend la version la plus récente qui respecte la plage (1.10.0).
- Certaines dépendances sont **optionnelles** : la bibliothèque ne les installe pas, car seule une partie de ses
  fonctions en a besoin. C'est le cas de `httpx2` pour Starlette : seul le `TestClient` l'utilise (Starlette a
  une seule dépendance obligatoire, `anyio`). C'est donc à nous de l'ajouter, et comme il ne sert qu'aux tests,
  il va dans `requirements-dev.in`.

```
fastapi ──(obligatoire)──> starlette ──(obligatoire)──> anyio
                              └──(optionnel, TestClient seulement)──> httpx2  ← ajouté par nous, en dev
```

### Verrouiller les dépendances : `requirements.txt` et `requirements-dev.txt` (SEC-6)

On ne choisit que 2 bibliothèques pour la production, mais elles en installent 14 au total. Sans verrouillage, les
12 autres peuvent changer de version d'un jour à l'autre, sans que personne ne l'ait décidé.

| Fichier | Écrit par | Contenu |
|---------|-----------|---------|
| `.in` | nous | la liste courte des bibliothèques **voulues** |
| `.txt` | `pip-compile` (ne pas modifier à la main) | **toutes** les bibliothèques, avec leur version exacte et leurs empreintes SHA-256 |

Une **empreinte** (*hash*) est calculée à partir du contenu du fichier : si un seul octet change, elle change
complètement. Avec `--require-hashes` (CI et Dockerfile), pip suit cet ordre :

1. il cherche le paquet par son **nom et sa version** ;
2. il le télécharge ;
3. il **calcule** l'empreinte du fichier reçu (`Got`) ;
4. il la compare aux empreintes du `.txt` (`Expected`) ;
5. si aucune ne correspond, il s'arrête **avant d'installer**.

**Pourquoi plusieurs empreintes par paquet ?** Un paquet est publié sous plusieurs formes : prêt à installer (`.whl`,
parfois un par système) et code source (`.tar.gz`). pip accepte n'importe laquelle de la liste.

**La limite :** une empreinte ne prouve pas qu'un fichier est **sain**, seulement que c'est **toujours le même**. C'est
la *confiance au premier contact* : si le paquet était déjà piégé au moment du verrouillage, on a verrouillé le
piège. D'où les protections en plus : pip-audit, le délai de 7 jours de Dependabot, les attestations PyPI.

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
| `FROM python:3.14-slim@sha256:…` | Part de l'image officielle Python, figée par son *digest* (son empreinte exacte). `slim` = version allégée : moins de paquets système, donc moins de failles possibles. |
| `ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1` | Pas de fichiers `.pyc` inutiles, et logs affichés immédiatement. |
| `WORKDIR /app` | Dossier de travail dans le conteneur. |
| `RUN apt-get update && apt-get install -y --only-upgrade passwd login.defs && rm -rf ...` | **Correctif temporaire** (CVE-2026-150246) : met à jour deux paquets Debian déjà présents dans l'image Python, qui n'est pas encore corrigée. `--only-upgrade` = met à jour, n'installe rien de nouveau. `rm -rf` supprime le catalogue de paquets téléchargé, devenu inutile. À retirer quand l'image Python contiendra le correctif. |
| `RUN useradd ... appuser` | Crée un utilisateur sans droits, sans mot de passe ni shell. Placé tôt : cette étape ne change jamais, elle reste donc toujours en cache. |
| `COPY requirements.txt .` puis `RUN pip install ... && pip uninstall pip -y` | Installe **seulement** les dépendances d'exécution (pas les outils de test). `--require-hashes` refuse un paquet dont l'empreinte ne correspond pas. `--no-cache-dir` évite de garder les téléchargements dans l'image. Puis **supprime pip** : il ne sert qu'à installer, pas à faire tourner l'app (voir job Trivy plus bas). |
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

## auth-service

Même organisation que `hello-service` (pyproject, requirements, Dockerfile, tests). Ce service gère les comptes :
pour l'instant l'inscription, `POST /auth/register` (US-1) ; la connexion (US-2) viendra à l'étape suivante.

Le trajet d'une inscription : la requête arrive dans `main.py`, `schemas.py` vérifie les données, `security.py`
calcule le hachage du mot de passe, `models.py` décrit la ligne à enregistrer et `db.py` fournit la connexion
à la base.

### Nouvelles dépendances (`requirements.in`)

| Paquet | Rôle |
|--------|------|
| `argon2-cffi` | Hachage des mots de passe avec Argon2id (SEC-1). |
| `sqlalchemy` | Accès à la base de données. Les valeurs sont envoyées **à part** du texte SQL : pas d'injection SQL possible. |
| `email-validator` | Vérifie le format des adresses e-mail pour le type `EmailStr` de Pydantic (SEC-4). Pas de requête réseau. |

Licences : `email-validator` est sous *Unlicense* et `cffi` (utilisé par `argon2-cffi`) sous *MIT-0*. Toutes
deux sont encore plus permissives que MIT ; on les a ajoutées à `allow-licenses` dans la CI (journal des
décisions de `docs/SPEC.md`, 2026-12-18).

### `app/config.py`
Les réglages lus dans les **variables d'environnement** (SEC-5). Pour l'instant un seul : `DATABASE_URL`, l'adresse
de la base. Par défaut, un fichier SQLite `auth.db` dans le dossier courant (ignoré par Git grâce à `*.db`).
En phase 4, ce sera une adresse PostgreSQL, qui contient un mot de passe : elle ne doit venir que de
l'environnement, jamais du code.

### `app/db.py`
La connexion à la base.

| Élément | Rôle |
|---------|------|
| `engine` | Le « moteur » qui gère les connexions. Créé une seule fois ; il ne se connecte vraiment qu'à la première requête. |
| `_connect_args` | Option propre à SQLite (`check_same_thread`) : FastAPI peut utiliser la connexion depuis plusieurs fils d'exécution. |
| `SessionLocal` | Une « fabrique » de sessions. Une session = une conversation avec la base (un lot de modifications). |
| `class Base` | La classe parente de toutes les tables du service. |
| `def get_db()` | Une **dépendance** FastAPI : donne à chaque requête sa propre session, fermée automatiquement à la fin. |

**`yield` dans `get_db` :** la fonction ouvre la session, la **prête** à la route (`yield`), se met en pause
pendant la requête, puis reprend pour la fermer (le `with`). Le type de retour `Iterator[Session]` dit à mypy
« cette fonction donne des sessions une par une ».

**Une session par requête :** deux requêtes simultanées ont chacune leur session et leur transaction. Un
`rollback` (annulation) dans l'une ne touche pas l'autre.

### `app/models.py`
La table `users`. Seul `auth-service` la lit ou l'écrit (règle : une base par service).

| Colonne | Rôle |
|---------|------|
| `id` | Identifiant, attribué par la base. |
| `email` | `unique=True` : la base elle-même refuse un deuxième compte avec le même e-mail, même si deux requêtes arrivent en même temps. 320 = longueur maximale d'une adresse. |
| `password_hash` | Le hachage Argon2id, **jamais** le mot de passe (SEC-1). |
| `created_at` | Date de création, en UTC. |

Pas de colonne `password_changed_at` pour l'instant. Elle servira plus tard à invalider les jetons émis avant
un changement de mot de passe.

### `app/schemas.py`
La **forme** des données acceptées et renvoyées, vérifiée par Pydantic (SEC-4). FastAPI s'en sert aussi pour
générer la documentation OpenAPI (`/docs`) : c'est l'approche *code-first* (le contrat est déduit du code).
L'inverse, *spec-first*, consiste à écrire d'abord le contrat OpenAPI puis le code ; utile quand plusieurs équipes
dépendent du contrat, mais il y a alors deux sources de vérité à garder d'accord.

| Élément | Rôle |
|---------|------|
| `PASSWORD_MIN_LENGTH = 15`, `PASSWORD_MAX_LENGTH = 128` | Les limites de longueur du mot de passe (voir ci-dessous). |
| `class RegisterRequest` | Le corps attendu par `POST /auth/register` : `email` et `password`. |
| `extra="forbid"` | Tout champ inattendu est refusé (422). Protège de l'*assignation de masse* : un client qui enverrait `{"is_admin": true}`. |
| `email: EmailStr` | Format vérifié par `email-validator`. |
| `Field(min_length=..., max_length=...)` | Longueur du mot de passe vérifiée avant d'arriver dans notre code. |
| `class UserPublic` | Ce que l'API renvoie : `id` et `email`, jamais le mot de passe ni son hachage. `from_attributes=True` permet de le construire à partir d'un objet `User`. |

**Pourquoi 15 à 128 caractères ?** Recommandation NIST SP 800-63B rév. 4 :
- au moins **15** caractères quand le mot de passe est le seul moyen de connexion (c'est notre cas) ;
- **pas de règles de composition** (majuscule, chiffre, caractère spécial obligatoires) : elles poussent à des
  mots de passe prévisibles comme `Motdepasse1!`. La longueur compte plus ;
- accepter des mots de passe d'au moins **64** caractères (phrases de passe, gestionnaires de mots de passe).
  128 laisse de la marge, tout en limitant le travail de hachage qu'un attaquant pourrait imposer au serveur
  avec un texte énorme (déni de service).

Pas encore fait : refuser les mots de passe déjà fuités (listes de mots de passe compromis), aussi recommandé
par le NIST.

**Les annotations de type** (`email: EmailStr`, `-> str`) : pour Python seul, elles ne changent rien à
l'exécution, un peu comme des commentaires. Mais des outils les lisent : mypy et Pylance pour vérifier le code
sans le lancer, et Pydantic **pendant** l'exécution, pour valider les données. Dans ce fichier, elles changent
donc vraiment le comportement.

### `app/security.py`
Le hachage des mots de passe (SEC-1).

| Élément | Rôle |
|---------|------|
| `_hasher = PasswordHasher()` | Argon2id avec les réglages par défaut de la bibliothèque, qui suivent la RFC 9106. |
| `def hash_password(password)` | Renvoie le hachage à stocker à la place du mot de passe. |

**Même mot de passe, hachages différents :** chaque hachage utilise un **sel** aléatoire. Deux utilisateurs avec
le même mot de passe n'ont donc pas le même hachage en base.

**Alors comment vérifier un mot de passe ?** Le résultat ressemble à
`$argon2id$v=19$m=65536,t=3,p=4$<sel>$<hachage>` : il contient lui-même les réglages et le sel. Pour vérifier,
on relit le sel, on recalcule le hachage du mot de passe saisi et on compare (ce sera l'étape de connexion).

### `app/main.py`

| Élément | Rôle |
|---------|------|
| `lifespan` | Code lancé au démarrage du serveur (avant le `yield`) et à l'arrêt (après). Ici : crée les tables si elles n'existent pas. Plus tard, un outil de migration (Alembic) le remplacera. Type de retour `AsyncGenerator[None]` (l'ancien `AsyncIterator` faisait râler Pylance). |
| `POST /auth/register` | Met l'e-mail en minuscules (`Alice@Example.com` = `alice@example.com`), hache le mot de passe, enregistre. Répond `201` avec `UserPublic`. |
| `except IntegrityError` | La contrainte `unique` a refusé l'e-mail : on annule (`rollback`) et on répond `409` avec un message court, `Email already registered`. |
| `from None` | Ne rattache pas l'erreur de la base à la réponse : le client ne voit aucun détail interne (SEC-4). |

**Pourquoi laisser la base vérifier le doublon**, plutôt que chercher l'e-mail avant d'insérer ? Entre la
recherche et l'insertion, une deuxième requête pourrait passer. La contrainte `unique` de la base, elle, ne
laisse jamais passer deux comptes identiques.

### `tests/conftest.py`
Les **fixtures** partagées par les tests : des objets préparés que pytest donne aux tests qui les demandent
en paramètre.

| Fixture | Rôle |
|---------|------|
| `db_session` | Une base SQLite **en mémoire**, vide, neuve pour chaque test, détruite après. `StaticPool` = toujours la même connexion, sinon chaque connexion verrait une autre base vide. |
| `client` | Un `TestClient` dont les routes utilisent cette base de test. `dependency_overrides` remplace `get_db` par notre session. |

### `tests/test_register.py`
Les tests de l'inscription (US-1, SEC-1, SEC-4).

| Test | Vérifie que… |
|------|--------------|
| `test_register_creates_account` | l'inscription répond `201` avec **exactement** `id` et `email`. `set(response.json())` ne garde que les clés du dictionnaire. |
| `test_password_is_stored_as_argon2id_hash` | la base contient un hachage Argon2id, pas le mot de passe. |
| `test_same_password_gives_different_hashes` | deux comptes avec le même mot de passe ont des hachages différents (sel). |
| `test_email_is_case_insensitive` | `Alice@Example.COM` est refusé (`409`) si `alice@example.com` existe déjà. |
| `test_invalid_email_is_rejected` | un e-mail mal formé est refusé (`422`). |
| `test_unknown_field_is_rejected` | `is_admin` en plus est refusé (`422`, assignation de masse). |
| `test_duplicate_email_is_rejected` | un e-mail déjà utilisé, même avec un autre mot de passe, est refusé (`409`) avec un message générique. |
| `test_password_at_limits_is_accepted` | 15 et 128 caractères sont acceptés (`201`). |
| `test_password_outside_limits_is_rejected` | 14 et 129 caractères sont refusés (`422`). |

**Le mot de passe de test** est tiré au hasard à chaque lancement (`secrets.token_urlsafe(16)`) : aucun mot de
passe écrit dans le code, même faux (Bandit le signalerait). Attention : `token_urlsafe(16)` compte 16 **octets**
aléatoires, ce qui donne environ 22 caractères, pas 16. Pour une longueur exacte, on écrit `"x" * 15`.

**Tests de limite :** on teste juste à l'intérieur (15, 128 : acceptés) et juste à l'extérieur (14, 129 : refusés)
de chaque limite. Les limites sont **recopiées** dans le fichier de test (`PASSWORD_MIN_LENGTH = 15`…) au lieu
d'être importées de `app/schemas.py`. C'est voulu : un test ne doit pas calculer ce qu'il attend à partir du code
qu'il vérifie. Si quelqu'un change la limite dans le code seulement, le test échoue et oblige à décider
consciemment. Le prix : deux endroits à modifier quand la règle change.

**`@pytest.mark.parametrize`** lance la même fonction de test avec plusieurs valeurs. Chaque valeur donne un test
séparé, nommé par `ids=` : `[shortest]`, `[longest]`, `[too_short]`, `[too_long]`. Si un cas échoue, le rapport
dit lequel. On regroupe quand seule la **donnée** change ; on sépare en plusieurs fonctions quand la
**vérification** change.

### `Dockerfile` (différences avec hello-service)
`RUN mkdir /app/data && chown appuser:appuser /app/data` crée le seul dossier où `appuser` peut écrire, pour le
fichier SQLite ; le code reste en lecture seule. `ENV DATABASE_URL=sqlite:////app/data/auth.db` pointe la base
vers ce dossier (quatre `/` : `sqlite:///` puis le chemin absolu `/app/...`). Temporaire : en phase 4, la base
sera PostgreSQL, dans son propre conteneur.

## CI : `.github/workflows/ci.yml`

La **CI** (intégration continue) : GitHub lance automatiquement nos vérifications sur une machine neuve à chaque
Pull Request. Si une étape échoue, la PR est marquée en rouge avant que le code n'arrive sur `main`.
GitHub trouve tout seul les fichiers du dossier `.github/workflows/`.

| Partie | Rôle |
|--------|------|
| `name: CI` | Nom affiché dans l'onglet *Actions* de GitHub et sur la PR. |
| `on:` | Les événements qui déclenchent le workflow : PR, push sur `main`, et tous les jours (`schedule`, voir plus bas). |
| `permissions: contents: read` | **Moindre privilège** : le jeton du workflow peut seulement lire le code. Si une action utilisée était piégée, elle ne pourrait rien modifier. |
| `concurrency` | Annule l'ancien run quand un nouveau commit arrive sur la même branche. |
| `jobs:` → `service-checks` | Un *job* = une suite d'étapes sur une machine (`runs-on: ubuntu-latest`). |
| `strategy.matrix.service` | Une **matrice** : le même job est lancé une fois par service de la liste (`hello-service`, `auth-service`), en parallèle. `${{ matrix.service }}` est remplacé par le nom du service. Nouveau service = une ligne de plus dans la liste. Le job `image-scan` (Trivy) utilise la même liste. |
| `fail-fast: false` | Si un service échoue, les autres sont quand même vérifiés : on voit tous les résultats. |
| `defaults.run.working-directory` | Toutes les commandes tournent dans `services/<service>`. |
| `uses: actions/checkout@<SHA> # vX.Y.Z` | Une *action* = un module réutilisable. Celle-ci télécharge le code du dépôt. `persist-credentials: false` évite de laisser le jeton GitHub sur le disque. |
| `uses: actions/setup-python@<SHA> # vX.Y.Z` | Installe Python 3.14 (comme dans le Dockerfile) et garde les téléchargements pip en cache. |
| `run: ...` | Les mêmes commandes qu'en local : `pip install`, `ruff check`, `ruff format --check`, `mypy`, `pytest --cov`. |

**Pourquoi un SHA et pas `@v7` ?** Une étiquette comme `v7` peut être déplacée vers un autre code, par exemple par un
pirate. Un SHA désigne toujours exactement le même code. Il garantit que le code **ne change pas**, pas qu'il est
**sans danger** : on lit les notes de version avant d'en accepter un nouveau. Le numéro de version est en commentaire
pour les humains ; Dependabot met à jour les deux.

**Pourquoi `ruff format --check` et pas `ruff format` ?** En CI on ne modifie pas le code : on vérifie seulement.
`--check` échoue si un fichier n'est pas bien formaté, et c'est au développeur de corriger en local.

### La CI quotidienne : `schedule`

`cron: "33 2 * * *"` relance toute la CI chaque jour à 02:33 UTC, même si personne ne touche au code. Une faille peut
être **découverte demain** dans un paquet qu'on utilise déjà : Trivy et pip-audit consultent à chaque fois une liste à
jour. GitHub ne lance les tâches programmées que depuis `main`.

**Une CI verte n'est vraie qu'au moment où elle a tourné.** Exemple vécu : la PR #5 était verte la veille, mais `main` est
devenue rouge juste après la fusion. La PR n'y était pour rien : entre-temps, Trivy connaissait une nouvelle faille de
l'image de base (CVE-2026-150246, corrigée par la PR #9). Pour une PR qui attend depuis un moment, relancer la CI avec
`gh pr update-branch` avant de fusionner.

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

Le job `service-checks` (un par service) ne garde que ce qui a besoin des bibliothèques du service : mypy, pytest, pip-audit.

**Nom d'un job = nom du contrôle exigé.** La règle « Protect main » sur GitHub exige des contrôles par leur **nom**
(par ex. `auth-service (types, tests, dependencies)`). Renommer un job, ou en ajouter un qu'on veut rendre
obligatoire, demande de mettre à jour cette règle. Sinon, une PR reste bloquée en attendant un contrôle qui ne
viendra jamais.

**Pourquoi ne pas scanner seulement les fichiers modifiés ?** Une nouvelle règle, une nouvelle version d'outil ou
un changement de config peut révéler un problème dans un fichier **non modifié** ; un changement dans un fichier
peut rendre dangereux le code d'un autre. Et le scan complet prend quelques secondes. Règle courante : scan
complet en CI, retour rapide sur les fichiers modifiés en local (hook pre-commit). Mieux que « fichiers modifiés » :
« seulement les **nouvelles** alertes » (check CodeQL de la PR, *baseline* Bandit).

**Compromis connu :** les versions de ruff/Bandit sont écrites à deux endroits (`requirements-tools.in` et
`requirements-dev.in` du service). Dependabot mettra les deux à jour ; à centraliser plus tard.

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

### Job `dependency-review` : ce que la PR change (SEC-6)

Il compare les dépendances de la PR à celles de `main`, grâce au **graphe de dépendances** de GitHub (à activer dans
*Settings → Advanced Security*, sinon le job échoue avec `Forbidden`).

| Réglage | Rôle |
|---------|------|
| `if: github.event_name == 'pull_request'` | Seulement sur les PR : un push ou la CI quotidienne n'a rien à comparer. |
| `fail-on-severity: moderate` | Bloque à partir d'une faille moyenne. Plus strict que Trivy (`HIGH`), car on ne juge que des paquets **nouveaux ou modifiés** : il est encore facile d'en choisir un autre. |
| `fail-on-scopes: runtime, development, unknown` | Contrôle aussi les outils de développement : piégés, ils agiraient sur nos machines et en CI. |
| `allow-licenses: MIT, Apache-2.0, …` | Seules ces licences passent. Une autre licence connue bloque ; une licence inconnue donne un avertissement. On n'en ajoute qu'en cas de besoin. |

**Premier blocage :** `typing-extensions`, licence `Python-2.0.1`. C'est la licence historique de Python, qui empile
celles de CWI, CNRI, BeOpen et de la Python Software Foundation. Elle est peu contraignante : on l'a autorisée.

**Limite :** d'après GitHub, les alertes de failles ne couvrent pas les actions figées par SHA (les nôtres). On garde
les SHA : ils empêchent de remplacer le code d'une action à notre insu, et Dependabot propose les nouvelles versions.

**Problème ouvert (2026-12-11) :** le job ne liste ni `requirements-dev.txt` ni `ci.yml`. L'oubli vient des données
renvoyées par GitHub, cause inconnue. Risque faible : pip-audit couvre les failles des outils de développement. Après
la fusion, regarder *Insights → Dependency graph* pour savoir si ces fichiers sont vus sur `main`.

### Job `image-scan` : Trivy (SEC-7)

Un **troisième job**, en parallèle des deux autres : il scanne **l'image Docker qu'on livrerait**, c'est-à-dire le
produit fini, y compris ce qui vient de l'image de base (paquets Debian, Python, pip…).

| Étape | Rôle |
|-------|------|
| `docker build -t "<service>:ci" "services/<service>"` | Construit l'image comme en production (une fois par service de la matrice). |
| `docker save "<service>:ci" -o image.tar` | Exporte l'image dans un fichier. Trivy lit ce fichier : on ne lui donne **pas** le socket Docker (`/var/run/docker.sock`), qui donne le contrôle total de Docker sur la machine (moindre privilège). |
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

## Figer les versions et les mettre à jour : `.github/dependabot.yml`

On **fige** tout ce qui vient de l'extérieur, pour que rien ne change sans passer par une PR :

| Quoi | Figé par | Pourquoi |
|------|----------|----------|
| Paquets Python | version + empreintes (`.txt`) | voir « Verrouiller les dépendances » |
| Image de base Docker | *digest* `@sha256:…` | le tag `3.14-slim` est une étiquette : il pointe vers une nouvelle image à chaque mise à jour |
| Actions GitHub | SHA du commit | un tag comme `v5` peut être déplacé vers un autre code, par exemple si le compte de l'auteur est piraté |

Le risque, si on fige, est de rester sur de vieilles versions. C'est le rôle de **Dependabot** : il ouvre une PR quand
une nouvelle version sort, la CI la teste, et un humain décide.

| Réglage | Rôle |
|---------|------|
| `package-ecosystem` : `pip`, `github-actions`, `docker`, `devcontainers` | Les quatre familles à surveiller. |
| `interval: "weekly"` | Cherche les nouveautés chaque semaine. |
| `cooldown: default-days: 7` | Attend 7 jours après une sortie : les versions piégées sont souvent repérées vite. Les corrections de sécurité ne sont pas retardées. |
| `groups` | Regroupe les mises à jour mineures Python dans une seule PR. Une version majeure a sa propre PR. |

GitHub ne l'applique que sur `main`, mais le valide dès la PR (contrôle `.github/dependabot.yml`). À ne pas confondre :
- ***version updates*** (ce fichier) : proposer les nouvelles versions ;
- ***security updates*** (réglage GitHub) : corriger une faille connue ;
- ***malware alerts*** (réglage GitHub) : prévenir d'un paquet piégé **exprès**, et pas d'une simple erreur.

## Protection de `main` (SEC-10)

Réglage du site GitHub (Settings → Rules → Rulesets → « Protect main »), pas un fichier du dépôt. Sans exception, même
pour le propriétaire :

| Règle | Effet |
|-------|-------|
| Pull Request obligatoire | Pas de `git push` direct sur `main`. |
| Contrôles obligatoires (*required status checks*) | Fusion refusée tant que les 8 contrôles de la CI ne sont pas verts. |
| Suppression et `push --force` interdits | L'historique de `main` ne peut être ni effacé ni réécrit. |

- **Les noms comptent :** GitHub reconnaît un contrôle par son nom exact. Renommer un job de la CI oblige à modifier la
  règle, sinon les PR attendent sans fin un contrôle qui n'existe plus.
- **`.github/dependabot.yml` n'est pas obligatoire :** ce contrôle de Dependabot n'apparaît que sur certaines PR (par
  exemple la #6) ; il bloquerait toutes les autres.
- **Trois contrôles CodeQL :** `CodeQL (python)` et `CodeQL (actions)` prouvent que l'analyse a tourné ; `CodeQL` donne
  son résultat.
- **Une PR n'a pas besoin d'être à jour avec `main`** pour être fusionnée : plus simple à une personne, et la CI tourne de
  nouveau sur `main` après la fusion.
- **Protection testée le 2026-12-16 :** fusion de la PR #9 demandée avant la fin de la CI, et refusée par GitHub
  (`Repository rule violations found`). Une fois les 8 contrôles verts, la fusion a été acceptée.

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
n'est jamais envoyé sur GitHub. Dans un nouveau Codespace, `.devcontainer/setup.sh` l'active ; ailleurs, chaque
développeur doit lancer ce script ou `pre-commit install` lui-même. Et chacun peut contourner le hook avec `git commit --no-verify`. Hook + CI = **défense en profondeur**.

**Pourquoi pre-commit a son propre venv, et pas celui du service :** il n'appartient à aucun service.
Le venv d'un service, c'est la caisse à outils d'un chantier (versions figées dans `requirements-dev.txt`,
reproduites en CI). `.devcontainer/.venv`, c'est l'établi de l'atelier : des outils pour tout le repo, accessibles partout
grâce à des raccourcis dans `~/.local/bin`. La version de pre-commit est fixée dans `.devcontainer/requirements.in`,
celle de gitleaks via `rev`.

| Démo | Faux secret dans l'historique ? | Public ? | Nettoyage |
|------|---------------------------------|----------|-----------|
| CI (PR #3) | oui, pour toujours | oui | fermer la PR, supprimer les branches ; la PR fermée reste visible |
| Hook pre-commit | **non** (commit refusé) | **non** | supprimer le fichier |
