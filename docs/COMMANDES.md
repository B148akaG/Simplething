# Récap des commandes

Les commandes utilisées dans le projet, dans l'ordre où on les a apprises, avec ce qu'elles font.
Mis à jour au fur et à mesure.

## Se déplacer et regarder

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `ls` | Liste les fichiers du dossier courant. |
| `ls -a` | Pareil, mais affiche aussi les fichiers cachés (ceux qui commencent par un point, comme `.gitignore` ou `.venv`). `-a` = *all*. |
| `cd services/hello-service` | Se place dans le dossier indiqué (*change directory*). N'affiche rien si ça marche. |
| `cd /workspaces/Simplething` | Revient à la racine du projet (chemin absolu, marche depuis n'importe où). |
| `cd ..` / `cd ../..` | Remonte d'un dossier (le parent) / de deux dossiers. `.` = le dossier courant, `..` = le parent. |

## Git : branches

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `git status` | Montre sur quelle branche on est et quels fichiers ont changé. |
| `git checkout -b <nom>` | Crée une nouvelle branche et se place dessus. Les modifications non commitées suivent. |
| `git switch -c <nom>` | Exactement la même chose, en version moderne (Git a découpé `checkout` en `switch` et `restore`). |
| `git checkout main` | Revient sur la branche `main`. |
| `git pull --ff-only origin main` | Récupère la dernière version de `main` depuis GitHub (par exemple après la fusion d'une PR). |

Branches créées jusqu'ici :
- `docs/spec-v1` : la spec et CLAUDE.md (phase 0, PR #1).
- `phase1/hello-service` : le service hello-world et la CI (phase 1).

Le nom suit le modèle `catégorie/sujet`.

> ⚠️ Piège rencontré : `git checkout - b phase1/hello-service` (avec un espace entre `-` et `b`) ne marche pas.
> Git ne voit plus l'option `-b` et croit que `-`, `b`, `phase1/hello-service` sont des fichiers :
> `error: pathspec '-' did not match any file(s)`. Une option s'écrit toujours collée : `-b`.

## Python : environnement virtuel et dépendances

À lancer depuis `services/hello-service/`.

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `python3 --version` | Affiche la version de Python installée (ici 3.14). |
| `python3 -m venv .venv` | Crée un environnement virtuel dans le dossier `.venv` : un Python et des bibliothèques propres à ce service. Ignoré par Git (`.gitignore`). |
| `source .venv/bin/activate` | Active le venv dans le terminal courant : ensuite `pip`, `pytest`… utilisent ceux du venv. L'invite affiche `(.venv)`. |
| `.venv/bin/pip install -r requirements-dev.txt` | Installe les bibliothèques listées dans le fichier (`-r` = lis la liste dans ce fichier). |
| `.venv/bin/pip uninstall -y <paquet>` | Désinstalle un paquet du venv. `-y` répond « oui » automatiquement à la confirmation. |
| `.venv/bin/pip show <paquet>` | Affiche les infos d'un paquet installé : version, emplacement, `Requires` (ses dépendances obligatoires), `Required-by` (qui l'a fait installer). |

> ⚠️ Piège rencontré : `pip show starlette` (sans `.venv/bin/`) répond `Package(s) not found`.
> C'est le pip global du Codespace, qui ne voit pas ce qui est installé dans le venv. Toujours utiliser `.venv/bin/pip`.

> 💡 Avec le préfixe `!` dans Claude Code, chaque commande tourne dans un shell neuf, donc `source ...activate`
> est oublié tout de suite. On appelle alors directement `.venv/bin/pip`, `.venv/bin/pytest`, etc.
> Dans un vrai terminal du Codespace, `activate` reste actif.

## Tests et qualité du code

À lancer depuis `services/hello-service/`.

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `.venv/bin/pytest` | Lance les tests du dossier `tests/` (réglage dans `pyproject.toml`). |
| `.venv/bin/ruff check .` | **Linter** : cherche les erreurs, bugs probables, imports mal rangés et problèmes de sécurité (règles dans `pyproject.toml`). `.` = le dossier courant. Ne s'occupe pas de la mise en forme. |
| `.venv/bin/ruff format --diff .` | **Formateur**, en mode aperçu : montre ce qu'il changerait (espaces, guillemets, lignes vides…) sans toucher aux fichiers. `-` = ligne retirée, `+` = ligne ajoutée. |
| `.venv/bin/ruff format .` | Applique vraiment la mise en forme standard aux fichiers. |
| `.venv/bin/mypy .` | **Vérificateur de types** : contrôle que les annotations (`-> dict[str, str]`, `-> None`…) correspondent à ce que fait le code, sans le lancer. Mode `strict` (dans `pyproject.toml`). |
| `.venv/bin/pytest --cov=app --cov-report=term-missing` | Lance les tests **et** mesure la couverture du dossier `app/` : le % de lignes exécutées par les tests, avec les numéros des lignes non testées (colonne `Missing`). Le projet exige ≥ 80 %. |
| `cd <dossier> && <commande>` | `&&` enchaîne deux commandes : la deuxième ne tourne que si la première a réussi. |

> ⚠️ Piège rencontré : `.venv/bin/pi install ...` (faute de frappe) → `No such file or directory`.
> Grâce au `&&`, la suite de la chaîne (pytest) ne s'est pas lancée.

> 💡 Astuces terminal : la flèche ↑ rappelle la commande précédente (pour la corriger au lieu de tout retaper),
> et la touche Tab complète les noms de fichiers et de commandes.

Lire le résultat de pytest :
- `collected 1 item` : pytest a trouvé 1 test.
- `tests/test_health.py .` : chaque `.` est un test réussi (`F` = échoué, `E` = erreur).
- `1 passed, 1 warning` : le bilan. Un *warning* n'est pas un échec, mais il signale quelque chose à corriger.
