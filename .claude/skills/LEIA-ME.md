# Skills do Fênix Nexa (cópias fixas, revisadas antes de empacotar)

| Skill | Origem | Versão | Licença |
|---|---|---|---|
| test-driven-development, systematic-debugging, verification-before-completion, requesting-code-review, receiving-code-review, brainstorming (só os textos) | github.com/obra/superpowers | tag v7.0.1, commit 2ce8aa1 (mesma da suíte) | MIT |
| plano-e-equipe | Adaptada (reescrita em português, ligada aos especialistas do Fênix) de `writing-plans`, `subagent-driven-development`, `dispatching-parallel-agents` e `executing-plans` de github.com/obra/superpowers — só o método, sem os scripts | 2.3.0 (27/11/2026) | MIT, Copyright (c) 2025 Jesse Vincent (ver `LICENSE-superpowers.txt`) |
| despejo | Fênix Nexa (27/11/2026; texto próprio): triagem da mensagem com vários assuntos → itens D-… no TAREFAS.md de cada projeto → execução pela `plano-e-equipe` | 2.3.0 | uso interno |
| seguranca-app, testar-e-quebrar, godot-jogos, monetizacao | Fênix Nexa (base OWASP MASVS e LGPD) | 1.3.0 | uso interno |
| pesquisa-com-fontes, escrever-documentacao, textos-de-marketing, resumo-semanal, analise-de-planilhas | Fênix Nexa (agentes de uso geral) | 2.3.0 | uso interno |
| roteiro-de-video, prompts-de-animacao | Fênix Nexa (Estúdio de Vídeo) | 2.3.0 | uso interno |
| orquestrar-chrome | Fênix Nexa (Orquestrador do Chrome) | 2.3.0 | uso interno |
| auditoria-projeto, design-system-fenix, apps-expo | Fênix Nexa (18/11/2026; texto próprio; a auditoria se inspira na ideia de "modo auditoria" de skills de pragmatismo, sem copiar texto) | 2.3.0 | uso interno |
| sites-estaticos, seguranca-web | Fênix Nexa (modo Site, 16/11/2026; texto próprio; base OWASP Top 10, MDN, WCAG 2.2, LGPD) | 2.3.0 | uso interno |
| revisao-seguranca | Adaptada (reescrita em português) de github.com/anthropics/claude-code-security-review — método, categorias, filtro de falsos positivos, confiança e formato | 2.3.0 (16/11/2026) | MIT, Copyright (c) 2025 Anthropic (ver `revisao-seguranca/LICENSE-claude-code-security-review.txt`) |

Projetos do tipo **site** (`site-estatico`) usam `sites-estaticos` + `seguranca-web` + `revisao-seguranca` (regras do CLAUDE.md do site, trilha do Modo Guiado e time "Desenvolvimento de Sites").
Avaliadas e NÃO trazidas (16/11/2026): Trail of Bits skills (CC BY-SA 4.0: só ideias), SecSkills e awesome-skills-security (conteúdo ofensivo), claude-agentic-framework (sem licença), Snyk Fix (depende de conta Snyk), Snyk Learning Path (repositório não encontrado). Nenhum script de terceiros foi trazido.

Retirados de propósito (igual à suíte): gancho de início de sessão, using-superpowers, worktrees (o Fênix usa git automático num ramo só), os scripts e modelos de prompt das skills de subagentes (o método delas entrou em 27/11/2026, reescrito, como `plano-e-equipe`, a pedido da pessoa), scripts do brainstorming (sobem servidor local), arquivos de teste da própria skill.
