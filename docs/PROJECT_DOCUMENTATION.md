# Project documentation

## Architecture

PromptLib Ultimate is a Python prompt-management library with a PySide6 GUI, a CLI, a Python API, SQLite storage, hybrid text/semantic search, variable rendering, and prompt-optimization services. The main package is under `promptlib/`; tests and supporting documentation are kept separately.

## Installation

Create a virtual environment and install the package:

```bash
python -m venv .venv
source .venv/bin/activate
pip install .
```

The package exposes `promptlib-cli` and `promptlib-gui` console commands through `setup.py`.

## Usage surfaces

Use `promptlib-gui` for interactive prompt management, `promptlib-cli --help` for scripted workflows, and the `PromptLib` Python API for integration. Prompt variables should be documented with their expected names and types.

## Data and search

SQLite stores local prompt data. Semantic search depends on embedding and vector-search dependencies; document model download, index creation, and offline/online behavior when those features are enabled.

## Quality and privacy

Add tests for rendering, search, persistence, import/export, and CLI errors. Treat prompts as potentially confidential intellectual property and protect the local database and generated indexes.
