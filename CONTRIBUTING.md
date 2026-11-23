# Contribuindo com o Active AI Memory

Obrigado por querer ajudar a evoluir este projeto!

## Princípios do Projeto
1. **Zero dependências externas obrigatórias:** o núcleo (`memoria_ativa.py`, `autoaprendizado.py`, `mcp_memoria.py`) usa **100% Python 3 stdlib** (SQLite FTS5 + JSON-RPC stdio).
2. **Markdown como fonte única da verdade:** o banco SQLite é sempre um índice derivado descartável em `.fenix/.cache/`.
3. **Esquecimento não-destrutivo:** memórias antigas nunca são deletadas cegamente — são movidas para `_arquivo/`.
4. **Privacidade em primeiro lugar:** nunca commitar segredos, caminhos absolutos pessoais ou dados sensíveis.

## Como rodar os testes localmente
```bash
python -m unittest discover -s testes -v
python benchmark.py
```

## Ideias abertas para PRs
- Suporte opcional a embeddings locais (ex.: Ollama) mantendo o modo Zero-LLM como padrão.
- Adaptadores de hooks para outros agentes (Cursor, Windsurf, Cline, Roo Code).
- Tradução/internacionalização da CLI e documentação (`EN` / `PT-BR`).
- Melhorias no algoritmo de deduplicação e promoção para `SKILL.md`.

## Fluxo de Pull Request
1. Faça um fork e crie uma branch (`feat/minha-melhoria` ou `fix/meu-ajuste`).
2. Adicione testes unitários em `testes/test_memoria_ativa.py`.
3. Garanta que `python -m unittest discover -s testes -v` passa 100%.
4. Abra o PR descrevendo claramente o problema e a medição de impacto.
