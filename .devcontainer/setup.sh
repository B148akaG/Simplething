#!/usr/bin/env bash
# Installs the project's tools. Run automatically when the Codespace is created
# (postCreateCommand in devcontainer.json). Can be run again by hand without risk.

# Stop at the first problem instead of continuing with a half-installed environment:
# -e = a command fails, -u = a variable doesn't exist, pipefail = a command fails inside a "|".
set -euo pipefail

# Go to the repository root, wherever the script is started from.
cd "$(dirname "$0")/.."

# --- 1. hello-service: virtual environment and development dependencies ---
python3 -m venv services/hello-service/.venv

# --require-hashes: refuse any package whose fingerprint doesn't match the lock file (SEC-6).
services/hello-service/.venv/bin/python -m pip install --require-hashes -r services/hello-service/requirements-dev.txt

# --- 2. Tools for the whole repository (pre-commit, pip-tools), in their own venv ---
python3 -m venv .devcontainer/.venv

# Same hash check as above. This file also locks the dependencies of the tools.
.devcontainer/.venv/bin/pip install --require-hashes -r .devcontainer/requirements.txt

# Make both commands usable from any folder: ~/.local/bin is in the PATH of the Codespace.
# ln -s = create a shortcut (symbolic link), -f = replace it if it already exists.
mkdir -p "$HOME/.local/bin"
ln -sf "$PWD/.devcontainer/.venv/bin/pre-commit" "$PWD/.devcontainer/.venv/bin/pip-compile" "$HOME/.local/bin/"

# --- 3. gitleaks hook (SEC-5) ---
# Installing pre-commit is not enough: the hook must also be activated in this clone.
.devcontainer/.venv/bin/pre-commit install
