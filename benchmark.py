"""Benchmark reproduzível (100% local, sem dados privados) do Active AI Memory v3.0.
Mede: latência SQLite FTS5, economia de tokens, deduplicação, decay não-destrutivo e servidor MCP.
Uso: python benchmark.py
"""
from __future__ import annotations

import json
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path

import autoaprendizado as AA
import mcp_memoria as MCP
import memoria_ativa as MA


def rodar_benchmark() -> dict:
    with tempfile.TemporaryDirectory(prefix="active_ai_memory_bench_") as td:
        raiz = Path(td)
        (raiz / ".fenix" / "memoria").mkdir(parents=True)
        (raiz / ".fenix" / "ESTADO.md").write_text(
            "# Project State\n\n## DO NOT\n- Never commit secrets or API keys.\n- Always run unit tests before deploy.\n",
            encoding="utf-8",
        )
        # Simula um projeto médio com 30 entradas de histórico/código
        linhas_cod = ["# Code Lessons"]
        for i in range(30):
            linhas_cod.append(f"- bug -> timeout in service_{i}.py during peak load -> add connection pool close -> service_{i}.py")
        (raiz / ".fenix" / "memoria" / "codigo.md").write_text("\n".join(linhas_cod) + "\n", encoding="utf-8")

        # 1) Indexação + Busca + Hook pré-edição
        t0 = time.perf_counter()
        MA._abrir_db(raiz, forcar=True).close()
        ms_index = round((time.perf_counter() - t0) * 1000, 1)

        tok_manual = MA._tokens_est((raiz / ".fenix" / "ESTADO.md").read_text(encoding="utf-8")) + MA._tokens_est(
            (raiz / ".fenix" / "memoria" / "codigo.md").read_text(encoding="utf-8")
        )
        t1 = time.perf_counter()
        ae = MA.antes_editar(raiz, str(raiz / "src" / "service_12.py"), top=3)
        ms_hook = round((time.perf_counter() - t1) * 1000, 1)

        # 2) Autoaprendizado: 5 bugs repetidos 2x + 10 observações episódicas distintas
        t2 = time.perf_counter()
        for b, arq in [
            ("utf8 encoding lost in PowerShell 5.1 -> save ps1 with UTF-8 BOM", "scripts/deploy.ps1"),
            ("sqlite database locked -> always close connection in finally block", "db/store.py"),
            ("inline onclick breaks with double quotes -> use data-* attributes", "web/ui.js"),
            ("ffmpeg fails on odd video height -> enforce scale=trunc(iw/2)*2", "media/render.py"),
            ("headless browser OOM with 8 workers -> cap concurrency to 3 workers", "jobs/worker.py"),
        ]:
            AA.aprender(raiz, b, tipo="bug", arquivo=arq)
            AA.aprender(raiz, b + " confirmed", tipo="bug", arquivo=arq)

        for ep in [
            "temporary timeout downloading package registry mirror",
            "transient 502 bad gateway while upstream server restarted",
            "stale npm cache corrupted local linter plugin",
            "docker build layer invalidated by timestamp file",
            "expired dev ssl certificate on localhost proxy",
            "flaky network socket reset during integration check",
            "missing trailing newline warning in temporary yaml",
            "slow cold start on first model weights load",
            "port 8080 already bound by orphan test process",
            "minor css alignment glitch on legacy viewport",
        ]:
            AA.aprender(raiz, ep, tipo="bug", camada="episodic")
        ms_aprender = round((time.perf_counter() - t2) * 1000, 1)

        tok_auto_antes = MA._tokens_est((raiz / ".fenix" / "memoria" / "auto-licoes.md").read_text(encoding="utf-8"))
        t3 = time.perf_counter()
        cons = AA.consolidar(raiz, dias_esquecer=30, ref=datetime.now() + timedelta(days=45))
        ms_cons = round((time.perf_counter() - t3) * 1000, 1)
        tok_auto_depois = MA._tokens_est((raiz / ".fenix" / "memoria" / "auto-licoes.md").read_text(encoding="utf-8"))

        # 3) Busca via servidor MCP JSON-RPC
        MA._abrir_db(raiz, forcar=True).close()
        t4 = time.perf_counter()
        resp = MCP.processar_mensagem({
            "jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": "memoria_buscar", "arguments": {"projeto": str(raiz), "query": "sqlite locked store.py", "top": 3}},
        })
        ms_mcp = round((time.perf_counter() - t4) * 1000, 1)
        body = json.loads(resp["result"]["content"][0]["text"])

        return {
            "ok": True,
            "ms_index": ms_index,
            "ms_hook": ms_hook,
            "tokens_leitura_manual": tok_manual,
            "tokens_hook_ativo": ae["tokens_est"],
            "reducao_tokens_hook_pct": round((1 - ae["tokens_est"] / max(1, tok_manual)) * 100, 1),
            "recall_hook_ok": "service_12.py" in ae["resumo"],
            "autoaprendizado": {
                "entradas_brutas": 20,
                "procedural_promovidas": cons["procedural"],
                "episodicas_arquivadas_decay": cons["arquivadas_agora"],
                "sugestoes_skills": cons["sugestoes_skills"],
                "tokens_antes_decay": tok_auto_antes,
                "tokens_depois_decay": tok_auto_depois,
                "reducao_ruido_decay_pct": round((1 - tok_auto_depois / max(1, tok_auto_antes)) * 100, 1),
                "ms_20_aprendizados": ms_aprender,
                "ms_consolidacao": ms_cons,
            },
            "mcp_busca_ms": ms_mcp,
            "mcp_recall_ok": any("sqlite" in it["texto"].lower() for it in body.get("itens", [])),
        }


if __name__ == "__main__":
    print(json.dumps(rodar_benchmark(), ensure_ascii=False, indent=2))
