# Active AI Memory v3.0

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Dependencies: Zero](https://img.shields.io/badge/Dependencies-Zero%20(stdlib)-brightgreen.svg)](#)

> **Zero-dependency, local-first long-term memory with self-learning, non-destructive forgetting, lifecycle hooks, and a native MCP server for AI coding agents** (**Claude Code**, **Antigravity**, **Codex**, **GitHub Copilot**).

**Active AI Memory** keeps plain, Git-versioned **Markdown files** as the single source of truth, accelerates retrieval with a derived local **SQLite FTS5** index (`1–5 ms`), automatically learns from resolved errors (`PostToolUse`), consolidates and archives stale noise without deleting history, and exposes a native **Model Context Protocol (MCP)** server — **100% Python 3 stdlib, no Docker, no Node.js, no opaque database, and zero API cost**.

---

## Key Features (v3.0)

- **Zero external dependencies:** pure Python 3 stdlib (`sqlite3` FTS5 + JSON-RPC stdio).
- **Markdown as the single source of truth:** `.fenix/ESTADO.md` and `.fenix/memoria/*.md` remain 100% human-readable and Git-friendly.
- **4-Tier Cognitive Memory (`episodic`, `semantic`, `procedural`, `working`):**
  - Temporary observations (`episodic`) decay over time if never accessed.
  - Confirmed rules (`procedural`) **never expire** and receive a ranking boost in FTS5 search.
- **Automatic `error → fix` Capture (`PostToolUse`):** watches tool failures and, when the same target succeeds shortly after, records the lesson automatically with built-in secret redaction.
- **Deduplication + Auto-Promotion to Skills:** recurring lessons (≥ 2 occurrences or ≥ 85% confidence) are automatically promoted to `procedural` and exported to `.fenix/memoria/sugestoes-skills.md`.
- **Non-Destructive Consolidation & Forgetting:** retention scoring (`confidence × access boost × time decay`) moves old unused episodic notes to `.fenix/memoria/_arquivo/` (out of the active index, still preserved in Git).
- **Native MCP Server (`mcp_memoria.py`):** exposes 5 tools over stdio JSON-RPC (`memoria_buscar`, `memoria_aprender`, `memoria_antes_editar`, `memoria_consolidar`, `memoria_contexto`).
- **Secret Scanner:** blocks API keys/tokens in `checkpoint-git` and redacts secrets before persisting any auto-learned note.

---

## Reproducible Benchmark

Run `python benchmark.py` on any machine to reproduce these metrics:

| Metric | Measured Result |
|---|---:|
| **SQLite FTS5 indexing** | `~18 ms` |
| **Pre-edit hook latency** | `~2.1 ms` |
| **Token reduction (hook vs. manual read)** | **`-93.4%`** (`791 → 52 tokens`) |
| **Pre-edit recall accuracy** | **`100%`** |
| **Noise reduction after 45-day decay** | **`-48.8%`** (`492 → 252 tokens` in `6.5 ms`) |
| **Native MCP search latency** | **`~8.4 ms`** |

---

## Quick Install (1 command)

### Windows (PowerShell)
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\instalar.ps1" -Destino "C:\path\to\your-project"
```

### Linux / macOS
```bash
bash ./instalar.sh /path/to/your-project
```

The installer:
1. Initializes `.fenix/` only if it does not exist yet (never overwrites existing `.md` files).
2. Installs **Claude Code** lifecycle hooks (`PreToolUse`, `PostToolUse`, `Stop`) into `.claude/settings.json`.
3. Installs **Antigravity** hooks (`PreInvocation`, `Stop`) into `.agents/hooks.json`.
4. Generates the project architecture tree (`.fenix/ARVORE.md`) and builds the local SQLite FTS5 index.

*(Optional: set `ACTIVE_MEMORY_IGNORE="sandbox,temp_dir"` to block installation/execution on isolated directories.)*

---

## MCP Server Configuration

Add to your `mcp_config.json` (Antigravity, Claude Code, or any MCP-compatible client):

```json
{
  "mcpServers": {
    "active-ai-memory": {
      "command": "python",
      "args": ["/path/to/active-ai-memory/mcp_memoria.py"]
    }
  }
}
```

---

## CLI Usage

```bash
# Search memory by topic or error message
python ferramentas/memoria-ativa/memoria_ativa.py buscar --q "sqlite locked" --top 5

# Check known pitfalls before editing a file
python ferramentas/memoria-ativa/memoria_ativa.py antes-editar --arquivo "src/store.py"

# Record a lesson manually (with deduplication & auto-promotion)
python ferramentas/memoria-ativa/memoria_ativa.py aprender --texto "PowerShell 5.1 requires UTF-8 BOM for accented scripts" --tipo regra --arquivo "deploy.ps1"

# Run consolidation (dedup + non-destructive decay + skill suggestions)
python ferramentas/memoria-ativa/memoria_ativa.py consolidar --dias 30

# View self-learning stats
python ferramentas/memoria-ativa/memoria_ativa.py status-aprendizado
```

---

## Tests & Benchmark

```bash
python -m unittest discover -s testes -v
python benchmark.py
```

---

## Contributing & License

Pull requests and issues are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).
Licensed under the **MIT License** — see [LICENSE](LICENSE).
