"""Active AI Memory v3.0 — Native MCP Server (stdio JSON-RPC 2.0, 100% Python stdlib).
Allows Antigravity, Claude Code, and Codex to query, learn, and consolidate long-term project memory
directly over MCP without Docker, Node.js, or paid API keys.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

RAIZ_TOOL = Path(__file__).resolve().parent
if str(RAIZ_TOOL) not in sys.path:
    sys.path.insert(0, str(RAIZ_TOOL))

import autoaprendizado as AA  # noqa: E402
import memoria_ativa as MA  # noqa: E402

SERVER_INFO = {"name": "active-ai-memory", "version": "3.0.0"}

TOOLS = [
    {
        "name": "memoria_buscar",
        "description": "Fast SQLite FTS5 search across project memory (.fenix/ESTADO.md, .fenix/memoria/, auto-licoes.md, ARVORE.md).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Keywords or error message to search in memory."},
                "projeto": {"type": "string", "description": "Project root path (optional; defaults to cwd)."},
                "top": {"type": "integer", "description": "Maximum results (default 5)."},
            },
            "required": ["query"],
        },
    },
    {
        "name": "memoria_aprender",
        "description": "Record a lesson (bug -> root cause -> fix, decision, or rule) with automatic deduplication, secret redaction, and auto-promotion to procedural rules.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "texto": {"type": "string", "description": "Concise lesson (e.g., 'bug -> root cause -> fix -> file')."},
                "tipo": {"type": "string", "enum": ["bug", "decisao", "regra", "padrao", "preferencia"], "description": "Lesson category."},
                "arquivo": {"type": "string", "description": "Related file path (optional)."},
                "tags": {"type": "array", "items": {"type": "string"}, "description": "Short tags (optional)."},
                "projeto": {"type": "string", "description": "Project root path (optional)."},
            },
            "required": ["texto"],
        },
    },
    {
        "name": "memoria_antes_editar",
        "description": "Fetch critical rules and known pitfalls related to a file before editing it.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "arquivo": {"type": "string", "description": "Path or filename about to be edited."},
                "projeto": {"type": "string", "description": "Project root path (optional)."},
                "top": {"type": "integer", "description": "Maximum results (default 5)."},
            },
            "required": ["arquivo"],
        },
    },
    {
        "name": "memoria_consolidar",
        "description": "Run memory consolidation: merge duplicate lessons, promote recurring lessons (>=2x) to permanent procedural rules / skill suggestions, and archive stale unused episodic notes non-destructively.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "projeto": {"type": "string", "description": "Project root path (optional)."},
                "dias_esquecer": {"type": "integer", "description": "Days without access before archiving episodic notes (default 30)."},
            },
        },
    },
    {
        "name": "memoria_contexto",
        "description": "Return a compact project entry snapshot (ESTADO.md + INDICE.md + self-learning stats) in a single call.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "projeto": {"type": "string", "description": "Project root path (optional)."},
            },
        },
    },
]


def _resolver_raiz(projeto: str = "") -> Path:
    base = Path(projeto) if projeto else Path(os.environ.get("ACTIVE_MEMORY_PROJECT") or os.getcwd())
    return MA._achar_raiz(base)


def _chamar_tool(nome: str, args: dict) -> dict:
    raiz = _resolver_raiz(str(args.get("projeto") or ""))
    if MA._caminho_ignorado(raiz):
        return {"ok": False, "erro": "Recusado: diretório bloqueado por ACTIVE_MEMORY_IGNORE."}

    if nome == "memoria_buscar":
        return MA.buscar(raiz, str(args.get("query") or ""), top=int(args.get("top") or 5))

    if nome == "memoria_aprender":
        res = AA.aprender(
            raiz,
            texto=str(args.get("texto") or ""),
            tipo=str(args.get("tipo") or "bug"),
            arquivo=str(args.get("arquivo") or ""),
            tags=args.get("tags") if isinstance(args.get("tags"), list) else None,
            origem="mcp",
        )
        if res.get("ok"):
            try:
                MA._abrir_db(raiz, forcar=True).close()
            except Exception:
                pass
        return res

    if nome == "memoria_antes_editar":
        return MA.antes_editar(raiz, str(args.get("arquivo") or ""), top=int(args.get("top") or 5))

    if nome == "memoria_consolidar":
        res = AA.consolidar(raiz, dias_esquecer=int(args.get("dias_esquecer") or 30))
        try:
            MA._abrir_db(raiz, forcar=True).close()
        except Exception:
            pass
        return res

    if nome == "memoria_contexto":
        est = raiz / ".fenix" / "ESTADO.md"
        ind = raiz / ".fenix" / "memoria" / "INDICE.md"
        return {
            "ok": True,
            "raiz": str(raiz),
            "estado_md": est.read_text(encoding="utf-8-sig")[:4500] if est.is_file() else "",
            "indice_md": ind.read_text(encoding="utf-8-sig")[:2500] if ind.is_file() else "",
            "autoaprendizado": AA.status_aprendizado(raiz),
        }

    return {"ok": False, "erro": f"Ferramenta desconhecida: {nome}"}


def processar_mensagem(msg: dict) -> dict | None:
    mid = msg.get("id")
    metodo = msg.get("method", "")
    params = msg.get("params") if isinstance(msg.get("params"), dict) else {}

    if metodo == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if metodo in ("notifications/initialized", "notifications/cancelled"):
        return None
    if metodo == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if metodo == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if metodo == "tools/call":
        nome = str(params.get("name") or "")
        args = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        try:
            res = _chamar_tool(nome, args)
            return {
                "jsonrpc": "2.0",
                "id": mid,
                "result": {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}]},
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": mid,
                "result": {"isError": True, "content": [{"type": "text", "text": json.dumps({"ok": False, "erro": str(e)}, ensure_ascii=False)}]},
            }
    if mid is None:
        return None
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Método não suportado: {metodo}"}}


def main() -> int:
    MA._stdio_utf8()  # JSON-RPC over stdio is UTF-8; Windows pipes default to cp1252
    for linha in sys.stdin:
        linha = linha.strip()
        if not linha:
            continue
        try:
            msg = json.loads(linha)
        except Exception:
            continue
        resp = processar_mensagem(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
