# Contributing to Active AI Memory

Thank you for helping improve **Active AI Memory**!

## Design Principles
1. **Zero required external dependencies:** the core (`memoria_ativa.py`, `autoaprendizado.py`, `mcp_memoria.py`) runs on **100% Python 3 stdlib** (`sqlite3` FTS5 + JSON-RPC stdio).
2. **Markdown as the single source of truth:** the SQLite database is always a disposable derived index under `.fenix/.cache/`.
3. **Non-destructive forgetting:** stale memories are archived to `_arquivo/` rather than blindly deleted.
4. **Privacy first:** never commit secrets, personal absolute paths, or private project names.

## Running Tests & Benchmarks Locally
```bash
python -m unittest discover -s testes -v
python benchmark.py
```

## Great Areas for Pull Requests
- Optional local vector/embedding retrieval (e.g., via Ollama) while keeping Zero-LLM as the default.
- Hook adapters for additional AI coding agents (Cursor, Windsurf, Cline, Roo Code).
- English CLI command aliases alongside existing commands.
- Improved deduplication and automated `SKILL.md` patch proposals.

## Pull Request Workflow
1. Fork the repository and create a branch (`feat/your-feature` or `fix/your-fix`).
2. Add unit tests in `testes/test_memoria_ativa.py`.
3. Make sure `python -m unittest discover -s testes -v` passes 100%.
4. Open a PR describing the problem, design, and measured impact.
