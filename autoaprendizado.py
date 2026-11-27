"""Fênix Memória Ativa v3.0 — Motor de Autoaprendizado, Consolidação e Esquecimento Não-Destrutivo.
Inspirado nos pilares do akitaonrails/ai-memory (Zero-LLM baseline, camadas cognitivas, decay, consolidação)
e NousResearch/hermes-agent (promoção de lições recorrentes para skills), 100% Python stdlib.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path

AUTO_JSON_REL = Path(".fenix") / "memoria" / "auto-licoes.json"
AUTO_MD_REL = Path(".fenix") / "memoria" / "auto-licoes.md"
SKILLS_MD_REL = Path(".fenix") / "memoria" / "sugestoes-skills.md"
ARQUIVO_DIR_REL = Path(".fenix") / "memoria" / "_arquivo"
ERROS_CACHE_REL = Path(".fenix") / ".cache" / "ultimos-erros.json"
CONS_STAMP_REL = Path(".fenix") / ".cache" / "ultima-consolidacao.txt"

MAX_TEXTO = 1800
MEIA_VIDA_DIAS = {"procedural": 99999.0, "semantic": 90.0, "episodic": 14.0, "working": 3.0}
STOPWORDS = {
    "para", "como", "mais", "sobre", "com", "que", "uma", "por", "dos", "das", "nos", "nas",
    "isso", "esse", "esta", "este", "aqui", "onde", "quando", "antes", "depois", "sempre",
    "nunca", "todo", "toda", "todos", "todas", "pode", "fazer", "usar", "pelo", "pela",
    "entre", "ainda", "agora", "arquivo", "arquivos", "codigo", "pasta", "projeto", "erro",
}

# Sanitização anti-segredos (nunca persistir chaves/senhas em lições automáticas)
RE_SEGREDOS = [
    re.compile(r"AIza[0-9A-Za-z\-_]{30,}"),
    re.compile(r"sk-[A-Za-z0-9\-_]{20,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{25,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9\-_.]{20,}", re.I),
    re.compile(r"(?i)(password|passwd|senha|secret|api[_-]?key|token)\s*[:=]\s*['\"]?([^\s'\"`]{8,})"),
]


def _agora() -> datetime:
    return datetime.now()


def _agora_iso() -> str:
    return _agora().isoformat(timespec="seconds")


def _parse_iso(s: str) -> datetime:
    try:
        return datetime.fromisoformat(str(s)[:19])
    except Exception:
        return _agora()


def _norm_tokens(texto: str) -> set[str]:
    s = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode("ascii").lower()
    toks = re.findall(r"[a-z0-9_./-]{3,}", s)
    return {t for t in toks if t not in STOPWORDS}


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    uni = len(a | b)
    return inter / uni if uni else 0.0


def sanitizar_texto(texto: str) -> str:
    t = str(texto or "").strip()
    for rx in RE_SEGREDOS:
        t = rx.sub("[SEGREDO_REMOVIDO]", t)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > MAX_TEXTO:
        t = t[: MAX_TEXTO - 1] + "…"
    return t


def _carregar_estado(raiz: Path) -> dict:
    p = raiz / AUTO_JSON_REL
    if p.is_file():
        try:
            d = json.loads(p.read_text(encoding="utf-8-sig"))
            if isinstance(d, dict) and isinstance(d.get("licoes"), list):
                return d
        except Exception:
            pass
    return {"versao": 3, "atualizado_em": _agora_iso(), "licoes": []}


def _salvar_estado(raiz: Path, estado: dict) -> None:
    estado["atualizado_em"] = _agora_iso()
    p = raiz / AUTO_JSON_REL
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _renderizar_markdown(raiz, estado)


def calcular_retencao(item: dict, ref: datetime | None = None) -> float:
    """Retention score inspirado no akitaonrails/ai-memory: confiança × reforço por uso × decay por camada."""
    ref = ref or _agora()
    camada = str(item.get("camada") or "episodic")
    conf = float(item.get("confianca") or 0.5)
    acessos = int(item.get("acessos") or 0)
    ocorr = int(item.get("ocorrencias") or 1)
    ult = _parse_iso(item.get("ultimo_acesso") or item.get("atualizado_em") or item.get("criado_em") or "")
    dias = max(0.0, (ref - ult).total_seconds() / 86400.0)
    meia_vida = MEIA_VIDA_DIAS.get(camada, 14.0)
    fator_idade = 1.0 if camada == "procedural" else math.exp(-math.log(2.0) * dias / meia_vida)
    reforco = 1.0 + 0.15 * math.log1p(acessos + max(0, ocorr - 1))
    return round(min(1.5, conf * reforco * fator_idade), 4)


def _renderizar_markdown(raiz: Path, estado: dict) -> None:
    ativas = [x for x in estado.get("licoes", []) if not x.get("arquivada")]
    proc = sorted([x for x in ativas if x.get("camada") == "procedural"], key=lambda x: (-int(x.get("ocorrencias", 1)), -float(x.get("confianca", 0))))
    sem = sorted([x for x in ativas if x.get("camada") == "semantic"], key=lambda x: (-float(x.get("confianca", 0)), str(x.get("atualizado_em", ""))), reverse=False)
    epi = sorted([x for x in ativas if x.get("camada") not in ("procedural", "semantic")], key=lambda x: str(x.get("atualizado_em", "")), reverse=True)

    linhas = [
        "# Autoaprendizado do Projeto (Fênix Memória Ativa v3.0)",
        f"> Atualizado em {estado.get('atualizado_em', '')} · Fonte estruturada: `auto-licoes.json` · Lições ativas: {len(ativas)}",
        "> Regras promovidas (`procedural`) nunca expiram; observações (`episodic`) antigas e nunca usadas são arquivadas automaticamente em `_arquivo/`.",
        "",
    ]

    def _bloco(titulo: str, lista: list[dict]) -> None:
        if not lista:
            return
        linhas.append(f"## {titulo}")
        for x in lista:
            arq = f" · `{x['arquivo']}`" if x.get("arquivo") else ""
            tags = f" · #{', #'.join(x['tags'])}" if x.get("tags") else ""
            meta = f"[id:{x['id']} · {x.get('tipo', 'licao')} · ×{x.get('ocorrencias', 1)} · conf:{int(round(float(x.get('confianca', 0.5)) * 100))}%{arq}{tags}]"
            linhas.append(f"- {x['texto']} {meta}")
        linhas.append("")

    _bloco("Regras Promovidas (Procedural — alta confiança)", proc)
    _bloco("Conhecimento Consolidado (Semantic)", sem)
    _bloco("Observações Recentes (Episodic)", epi)

    md_path = raiz / AUTO_MD_REL
    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text("\n".join(linhas).rstrip() + "\n", encoding="utf-8")


def _renderizar_sugestoes_skills(raiz: Path, estado: dict) -> int:
    promovidas = [
        x for x in estado.get("licoes", [])
        if not x.get("arquivada") and x.get("camada") == "procedural" and int(x.get("ocorrencias", 1)) >= 2
    ]
    p = raiz / SKILLS_MD_REL
    if not promovidas:
        return 0
    linhas = [
        "# Sugestões de Evolução de Skills (Auto-promoção)",
        f"> Gerado automaticamente em {_agora_iso()} · Lições confirmadas (≥ 2 ocorrências) prontas para incorporar em `SKILL.md` ou `ESTADO.md`.",
        "",
    ]
    for x in promovidas:
        arq = f" (`{x['arquivo']}`)" if x.get("arquivo") else ""
        tags = f" — tags: {', '.join(x['tags'])}" if x.get("tags") else ""
        linhas.append(f"- **[×{x['ocorrencias']} · {int(round(x['confianca']*100))}%]** {x['texto']}{arq}{tags}")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return len(promovidas)


def aprender(
    raiz: Path,
    texto: str,
    tipo: str = "bug",
    arquivo: str = "",
    tags: list[str] | None = None,
    camada: str = "",
    origem: str = "agente",
) -> dict:
    """Registra uma lição com deduplicação automática, sanitização anti-segredos e auto-promoção."""
    limpo = sanitizar_texto(texto)
    if len(limpo) < 12:
        return {"ok": False, "erro": "Texto muito curto para virar lição (mín. 12 caracteres)."}

    tipo_n = (tipo or "bug").strip().lower()
    if tipo_n not in ("bug", "decisao", "regra", "padrao", "preferencia"):
        tipo_n = "bug"
    camada_n = (camada or "").strip().lower()
    if not camada_n:
        if tipo_n == "regra":
            camada_n = "procedural"
        elif tipo_n in ("decisao", "padrao", "preferencia"):
            camada_n = "semantic"
        else:
            camada_n = "episodic" if origem == "auto-hook" else "semantic"

    arq_n = str(arquivo or "").strip().replace("\\", "/")
    tags_n = sorted({re.sub(r"[^a-z0-9_-]", "", t.lower()) for t in (tags or []) if t and len(t.strip()) >= 2})[:8]

    estado = _carregar_estado(raiz)
    toks_novo = _norm_tokens(limpo)
    melhor_idx = -1
    melhor_sim = 0.0

    for i, it in enumerate(estado["licoes"]):
        if it.get("arquivada"):
            continue
        sim = _jaccard(toks_novo, _norm_tokens(it.get("texto", "")))
        if arq_n and it.get("arquivo") and Path(arq_n).name.lower() == Path(it["arquivo"]).name.lower():
            sim = min(1.0, sim + 0.15)
        if sim > melhor_sim:
            melhor_sim = sim
            melhor_idx = i

    agora = _agora_iso()
    if melhor_idx >= 0 and melhor_sim >= 0.55:
        it = estado["licoes"][melhor_idx]
        it["ocorrencias"] = int(it.get("ocorrencias", 1)) + 1
        it["confianca"] = round(min(0.99, float(it.get("confianca", 0.6)) + 0.15), 2)
        it["atualizado_em"] = agora
        it["ultimo_acesso"] = agora
        if arq_n and not it.get("arquivo"):
            it["arquivo"] = arq_n
        if tags_n:
            it["tags"] = sorted(set(it.get("tags") or []) | set(tags_n))[:8]
        # Auto-promoção para procedural quando confirmada >= 2x ou confiança >= 0.85
        if it["ocorrencias"] >= 2 or it["confianca"] >= 0.85:
            it["camada"] = "procedural"
            it["promovida"] = True
        _salvar_estado(raiz, estado)
        _renderizar_sugestoes_skills(raiz, estado)
        return {"ok": True, "acao": "reforcada", "similaridade": round(melhor_sim, 2), "item": it}

    lid = hashlib.sha1(f"{agora}|{limpo}".encode("utf-8")).hexdigest()[:8]
    conf_ini = 0.85 if camada_n == "procedural" else (0.70 if camada_n == "semantic" else 0.55)
    novo = {
        "id": lid,
        "camada": camada_n,
        "tipo": tipo_n,
        "texto": limpo,
        "arquivo": arq_n,
        "tags": tags_n,
        "origem": origem,
        "ocorrencias": 1,
        "acessos": 0,
        "confianca": conf_ini,
        "promovida": camada_n == "procedural",
        "arquivada": False,
        "criado_em": agora,
        "atualizado_em": agora,
        "ultimo_acesso": agora,
    }
    estado["licoes"].append(novo)
    _salvar_estado(raiz, estado)
    return {"ok": True, "acao": "criada", "item": novo}


def registrar_acesso_por_texto(raiz: Path, trechos: list[str]) -> int:
    """Reforça lições aprendidas que foram realmente retornadas numa busca (uso fortalece a memória)."""
    p = raiz / AUTO_JSON_REL
    if not p.is_file() or not trechos:
        return 0
    estado = _carregar_estado(raiz)
    junto = "\n".join(trechos)
    ids = set(re.findall(r"\[id:([a-f0-9]{8})\b", junto))
    if not ids:
        return 0
    mudou = 0
    agora = _agora_iso()
    for it in estado["licoes"]:
        if it.get("id") in ids and not it.get("arquivada"):
            it["acessos"] = int(it.get("acessos", 0)) + 1
            it["ultimo_acesso"] = agora
            if it["acessos"] >= 3 and it.get("camada") == "episodic":
                it["camada"] = "semantic"
                it["confianca"] = round(min(0.95, float(it.get("confianca", 0.55)) + 0.1), 2)
            mudou += 1
    if mudou:
        _salvar_estado(raiz, estado)
    return mudou


def consolidar(raiz: Path, dias_esquecer: int = 30, ref: datetime | None = None) -> dict:
    """Loop de consolidação + esquecimento não-destrutivo + auto-promoção de skills."""
    ref = ref or _agora()
    estado = _carregar_estado(raiz)
    licoes = estado.get("licoes", [])
    fundidas = 0
    promovidas = 0
    arquivadas: list[dict] = []

    # 1) Deduplicação em lote entre lições ativas
    ativas_idx = [i for i, x in enumerate(licoes) if not x.get("arquivada")]
    removidos: set[int] = set()
    for pos_a, ia in enumerate(ativas_idx):
        if ia in removidos:
            continue
        ta = _norm_tokens(licoes[ia].get("texto", ""))
        for ib in ativas_idx[pos_a + 1:]:
            if ib in removidos:
                continue
            sim = _jaccard(ta, _norm_tokens(licoes[ib].get("texto", "")))
            if sim >= 0.62:
                licoes[ia]["ocorrencias"] = int(licoes[ia].get("ocorrencias", 1)) + int(licoes[ib].get("ocorrencias", 1))
                licoes[ia]["acessos"] = int(licoes[ia].get("acessos", 0)) + int(licoes[ib].get("acessos", 0))
                licoes[ia]["confianca"] = round(min(0.99, max(float(licoes[ia].get("confianca", 0.5)), float(licoes[ib].get("confianca", 0.5))) + 0.12), 2)
                licoes[ia]["tags"] = sorted(set(licoes[ia].get("tags") or []) | set(licoes[ib].get("tags") or []))[:8]
                licoes[ia]["atualizado_em"] = ref.isoformat(timespec="seconds")
                removidos.add(ib)
                fundidas += 1

    if removidos:
        estado["licoes"] = [x for i, x in enumerate(licoes) if i not in removidos]
        licoes = estado["licoes"]

    # 2) Promoção + Esquecimento (decay) não-destrutivo
    for it in licoes:
        if it.get("arquivada"):
            continue
        ocorr = int(it.get("ocorrencias", 1))
        acessos = int(it.get("acessos", 0))
        if (ocorr >= 2 or float(it.get("confianca", 0)) >= 0.85) and it.get("camada") != "procedural":
            it["camada"] = "procedural"
            it["promovida"] = True
            promovidas += 1
            continue

        if it.get("camada") in ("episodic", "working"):
            ult = _parse_iso(it.get("ultimo_acesso") or it.get("atualizado_em") or it.get("criado_em") or "")
            idade_dias = (ref - ult).total_seconds() / 86400.0
            ret = calcular_retencao(it, ref=ref)
            if idade_dias >= dias_esquecer and ocorr <= 1 and acessos == 0 and ret < 0.35:
                it["arquivada"] = True
                it["arquivada_em"] = ref.isoformat(timespec="seconds")
                arquivadas.append(it)

    # 3) Grava as esquecidas em _arquivo/ (não-destrutivo!)
    arq_md = ""
    if arquivadas:
        dir_arq = raiz / ARQUIVO_DIR_REL
        dir_arq.mkdir(parents=True, exist_ok=True)
        destino = dir_arq / f"esquecidas-{ref.strftime('%Y-%m')}.md"
        cab = f"# Memórias Arquivadas por Decay ({ref.strftime('%Y-%m')})\n\n" if not destino.exists() else ""
        novas_linhas = [
            f"- [{x['id']} · {x.get('criado_em', '')[:10]} · {x.get('tipo', 'licao')}] {x['texto']}"
            for x in arquivadas
        ]
        with destino.open("a", encoding="utf-8") as f:
            if cab:
                f.write(cab)
            f.write("\n".join(novas_linhas) + "\n")
        arq_md = str(destino)

    _salvar_estado(raiz, estado)
    qtd_skills = _renderizar_sugestoes_skills(raiz, estado)

    stamp = raiz / CONS_STAMP_REL
    stamp.parent.mkdir(parents=True, exist_ok=True)
    stamp.write_text(ref.isoformat(timespec="seconds"), encoding="utf-8")

    ativas = [x for x in estado["licoes"] if not x.get("arquivada")]
    return {
        "ok": True,
        "ativas": len(ativas),
        "procedural": sum(1 for x in ativas if x.get("camada") == "procedural"),
        "semantic": sum(1 for x in ativas if x.get("camada") == "semantic"),
        "episodic": sum(1 for x in ativas if x.get("camada") == "episodic"),
        "fundidas": fundidas,
        "promovidas_agora": promovidas,
        "arquivadas_agora": len(arquivadas),
        "sugestoes_skills": qtd_skills,
        "arquivo_decay": arq_md,
    }


def consolidar_se_preciso(raiz: Path, intervalo_horas: int = 24) -> dict | None:
    """Roda consolidação silenciosa no Stop apenas se passaram >= intervalo_horas."""
    if not (raiz / AUTO_JSON_REL).is_file():
        return None
    stamp = raiz / CONS_STAMP_REL
    if stamp.is_file():
        try:
            ult = _parse_iso(stamp.read_text(encoding="utf-8").strip())
            if _agora() - ult < timedelta(hours=intervalo_horas):
                return None
        except Exception:
            pass
    return consolidar(raiz)


EDIT_TOOLS = {
    "edit", "write", "multiedit", "notebookedit",  # Claude Code
    "write_to_file", "replace_file_content", "multi_replace_file_content",  # Antigravity
}
RE_OUTPUT_WITH_ERROR = re.compile(
    r"(^\s*exit code [1-9]|Traceback|SyntaxError|ParseError|CommandNotFoundException|exit (?:code|status) [1-9]|ENOENT|ERR!)",
    re.I,
)


def _summarize_error(text: str) -> str:
    """Short error summary: first line ('Exit code N') + last useful line (the actual message)."""
    lines = [ln.strip() for ln in str(text or "").splitlines() if ln.strip()]
    if not lines:
        return "execution failed"
    first, last = lines[0], lines[-1]
    summary = first if first == last else f"{first} · {last}"
    return sanitizar_texto(summary)[:220]


def normalizar_evento_ferramenta(evento: dict) -> dict:
    """Normalize a hook payload (Claude Code or Antigravity) into one shape.

    Claude Code (https://code.claude.com/docs/en/hooks):
      - PostToolUse: tool_name, tool_input, tool_response (dict on success; error text if the call failed).
      - PostToolUseFailure: tool_name, tool_input, error ("Exit code N\\n<output>"), is_interrupt.
        A Bash/PowerShell command exiting non-zero arrives HERE, not in PostToolUse.
    Antigravity (.agents/hooks.json, PostToolUse): toolCall {name, args}, error ("exit status 1") when it failed.
    """
    tc = evento.get("toolCall") if isinstance(evento.get("toolCall"), dict) else None
    if tc is not None:  # Antigravity
        tool = str(tc.get("name") or "").strip()
        args = tc.get("args") if isinstance(tc.get("args"), dict) else {}
        target = str(args.get("TargetFile") or args.get("CommandLine") or args.get("AbsolutePath") or "")
        err = str(evento.get("error") or "").strip()
        return {"tool": tool, "alvo": target, "falhou": bool(err), "erro": err, "interrompido": False}

    tool = str(evento.get("tool_name") or evento.get("tool") or "").strip()
    t_in = evento.get("tool_input") if isinstance(evento.get("tool_input"), dict) else {}
    target = str(t_in.get("file_path") or t_in.get("notebook_path") or t_in.get("path") or t_in.get("command") or "")
    event_name = str(evento.get("hook_event_name") or "")
    top_error = evento.get("error")
    interrupted = bool(evento.get("is_interrupt"))

    if event_name == "PostToolUseFailure" or (isinstance(top_error, str) and top_error.strip()):
        err = str(top_error or "execution failed")
        return {"tool": tool, "alvo": target, "falhou": True, "erro": err, "interrompido": interrupted}

    t_out = evento.get("tool_response")
    if t_out is None:
        t_out = evento.get("tool_output") or evento.get("output") or ""
    if isinstance(t_out, dict):
        if t_out.get("interrupted"):
            interrupted = True
        failed = bool(t_out.get("is_error") or t_out.get("error") or (t_out.get("exit_code") not in (None, 0)))
        err = str(t_out.get("error") or t_out.get("stderr") or json.dumps(t_out, ensure_ascii=False)) if failed else ""
    else:
        out_txt = str(t_out)
        failed = bool(evento.get("is_error") or RE_OUTPUT_WITH_ERROR.search(out_txt))
        err = out_txt if failed else ""
    return {"tool": tool, "alvo": target, "falhou": failed, "erro": err, "interrompido": interrupted}


def capturar_pos_ferramenta(raiz: Path, evento: dict) -> dict:
    """Automatic error -> fix capture (fire-and-forget, zero LLM).

    Flow: (1) a failure (PostToolUseFailure, or PostToolUse carrying an error) is stored in
    .fenix/.cache/ultimos-erros.json; (2) successful edits right after it are attached to the pending
    errors; (3) when the SAME tool/target succeeds, a lesson is written to .fenix/memoria/auto-licoes.json.
    """
    ev = normalizar_evento_ferramenta(evento if isinstance(evento, dict) else {})
    if ev["interrompido"]:
        return {"ok": True, "acao": "ignorado_interrupcao"}
    tool, target = ev["tool"], ev["alvo"]
    if not tool:
        return {"ok": True, "acao": "ignorado"}
    short = Path(target).name if ("/" in target or "\\" in target) and not target.startswith(("python", "node", "git", "powershell", "npm", "npx")) else target[:80]
    key = f"{tool.lower()}::{short.lower()}"

    cache_p = raiz / ERROS_CACHE_REL
    cache_p.parent.mkdir(parents=True, exist_ok=True)
    buf: list[dict] = []
    if cache_p.is_file():
        try:
            buf = json.loads(cache_p.read_text(encoding="utf-8"))
            if not isinstance(buf, list):
                buf = []
        except Exception:
            buf = []

    now = _agora()
    # Drop errors older than 15 minutes
    buf = [b for b in buf if isinstance(b, dict) and (now - _parse_iso(b.get("ts", ""))).total_seconds() <= 900]

    if ev["falhou"]:
        buf.append({
            "chave": key, "tool": tool, "alvo": sanitizar_texto(short)[:120],
            "erro": _summarize_error(ev["erro"]), "edicoes": [], "ts": _agora_iso(),
        })
        cache_p.write_text(json.dumps(buf[-8:], ensure_ascii=False, indent=2), encoding="utf-8")
        return {"ok": True, "acao": "erro_registrado"}

    # Success: look for a recent error on the same tool/target
    found = None
    rest = []
    for b in buf:
        if found is None and (b.get("chave") == key or (b.get("tool") == tool and b.get("alvo") and b.get("alvo") in target)):
            found = b
        else:
            rest.append(b)

    if not found:
        # A successful edit while an error is pending: remember it as the likely fix
        if tool.lower() in EDIT_TOOLS and buf and short:
            f = sanitizar_texto(short)[:120]
            for b in buf:
                edits = b.setdefault("edicoes", [])
                if f not in edits:
                    edits.append(f)
                    del edits[:-5]
            cache_p.write_text(json.dumps(buf[-8:], ensure_ascii=False, indent=2), encoding="utf-8")
            return {"ok": True, "acao": "edicao_registrada"}
        return {"ok": True, "acao": "ignorado"}

    cache_p.write_text(json.dumps(rest[-8:], ensure_ascii=False, indent=2), encoding="utf-8")
    fix = sanitizar_texto(target[:180])
    edits = [e for e in (found.get("edicoes") or []) if e]
    if edits:
        lesson = f"Auto-capture ({tool}): '{fix}' failed with '{found['erro']}' and passed after editing {', '.join(edits)}"
        file_ref = edits[-1] if "." in edits[-1] and " " not in edits[-1] else ""
    else:
        lesson = f"Auto-capture ({tool}): failure '{found['erro']}' fixed after adjusting '{fix}'"
        file_ref = short if "." in short and " " not in short else ""
    res = aprender(raiz, lesson, tipo="bug", arquivo=file_ref, tags=[tool.lower(), "auto-capture"], camada="episodic", origem="auto-hook")
    return {"ok": True, "acao": "licao_capturada", "resultado": res}


def status_aprendizado(raiz: Path) -> dict:
    estado = _carregar_estado(raiz)
    ativas = [x for x in estado.get("licoes", []) if not x.get("arquivada")]
    arqs = [x for x in estado.get("licoes", []) if x.get("arquivada")]
    return {
        "ok": True,
        "total_ativas": len(ativas),
        "procedural": sum(1 for x in ativas if x.get("camada") == "procedural"),
        "semantic": sum(1 for x in ativas if x.get("camada") == "semantic"),
        "episodic": sum(1 for x in ativas if x.get("camada") == "episodic"),
        "arquivadas_decay": len(arqs),
        "top_promovidas": [
            {"id": x["id"], "ocorrencias": x["ocorrencias"], "confianca": x["confianca"], "texto": x["texto"][:140]}
            for x in sorted(ativas, key=lambda i: (-int(i.get("ocorrencias", 1)), -float(i.get("confianca", 0))))[:5]
        ],
    }
