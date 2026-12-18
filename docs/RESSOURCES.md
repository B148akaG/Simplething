# Ressources pour se former

Liens à lire pour approfondir les sujets rencontrés dans le projet.
Un sujet par section ; on en ajoute au fur et à mesure.

## Choisir une image de base Docker

**Pour commencer (dans cet ordre) :**

1. [Page officielle de l'image `python` sur Docker Hub](https://hub.docker.com/_/python)
   Lire la section *Image Variants* : elle explique la différence entre l'image
   complète, `-slim` et `-alpine`.
2. [The best Docker base image for your Python application (pythonspeed.com)](https://pythonspeed.com/articles/base-image-python-docker-images/)
   Comparaison des images de base pour Python et critères de choix.
3. [Using Alpine can make Python Docker builds 50× slower (pythonspeed.com)](https://pythonspeed.com/articles/alpine-docker-python/)
   Pourquoi Alpine n'est pas toujours le bon choix pour Python (musl vs glibc, wheels).

**Pour voir ce qu'il y a vraiment dans une image :**

- [Les Dockerfiles des images Python officielles (GitHub docker-library/python)](https://github.com/docker-library/python)
  Ouvrir un dossier comme `3.14/slim-.../Dockerfile` : c'est la recette exacte de `python:3.14-slim`.
- [Différences entre musl (Alpine) et glibc (Debian)](https://wiki.musl-libc.org/functional-differences-from-glibc.html)
  Plus technique, à lire en dernier.

**Pour aller plus loin (images minimales) :**

- [Distroless (Google)](https://github.com/GoogleContainerTools/distroless)
  Images sans shell ni gestionnaire de paquets : encore moins de surface d'attaque.
- [Chainguard Images](https://images.chainguard.dev/)
  Images minimales reconstruites souvent pour avoir très peu de CVE.

**Bonnes pratiques et sécurité des Dockerfiles :**

- [Docker — Building best practices](https://docs.docker.com/build/building/best-practices/)
  Choix de l'image, ordre des instructions, cache, utilisateur non-root.
- [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/)
  Une seule recette pour plusieurs images (ex. une image de dev et une de prod).
- [Référence complète des instructions Dockerfile](https://docs.docker.com/reference/dockerfile/)
  `FROM`, `COPY`, `RUN`, `USER`… avec tous les détails.
- [OWASP Docker Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html)
  Checklist sécurité des conteneurs.
- [Trivy (scanner de vulnérabilités)](https://github.com/aquasecurity/trivy)
  L'outil qu'on utilisera en CI pour scanner nos images et trouver les CVE.

## Mettre à jour les images sans casser l'application

- [Référence Dockerfile — `FROM` (tags et digests)](https://docs.docker.com/reference/dockerfile/#from)
  Épingler une image par son *digest* (`@sha256:...`) pour des builds reproductibles.
- [Dependabot — mises à jour de versions](https://docs.github.com/en/code-security/dependabot/dependabot-version-updates)
  Dependabot ouvre une Pull Request quand une nouvelle image ou dépendance sort ; la CI la teste avant la fusion.

## Alternatives à Docker (sans démon, rootless)

- [Podman](https://podman.io/)
  Moteur de conteneurs sans démon, rootless par défaut, commandes quasi identiques à Docker.
- [Buildah](https://buildah.io/)
  Outil de construction d'images (OCI) sans démon, utilisé par Podman.
- [Docker en mode rootless](https://docs.docker.com/engine/security/rootless/)
  Faire tourner le démon Docker lui-même sans les droits root.
- [Open Container Initiative (OCI)](https://opencontainers.org/)
  Le standard d'image commun : une image construite avec Docker tourne avec Podman, et inversement.

## Sécurité du code et des dépendances (SAST / SCA)

- [Bandit — documentation](https://bandit.readthedocs.io/)
  La liste des règles (`B101`, `B105`…) explique chaque motif dangereux avec un exemple.
- [pip-audit (GitHub)](https://github.com/pypa/pip-audit)
  Scanner de vulnérabilités des dépendances Python, maintenu par la PyPA.
- [OSV — base de vulnérabilités open source](https://osv.dev/)
  La base que consulte pip-audit : on peut y chercher un paquet et voir ses failles.
- [OWASP — Source Code Analysis Tools](https://owasp.org/www-community/Source_Code_Analysis_Tools)
  Ce qu'est le SAST, ses forces et ses limites (faux positifs, ce qu'il ne voit pas).
- [OWASP Top 10 — A06 Vulnerable and Outdated Components](https://owasp.org/Top10/A06_2021-Vulnerable_and_Outdated_Components/)
  Pourquoi scanner ses dépendances est l'une des 10 priorités de sécurité web.

## Verrouiller et surveiller ses dépendances (SEC-6)

- [pip-tools — documentation](https://pip-tools.pypa.io/en/stable/)
  `pip-compile` : passer d'une liste courte (`.in`) à un fichier verrouillé (`.txt`).
- [pip — Secure installs](https://pip.pypa.io/en/stable/topics/secure-installs/)
  Comment marche `--require-hashes`, par l'équipe de pip.
- [PyPI — Attestations](https://docs.pypi.org/attestations/)
  La preuve signée qu'un paquet vient bien du dépôt de son auteur : ce qu'une empreinte seule ne dit pas.
- [Dependabot — toutes les options](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference)
  `cooldown`, `groups`, `directories`…
- [GitHub — Le graphe de dépendances](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-graph)
  et [la revue des dépendances](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-review)
- [dependency-review-action (GitHub)](https://github.com/actions/dependency-review-action)
  Les réglages possibles : gravité, licences, paquets interdits.
- [Choose a License — comparer les licences](https://choosealicense.com/licenses/)
  Ce que chaque licence permet, interdit et exige, en un coup d'œil. Le meilleur point de départ.
- [SPDX — liste officielle des licences](https://spdx.org/licenses/)
  Les identifiants (`MIT`, `Python-2.0.1`…) utilisés dans `allow-licenses`.

Lire ce qui change dans une action GitHub avant de la mettre à jour :

- [actions/checkout — notes de version](https://github.com/actions/checkout/releases)
  Chercher ce qui est supprimé, bloqué ou renommé, dans toutes les versions entre la nôtre et la nouvelle.
- [actions/setup-python — notes de version](https://github.com/actions/setup-python/releases)
  Exemple : la v7.0.0 supprime l'option `pip-install` (annoncé sous « Enhancements », donc facile à rater).
- [L'attaque de `tj-actions/changed-files` (mars 2025)](https://github.com/advisories/GHSA-mrrh-fwg8-r2c3)
  Des étiquettes de version redirigées vers du code pirate : pourquoi on épingle les actions par SHA.

## Lancer la CI à heure fixe (cron)

- [crontab.guru](https://crontab.guru/)
  Traduit un cron (`33 2 * * *`) en phrase : pratique pour vérifier.
- [GitHub Actions — les événements déclencheurs](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
  Voir `schedule` : heure UTC, branche par défaut seulement, retards possibles.

## Observabilité : OpenTelemetry (phase 5)

- [Qu'est-ce qu'OpenTelemetry ?](https://opentelemetry.io/docs/what-is-opentelemetry/)
  Par où commencer : ce que c'est, et ce que ce n'est pas (il ne stocke et n'affiche rien).
- [Les traces](https://opentelemetry.io/docs/concepts/signals/traces/)
  Suivre une requête de service en service.
- [Premiers pas en Python](https://opentelemetry.io/docs/languages/python/getting-started/)
- Les outils pour voir les données : [Jaeger](https://www.jaegertracing.io/) (traces),
  [Prometheus](https://prometheus.io/docs/introduction/overview/) (métriques),
  [Grafana](https://grafana.com/docs/grafana/latest/introduction/) (tableaux de bord)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
  Quoi journaliser, et surtout quoi ne **jamais** journaliser (mots de passe, jetons).

## Analyse de code avancée : CodeQL

- [CodeQL — documentation](https://codeql.github.com/docs/)
  Comment le code devient une base de données, et le langage de requêtes pour écrire ses propres règles.
- [GitHub — About code scanning with CodeQL](https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning-with-codeql)
  Default setup vs advanced setup (workflow écrit à la main), et où voir les alertes.
- [CodeQL — query suites (`security-extended`…)](https://docs.github.com/en/code-security/code-scanning/managing-your-code-scanning-configuration/codeql-query-suites)
  Ce que contient chaque suite de règles.
- [GitHub Security Lab — Keeping your GitHub Actions and workflows secure](https://securitylab.github.com/resources/github-actions-untrusted-input/)
  L'injection via le titre d'une PR ou un nom de branche : ce que CodeQL `actions` détecte.
- [GitHub Actions — expressions et contextes (`${{ }}`, `matrix`)](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions)

## Scanner les images Docker et gérer les vulnérabilités (SEC-7)

- [Trivy — documentation](https://trivy.dev/)
  Options de scan d'image (`--severity`, `--ignore-unfixed`, `--exit-code`), fichier `.trivyignore`, formats de sortie.
- [GitHub Actions — commandes de workflow (`::warning::`, `::error::`)](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)
  Afficher des avertissements et des erreurs sur la page du run sans faire échouer l'étape.
- [OpenVEX](https://github.com/openvex/spec)
  Format standard pour écrire « cette CVE ne nous concerne pas, et voici pourquoi » (faux positifs documentés).
- [CISA — Minimum Requirements for VEX](https://www.cisa.gov/resources-tools/resources/minimum-requirements-vulnerability-exploitability-exchange-vex)
  Les statuts officiels : *not affected*, *affected*, *fixed*, *under investigation*.
- [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/)
  Construire dans une image « atelier » et ne copier que le résultat dans l'image finale.
- [Distroless (Google)](https://github.com/GoogleContainerTools/distroless)
  Images sans shell ni gestionnaire de paquets : rien d'utilisable pour un attaquant.

## Gestion des secrets (SEC-5)

- [gitleaks (GitHub)](https://github.com/gitleaks/gitleaks)
  Le README liste les commandes (`git`, `dir`), les options et le fichier `.gitleaksignore`.
- [actions/checkout — option `fetch-depth`](https://github.com/actions/checkout#usage)
  Pourquoi `fetch-depth: 0` pour récupérer tout l'historique.
- [GitHub — Push Protection](https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection)
  GitHub bloque le push d'un jeton reconnu, avant qu'il ne soit public.
- [GitHub — Supprimer des données sensibles d'un dépôt](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
  Nettoyer l'historique avec `git filter-repo`, et pourquoi il faut d'abord révoquer le secret.
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
  Bonnes pratiques : stockage, rotation, détection des fuites.
- [Docker — `docker run` et les volumes (`-v`)](https://docs.docker.com/engine/storage/volumes/)
  Comment partager un dossier avec un conteneur.

## Configuration Python : `pyproject.toml`

- [PEP 518 — Le fichier `pyproject.toml` (2016)](https://peps.python.org/pep-0518/)
  Sa naissance : déclarer les outils de build, et réserver une section `[tool.xxx]` à chaque outil.
- [PEP 621 — Les métadonnées du projet dans `[project]` (2020)](https://peps.python.org/pep-0621/)
  Nom, version, dépendances : écrits en données, plus en code (`setup.py`).
- [Python Packaging User Guide — Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
  Le guide pratique officiel.

## Platform engineering et DevSecOps à l'échelle d'une entreprise

**Comprendre l'idée :**

- [CNCF — Platforms White Paper](https://tag-app-delivery.cncf.io/whitepapers/platforms/)
  Ce qu'est une plateforme interne, à quoi elle sert, qui la construit. Bon point de départ.
- [CNCF — Platform Engineering Maturity Model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/)
  Les étapes pour passer de « chaque équipe se débrouille » à une plateforme commune.
- [Martin Fowler — What I Talk About When I Talk About Platforms](https://martinfowler.com/articles/talk-about-platforms.html)
  Article court et clair sur ce qu'est (et n'est pas) une plateforme.
- [Spotify — How we use Golden Paths to solve fragmentation](https://engineering.atspotify.com/2020/08/how-we-use-golden-paths-to-solve-fragmentation-in-our-software-ecosystem/)
  L'origine de l'expression *golden path* (« route pavée ») : un chemin standard recommandé, pas imposé.
- [Team Topologies](https://teamtopologies.com/)
  Le livre de référence sur l'organisation des équipes (équipe plateforme, équipes produit…).
- [platformengineering.org](https://platformengineering.org/)
  Communauté : articles, conférences, retours d'expérience.

**Outils de plateforme :**

- [Backstage](https://backstage.io/)
  Portail développeur open source (créé par Spotify) : catalogue des services, modèles de nouveaux projets.
- [GitHub — Workflows réutilisables](https://docs.github.com/en/actions/sharing-automations/reusing-workflows)
  Un workflow de CI maintenu au centre, appelé par chaque projet en quelques lignes.

**Sécurité intégrée (DevSecOps) :**

- [OWASP DevSecOps Guideline](https://owasp.org/www-project-devsecops-guideline/)
  Quelles vérifications placer à quelle étape (commit, build, déploiement).
- [OWASP Security Champions Guide](https://owasp.org/www-project-security-champions-guidebook/)
  Mettre en place des développeurs « relais sécurité » dans chaque équipe.
- [OpenSSF Scorecard](https://github.com/ossf/scorecard)
  Note automatiquement les bonnes pratiques de sécurité d'un repo (protection de branche, CI, dépendances épinglées…).
- [SLSA — Supply-chain Levels for Software Artifacts](https://slsa.dev/)
  Niveaux de sécurité de la chaîne de fabrication logicielle (du code source à l'image livrée).

## Outils de sécurité multi-langages et centralisation des résultats

- [Semgrep — documentation](https://semgrep.dev/docs/) et [Playground](https://semgrep.dev/playground)
  SAST multi-langages ; le playground permet d'écrire et tester une règle dans le navigateur.
- [Semgrep Community Edition (GitHub)](https://github.com/semgrep/semgrep)
  Le moteur open source, utilisable gratuitement.
- [MegaLinter](https://megalinter.io/)
  Regroupe une centaine d'outils (linters, scanners) dans une seule image Docker avec une seule configuration.
- [SARIF — format standard des résultats d'analyse](https://sarifweb.azurewebsites.net/)
  Le format commun que la plupart des scanners savent produire.
- [GitHub — Envoyer un fichier SARIF vers l'onglet Security](https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/uploading-a-sarif-file-to-github)
  Afficher les résultats de n'importe quel outil au même endroit que CodeQL.
- [OWASP DefectDojo](https://github.com/DefectDojo/django-DefectDojo)
  Plateforme open source qui importe les résultats de 150+ outils, supprime les doublons et suit leur correction.
- [OWASP Dependency-Track](https://dependencytrack.org/)
  Suit les composants (via les SBOM) de tous les projets et alerte quand une nouvelle faille les touche.

## Sécurité de la chaîne logicielle et des agents IA

- [OWASP Top 10 for LLM Applications](https://genai.owasp.org/)
  Le risque n°1 est l'injection de prompt : un contenu lu par l'IA qui lui donne de fausses instructions.
- [GitHub — CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
  Exiger la relecture d'une personne précise quand certains fichiers sont modifiés.
- [GitHub — Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
  Moindre privilège, actions tierces, pourquoi éviter `pull_request_target`.

## Dev containers et Codespaces

- [GitHub — Introduction aux dev containers](https://docs.github.com/en/codespaces/setting-up-your-project-for-codespaces/adding-a-dev-container-configuration/introduction-to-dev-containers)
  Comment GitHub utilise `.devcontainer/` pour construire un Codespace. À lire en premier.
- [Référence de `devcontainer.json`](https://containers.dev/implementors/json_reference/)
  Toutes les options possibles du fichier.
- [Liste des features](https://containers.dev/features)
  Les blocs prêts à l'emploi. N'importe qui peut en publier : regarder qui est l'auteur.
- [Claude Code — Development containers](https://code.claude.com/docs/en/devcontainer)
  Installer Claude Code dans un dev container, et ce qui est conservé ou non.
