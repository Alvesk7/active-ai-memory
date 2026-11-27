"""Testes unitários do Active AI Memory v3.0 (python -m unittest discover -s testes -v)."""
from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

RAIZ_REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ_REPO))
import autoaprendizado as AA  # noqa: E402
import mcp_memoria as MCP  # noqa: E402
import memoria_ativa as MA  # noqa: E402


class TestActiveAIMemory(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="active memory space ")
        self.raiz = Path(self.tmp.name)
        (self.raiz / ".fenix" / "memoria").mkdir(parents=True)
        (self.raiz / ".fenix" / "ESTADO.md").write_text(
            "# Onde paramos\n\n## NÃO FAZER\n- Nunca commitar chaves de API ou segredos.\n",
            encoding="utf-8",
        )
        (self.raiz / ".fenix" / "memoria" / "codigo.md").write_text(
            "# Código\n"
            "- bug -> script deploy.ps1 perdeu acentos no PS 5.1 -> salvar .ps1 sempre com UTF-8 BOM -> deploy.ps1\n"
            "- bug -> timeout no pool de conexões -> fechar conexão no finally -> core.py\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_indexar_e_buscar_com_espaco_no_caminho(self) -> None:
        r = MA.buscar(self.raiz, "timeout pool core.py", top=3)
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(len(r["itens"]), 1)
        self.assertIn("core.py", r["itens"][0]["texto"])

    def test_antes_editar_por_arquivo_e_extensao(self) -> None:
        r = MA.antes_editar(self.raiz, str(self.raiz / "scripts" / "deploy.ps1"), top=3)
        self.assertTrue(r["ok"])
        self.assertIn("UTF-8 BOM", r["resumo"])
        self.assertGreater(r["tokens_est"], 0)

    def test_hook_claude_injeta_contexto_e_ignora_pasta_memoria(self) -> None:
        ev = json.dumps({"tool_input": {"file_path": str(self.raiz / "app" / "core.py")}})
        buf = io.StringIO()
        with patch("sys.stdin", io.StringIO(ev)), patch("sys.stdout", buf):
            code = MA.hook_claude(self.raiz)
        self.assertEqual(code, 0)
        out = json.loads(buf.getvalue())
        self.assertIn("core.py", out["hookSpecificOutput"]["additionalContext"])

        ev2 = json.dumps({"tool_input": {"file_path": str(self.raiz / ".fenix" / "ESTADO.md")}})
        buf2 = io.StringIO()
        with patch("sys.stdin", io.StringIO(ev2)), patch("sys.stdout", buf2):
            MA.hook_claude(self.raiz)
        self.assertEqual(buf2.getvalue(), "")

    def test_hook_antigravity_injeta_na_inv1_e_nao_duplica_na_inv2(self) -> None:
        ev1 = json.dumps({"invocationNum": 1, "lastUserInput": "corrigir bug do deploy.ps1 sem acento"})
        buf1 = io.StringIO()
        with patch("sys.stdin", io.StringIO(ev1)), patch("sys.stdout", buf1):
            MA.hook_antigravity(self.raiz)
        out1 = json.loads(buf1.getvalue())
        self.assertIn("injectSteps", out1)
        self.assertIn("UTF-8 BOM", out1["injectSteps"][0]["systemMessage"]["systemMessage"])

        ev2 = json.dumps({"invocationNum": 2, "lastUserInput": "corrigir bug do deploy.ps1 sem acento"})
        buf2 = io.StringIO()
        with patch("sys.stdin", io.StringIO(ev2)), patch("sys.stdout", buf2):
            MA.hook_antigravity(self.raiz)
        self.assertEqual(json.loads(buf2.getvalue()), {})

    def test_instalar_hooks_preserva_configs_e_respeita_ignore(self) -> None:
        (self.raiz / ".claude").mkdir(exist_ok=True)
        (self.raiz / ".claude" / "settings.json").write_text('{"env": {"TESTE": "1"}}', encoding="utf-8")
        r = MA.instalar_hooks(self.raiz)
        self.assertTrue(r["ok"])
        c = json.loads((self.raiz / ".claude" / "settings.json").read_text(encoding="utf-8"))
        self.assertEqual(c["env"]["TESTE"], "1")
        self.assertEqual(len(c["hooks"]["PreToolUse"]), 1)
        self.assertEqual(len(c["hooks"]["PostToolUse"]), 1)

        with patch.dict(os.environ, {"ACTIVE_MEMORY_IGNORE": "isolated_sandbox"}):
            bloq = MA.instalar_hooks(Path("/tmp/isolated_sandbox"))
            self.assertFalse(bloq["ok"])

    def test_checkpoint_git_bloqueia_segredo_e_registra_sessao(self) -> None:
        MA._git(self.raiz, "init", "-b", "main")
        MA._git(self.raiz, "config", "user.email", "dev@example.com")
        MA._git(self.raiz, "config", "user.name", "Dev")
        (self.raiz / "app.py").write_text("print('ok')\n", encoding="utf-8")
        (self.raiz / "leak.txt").write_text("key=AIzaSyD123456789012345678901234567890\n", encoding="utf-8")
        (self.raiz / "secrets.local.json").write_text('{"x":"1"}\n', encoding="utf-8")

        s = MA.registrar_sessao(self.raiz)
        self.assertTrue(s["registrado"])
        cp = MA.checkpoint_git(self.raiz, push=False)
        self.assertTrue(cp["ok"])
        self.assertTrue(cp["commitado"])
        nomes_bloq = [b["arquivo"] for b in cp["bloqueados"]]
        self.assertIn("leak.txt", nomes_bloq)
        _, arqs_commit, _ = MA._git(self.raiz, "show", "--name-only", "--pretty=format:", "HEAD")
        self.assertIn("app.py", arqs_commit)
        self.assertNotIn("leak.txt", arqs_commit)

    def test_gerar_arvore_e_indexacao_automatica(self) -> None:
        (self.raiz / "services" / "billing").mkdir(parents=True)
        (self.raiz / "services" / "billing" / "api.py").write_text("URL = 'http://127.0.0.1:8080'\n", encoding="utf-8")
        r = MA.gerar_arvore(self.raiz)
        self.assertTrue(r["ok"])
        self.assertEqual(r["sub_frentes"], 1)
        self.assertIn("8080", r["portas"])
        b = MA.buscar(self.raiz, "services/billing 8080", top=3)
        self.assertTrue(any("ARVORE.md" in it["fonte"] for it in b["itens"]))

    def test_autoaprendizado_deduplica_promove_e_sanitiza_segredo(self) -> None:
        r1 = AA.aprender(
            self.raiz,
            "bug -> driver vulkan crasha app com overlays -> usar opengl3 -> render.js (key=AIzaSyD123456789012345678901234567890)",
            tipo="bug", arquivo="core/render.js", tags=["render", "opengl3"],
        )
        self.assertTrue(r1["ok"])
        self.assertIn("[SEGREDO_REMOVIDO]", r1["item"]["texto"])
        self.assertNotIn("AIzaSyD", r1["item"]["texto"])

        r2 = AA.aprender(
            self.raiz,
            "driver vulkan crasha app por overlays implicitos -> usar opengl3 no render.js",
            tipo="bug", arquivo="core/render.js",
        )
        self.assertEqual(r2["acao"], "reforcada")
        self.assertEqual(r2["item"]["camada"], "procedural")
        self.assertTrue((self.raiz / ".fenix" / "memoria" / "sugestoes-skills.md").is_file())

    def test_captura_automatica_erro_para_correcao_post_tool(self) -> None:
        ev_err = {"tool_name": "Bash", "tool_input": {"command": "python test_app.py"}, "tool_response": {"exit_code": 1, "error": "SyntaxError"}}
        self.assertEqual(AA.capturar_pos_ferramenta(self.raiz, ev_err)["acao"], "erro_registrado")
        ev_ok = {"tool_name": "Bash", "tool_input": {"command": "python test_app.py"}, "tool_response": {"exit_code": 0, "output": "OK"}}
        self.assertEqual(AA.capturar_pos_ferramenta(self.raiz, ev_ok)["acao"], "licao_capturada")

    # --- Real Claude Code sequence (exact JSON from https://code.claude.com/docs/en/hooks) ---
    def _ev_bash_failure(self, command: str, error: str) -> dict:
        return {
            "session_id": "abc123",
            "transcript_path": "/Users/x/.claude/projects/p/00893aaf.jsonl",
            "cwd": str(self.raiz),
            "permission_mode": "default",
            "hook_event_name": "PostToolUseFailure",
            "tool_name": "Bash",
            "tool_input": {"command": command, "description": "Run test suite"},
            "tool_use_id": "toolu_01ABC123",
            "error": error,
            "is_interrupt": False,
            "duration_ms": 4187,
        }

    def _ev_ok(self, tool: str, tool_input: dict, tool_response: dict) -> dict:
        return {
            "session_id": "abc123",
            "transcript_path": "/Users/x/.claude/projects/p/00893aaf.jsonl",
            "cwd": str(self.raiz),
            "permission_mode": "default",
            "hook_event_name": "PostToolUse",
            "tool_name": tool,
            "tool_input": tool_input,
            "tool_response": tool_response,
            "tool_use_id": "toolu_01ABC124",
            "duration_ms": 12,
        }

    def test_capture_real_sequence_failure_edit_then_success(self) -> None:
        f = str(self.raiz / "src" / "server.js")
        r1 = AA.capturar_pos_ferramenta(self.raiz, self._ev_bash_failure(
            "npm test", "Exit code 1\nError: Cannot find module 'express'"))
        self.assertEqual(r1["acao"], "erro_registrado")
        cache = self.raiz / ".fenix" / ".cache" / "ultimos-erros.json"
        self.assertTrue(cache.is_file())
        r2 = AA.capturar_pos_ferramenta(self.raiz, self._ev_ok(
            "Edit", {"file_path": f, "old_string": "a", "new_string": "b"}, {"filePath": f}))
        self.assertEqual(r2["acao"], "edicao_registrada")
        r3 = AA.capturar_pos_ferramenta(self.raiz, self._ev_ok(
            "Bash", {"command": "npm test", "description": "Run test suite"},
            {"stdout": "12 passing", "stderr": "", "interrupted": False, "isImage": False}))
        self.assertEqual(r3["acao"], "licao_capturada")
        item = r3["resultado"]["item"]
        self.assertIn("Exit code 1", item["texto"])
        self.assertIn("Cannot find module 'express'", item["texto"])
        self.assertIn("server.js", item["texto"])
        self.assertEqual(item["arquivo"], "server.js")
        self.assertEqual(json.loads(cache.read_text(encoding="utf-8")), [])

    def test_capture_bash_failure_as_post_tool_use_string(self) -> None:
        ev = self._ev_ok("Bash", {"command": "python app.py"}, {})
        ev["tool_response"] = "Exit code 2\nTraceback (most recent call last):\nNameError: name 'x' is not defined"
        self.assertEqual(AA.capturar_pos_ferramenta(self.raiz, ev)["acao"], "erro_registrado")
        ok = self._ev_ok("Bash", {"command": "python app.py"},
                         {"stdout": "ok", "stderr": "", "interrupted": False, "isImage": False})
        r = AA.capturar_pos_ferramenta(self.raiz, ok)
        self.assertEqual(r["acao"], "licao_capturada")
        self.assertIn("NameError", r["resultado"]["item"]["texto"])

    def test_capture_ignores_interrupt_and_success_without_error(self) -> None:
        ev = self._ev_bash_failure("npm run dev", "Interrupted by user")
        ev["is_interrupt"] = True
        self.assertEqual(AA.capturar_pos_ferramenta(self.raiz, ev)["acao"], "ignorado_interrupcao")
        ok = self._ev_ok("Bash", {"command": "npm run dev"},
                         {"stdout": "ok", "stderr": "", "interrupted": False, "isImage": False})
        self.assertEqual(AA.capturar_pos_ferramenta(self.raiz, ok)["acao"], "ignorado")
        self.assertFalse((self.raiz / ".fenix" / "memoria" / "auto-licoes.json").is_file())

    def test_capture_antigravity_post_tool_use_with_error(self) -> None:
        base = {"conversationId": "c1", "workspacePaths": [str(self.raiz)], "stepIdx": 5}
        fail = dict(base, toolCall={"name": "run_command", "args": {"CommandLine": "npm test"}}, error="exit status 1")
        self.assertEqual(AA.capturar_pos_ferramenta(self.raiz, fail)["acao"], "erro_registrado")
        edit = dict(base, toolCall={"name": "replace_file_content", "args": {"TargetFile": str(self.raiz / "app.js")}})
        self.assertEqual(AA.capturar_pos_ferramenta(self.raiz, edit)["acao"], "edicao_registrada")
        ok = dict(base, toolCall={"name": "run_command", "args": {"CommandLine": "npm test"}})
        r = AA.capturar_pos_ferramenta(self.raiz, ok)
        self.assertEqual(r["acao"], "licao_capturada")
        self.assertIn("app.js", r["resultado"]["item"]["texto"])

    def test_install_hooks_registers_failure_event_and_antigravity(self) -> None:
        (self.raiz / ".claude").mkdir(exist_ok=True)
        old = {"hooks": {"PostToolUse": [{"matcher": "Bash|Edit|Write|MultiEdit", "hooks": [
            {"type": "command", "command": 'python "x/memoria_ativa.py" --raiz "y" hook-post-claude', "timeout": 5}]}]}}
        (self.raiz / ".claude" / "settings.json").write_text(json.dumps(old), encoding="utf-8")
        MA.instalar_hooks(self.raiz)
        MA.instalar_hooks(self.raiz)  # idempotent
        c = json.loads((self.raiz / ".claude" / "settings.json").read_text(encoding="utf-8"))
        for ev in ("PostToolUse", "PostToolUseFailure"):
            self.assertEqual(len(c["hooks"][ev]), 1, ev)
            self.assertIn("PowerShell", c["hooks"][ev][0]["matcher"])
            self.assertIn("hook-post-claude", c["hooks"][ev][0]["hooks"][0]["command"])
        a = json.loads((self.raiz / ".agents" / "hooks.json").read_text(encoding="utf-8"))
        post_a = next(iter(a.values()))["PostToolUse"][0]
        self.assertIn("run_command", post_a["matcher"])
        self.assertIn("hook-post-antigravity", post_a["hooks"][0]["command"])

    def test_cli_hook_post_claude_end_to_end_via_pipe(self) -> None:
        import subprocess
        script = str(RAIZ_REPO / "memoria_ativa.py")
        f = str(self.raiz / "calc.py")
        events = [
            self._ev_bash_failure("python calc.py", "Exit code 1\nZeroDivisionError: division by zero"),
            self._ev_ok("Edit", {"file_path": f, "old_string": "/0", "new_string": "/2"}, {"filePath": f}),
            self._ev_ok("Bash", {"command": "python calc.py"},
                        {"stdout": "5.0", "stderr": "", "interrupted": False, "isImage": False}),
        ]
        for ev in events:
            p = subprocess.run([sys.executable, script, "--raiz", str(self.raiz), "hook-post-claude"],
                               input=json.dumps(ev).encode("utf-8"), capture_output=True, timeout=30)
            self.assertEqual(p.returncode, 0, p.stderr.decode("utf-8", "replace"))
        data = json.loads((self.raiz / ".fenix" / "memoria" / "auto-licoes.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["licoes"]), 1)
        self.assertIn("ZeroDivisionError", data["licoes"][0]["texto"])
        self.assertIn("calc.py", data["licoes"][0]["texto"])

    def test_consolidacao_e_esquecimento_nao_destrutivo(self) -> None:
        AA.aprender(self.raiz, "observacao temporaria sobre porta 9999 que nunca mais foi usada", tipo="bug", camada="episodic")
        AA.aprender(self.raiz, "nunca rodar migracoes destrutivas sem backup previo", tipo="regra", camada="procedural")
        futuro = datetime.now() + timedelta(days=45)
        res = AA.consolidar(self.raiz, dias_esquecer=30, ref=futuro)
        self.assertEqual(res["arquivadas_agora"], 1)
        self.assertEqual(res["procedural"], 1)
        MA._abrir_db(self.raiz, forcar=True).close()
        self.assertEqual(len(MA.buscar(self.raiz, "porta 9999 temporaria", top=3)["itens"]), 0)
        self.assertGreaterEqual(len(MA.buscar(self.raiz, "migracoes destrutivas backup", top=3)["itens"]), 1)

    def test_servidor_mcp_jsonrpc_completo(self) -> None:
        init = MCP.processar_mensagem({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init["result"]["serverInfo"]["name"], "active-ai-memory")
        call_ap = MCP.processar_mensagem({
            "jsonrpc": "2.0", "id": 2, "method": "tools/call",
            "params": {"name": "memoria_aprender", "arguments": {
                "projeto": str(self.raiz),
                "texto": "PS 5.1 exige BOM UTF-8 em scripts com acento -> usar UTF8Encoding($true)",
                "tipo": "regra", "arquivo": "deploy.ps1",
            }},
        })
        self.assertTrue(json.loads(call_ap["result"]["content"][0]["text"])["ok"])
        call_ctx = MCP.processar_mensagem({
            "jsonrpc": "2.0", "id": 3, "method": "tools/call",
            "params": {"name": "memoria_contexto", "arguments": {"projeto": str(self.raiz)}},
        })
        ctx = json.loads(call_ctx["result"]["content"][0]["text"])
        self.assertEqual(ctx["autoaprendizado"]["procedural"], 1)


if __name__ == "__main__":
    unittest.main()
