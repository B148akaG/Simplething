# Simplething

A small task-manager REST API built as microservices, as a learning project
(Claude Code, application security, microservice architecture).
The specification is in [docs/SPEC.md](docs/SPEC.md).

## Developer setup

Activate the Git hooks once per machine (they block secrets before they are committed, SEC-5):

```bash
pipx install pre-commit
pre-commit install
```
