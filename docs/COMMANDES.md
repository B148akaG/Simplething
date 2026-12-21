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

## Git : commits

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `git add <fichiers ou dossiers>` | Met des fichiers dans la **zone de préparation** (*staging*) : la liste de ce qui partira dans le prochain commit. Un dossier ajoute tout son contenu (sauf ce qui est dans `.gitignore`). |
| `git add --dry-run <...>` | Simule le `git add` : montre ce qui serait ajouté, sans rien faire. Pratique pour vérifier que le `.gitignore` marche. |
| `git restore --staged <fichier>` | Retire un fichier de la préparation (ses modifications sont gardées). |
| `git commit -m "titre" -m "corps"` | Enregistre la préparation dans l'historique, avec un message. |
| `git push -u origin <branche>` | Envoie les commits de la branche sur GitHub (`origin`). `-u` relie la branche locale à celle de GitHub : ensuite, un simple `git push` suffit. |
| `git log --oneline` | Affiche l'historique, un commit par ligne (identifiant court + titre). |

Bonnes pratiques :
- **Un commit = une idée** (ex. : un commit pour la doc, un pour le code).
- Titre au format *Conventional Commits* : `docs:` (documentation), `feat:` (fonctionnalité), `fix:` (correction), `ci:` (CI), `test:` (tests).
- Dans `git status` : `Changes to be committed` = préparé, `Changes not staged` = modifié mais pas préparé, `Untracked` = nouveau, pas encore suivi.

## Git : branches existantes

Branches créées jusqu'ici :
- `docs/spec-v1` : la spec et CLAUDE.md (phase 0, PR #1).
- `phase1/hello-service` : le service hello-world et la CI (phase 1).

Le nom suit le modèle `catégorie/sujet`.

> ⚠️ Piège rencontré : `git checkout - b phase1/hello-service` (avec un espace entre `-` et `b`) ne marche pas.
> Git ne voit plus l'option `-b` et croit que `-`, `b`, `phase1/hello-service` sont des fichiers :
> `error: pathspec '-' did not match any file(s)`. Une option s'écrit toujours collée : `-b`.

## Python : environnement virtuel et dépendances

À lancer depuis le dossier du service : `services/hello-service/` ou `services/auth-service/`. Chaque service a son
propre `.venv` : les commandes sont les mêmes, seul le dossier change.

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

À lancer depuis le dossier du service : `services/hello-service/` ou `services/auth-service/`.

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `.venv/bin/pytest` | Lance les tests du dossier `tests/` (réglage dans `pyproject.toml`). |
| `.venv/bin/ruff check .` | **Linter** : cherche les erreurs, bugs probables, imports mal rangés et problèmes de sécurité (règles dans `pyproject.toml`). `.` = le dossier courant. Ne s'occupe pas de la mise en forme. |
| `.venv/bin/ruff format --diff .` | **Formateur**, en mode aperçu : montre ce qu'il changerait (espaces, guillemets, lignes vides…) sans toucher aux fichiers. `-` = ligne retirée, `+` = ligne ajoutée. |
| `.venv/bin/ruff format .` | Applique vraiment la mise en forme standard aux fichiers. |
| `.venv/bin/mypy .` | **Vérificateur de types** : contrôle que les annotations (`-> dict[str, str]`, `-> None`…) correspondent à ce que fait le code, sans le lancer. Mode `strict` (dans `pyproject.toml`). |
| `.venv/bin/pytest --cov=app --cov-report=term-missing` | Lance les tests **et** mesure la couverture du dossier `app/` : le % de lignes exécutées par les tests, avec les numéros des lignes non testées (colonne `Missing`). Le projet exige ≥ 80 %. |
| `cd <dossier> && <commande>` | `&&` enchaîne deux commandes : la deuxième ne tourne que si la première a réussi. |
| `.venv/bin/pytest -v` | Pareil, en mode bavard (*verbose*) : une ligne par test, avec `PASSED` ou `FAILED`. |
| `.venv/bin/pytest tests/test_register.py::test_duplicate_email_is_rejected` | Lance **un seul** test : `fichier::nom_du_test`. |
| `.venv/bin/pytest "tests/test_register.py::test_password_outside_limits_is_rejected[too_long]"` | Lance un seul cas d'un test paramétré : son nom est entre crochets. Les guillemets empêchent le terminal d'interpréter les `[ ]`. |
| `services/auth-service/.venv/bin/ruff format services/auth-service` | Depuis la racine : on donne le chemin complet de ruff, puis le dossier à formater. |

> ⚠️ Piège rencontré : `.venv/bin/pi install ...` (faute de frappe) → `No such file or directory`.
> Grâce au `&&`, la suite de la chaîne (pytest) ne s'est pas lancée.

> ⚠️ Piège rencontré : `ruff format` tout seul → `command not found`. ruff n'est pas installé pour tout le
> système, seulement dans le `.venv` de chaque service. Il faut donc l'appeler par son chemin :
> `.venv/bin/ruff` depuis le service, ou `services/auth-service/.venv/bin/ruff` depuis la racine.

> 💡 Astuces terminal : la flèche ↑ rappelle la commande précédente (pour la corriger au lieu de tout retaper),
> et la touche Tab complète les noms de fichiers et de commandes.

Lire le résultat de pytest :
- `collected 1 item` : pytest a trouvé 1 test.
- `tests/test_health.py .` : chaque `.` est un test réussi (`F` = échoué, `E` = erreur).
- `1 passed, 1 warning` : le bilan. Un *warning* n'est pas un échec, mais il signale quelque chose à corriger.
- En cas d'échec, pytest affiche la ligne fautive précédée de `>` et l'explication précédée de `E`, par exemple
  `E  assert 201 == 422` : on attendait `422`, le serveur a répondu `201`.

## Docker

À lancer depuis la racine du projet.

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `docker build -t hello-service services/hello-service` | Construit l'image à partir du Dockerfile du dossier donné (le *contexte de build*). `-t` lui donne un nom (*tag*), ici `hello-service` (= `hello-service:latest`). |
| `docker run --rm hello-service id` | Crée un conteneur à partir de l'image, mais lance `id` à la place du `CMD` : affiche l'utilisateur courant. `--rm` supprime le conteneur une fois terminé. |
| `docker run --rm -d -p 8000:8000 --name hello hello-service` | Lance le serveur en arrière-plan (`-d`, *detached*). `-p 8000:8000` = port 8000 de ma machine → port 8000 du conteneur. `--name` lui donne un nom pratique. Affiche l'identifiant (ID) du conteneur créé. |
| `curl http://localhost:8000/health` | Envoie une requête HTTP GET et affiche la réponse. Ajouter `-s` (*silent*) pour masquer le tableau de progression. |
| `docker pull python:3.14-slim` | Télécharge la dernière version de l'image Python de base. |
| `docker run --rm python:3.14-slim dpkg-query -W passwd login.defs` | Affiche la version de ces deux paquets Debian dans l'image. À comparer avec la colonne « Fixed Version » de Trivy pour savoir si l'image est corrigée. |
| `docker ps` | Liste les conteneurs en cours d'exécution. |
| `docker logs hello` | Affiche ce que le conteneur a écrit (logs d'uvicorn). |
| `docker stop hello` | Arrête le conteneur (et le supprime, grâce au `--rm`). |

Lire la sortie de `docker build` :
- `[1/6]`, `[2/6]`… : une étape par instruction du Dockerfile. `CACHED` = étape réutilisée du cache.
- `FROM ...python:3.14-slim@sha256:...` : Docker affiche le *digest*, l'empreinte exacte de l'image de base utilisée.
- `WARNING: Running pip as the 'root' user` : normal dans un Dockerfile (le conteneur est isolé et Python est
  dans `/usr/local`, séparé des paquets Debian). Ce n'est pas une erreur.

Lire les logs d'uvicorn :
- `Started server process [1]` : uvicorn est le processus n°1 (PID 1) du conteneur, c'est lui « le conteneur ».
- `172.17.0.1:52016 - "GET /health HTTP/1.1" 200 OK` : la requête vient de `172.17.0.1`, la passerelle du réseau
  Docker, donc de **l'extérieur** du conteneur. C'est pour ça qu'uvicorn doit écouter sur `0.0.0.0` et pas `127.0.0.1`.

Résultat attendu de `id` : `uid=10001(appuser)`. Si on voyait `uid=0(root)`, le `USER` ne serait pas appliqué.

## YAML et workflows GitHub

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `python3 -c "import yaml; print(yaml.safe_load(open('.github/workflows/ci.yml'))[True])"` | Lit le fichier avec un lecteur YAML : s'il y a une erreur de syntaxe, il indique la ligne et la colonne. Affiche le bloc `on:` (rangé sous la clé `True`, car YAML lit le mot `on` comme « vrai »). |

> ⚠️ Pièges rencontrés en YAML :
> - `pull_request` sans `:` → `mapping values are not allowed here`. Une clé se termine toujours par `:`.
> - `branches: - main` sur une seule ligne → `sequence entries are not allowed here`. Un élément de liste `- `
>   va sur sa propre ligne, indenté sous la clé (ou bien en ligne : `branches: [main]`).
> - `branch:` au lieu de `branches:` : syntaxe YAML valide, mais GitHub refuse les clés qu'il ne connaît pas.
> - Chemin `.github/workflow/` (sans `s`) → `FileNotFoundError`. GitHub ne lit **que** `.github/workflows/` :
>   un fichier mal rangé est ignoré sans aucun message.

## Sécurité : Bandit et pip-audit

À lancer depuis `services/hello-service/` (ou précédé de `cd /workspaces/Simplething/services/hello-service &&`).

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `.venv/bin/bandit -r app/` | **SAST** : analyse le code de `app/` et ses sous-dossiers (`-r` = récursif) à la recherche de motifs dangereux. |
| `.venv/bin/pip-audit` | **SCA** : compare chaque paquet installé dans le venv à une base de failles connues. Tableau : paquet, version, identifiant de la faille, version qui la corrige. |
| `.venv/bin/python -m pip install --upgrade pip` | Met pip à jour. `python -m pip` plutôt que `pip`, car un programme qui se remplace pendant qu'il tourne peut mal finir. |

> ⚠️ Pièges rencontrés :
> - `.venv/bin/ bandit` (espace) : le shell coupe la commande en deux. Le chemin et le nom du programme sont collés.
> - Chemin relatif (`cd services/hello-service`, `.venv/bin/...`) qui ne marche plus selon le dossier où l'on est :
>   utiliser un chemin absolu, qui commence par `/` (`cd /workspaces/Simplething/services/hello-service`).
> - pip-audit a trouvé 10 failles dans **pip 25.3** du venv (créé avec ce vieux pip, jamais mis à jour).
>   Une faille peut se cacher dans l'outil d'installation lui-même, pas seulement dans nos dépendances.

## Secrets : gitleaks (SEC-5)

À lancer depuis la racine du projet (`/workspaces/Simplething`).

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `echo $PWD` | Affiche le dossier courant. `PWD` (*Print Working Directory*) est une variable d'environnement mise à jour **automatiquement** par le shell à chaque `cd`. `$` = « remplace par la valeur de ». |
| `docker run --rm -v "$PWD:/repo" ghcr.io/gitleaks/gitleaks:v8.30.1 git --redact --verbose /repo` | Scanne **tout l'historique Git** à la recherche de secrets, avec l'image Docker officielle de gitleaks (rien à installer). |
| `echo $?` | Affiche le **code de sortie** de la commande précédente : `0` = succès (aucune fuite), `1` = fuite trouvée. C'est ce code que la CI utilise pour mettre un job au vert ou au rouge. |

Détail de la commande `docker run` :
- `--rm` : supprime le conteneur à la fin (il ne sert qu'une fois).
- `-v "$PWD:/repo"` : partage un dossier (*volume*). Gauche = chemin sur le Codespace, droite = chemin **dans** le
  conteneur. `/repo` est un nom choisi par nous : le conteneur ne voit pas nos fichiers sans ce partage.
  Les guillemets protègent contre les espaces dans le chemin.
- `ghcr.io/gitleaks/gitleaks:v8.30.1` : l'image, **épinglée à une version** (même résultat en local et en CI).
- `git` : scanner l'historique Git (chaque commit), pas seulement les fichiers actuels.
- `--redact` : masque la valeur du secret dans l'affichage. Indispensable en CI : les logs d'un repo public sont publics.
- `--verbose` : détaille chaque fuite (fichier, ligne, commit, règle).
- `/repo` : le dossier à scanner, vu depuis l'intérieur du conteneur.

> ⚠️ Pièges rencontrés :
> - `echo $?` doit être lancé **juste après** la commande à vérifier : chaque commande écrase `$?`.
> - Avec le préfixe `!` dans Claude Code, chaque commande tourne dans un **nouveau shell** : `$?` ne reflète pas
>   la commande d'avant. Mettre les deux sur une ligne : `commande ; echo $?` (`;` = « puis »).
> - `gh pr checks 2 --watch` lancé **juste après** `git push` affiche l'**ancien** résultat : GitHub met quelques
>   secondes à démarrer la nouvelle CI. Attendre 10-20 s, et vérifier que le numéro de run dans le lien a changé.

## Démo gitleaks : branches, PR, e-mail des commits

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `git switch -c demo/gitleaks` | Crée une branche **à partir de la branche actuelle** et s'y place (`-c` = *create*). |
| `cat > fichier <<'FIN'` … `FIN` | Écrit dans `fichier` tout ce qui se trouve entre les deux `FIN` (un *heredoc*). Pas de message si ça réussit. |
| `git push -u origin demo/gitleaks` | Envoie une nouvelle branche sur GitHub. `-u` la lie à la branche distante pour les prochains `push`/`pull`. |
| `gh pr create --draft --base X --head Y --title "…" --body "…"` | Ouvre une PR en brouillon : `--head` propose le code, `--base` le recevrait. Une base autre que `main` permet une PR qui ne montre qu'un petit changement. |
| `gh pr checks --watch` | Sans numéro : suit les checks de la PR de la branche courante. |
| `gh pr ready 2` | Sort la PR #2 du mode brouillon. |
| `gh pr edit 4 --base main` | Change la branche visée par la PR #4. |
| `gh pr diff 4 --name-only` | Liste les fichiers modifiés par la PR #4. |
| `gh pr merge 2 --merge` | Fusionne la PR #2 en gardant ses commits (*merge commit*). Peut ne rien afficher : vérifier avec `gh pr view 2 --json state`. |
| `gh pr update-branch 6` | Ajoute le `main` actuel à la branche de la PR #6, ce qui relance la CI. Utile si ses contrôles verts sont anciens. |
| `gh run list --branch main --limit 2` | Les 2 derniers runs de la CI sur `main`. Après une fusion, attendre `completed success` pour `CI` et `CodeQL`. |
| `gh run view <numéro> --log-failed` | Affiche seulement les logs des étapes en échec d'un run (numéro donné par `gh run list`). |
| `git push origin --delete branche` | Supprime une branche sur GitHub. À faire une fois la PR fusionnée. |
| `gh pr close 3 --delete-branch` | Ferme la PR #3 et supprime sa branche, sur GitHub et en local. |
| `git branch -a` | Liste les branches locales **et** les copies locales des branches distantes (`remotes/origin/...`). |
| `git ls-remote --heads origin` | Demande **à GitHub** les branches qui existent vraiment en ce moment. |
| `git fetch --prune` | Met à jour les copies locales des branches distantes et supprime celles qui n'existent plus sur GitHub. |
| `git config user.email "…"` | Règle l'e-mail des commits pour **ce repo** (écrit dans `.git/config`). Avec `--global` : pour tout l'utilisateur (`~/.gitconfig`). |
| `git config --show-origin user.email` | Affiche la valeur qui **gagne** et le fichier d'où elle vient. Ajouter `--get-all` pour voir tous les niveaux. |
| `git commit --amend --reset-author --no-edit` | Remplace le dernier commit par un nouveau avec l'auteur actuel, sans changer le message. **Seulement si le commit n'a pas encore été poussé.** |
| `git log -1 --format='%h %ae %s'` | Le dernier commit : hash court (`%h`), e-mail de l'auteur (`%ae`), titre (`%s`). |

Ordre de priorité des réglages Git, du plus faible au plus fort : système (`/etc/gitconfig`) → utilisateur
(`~/.gitconfig`) → repo (`.git/config`). Le plus précis gagne.

> ⚠️ Pièges rencontrés :
> - `GH007: Your push would publish a private email address` : avec l'option GitHub *Block command line pushes that
>   expose my email*, GitHub refuse tout commit signé avec l'e-mail personnel. Solution : utiliser l'adresse anonyme
>   `ID+pseudo@users.noreply.github.com`, puis refaire le commit non poussé (`--amend --reset-author`).
>   Les commits déjà poussés gardent l'ancienne adresse : elle est déjà publique.
> - Dans un Codespace, `/etc/gitconfig` contient l'e-mail personnel, et `~/.gitconfig` n'existe que dans **ce**
>   Codespace. Dans un nouveau Codespace, vérifier `git config user.email` avant le premier commit.
> - `GraphQL: Repository rule violations found` après `gh pr merge` : la protection de `main` refuse la fusion, par
>   exemple parce que la CI n'est pas finie. Attendre les 8 contrôles verts (`gh pr checks --watch`), puis recommencer.
> - Un push sur une branche quelconque ne lance **pas** la CI : elle ne se déclenche que sur les PR et sur `main`.
> - Après `gh pr close --delete-branch`, `git branch -a` peut encore afficher `remotes/origin/demo/gitleaks` :
>   c'est une **copie locale périmée**. `git fetch --prune` la supprime.
> - Une PR fermée reste visible sur GitHub **avec ses commits**, même si la branche est supprimée.

## Outils du repo : pipx et pre-commit

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `pipx install X` | Installe un **outil en ligne de commande** dans son propre venv dédié, et place un raccourci dans un dossier du `PATH` : utilisable partout, sans conflit de dépendances. |
| `pre-commit --version` | Vérifie l'installation (faite par `.devcontainer/setup.sh`). |
| `pre-commit validate-config` | Vérifie que `.pre-commit-config.yaml` est valide. Aucun message = valide. |
| `pre-commit install` | Active le hook dans **ce** repo : écrit `.git/hooks/pre-commit`. À faire une fois par repo et par machine. |
| `pre-commit run --all-files` | Lance les hooks à la main sur tous les fichiers, sans commit. La 1re fois, télécharge et compile les outils (cache dans `~/.cache/pre-commit/`). |
| `git restore --staged fichier` | L'inverse de `git add` : retire le fichier de la zone « à committer », sans toucher à son contenu. |
| `git log -1 --oneline` | Le dernier commit sur une ligne (hash court + titre). |
| `echo $PATH \| tr ':' '\n'` | Affiche la liste des dossiers où le shell cherche les commandes, une par ligne. |
| `which -a bandit` | Tous les `bandit` trouvables via le `PATH`, dans l'ordre (le premier gagne). |

**pip ou pipx ?**

| Commande | Où ça s'installe | Problème |
|----------|------------------|----------|
| `pip install X` | Python principal, partagé | conflits de dépendances entre outils ; souvent refusé (`externally-managed-environment`, PEP 668) |
| `pip install --user X` | `~/.local/`, partagé | mêmes conflits |
| `.venv/bin/pip install X` | venv d'un service | isolé, mais lié à un seul service et invisible sans le chemin complet |
| `pipx install X` | un venv **dédié à X seul** + raccourci dans le `PATH` | isolé **et** utilisable partout |

Règle : une **bibliothèque** dont le code a besoin → pip dans le venv du projet. Un **outil** pour soi ou pour tout le
repo → pipx (ou `uv tool install`, équivalent plus récent). L'interpréteur Python reste partagé : s'il change,
`pipx reinstall-all` reconstruit les outils.

Dans ce repo, `pre-commit` et `pip-tools` ne passent plus par pipx : `setup.sh` fait la même chose à la main (un venv et
des raccourcis dans `~/.local/bin`), pour vérifier les empreintes et laisser Dependabot proposer les mises à jour.

**Le `PATH` et les venvs :** le shell cherche une commande dans les dossiers du `PATH`, dans l'ordre, et prend la
première trouvée. `/usr/local/py-utils/bin` (outils pipx de l'image Codespace) est dans le `PATH` ;
`services/hello-service/.venv/bin` ne l'est pas, d'où `.venv/bin/bandit`. `source .venv/bin/activate` ajoute
simplement `.venv/bin` en tête du `PATH` pour ce terminal ; `deactivate` l'enlève.

> ⚠️ Pièges rencontrés :
> - L'image Codespace par défaut contient déjà `bandit`, `mypy`, `pytest`… (installés par pipx, version inconnue). Taper `bandit`
>   lance **celui de l'image**, pas celui du venv (version épinglée, comme en CI). Toujours utiliser `.venv/bin/...`.
> - Remplir un TODO en **décommentant** une ligne d'explication au lieu d'écrire la valeur après `id:` : la ligne
>   devient du YAML invalide et `id:` reste vide.
> - YAML : `v8.30.1` est lu comme du texte sans guillemets, mais `1.10` serait lu comme le nombre `1.1`.
>   Dans le doute, mettre des guillemets.
> - pre-commit et le hook n'existent que dans **ce** Codespace. Dans un nouveau, `.devcontainer/setup.sh` les
>   réinstalle automatiquement (voir « Codespace : la recette `.devcontainer/` »).

## Images Docker : Trivy (SEC-7)

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `docker build -t hello-service:latest services/hello-service` | Reconstruit l'image après une modification du Dockerfile. |
| `docker run --rm --entrypoint sh hello-service:latest -c 'command -v pip \|\| echo "pip absent"'` | Lance une commande dans un conteneur jetable de l'image (`--entrypoint sh` remplace le démarrage de l'app par un shell). Ici : vérifier que pip a disparu. |
| `docker save hello-service:latest -o /tmp/image.tar` | Exporte l'image dans un fichier `.tar` (pour que Trivy la lise sans accès au socket Docker). |
| `docker run --rm -v /tmp:/scan aquasec/trivy:0.77.0 image --input /scan/image.tar --ignore-unfixed --no-progress --severity HIGH,CRITICAL --exit-code 1` | Scan de l'image, comme en CI. `--severity` = niveaux pris en compte ; `--ignore-unfixed` = ignore les failles sans correctif ; `--exit-code 1` = renvoie 1 (rouge) si quelque chose est trouvé. |
| `echo $?` | Affiche le code de sortie de la commande précédente (`0` = succès). |
| `echo "::warning title=Titre::Message"` | Dans un `run:` de GitHub Actions : crée un **avertissement jaune** sur la page du run, sans faire échouer l'étape. |
| `if ! commande; then ...; fi` | Bash : « si la commande **échoue**, alors… ». Sert à transformer un échec en avertissement. |

> ⚠️ Pièges rencontrés :
> - `pip uninstall -y` sans nom de paquet échoue (« You must give at least one requirement ») et casse le build.
>   Il faut `pip uninstall -y pip`.
> - YAML : sans `|`, les lignes d'un `run:` sont **collées en une seule** avec des espaces. Pour un script de
>   plusieurs lignes (`if/then/fi`), `fi` se retrouve collé au `echo` sans `;` et bash répond
>   `syntax error: unexpected end of file`. Utiliser `run: |`, qui garde les retours à la ligne.
>   (`>-` colle aussi les lignes : bien pour une longue commande, pas pour un script.)
> - Dans un tableau Markdown, `|` doit s'écrire `\|`.

## Workflows GitHub Actions : comment GitHub les lit (CodeQL)

| Notion | Explication |
|--------|-------------|
| Plusieurs fichiers dans `.github/workflows/` | À chaque événement (push, PR, `schedule`…), GitHub lit **tous** les fichiers et lance ceux dont le `on:` correspond. Chaque workflow = un *run* séparé dans l'onglet *Actions* et sur la PR. |
| Ordre d'exécution | Les **jobs** tournent **en parallèle** (sauf `needs:`). Les **steps** d'un job tournent **dans l'ordre** (c'est une liste, avec des `-`). |
| Le YAML n'est pas lu « ligne par ligne » | C'est une **description** : GitHub lit tout le fichier avant d'agir. Une clé peut donc utiliser une valeur écrite plus bas (`name: CodeQL (${{ matrix.language }})` au-dessus de `matrix:`). |
| `${{ ... }}` | Une **expression** que GitHub remplace avant de lancer le job (ex. `${{ matrix.language }}` → `python`). Dans un commentaire (`# ...`), elle est ignorée, même si l'éditeur la colore. |
| `strategy: matrix:` | Lance le même job une fois par valeur de la liste. |
| `permissions:` au niveau d'un job | **Remplace** celles du haut du fichier pour ce job : il faut redonner `contents: read`. |
| `cron: "27 4 * * 1"` | minute, heure, jour du mois, mois, jour de la semaine (1 = lundi), en heure UTC. |

> ⚠️ Pièges rencontrés :
> - CodeQL : le langage des workflows s'appelle `actions`, pas `yaml` (CodeQL comprend le **sens** d'un workflow,
>   pas le YAML en général). Un nom inconnu fait échouer l'étape `init`.
> - Le « default setup » de CodeQL (Settings) et un workflow `codeql.yml` ne peuvent pas être actifs ensemble.

## Vérifier tout le repo depuis la racine (ruff + Bandit)

| Commande (depuis `/workspaces/Simplething`) | Ce qu'elle fait |
|----------|-----------------|
| `services/hello-service/.venv/bin/ruff check .` | Lint de tout le repo ; chaque fichier utilise le `pyproject.toml` le plus proche. |
| `services/hello-service/.venv/bin/ruff format --check .` | Vérifie le formatage de tout le repo sans rien modifier (y compris les blocs Python des `.md`). |
| `services/hello-service/.venv/bin/bandit -c pyproject.toml -r .` | Bandit sur tout le repo avec la config racine (`-c` = fichier de config, `-r` = récursif). |
| `ruff format --check . -v` | `-v` (*verbose*) : affiche le détail, par exemple la liste des fichiers vérifiés. |

> ⚠️ Pièges rencontrés :
> - TOML : un texte doit être **entre guillemets** : `[".venv", ".git"]`, pas `[.venv, .git]` (fichier invalide).
> - Bandit ne lit pas `.gitignore` : sans `exclude_dirs`, il scanne `.venv/` (4 273 alertes qui ne sont pas à nous).
> - N'exclure que ce qui n'est **pas notre code** : exclure `.github` ou `docs` cacherait un futur script Python placé là.

## Verrouiller les dépendances : pip-compile et empreintes (SEC-6)

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `pip-compile --generate-hashes --strip-extras requirements.in` | Génère `requirements.txt` : toutes les dépendances, avec versions et empreintes. Depuis `services/hello-service/`. |
| `pip-compile --allow-unsafe --generate-hashes --strip-extras requirements-dev.in` | Pareil pour les outils de développement. À lancer **après** la commande précédente, car il reprend les versions de `requirements.txt`. |
| `pip-compile --allow-unsafe --generate-hashes --strip-extras requirements-tools.in` | Pareil pour les outils de tout le repo. Depuis la **racine**. |
| `pip-compile --allow-unsafe --generate-hashes --strip-extras requirements.in` | Pareil pour les outils du Codespace. Depuis **`.devcontainer/`**. |
| `services/hello-service/.venv/bin/python -m pip install --require-hashes -r services/hello-service/requirements-dev.txt` | Aligne le venv local sur les versions verrouillées. Depuis la racine. |
| `code -g fichier:16` | Ouvre un fichier dans l'éditeur, à la ligne 16. |

Les options :
- `--generate-hashes` : écrit les empreintes SHA-256.
- `--strip-extras` : retire les options entre crochets des noms de paquets (`paquet[option]` devient `paquet`).
- `--allow-unsafe` : verrouille aussi `pip` et `setuptools`, que pip-compile laisse de côté par défaut.
- `--require-hashes` : pip refuse tout paquet sans empreinte, ou dont l'empreinte ne correspond pas.

**Ajouter ou changer une dépendance :** modifier le `.in`, relancer `pip-compile`, puis committer le `.in` **et** le `.txt`.

**Entretenir le venv :** pip remplace l'ancienne version d'un paquet par la nouvelle, mais ne supprime pas les paquets
absents du fichier. Pas de ménage régulier à faire : le venv est jetable, on peut le supprimer et le recréer s'il est
cassé, si on change de version de Python, ou si un test passe en local mais échoue en CI.

### Démo : une fausse empreinte

1. Copier les lignes de `h11` de `requirements.txt` dans un fichier `h11-test.txt`, **hors du projet**.
2. Changer un caractère dans chaque empreinte.
3. Lancer `pip download --no-deps --no-cache-dir --require-hashes -d <dossier> -r <dossier>/h11-test.txt`
   (`download` télécharge sans installer, `--no-deps` ignore les sous-dépendances, `--no-cache-dir` force un vrai
   téléchargement, `-d` choisit le dossier d'arrivée).

Résultat : `ERROR: THESE PACKAGES DO NOT MATCH THE HASHES`, avec `Expected` (l'empreinte du fichier, fausse) et `Got`
(celle que pip a calculée).

> ⚠️ Pièges rencontrés :
> - Avec `!` dans Claude Code, `cd` vers un dossier **hors du projet** est annulé (`Shell cwd was reset`) : utiliser
>   des chemins complets.
> - `[WARNING] Unstaged files detected` au commit : normal. pre-commit met de côté les modifications non préparées
>   pendant son analyse, puis les remet (`Restored changes`).
> - `A new release of pip is available` juste après une mise à jour de pip : le message vient de l'**ancien** pip, qui
>   tournait encore.
> - `dependency-review` rouge avec `Forbidden` : le graphe de dépendances est désactivé dans les réglages GitHub.

## Codespace : la recette `.devcontainer/`

| Commande | Ce qu'elle fait |
|----------|-----------------|
| `bash .devcontainer/setup.sh` | Prépare le projet : venvs, pre-commit, pip-tools, hook. Lancé tout seul dans un nouveau Codespace ; peut être relancé à la main. Depuis la racine. |
| `ln -sf cible raccourci` | Crée un raccourci (lien symbolique, `-s`) vers un fichier ; `-f` remplace le raccourci s'il existe déjà. |
| `bash -n script.sh` | Vérifie la **syntaxe** d'un script sans l'exécuter. Aucun message = correct. Ne vérifie pas que les chemins existent. |
| `grep -rn "texte" dossier` | Cherche un texte dans tous les fichiers d'un dossier (`-r`), avec les numéros de ligne (`-n`). |
| `git switch -c ma-branche` | Crée une branche et s'y place (`-c` = *create*). |
| `sudo commande` | Exécute la commande avec les droits de **root**. Toujours comprendre la commande avant. |
| `rm -rf dossier` | Supprime un dossier et son contenu (`-r`), sans confirmation (`-f`). **Définitif** : vérifier le chemin avant. |
| `docker rm -f conteneur` | Arrête et supprime un conteneur, même s'il tourne. |

**Dans un nouveau Codespace :**

1. Attendre la fin de l'installation (quelques minutes).
2. Lancer `claude` et se connecter. Si le navigateur affiche une erreur `localhost` : copier l'URL affichée dans le
   terminal, l'ouvrir dans le navigateur, puis coller le code obtenu dans le terminal.
3. Vérifier `git config user.email` avant le premier commit (adresse `...@users.noreply.github.com`).

**À la fin de chaque séance :** commit + push. Ce qui n'est pas poussé disparaît si le Codespace est supprimé.

> ⚠️ Pièges rencontrés :
> - Un `/` au début d'un chemin change tout : `/services/...` part de la racine de la **machine** (chemin absolu),
>   `services/...` part du dossier courant (chemin relatif).
> - Dans Claude Code, une commande doit commencer par `!` pour être exécutée ; sans `!`, c'est un message pour Claude.
> - `DeprecationWarning: The opentelemetry._logs module is deprecated` pendant les tests : vient du code de FastAPI, pas
>   du nôtre. Sans danger : ça marche encore, et les versions sont verrouillées. Ne pas le masquer.
> - Dependabot : l'écosystème s'écrit `devcontainers`, avec un `s`. Sans lui, le YAML est valide mais Dependabot refuse la
>   configuration (contrôle `.github/dependabot.yml` de la PR) : un fichier bien écrit n'est pas forcément un fichier juste.
> - Pylance (VS Code) souligne `import fastapi` : « Impossible de résoudre l'importation ». VS Code utilise un autre
>   Python que le `.venv` du service. Le code est bon (pytest et mypy passent). Corriger : *Python: Select Interpreter*
>   → `services/<service>/.venv/bin/python`.
> - *Rebuild Container* efface la connexion à Claude Code, les conversations et sa mémoire.
