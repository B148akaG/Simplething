# Simplething

A small task-manager REST API built as microservices, as a learning project
(Claude Code, application security, microservice architecture).
The specification is in [docs/SPEC.md](docs/SPEC.md).

## Developer setup

In a new GitHub Codespace, everything is installed automatically (see [.devcontainer/](.devcontainer/)):
Python, Docker, Claude Code, the virtual environment and the Git hook that blocks secrets before
they are committed (SEC-5). Only the Claude Code login is manual: run `claude` in a terminal.

On another machine with Python 3.14 (and `~/.local/bin` in the `PATH`), run this once from the repository root:

```bash
bash .devcontainer/setup.sh
```
