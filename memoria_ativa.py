"""Fênix Memória Ativa — Índice local SQLite FTS5 + Hook pré-edição sobre .fenix/ESTADO.md e .fenix/memoria/.
100% Python stdlib (zero dependências externas), funciona no Windows mesmo com espaços no caminho.
Fonte única da verdade: os próprios arquivos .md em .fenix/ (nunca cria banco paralelo opaco).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
import unicodedata
from datetime import datetime
from pathlib import Path

CACHE_REL = Path(".fenix") / ".cache" / "memoria-ativa.sqlite"
EXTS_CODIGO = {".py", ".js", ".ts", ".jsx", ".tsx", ".ps1", ".cmd", ".bat", ".sh", ".json", ".html", ".css", ".gd", ".tscn", ".sql"}
STOPWORDS = {
    "para", "como", "mais", "sobre", "com", "que", "uma", "por", "dos", "das", "nos", "nas",
    "isso", "esse", "esta", "este", "aqui", "onde", "quando", "antes", "depois", "sempre",
    "nunca", "todo", "toda", "todos", "todas", "pode", "fazer", "usar", "pelo", "pela",
    "entre", "ainda", "agora", "arquivo", "arquivos", "codigo", "pasta", "projeto",
}

RE_ARQ = re.compile(r"\b([a-zA-Z0-9_.-]+\.(?:py|js|ts|ps1|cmd|json|html|css|gd|md|sh|sql))\b", re.I)
RE_EXT = re.compile(r"(?:^|[\s(`\"'/])(\.(?:ps1|py|js|ts|json|cmd|sh|gd|html|css))\b", re.I)
RE_IDENT = re.compile(r"`([a-zA-Z0-9_./:-]{3,60})`")


def _stdio_utf8() -> None:
    """Força UTF-8 no stdin/stdout/stderr. Por pipe (ganchos e MCP), o Python no Windows usa cp1252:
    acentos como "Á" quebram a leitura do JSON e "⚠"/"→" derrubam a escrita (UnicodeEncodeError)."""
    for nome, erros in (("stdin", "replace"), ("stdout", "strict"), ("stderr", "backslashreplace")):
        fluxo = getattr(sys, nome, None)
        try:
            if fluxo is not None and hasattr(fluxo, "reconfigure"):
                fluxo.reconfigure(encoding="utf-8", errors=erros)
        except Exception:
            pass


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", s.lower()).strip()


def _tokens_est(texto: str) -> int:
    # Estimativa padrão (~3.8 chars/token em PT-BR + código)
    return max(1, round(len(texto) / 3.8))


def _achar_raiz(inicio: Path | None = None) -> Path:
    p = (inicio or Path.cwd()).resolve()
    for d in [p, *p.parents]:
        if (d / ".fenix").is_dir():
            return d
    return p


def _listar_mds(raiz: Path, com_historico: bool = False) -> list[Path]:
    fenix = raiz / ".fenix"
    if not fenix.is_dir():
        return []
    out: list[Path] = []
    for extra in ("ESTADO.md", "MAPA-FRENTES.md", "ARVORE.md"):
        p_ex = fenix / extra
        if p_ex.is_file():
            out.append(p_ex)
    mem = fenix / "memoria"
    if mem.is_dir():
        for arq in sorted(mem.rglob("*.md")):
            nome = arq.name.lower()
            if nome == "indice.md":
                continue
            if not com_historico and ("_arquivo" in arq.parts or "historico-estado" in nome or nome.startswith("estado-estudio-")):
                continue
            out.append(arq)
    return out


def _extrair_blocos(raiz: Path, arq: Path) -> list[dict]:
    try:
        txt = arq.read_text(encoding="utf-8-sig")
    except Exception:
        return []
    rel = str(arq.relative_to(raiz)).replace("\\", "/")
    eh_estado = rel.endswith("ESTADO.md")
    linhas = txt.splitlines()
    blocos: list[dict] = []
    secao = arq.stem
    buf: list[str] = []
    buf_ini = 1

    def flush(fim_ln: int) -> None:
        nonlocal buf
        corpo = "\n".join(buf).strip()
        buf = []
        if len(corpo) < 18:
            return
        # Em arquivos de lições (- bug -> ...), cada bullet grande vira bloco próprio; senão agrupa por seção
        arqs = sorted({m.group(1).lower() for m in RE_ARQ.finditer(corpo)})
        exts = sorted({m.group(1).lower() for m in RE_EXT.finditer(corpo)})
        idents = sorted({m.group(1).lower() for m in RE_IDENT.finditer(corpo)})
        critico = 1 if re.search(r"\b(N[ÃA]O|NUNCA|PERIGO|PROIBIDO|BLOQUEADO|BOM|bug|causa)\b", corpo) else 0
        blocos.append({
            "fonte": rel,
            "secao": secao,
            "linha_ini": buf_ini,
            "linha_fim": fim_ln,
            "texto": corpo,
            "texto_norm": _norm(f"{secao} {corpo}"),
            "arquivos": " ".join(arqs),
            "extensoes": " ".join(exts),
            "identificadores": " ".join(idents),
            "critico": critico,
            "eh_estado": 1 if eh_estado else 0,
        })

    for idx, ln in enumerate(linhas, start=1):
        s = ln.strip()
        if s.startswith(">") and idx <= 5:
            continue
        if s.startswith("#"):
            flush(idx - 1)
            secao = s.lstrip("#").strip()
            buf_ini = idx + 1
            continue
        # Se for bullet de lição longa (típico de codigo.md / postagem.md / decisoes.md), separa por bullet
        if s.startswith("- ") and len(s) >= 45 and not s.startswith("- bug →") and not s.startswith("- causa →") and not s.startswith("- correção →") and not s.startswith("- arquivos →"):
            flush(idx - 1)
            buf = [ln]
            buf_ini = idx
            continue
        if not buf:
            buf_ini = idx
        buf.append(ln)
        if len("\n".join(buf)) > 1100:
            flush(idx)
            buf_ini = idx + 1
    flush(len(linhas))
    return blocos


def _assinatura_mds(arqs: list[Path]) -> str:
    h = hashlib.sha1()
    for a in arqs:
        try:
            st = a.stat()
            h.update(f"{a}:{st.st_mtime_ns}:{st.st_size}\n".encode("utf-8"))
        except Exception:
            pass
    return h.hexdigest()


def _abrir_db(raiz: Path, com_historico: bool = False, forcar: bool = False) -> sqlite3.Connection:
    db_path = raiz / CACHE_REL
    db_path.parent.mkdir(parents=True, exist_ok=True)
    arqs = _listar_mds(raiz, com_historico=com_historico)
    ass = _assinatura_mds(arqs)

    con = sqlite3.connect(str(db_path))
    con.row_factory = sqlite3.Row
    con.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    atual = con.execute("SELECT v FROM meta WHERE k='assinatura'").fetchone()
    if not forcar and atual and atual["v"] == ass:
        return con

    con.executescript("""
        DROP TABLE IF EXISTS blocos;
        DROP TABLE IF EXISTS blocos_fts;
        CREATE TABLE blocos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fonte TEXT NOT NULL,
            secao TEXT NOT NULL,
            linha_ini INTEGER,
            linha_fim INTEGER,
            texto TEXT NOT NULL,
            texto_norm TEXT NOT NULL,
            arquivos TEXT,
            extensoes TEXT,
            identificadores TEXT,
            critico INTEGER DEFAULT 0,
            eh_estado INTEGER DEFAULT 0
        );
        CREATE VIRTUAL TABLE blocos_fts USING fts5(
            secao, texto_norm, arquivos, extensoes, identificadores,
            content='blocos', content_rowid='id', tokenize='unicode61 remove_diacritics 2'
        );
    """)
    todos = []
    for a in arqs:
        todos.extend(_extrair_blocos(raiz, a))
    for b in todos:
        cur = con.execute(
            "INSERT INTO blocos (fonte, secao, linha_ini, linha_fim, texto, texto_norm, arquivos, extensoes, identificadores, critico, eh_estado) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (b["fonte"], b["secao"], b["linha_ini"], b["linha_fim"], b["texto"], b["texto_norm"], b["arquivos"], b["extensoes"], b["identificadores"], b["critico"], b["eh_estado"]),
        )
        bid = cur.lastrowid
        con.execute(
            "INSERT INTO blocos_fts (rowid, secao, texto_norm, arquivos, extensoes, identificadores) VALUES (?,?,?,?,?,?)",
            (bid, b["secao"], b["texto_norm"], b["arquivos"], b["extensoes"], b["identificadores"]),
        )
    con.execute("INSERT OR REPLACE INTO meta (k, v) VALUES ('assinatura', ?)", (ass,))
    con.execute("INSERT OR REPLACE INTO meta (k, v) VALUES ('total_blocos', ?)", (str(len(todos)),))
    con.execute("INSERT OR REPLACE INTO meta (k, v) VALUES ('total_arquivos', ?)", (str(len(arqs)),))
    con.commit()
    return con


def _termos_fts(q: str) -> list[str]:
    norm = _norm(q)
    toks = [t for t in re.findall(r"[a-z0-9_]+", norm) if len(t) >= 2 and t not in STOPWORDS]
    # Remove duplicados mantendo ordem
    vistos = set()
    out = []
    for t in toks:
        if t not in vistos:
            vistos.add(t)
            out.append(t)
    return out[:14]


def buscar(raiz: Path, query: str, top: int = 5, com_historico: bool = False) -> dict:
    t0 = time.perf_counter()
    con = _abrir_db(raiz, com_historico=com_historico)
    termos = _termos_fts(query)
    if not termos:
        con.close()
        return {"ok": True, "query": query, "ms": round((time.perf_counter() - t0) * 1000, 1), "itens": [], "tokens_est": 0}

    fts_q = " OR ".join(f'"{t}"*' for t in termos)
    rows = con.execute(
        """
        SELECT b.*, bm25(blocos_fts, 2.0, 1.0, 4.0, 2.5, 3.0) AS rank
        FROM blocos_fts f
        JOIN blocos b ON b.id = f.rowid
        WHERE blocos_fts MATCH ?
        ORDER BY rank ASC
        LIMIT 30
        """,
        (fts_q,),
    ).fetchall()

    q_norm = _norm(query)
    pontuados = []
    for r in rows:
        # BM25 no SQLite FTS5 é negativo quanto melhor; convertemos para score positivo
        score = -float(r["rank"] or 0.0)
        # Bônus por quantos termos da query aparecem no bloco
        hits = sum(1 for t in termos if t in r["texto_norm"])
        score += hits * 1.8
        # Bônus forte se cita exatamente um arquivo ou identificador mencionado na query
        for tok in re.findall(r"[a-z0-9_.-]+\.[a-z0-9]{1,5}", q_norm):
            if tok in (r["arquivos"] or "") or tok in r["texto_norm"]:
                score += 6.0
        if r["critico"]:
            score += 0.9
        if not r["eh_estado"]:
            score += 0.4  # prioriza lições específicas em memoria/
        if "auto-licoes.md" in (r["fonte"] or "") and "Procedural" in (r["secao"] or ""):
            score += 0.7  # prioriza regras promovidas pelo autoaprendizado
        pontuados.append((score, dict(r)))

    pontuados.sort(key=lambda x: x[0], reverse=True)
    itens = []
    for sc, b in pontuados[:top]:
        itens.append({
            "score": round(sc, 2),
            "fonte": b["fonte"],
            "secao": b["secao"],
            "linha": b["linha_ini"],
            "texto": b["texto"],
        })
    con.close()
    try:
        import autoaprendizado as _AA
        _AA.registrar_acesso_por_texto(raiz, [it["texto"] for it in itens if "auto-licoes.md" in it["fonte"]])
    except Exception:
        pass
    saida_txt = "\n".join(f"[{it['fonte']}:{it['linha']}] {it['texto']}" for it in itens)
    return {
        "ok": True,
        "query": query,
        "ms": round((time.perf_counter() - t0) * 1000, 1),
        "itens": itens,
        "tokens_est": _tokens_est(saida_txt) if itens else 0,
    }


def antes_editar(raiz: Path, caminho_arquivo: str, top: int = 5) -> dict:
    """Retorna avisos cirúrgicos de .fenix/memoria/ relevantes para o arquivo que o agente vai editar."""
    t0 = time.perf_counter()
    con = _abrir_db(raiz)
    p = Path(caminho_arquivo)
    nome = p.name.lower()
    stem = p.stem.lower()
    ext = p.suffix.lower()
    partes_dir = [x.lower() for x in p.parts[:-1] if len(x) >= 3 and x.lower() not in {"app", "lib", "web", "src", "ferramentas", "tools", "scripts"}]
    pasta_pai = partes_dir[-1] if partes_dir else ""

    rows = con.execute("SELECT * FROM blocos").fetchall()
    candidatos = []
    for r in rows:
        score = 0.0
        motivos = []
        arqs = (r["arquivos"] or "").lower()
        exts = (r["extensoes"] or "").lower()
        txt = r["texto_norm"]

        if nome and (nome in arqs or nome in txt):
            score += 12.0
            motivos.append(f"cita {nome}")
        elif stem and len(stem) >= 4 and re.search(rf"\b{re.escape(stem)}\b", txt):
            score += 6.0
            motivos.append(f"cita {stem}")

        if pasta_pai and len(pasta_pai) >= 4 and re.search(rf"\b{re.escape(pasta_pai)}\b", txt):
            score += 4.5
            motivos.append(f"módulo {pasta_pai}")

        # Regra por extensão (ex: .ps1 -> UTF-8 BOM, .py -> venv/flags)
        if ext and ext in EXTS_CODIGO and ext in exts and r["critico"]:
            score += 4.0
            motivos.append(f"regra global {ext}")

        # Se a pasta/nome sugere domínio conhecido (chrome, postar, voz, direitos, sala, canal)
        for dom in ("auth", "deploy", "database", "sqlite", "docker", "api", "cache", "build", "test", "hook", "mcp", "security"):
            if dom in _norm(caminho_arquivo) and dom in txt:
                score += 2.5
                motivos.append(f"domínio {dom}")

        if score >= 4.0:
            if r["critico"]:
                score += 1.0
            if not r["eh_estado"]:
                score += 0.5
            candidatos.append((score, motivos, dict(r)))

    candidatos.sort(key=lambda x: x[0], reverse=True)
    itens = []
    for sc, mots, b in candidatos[:top]:
        itens.append({
            "score": round(sc, 2),
            "motivos": list(dict.fromkeys(mots)),
            "fonte": b["fonte"],
            "secao": b["secao"],
            "linha": b["linha_ini"],
            "texto": b["texto"],
        })
    con.close()
    resumo_md = ""
    if itens:
        linhas = [f"⚠ MEMÓRIA ATIVA — Avisos antes de editar `{nome}` ({len(itens)} item(ns)):"]
        for it in itens:
            linhas.append(f"- [{it['fonte']}:{it['linha']}] {it['texto']}")
        resumo_md = "\n".join(linhas)
    return {
        "ok": True,
        "arquivo": caminho_arquivo,
        "ms": round((time.perf_counter() - t0) * 1000, 1),
        "itens": itens,
        "resumo": resumo_md,
        "tokens_est": _tokens_est(resumo_md) if resumo_md else 0,
    }


def hook_claude(raiz: Path) -> int:
    """Handler oficial PreToolUse do Claude Code (Edit/Write/MultiEdit). Nunca bloqueia (exit 0)."""
    try:
        raw = sys.stdin.read()
        ev = json.loads(raw) if raw.strip() else {}
    except Exception:
        return 0
    ti = ev.get("tool_input") or {}
    caminho = ti.get("file_path") or ti.get("path") or ""
    if not caminho:
        return 0
    # Não injeta aviso ao editar a própria pasta .fenix/
    norm_c = str(caminho).replace("\\", "/").lower()
    if "/.fenix/" in norm_c:
        return 0
    r = antes_editar(raiz, caminho, top=4)
    if r.get("resumo"):
        out = {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "additionalContext": r["resumo"],
            }
        }
        sys.stdout.write(json.dumps(out, ensure_ascii=False))
    return 0


def hook_antigravity(raiz: Path) -> int:
    """Handler oficial PreInvocation do Antigravity (.agents/hooks.json).
    Injeta avisos cirúrgicos da memória na 1ª invocação do turno com base no pedido do usuário.
    """
    try:
        raw = sys.stdin.read()
        ev = json.loads(raw) if raw.strip() else {}
    except Exception:
        sys.stdout.write("{}")
        return 0
    # Só injeta na primeira invocação do turno para não repetir em cada passo de tool
    inv = int(ev.get("invocationNum") or 1)
    if inv > 1:
        sys.stdout.write("{}")
        return 0
    pedido = str(ev.get("lastUserInput") or "").strip()
    if len(pedido) < 6:
        sys.stdout.write("{}")
        return 0

    r = buscar(raiz, pedido, top=4)
    itens = r.get("itens") or []
    # Só injeta se houver match realmente relevante (score >= 4.0)
    bons = [it for it in itens if it.get("score", 0) >= 4.0]
    if not bons:
        sys.stdout.write("{}")
        return 0
    linhas = [f"⚠ FÊNIX MEMÓRIA ATIVA — contexto relevante para este pedido ({len(bons)} item(ns), ~{r.get('tokens_est', 0)} tokens):"]
    for it in bons:
        linhas.append(f"- [{it['fonte']}:{it['linha']}] {it['texto']}")
    msg = "\n".join(linhas)
    out = {
        "injectSteps": [
            {"systemMessage": {"systemMessage": msg}}
        ]
    }
    sys.stdout.write(json.dumps(out, ensure_ascii=False))
    return 0


RE_SEGREDOS = re.compile(
    r"(AIza[0-9A-Za-z_-]{25,}|sk-ant-[0-9A-Za-z_-]{20,}|sk-proj-[0-9A-Za-z_-]{20,}|"
    r"ghp_[0-9A-Za-z]{25,}|GOCSPX-[0-9A-Za-z_-]{15,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)
RE_NOME_SEGREDO = re.compile(
    r"(^|/)(?:\.env(?:\..+)?|.*client_secret.*\.json|chaves\.local\.json|segredos\.bin|"
    r"contas(?:-fenix|-bi)?\.json|token.*\.json|.*\.pem|.*\.key|.*\.p12|.*\.jks|.*\.keystore)$",
    re.I,
)
GITIGNORE_PADRAO = [
    "# --- Fênix Memória Ativa: proteção contra segredos, caches e mídia pesada ---",
    ".fenix/.cache/",
    "*.sqlite",
    "*.sqlite-wal",
    "*.sqlite-shm",
    ".env",
    ".env.*",
    "*client_secret*.json",
    "chaves.local.json",
    "segredos.bin",
    "*.pem",
    "*.key",
    "*.mp4",
    "*.mkv",
    "*.webm",
    "*.mov",
    "*.wav",
    "*.mp3",
    "*.gguf",
    "*.safetensors",
    "*.pt",
    "*.onnx",
    "*.bak",
    "node_modules/",
    ".venv/",
    "venv/",
    "__pycache__/",
]


def _git(raiz: Path, *args: str, timeout: int = 30) -> tuple[int, str, str]:
    try:
        r = subprocess.run(
            ["git", "-C", str(raiz), *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout,
        )
        return r.returncode, r.stdout, r.stderr
    except Exception as e:
        return 1, "", str(e)


def garantir_gitignore(raiz: Path) -> bool:
    gi = raiz / ".gitignore"
    atual = gi.read_text(encoding="utf-8-sig") if gi.is_file() else ""
    linhas_exist = {ln.strip() for ln in atual.splitlines()}
    faltando = [ln for ln in GITIGNORE_PADRAO if ln not in linhas_exist]
    if not faltando:
        return False
    sep = "\n" if (atual and not atual.endswith("\n")) else ""
    gi.write_text(atual + sep + ("\n" if atual else "") + "\n".join(faltando) + "\n", encoding="utf-8")
    return True


def registrar_sessao(raiz: Path) -> dict:
    """Registra arquivos alterados no git em .fenix/memoria/sessoes.md (sem apagar nada) e reindexa."""
    code, out, _ = _git(raiz, "status", "--porcelain")
    if code != 0 or not out.strip():
        return {"ok": True, "registrado": False, "motivo": "sem mudanças git"}
    arqs = []
    for ln in out.splitlines():
        if len(ln) < 4:
            continue
        p = ln[3:].strip().strip('"').replace("\\", "/")
        if "/.cache/" in p or p.startswith(".fenix/memoria/sessoes.md") or p.endswith(".sqlite"):
            continue
        arqs.append(p)
    if not arqs:
        return {"ok": True, "registrado": False, "motivo": "só arquivos de cache"}

    mem_dir = raiz / ".fenix" / "memoria"
    mem_dir.mkdir(parents=True, exist_ok=True)
    arq_sess = mem_dir / "sessoes.md"
    cab = "# Sessões recentes (registro automático — não apaga lições)\n"
    linhas = arq_sess.read_text(encoding="utf-8-sig").splitlines() if arq_sess.is_file() else [cab.strip()]
    agora = datetime.now().strftime("%Y-%m-%d %H:%M")
    resumo_arqs = ", ".join(arqs[:8]) + (f" (+{len(arqs) - 8})" if len(arqs) > 8 else "")
    nova = f"- {agora} · {len(arqs)} arquivo(s) alterados: {resumo_arqs}"
    # Evita duplicar exatamente a mesma lista seguida
    ult = linhas[-1] if linhas else ""
    if resumo_arqs in ult:
        _abrir_db(raiz).close()
        return {"ok": True, "registrado": False, "motivo": "já registrado"}
    corpo = [l for l in linhas[1:] if l.strip()][-39:]
    corpo.append(nova)
    arq_sess.write_text(cab + "\n".join(corpo) + "\n", encoding="utf-8")
    _abrir_db(raiz, forcar=True).close()
    return {"ok": True, "registrado": True, "linha": nova}


def checkpoint_git(raiz: Path, push: bool = False, msg: str = "", max_mb: float = 20.0) -> dict:
    """Faz commit local seguro (com scanner anti-segredos e anti-binário pesado) e opcionalmente push."""
    if not (raiz / ".git").exists():
        return {"ok": False, "erro": "pasta sem git"}
    garantir_gitignore(raiz)
    code, out, err = _git(raiz, "status", "--porcelain")
    if code != 0:
        return {"ok": False, "erro": err.strip()}
    if not out.strip():
        return {"ok": True, "commitado": False, "motivo": "limpo"}

    _git(raiz, "add", "-A")
    code, staged_raw, _ = _git(raiz, "diff", "--cached", "--name-only")
    staged = [s.strip().strip('"') for s in staged_raw.splitlines() if s.strip()]
    bloqueados = []
    max_bytes = int(max_mb * 1024 * 1024)

    for rel in staged:
        rel_n = rel.replace("\\", "/")
        fp = raiz / rel
        motivo = ""
        if RE_NOME_SEGREDO.search(rel_n):
            motivo = "nome de arquivo sensível"
        elif fp.is_file():
            try:
                sz = fp.stat().st_size
                if sz > max_bytes:
                    motivo = f"arquivo > {max_mb:.0f} MB ({sz / 1048576:.1f} MB)"
                elif sz <= 2 * 1024 * 1024:
                    txt = fp.read_text(encoding="utf-8", errors="ignore")
                    if RE_SEGREDOS.search(txt):
                        motivo = "padrão de chave/segredo detectado"
            except Exception:
                pass
        if motivo:
            _git(raiz, "reset", "HEAD", "--", rel)
            bloqueados.append({"arquivo": rel_n, "motivo": motivo})

    code, staged2, _ = _git(raiz, "diff", "--cached", "--name-only")
    restantes = [s.strip() for s in staged2.splitlines() if s.strip()]
    if not restantes:
        return {"ok": True, "commitado": False, "bloqueados": bloqueados, "motivo": "nada seguro para commitar"}

    resumo = ", ".join(Path(x).name for x in restantes[:4]) + (f" (+{len(restantes) - 4})" if len(restantes) > 4 else "")
    mensagem = msg or f"checkpoint: {len(restantes)} arquivo(s) ({resumo})"
    c_com, o_com, e_com = _git(raiz, "commit", "-m", mensagem)
    if c_com != 0:
        return {"ok": False, "erro": (e_com or o_com).strip(), "bloqueados": bloqueados}

    pushed = False
    push_erro = ""
    if push:
        c_rem, rem, _ = _git(raiz, "remote", "get-url", "origin")
        if c_rem == 0 and rem.strip():
            c_p, o_p, e_p = _git(raiz, "push", timeout=60)
            pushed = c_p == 0
            if not pushed:
                push_erro = (e_p or o_p).strip()[:200]

    return {
        "ok": True,
        "commitado": True,
        "arquivos": len(restantes),
        "mensagem": mensagem,
        "bloqueados": bloqueados,
        "pushed": pushed,
        "push_erro": push_erro,
    }


IGNORAR_DIRS = {
    ".git", ".fenix", ".claude", ".agents", ".vscode", ".godot", ".expo", ".next",
    "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "backups",
    "scratch", "scratchpad", "tmp", "temp", "entrada", "saida", "publicar",
    "trabalho", "producao", "videos", "referencias", "motor", "entregas-ia",
}
RE_PORTA = re.compile(r"(?:127\.0\.0\.1|localhost):(\d{4,5})\b")
_ENV_PROJS = [re.escape(x.strip()) for x in re.split(r"[,;]", os.environ.get("ACTIVE_MEMORY_PROJECTS", "")) if x.strip()]
RE_REF_PROJ = re.compile(r"\b(" + "|".join(_ENV_PROJS) + r")\b", re.I) if _ENV_PROJS else re.compile(r"\[\[([a-zA-Z0-9_.-]{3,40})\]\]")


def _analisar_ramo(pasta: Path) -> dict:
    """Analisa uma sub-frente real do projeto: arquivos, tecnologias, portas, conexões e idade."""
    arqs = 0
    exts: dict[str, int] = {}
    portas: set[str] = set()
    conexoes: set[str] = set()
    tem_teste = False
    max_mtime = 0.0
    principais: list[str] = []

    for root, dirs, files in os.walk(pasta):
        dirs[:] = [d for d in dirs if d not in IGNORAR_DIRS and not d.startswith(".")]
        for fn in files:
            ext = Path(fn).suffix.lower()
            if ext not in EXTS_CODIGO and ext != ".md":
                continue
            fp = Path(root) / fn
            arqs += 1
            exts[ext] = exts.get(ext, 0) + 1
            if re.search(r"(test|spec|teste|bench)", fn, re.I):
                tem_teste = True
            if len(principais) < 4 and ext in {".py", ".js", ".ts", ".gd", ".ps1", ".sh", ".html"}:
                principais.append(fn)
            try:
                st = fp.stat()
                if st.st_mtime > max_mtime:
                    max_mtime = st.st_mtime
                if st.st_size <= 150_000 and ext in EXTS_CODIGO:
                    txt = fp.read_text(encoding="utf-8", errors="ignore")
                    portas.update(RE_PORTA.findall(txt))
                    conexoes.update(m.group(1) for m in RE_REF_PROJ.finditer(txt))
            except Exception:
                pass

    idade_dias = round((time.time() - max_mtime) / 86400.0, 1) if max_mtime > 0 else 999.0
    if arqs == 0:
        status = "vazio"
    elif idade_dias <= 7:
        status = "ativo"
    elif idade_dias <= 21:
        status = "estavel"
    else:
        status = "sem-atividade"

    top_exts = ", ".join(k for k, _ in sorted(exts.items(), key=lambda kv: kv[1], reverse=True)[:3])
    return {
        "arquivos": arqs,
        "tech": top_exts or "—",
        "portas": sorted(portas)[:5],
        "conexoes": sorted(conexoes)[:6],
        "tem_teste": tem_teste,
        "idade_dias": idade_dias,
        "status": status,
        "principais": principais,
    }


def gerar_arvore(raiz: Path) -> dict:
    """Gera .fenix/ARVORE.md — árvore genealógica viva de todas as frentes/sub-frentes do projeto (compatível com Obsidian)."""
    nome = raiz.name
    ramos = []
    # 1) Subpastas de 1º nível (e 2º nível dentro de ferramentas/ ou app/ ou resources/app-src/)
    alvos: list[tuple[str, Path]] = []
    for d in sorted(raiz.iterdir()):
        if not d.is_dir() or d.name in IGNORAR_DIRS or d.name.startswith("."):
            continue
        if d.name.lower() in {"ferramentas", "servidor", "src", "tools"}:
            subs = [s for s in sorted(d.iterdir()) if s.is_dir() and s.name not in IGNORAR_DIRS and not s.name.startswith(".")]
            if subs:
                for s in subs:
                    alvos.append((f"{d.name}/{s.name}", s))
            else:
                alvos.append((d.name, d))
        elif d.name == "resources" and (d / "app-src").is_dir():
            for s in sorted((d / "app-src").iterdir()):
                if s.is_dir() and s.name not in IGNORAR_DIRS and not s.name.startswith("."):
                    alvos.append((f"app-src/{s.name}", s))
        else:
            alvos.append((d.name, d))

    todas_conexoes: set[str] = set()
    todas_portas: set[str] = set()
    for rotulo, p_ramo in alvos:
        info = _analisar_ramo(p_ramo)
        if info["arquivos"] == 0:
            continue
        # Remove autorreferência
        info["conexoes"] = [c for c in info["conexoes"] if c.lower() != nome.lower()]
        todas_conexoes.update(info["conexoes"])
        todas_portas.update(info["portas"])
        ramos.append({"ramo": rotulo, **info})

    # Memórias existentes no projeto
    mem_dir = raiz / ".fenix" / "memoria"
    areas_mem = sorted(a.stem for a in mem_dir.rglob("*.md") if a.name.lower() != "indice.md" and "historico-estado" not in a.name.lower()) if mem_dir.is_dir() else []

    # Git remoto e último commit
    _, rem, _ = _git(raiz, "remote", "get-url", "origin")
    _, ult_c, _ = _git(raiz, "log", "-1", "--format=%cs · %s")
    rem_limpo = rem.strip().replace("https://github.com/", "").replace(".git", "") if rem.strip() else "só local / sem git"

    agora = datetime.now().strftime("%d/%m/%Y %H:%M")
    linhas = [
        f"# Árvore Genealógica de Frentes — {nome}",
        f"> Generated automatically on **{agora}** by `Active AI Memory v3.0` (Obsidian-compatible and indexed in SQLite FTS5).",
        f"> **GitHub:** `{rem_limpo}` · **Último commit:** `{ult_c.strip()[:90] if ult_c.strip() else '—'}`",
        "",
        "## Resumo do Projeto",
        f"- **Sub-frentes mapeadas:** {len(ramos)} · **Áreas de memória:** {', '.join(f'`{a}`' for a in areas_mem) or 'nenhuma'}",
        f"- **Portas locais citadas no código:** {', '.join(f'`:{p}`' for p in sorted(todas_portas)) or 'nenhuma'}",
        f"- **Conexões com outros projetos Fênix:** {', '.join(f'[[{c}]]' for c in sorted(todas_conexoes)) or 'independente'}",
        "",
        "## Ramos e Sub-frentes (do código real)",
        "| Sub-frente | Status | Arqs | Tech | Portas | Testes | Conexões | Arquivos-chave |",
        "|---|---|---:|---|---|---:|---|---|",
    ]
    ico = {"ativo": "🟢 ativo", "estavel": "🟡 estável", "sem-atividade": "⚪ parado (>21d)"}
    for rm in ramos:
        st_txt = ico.get(rm["status"], rm["status"])
        pts = ", ".join(rm["portas"]) or "—"
        cxs = ", ".join(f"[[{c}]]" for c in rm["conexoes"][:3]) or "—"
        tst = "✅" if rm["tem_teste"] else "—"
        princ = ", ".join(rm["principais"][:3]) or "—"
        linhas.append(f"| `{rm['ramo']}` | {st_txt} | {rm['arquivos']} | {rm['tech']} | {pts} | {tst} | {cxs} | {princ} |")

    # Alertas automáticos de sinergia/saúde
    sem_teste = [rm["ramo"] for rm in ramos if not rm["tem_teste"] and rm["arquivos"] >= 5]
    parados = [rm["ramo"] for rm in ramos if rm["status"] == "sem-atividade"]
    linhas.extend(["", "## Alertas de Saúde e Sinergia"])
    if sem_teste:
        linhas.append(f"- **Ramos com ≥ 5 arquivos sem teste detectado:** {', '.join(f'`{x}`' for x in sem_teste[:8])}")
    if parados:
        linhas.append(f"- **Ramos sem alteração há >21 dias (conferir se defasou):** {', '.join(f'`{x}`' for x in parados[:8])}")
    if not sem_teste and not parados:
        linhas.append("- Nenhum alerta crítico de estrutura detectado.")

    # Mini diagrama Mermaid para visualização imediata no Obsidian / GitHub
    if ramos:
        linhas.extend(["", "## Mapa Visual (Mermaid)", "```mermaid", "flowchart LR"])
        pid = re.sub(r"[^a-zA-Z0-9]", "_", nome)
        linhas.append(f'  {pid}["{nome}"]')
        for idx, rm in enumerate(ramos[:18], start=1):
            nid = f"R{idx}"
            lbl = rm["ramo"].replace('"', "'")
            linhas.append(f'  {pid} --> {nid}["{lbl} ({rm["arquivos"]})"]')
        for idx, cx in enumerate(sorted(todas_conexoes)[:8], start=1):
            cid = f"C{idx}"
            linhas.append(f'  {pid} -.-> {cid}(("{cx}"))')
        linhas.append("```")

    dest = raiz / ".fenix" / "ARVORE.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    _abrir_db(raiz, forcar=True).close()
    return {
        "ok": True,
        "projeto": nome,
        "arquivo": str(dest),
        "sub_frentes": len(ramos),
        "portas": sorted(todas_portas),
        "conexoes": sorted(todas_conexoes),
    }


def gerar_arvore_ecossistema(pastas: list[Path], destino_md: Path) -> dict:
    """Gera a árvore genealógica consolidada de TODOS os projetos do ecossistema (compatível com Obsidian e GitHub)."""
    resumos = []
    arestas = []
    for p in pastas:
        if not p.is_dir():
            continue
        r = gerar_arvore(p)
        resumos.append(r)
        for cx in r.get("conexoes") or []:
            arestas.append((r["projeto"], cx))

    agora = datetime.now().strftime("%d/%m/%Y %H:%M")
    linhas = [
        "# Árvore Genealógica do Ecossistema Fênix Nexa",
        f"> Gerada automaticamente em **{agora}** a partir do código real de **{len(resumos)} projetos**.",
        "> Abra este arquivo no **Obsidian** ou **GitHub** para navegar por toda a árvore de projetos, sub-frentes, portas e conexões.",
        "",
        "## Todos os Projetos Mapeados",
        "| Projeto | Sub-frentes | Portas | Conecta com | Árvore detalhada |",
        "|---|---:|---|---|---|",
    ]
    for r in resumos:
        pts = ", ".join(f"`:{x}`" for x in r["portas"]) or "—"
        cxs = ", ".join(f"[[{x}]]" for x in r["conexoes"][:5]) or "—"
        linhas.append(f"| **{r['projeto']}** | {r['sub_frentes']} | {pts} | {cxs} | `{r['arquivo']}` |")

    linhas.extend(["", "## Grafo de Conexões do Ecossistema", "```mermaid", "flowchart TD"])
    nos_vistos = set()
    def nid(s: str) -> str:
        return "N_" + re.sub(r"[^a-zA-Z0-9]", "_", s)
    for r in resumos:
        n = nid(r["projeto"])
        if n not in nos_vistos:
            nos_vistos.add(n)
            linhas.append(f'  {n}["{r["projeto"]} ({r["sub_frentes"]} frentes)"]')
    arestas_unicas = sorted(set(arestas))
    for a, b in arestas_unicas:
        na, nb = nid(a), nid(b)
        if nb not in nos_vistos:
            nos_vistos.add(nb)
            linhas.append(f'  {nb}["{b}"]')
        linhas.append(f"  {na} --> {nb}")
    linhas.append("```")

    destino_md.parent.mkdir(parents=True, exist_ok=True)
    destino_md.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return {"ok": True, "projetos": len(resumos), "conexoes": len(arestas_unicas), "destino": str(destino_md)}


def _capture_event_from_stdin(raiz: Path) -> None:
    try:
        raw = sys.stdin.read()
        ev = json.loads(raw) if raw.strip() else {}
    except Exception:
        return
    try:
        import autoaprendizado as _AA
        r = _AA.capturar_pos_ferramenta(raiz, ev)
        if r.get("acao") == "licao_capturada":
            _abrir_db(raiz, forcar=True).close()
    except Exception:
        pass


def hook_post_claude(raiz: Path) -> int:
    """Claude Code PostToolUse AND PostToolUseFailure hook: automatic error -> fix capture.
    Note: Claude Code does NOT fire PostToolUse when a tool fails (e.g. Bash exiting non-zero);
    the failure only arrives in PostToolUseFailure, so both events point to this handler."""
    _capture_event_from_stdin(raiz)
    return 0


def hook_post_antigravity(raiz: Path) -> int:
    """Antigravity PostToolUse hook (.agents/hooks.json): same capture; replies {}."""
    _capture_event_from_stdin(raiz)
    sys.stdout.write("{}")
    return 0


def hook_stop_claude(raiz: Path) -> int:
    """Hook Stop do Claude Code: registra sessão e roda consolidação periódica (24h)."""
    try:
        sys.stdin.read()
    except Exception:
        pass
    try:
        registrar_sessao(raiz)
    except Exception:
        pass
    try:
        import autoaprendizado as _AA
        if _AA.consolidar_se_preciso(raiz):
            _abrir_db(raiz, forcar=True).close()
    except Exception:
        pass
    return 0


def hook_stop_antigravity(raiz: Path) -> int:
    """Hook Stop do Antigravity: registra sessão, consolida (24h) e reindexa memória (retorna {})."""
    try:
        sys.stdin.read()
    except Exception:
        pass
    try:
        registrar_sessao(raiz)
    except Exception:
        pass
    try:
        import autoaprendizado as _AA
        if _AA.consolidar_se_preciso(raiz):
            _abrir_db(raiz, forcar=True).close()
    except Exception:
        pass
    sys.stdout.write("{}")
    return 0


def _caminho_ignorado(raiz: Path) -> bool:
    raw = os.environ.get("ACTIVE_MEMORY_IGNORE", "")
    s = str(raiz).lower()
    return any(p.strip().lower() in s for p in re.split(r"[,;]", raw) if p.strip())


MATCHER_POST_CLAUDE = "Bash|PowerShell|Edit|Write|MultiEdit|NotebookEdit"
MATCHER_POST_ANTIGRAVITY = "run_command|write_to_file|replace_file_content|multi_replace_file_content"


def instalar_hooks(raiz: Path) -> dict:
    """Instala/atualiza os hooks nativos do Claude Code (.claude/settings.json) e do Antigravity (.agents/hooks.json)."""
    if _caminho_ignorado(raiz):
        return {"ok": False, "erro": "Recusado: diretório bloqueado por ACTIVE_MEMORY_IGNORE."}
    py_tool = (raiz / "ferramentas" / "memoria-ativa" / "memoria_ativa.py").resolve()
    if not py_tool.is_file():
        py_tool = Path(__file__).resolve()

    # 1) Claude Code: .claude/settings.json (PreToolUse + Stop)
    c_dir = raiz / ".claude"
    c_dir.mkdir(parents=True, exist_ok=True)
    c_file = c_dir / "settings.json"
    c_data = {}
    if c_file.exists():
        try:
            c_data = json.loads(c_file.read_text(encoding="utf-8-sig"))
        except Exception:
            c_data = {}
    hooks = c_data.setdefault("hooks", {})
    pre = hooks.setdefault("PreToolUse", [])
    cmd_claude = f'python "{py_tool}" --raiz "{raiz}" hook-claude'
    ja = any(
        isinstance(it, dict) and it.get("matcher") == "Edit|Write|MultiEdit"
        and any("memoria_ativa.py" in str(h.get("command", "")) for h in (it.get("hooks") or []))
        for it in pre
    )
    if not ja:
        pre.append({
            "matcher": "Edit|Write|MultiEdit",
            "hooks": [{"type": "command", "command": cmd_claude, "timeout": 5}],
        })
    # Error -> fix capture: success arrives in PostToolUse; failure (Bash exit != 0, etc.) ONLY in PostToolUseFailure.
    cmd_post_c = f'python "{py_tool}" --raiz "{raiz}" hook-post-claude'
    for post_event in ("PostToolUse", "PostToolUseFailure"):
        entries = hooks.setdefault(post_event, [])
        ours = [
            it for it in entries
            if isinstance(it, dict) and any("hook-post-claude" in str(h.get("command", "")) for h in (it.get("hooks") or []))
        ]
        if ours:
            for it in ours:
                it["matcher"] = MATCHER_POST_CLAUDE
        else:
            entries.append({
                "matcher": MATCHER_POST_CLAUDE,
                "hooks": [{"type": "command", "command": cmd_post_c, "timeout": 5}],
            })
    stop_c = hooks.setdefault("Stop", [])
    cmd_stop_c = f'python "{py_tool}" --raiz "{raiz}" hook-stop-claude'
    ja_stop = any(
        isinstance(it, dict) and any("hook-stop-claude" in str(h.get("command", "")) for h in (it.get("hooks") or []))
        for it in stop_c
    )
    if not ja_stop:
        stop_c.append({"hooks": [{"type": "command", "command": cmd_stop_c, "timeout": 8}]})
    c_file.write_text(json.dumps(c_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2) Antigravity: .agents/hooks.json (PreInvocation + Stop)
    a_dir = raiz / ".agents"
    a_dir.mkdir(parents=True, exist_ok=True)
    a_file = a_dir / "hooks.json"
    a_data = {}
    if a_file.exists():
        try:
            a_data = json.loads(a_file.read_text(encoding="utf-8-sig"))
        except Exception:
            a_data = {}
    cmd_agy = f'python "{py_tool}" --raiz "{raiz}" hook-antigravity'
    cmd_stop_a = f'python "{py_tool}" --raiz "{raiz}" hook-stop-antigravity'
    cmd_post_a = f'python "{py_tool}" --raiz "{raiz}" hook-post-antigravity'
    a_data["fenix-memoria-ativa"] = {
        "PreInvocation": [{"type": "command", "command": cmd_agy, "timeout": 5}],
        # Antigravity: PostToolUse takes a matcher + nested hooks; a failure comes in the "error" field.
        "PostToolUse": [{
            "matcher": MATCHER_POST_ANTIGRAVITY,
            "hooks": [{"type": "command", "command": cmd_post_a, "timeout": 5}],
        }],
        "Stop": [{"type": "command", "command": cmd_stop_a, "timeout": 8}],
    }
    a_file.write_text(json.dumps(a_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"ok": True, "claude": str(c_file), "antigravity": str(a_file)}


def main() -> int:
    _stdio_utf8()
    ap = argparse.ArgumentParser(description="Fênix Memória Ativa (SQLite FTS5 + Hooks Claude & Antigravity)")
    ap.add_argument("--raiz", default="", help="Raiz do projeto (onde fica .fenix/)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_idx = sub.add_parser("indexar")
    p_idx.add_argument("--forcar", action="store_true")

    p_bus = sub.add_parser("buscar")
    p_bus.add_argument("--q", required=True)
    p_bus.add_argument("--top", type=int, default=5)
    p_bus.add_argument("--com-historico", action="store_true")

    p_ae = sub.add_parser("antes-editar")
    p_ae.add_argument("--arquivo", required=True)
    p_ae.add_argument("--top", type=int, default=5)

    sub.add_parser("hook-claude")
    sub.add_parser("hook-post-claude")
    sub.add_parser("hook-antigravity")
    sub.add_parser("hook-post-antigravity")
    sub.add_parser("hook-stop-claude")
    sub.add_parser("hook-stop-antigravity")
    sub.add_parser("instalar-hooks")
    sub.add_parser("registrar-sessao")
    sub.add_parser("gerar-arvore")
    p_apr = sub.add_parser("aprender")
    p_apr.add_argument("--texto", required=True)
    p_apr.add_argument("--tipo", default="bug")
    p_apr.add_argument("--arquivo", default="")
    p_apr.add_argument("--tags", default="")
    p_cons = sub.add_parser("consolidar")
    p_cons.add_argument("--dias", type=int, default=30)
    sub.add_parser("status-aprendizado")
    p_eco = sub.add_parser("arvore-ecossistema")
    p_eco.add_argument("--saida", required=True)
    p_eco.add_argument("projetos", nargs="+")
    p_cp = sub.add_parser("checkpoint-git")
    p_cp.add_argument("--push", action="store_true")
    p_cp.add_argument("--msg", default="")

    args = ap.parse_args()
    raiz = _achar_raiz(Path(args.raiz) if args.raiz else None)

    if args.cmd == "indexar":
        t0 = time.perf_counter()
        con = _abrir_db(raiz, forcar=args.forcar)
        m = dict(con.execute("SELECT k, v FROM meta").fetchall())
        con.close()
        print(json.dumps({"ok": True, "raiz": str(raiz), "ms": round((time.perf_counter() - t0) * 1000, 1), **m}, ensure_ascii=False))
        return 0
    if args.cmd == "buscar":
        print(json.dumps(buscar(raiz, args.q, top=args.top, com_historico=args.com_historico), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "antes-editar":
        print(json.dumps(antes_editar(raiz, args.arquivo, top=args.top), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "hook-claude":
        return hook_claude(raiz)
    if args.cmd == "hook-post-claude":
        return hook_post_claude(raiz)
    if args.cmd == "hook-antigravity":
        return hook_antigravity(raiz)
    if args.cmd == "hook-post-antigravity":
        return hook_post_antigravity(raiz)
    if args.cmd == "aprender":
        import autoaprendizado as _AA
        tags = [t.strip() for t in str(args.tags or "").split(",") if t.strip()]
        r = _AA.aprender(raiz, args.texto, tipo=args.tipo, arquivo=args.arquivo, tags=tags, origem="cli")
        if r.get("ok"):
            _abrir_db(raiz, forcar=True).close()
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0 if r.get("ok") else 1
    if args.cmd == "consolidar":
        import autoaprendizado as _AA
        r = _AA.consolidar(raiz, dias_esquecer=args.dias)
        _abrir_db(raiz, forcar=True).close()
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "status-aprendizado":
        import autoaprendizado as _AA
        print(json.dumps(_AA.status_aprendizado(raiz), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "hook-stop-claude":
        return hook_stop_claude(raiz)
    if args.cmd == "hook-stop-antigravity":
        return hook_stop_antigravity(raiz)
    if args.cmd == "instalar-hooks":
        r = instalar_hooks(raiz)
        print(json.dumps(r, ensure_ascii=False))
        return 0 if r.get("ok") else 1
    if args.cmd == "registrar-sessao":
        print(json.dumps(registrar_sessao(raiz), ensure_ascii=False))
        return 0
    if args.cmd == "gerar-arvore":
        print(json.dumps(gerar_arvore(raiz), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "arvore-ecossistema":
        r = gerar_arvore_ecossistema([Path(p) for p in args.projetos], Path(args.saida))
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "checkpoint-git":
        r = checkpoint_git(raiz, push=args.push, msg=args.msg)
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0 if r.get("ok") else 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

