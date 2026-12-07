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
