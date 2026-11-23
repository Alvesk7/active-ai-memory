"""Fênix Memória Ativa v3.0 — Servidor MCP Nativo (stdio JSON-RPC 2.0, 100% Python stdlib).
Permite que Antigravity, Claude Code e Codex consultem, gravem e consolidem a memória ativa
diretamente por ferramentas MCP, sem depender de Docker, Node ou API paga.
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
        "description": "Busca rápida (SQLite FTS5) na memória ativa (.fenix/ESTADO.md, .fenix/memoria/, auto-licoes.md, ARVORE.md) do projeto.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Palavras-chave ou erro para buscar na memória."},
                "projeto": {"type": "string", "description": "Caminho da pasta do projeto (opcional; usa cwd se omitido)."},
                "top": {"type": "integer", "description": "Máximo de resultados (padrão 5)."},
            },
            "required": ["query"],
        },
    },
    {
        "name": "memoria_aprender",
        "description": "Registra um aprendizado (bug -> causa -> correção, decisão ou regra) com deduplicação automática, sanitização anti-segredos e promoção automática para regra permanente.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "texto": {"type": "string", "description": "Lição objetiva (ex.: 'bug -> causa -> correção -> arquivo')."},
                "tipo": {"type": "string", "enum": ["bug", "decisao", "regra", "padrao", "preferencia"], "description": "Tipo da lição."},
                "arquivo": {"type": "string", "description": "Arquivo relacionado (opcional)."},
                "tags": {"type": "array", "items": {"type": "string"}, "description": "Tags curtas (opcional)."},
                "projeto": {"type": "string", "description": "Caminho da pasta do projeto (opcional)."},
            },
            "required": ["texto"],
        },
    },
    {
        "name": "memoria_antes_editar",
        "description": "Consulta regras críticas e bugs conhecidos relacionados a um arquivo antes de editá-lo.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "arquivo": {"type": "string", "description": "Caminho ou nome do arquivo que será editado."},
                "projeto": {"type": "string", "description": "Caminho da pasta do projeto (opcional)."},
                "top": {"type": "integer", "description": "Máximo de resultados (padrão 5)."},
            },
            "required": ["arquivo"],
        },
    },
    {
        "name": "memoria_consolidar",
        "description": "Executa consolidação da memória: funde lições duplicadas, promove lições recorrentes (>=2x) para regras permanentes/sugestões de skill e arquiva observações antigas nunca usadas (não-destrutivo).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "projeto": {"type": "string", "description": "Caminho da pasta do projeto (opcional)."},
                "dias_esquecer": {"type": "integer", "description": "Dias sem uso para arquivar observações episódicas (padrão 30)."},
            },
        },
    },
    {
        "name": "memoria_contexto",
        "description": "Retorna o resumo de entrada do projeto (ESTADO.md + INDICE.md + status de autoaprendizado) em uma chamada enxuta.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "projeto": {"type": "string", "description": "Caminho da pasta do projeto (opcional)."},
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
