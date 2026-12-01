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
