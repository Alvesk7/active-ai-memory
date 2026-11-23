# Active AI Memory v3.0

> **Zero-dependency, local-first long-term memory with self-learning, non-destructive forgetting, lifecycle hooks, and a native MCP server for AI coding agents** (**Claude Code**, **Antigravity**, **Codex**, **GitHub Copilot**).

**Active AI Memory** mantém arquivos **Markdown versionáveis no Git** como fonte única da verdade, acelera buscas com um índice local **SQLite FTS5** (1–5 ms), aprende automaticamente com erros corrigidos (`PostToolUse`), consolida e arquiva ruído antigo sem apagar histórico e conversa direto via **Model Context Protocol (MCP)** — **100% Python 3 stdlib, sem Docker, sem Node, sem banco opaco e sem custo de API**.

---

## Principais Recursos (v3.0)

- **Zero dependências externas:** apenas Python 3 (stdlib + `sqlite3` FTS5).
- **Markdown como fonte única da verdade:** `.fenix/ESTADO.md` e `.fenix/memoria/*.md` continuam 100% legíveis por humanos e versionáveis no Git.
- **Modelo Cognitivo em 4 Camadas (`episodic`, `semantic`, `procedural`, `working`):**
  - Observações temporárias (`episodic`) sofrem *decay* se nunca forem usadas.
  - Regras confirmadas (`procedural`) **nunca expiram** e recebem bônus no ranking FTS5.
- **Captura Automática `erro → correção` (`PostToolUse`):** detecta quando um comando ou edição falha e passa logo em seguida, registrando a lição automaticamente com sanitização anti-segredos.
- **Deduplicação + Auto-promoção para Skills:** lições confirmadas (≥ 2 ocorrências ou confiança ≥ 85%) são promovidas para `procedural` e geram `.fenix/memoria/sugestoes-skills.md`.
- **Consolidação & Esquecimento Não-Destrutivo:** *retention score* (`confiança × reforço por acesso × decay`) move observações antigas nunca usadas para `.fenix/memoria/_arquivo/` (fora do índice ativo, mas preservadas).
- **Servidor MCP Nativo (`mcp_memoria.py`):** expõe 5 ferramentas via JSON-RPC stdio (`memoria_buscar`, `memoria_aprender`, `memoria_antes_editar`, `memoria_consolidar`, `memoria_contexto`).
- **Scanner Anti-Segredos:** bloqueia chaves de API/tokens no `checkpoint-git` e mascara segredos antes de gravar qualquer lição.

---

## Instalação Rápida (1 comando)

### Windows (PowerShell)
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\instalar.ps1" -Destino "C:\caminho\do\seu-projeto"
```

### Linux / macOS
```bash
bash ./instalar.sh /caminho/do/seu-projeto
```

O instalador:
1. Cria a estrutura `.fenix/` apenas se ainda não existir (nunca sobrescreve seus `.md`).
2. Configura os hooks **`PreToolUse`**, **`PostToolUse`** e **`Stop`** do **Claude Code** em `.claude/settings.json`.
3. Configura os hooks **`PreInvocation`** e **`Stop`** do **Antigravity** em `.agents/hooks.json`.
4. Gera a árvore do projeto (`.fenix/ARVORE.md`) e indexa no SQLite FTS5.

---

## Configuração do Servidor MCP

Adicione ao seu `mcp_config.json` (Antigravity, Claude Code ou cliente compatível):

```json
{
  "mcpServers": {
    "active-ai-memory": {
      "command": "python",
      "args": ["/caminho/para/active-ai-memory/mcp_memoria.py"]
    }
  }
}
```

---

## Uso via CLI

```bash
# Buscar contexto por assunto ou erro
python ferramentas/memoria-ativa/memoria_ativa.py buscar --q "sqlite locked" --top 5

# Consultar armadilhas conhecidas antes de editar um arquivo
python ferramentas/memoria-ativa/memoria_ativa.py antes-editar --arquivo "src/store.py"

# Registrar uma lição manualmente (com deduplicação e auto-promoção)
python ferramentas/memoria-ativa/memoria_ativa.py aprender --texto "PS 5.1 exige UTF-8 BOM em .ps1 com acento" --tipo regra --arquivo "deploy.ps1"

# Consolidar memória (dedup + decay não-destrutivo + sugestões de skills)
python ferramentas/memoria-ativa/memoria_ativa.py consolidar --dias 30

# Ver status de autoaprendizado
python ferramentas/memoria-ativa/memoria_ativa.py status-aprendizado
```

---

## Testes & Benchmark Reproduzível

```bash
python -m unittest discover -s testes -v
python benchmark.py
```

---

## Contribuindo & Licença

Pull Requests são muito bem-vindos! Veja [CONTRIBUTING.md](CONTRIBUTING.md).
Distribuído sob a licença **MIT** — veja [LICENSE](LICENSE).
