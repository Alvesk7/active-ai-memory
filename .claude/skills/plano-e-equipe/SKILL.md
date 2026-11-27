---
name: plano-e-equipe
description: Use quando um pedido tiver 2 ou mais etapas (ou vier do /despejo como tamanho M ou G) e precisar de especialistas — código, tela, jogo, vídeo, texto de canal, site. Escreve um plano com tarefas pequenas e verificáveis em .fenix/planos/, entrega cada tarefa a UM especialista novo do Fênix, manda um revisor independente conferir, roda em paralelo só o que não divide arquivo e guarda o progresso num diário que sobrevive à compactação. Não use para ajuste de 1 arquivo (faça direto) nem para ideia ainda sem forma (use brainstorming antes).
---

# Plano e equipe de especialistas

> Adaptado em português para o Fênix a partir de `writing-plans`, `subagent-driven-development`,
> `dispatching-parallel-agents` e `executing-plans` de github.com/obra/superpowers (MIT, Copyright (c) 2025 Jesse Vincent;
> ver `LICENSE-superpowers.txt`). Só o método; sem scripts de terceiros.

Você é o **coordenador**. Você não faz o trabalho pesado: planeja, entrega cada tarefa ao especialista certo,
manda conferir e decide. Assim o seu contexto fica limpo para coordenar, e cada especialista trabalha focado,
sem herdar a conversa inteira.

**Princípio:** especialista novo por tarefa + revisão independente por tarefa + revisão final do conjunto = qualidade alta
sem a pessoa precisar acompanhar.

## 1. Escrever o plano (antes de tocar em qualquer arquivo)

Salve em `.fenix/planos/AAAA-MM-DD-<nome>.md` do projeto. Plano que toca **vários projetos** mora no Fênix HUB
(`F:/00_Fenix/FenixApps/FenixApps_2.3.0_programa_completo/Fenix Apps 2.3.0/.fenix/planos/`) e cada tarefa diz em qual
pasta trabalha. Comece assim:

```markdown
# Plano: <nome>
**Objetivo:** <1 frase>   **Origem:** <pedido da pessoa ou item D-... do /despejo>
**Como:** <2-3 frases de abordagem>   **Projeto:** <pasta>   **Dá dinheiro?** <sim/não e como>
## Regras globais (valem para TODAS as tarefas)
- <cópia literal das regras que pesam aqui: ESTADO.md "NÃO FAZER", CLAUDE.md, bíblia do canal, limites de GPU…>
```

Cada tarefa:

```markdown
### T1: <nome>
**Especialista:** <agente>   **Modelo:** <inherit | sonnet — ver seção 3>   **Depende de:** <T… ou nada>
**Arquivos:** criar `...` · mudar `...` · teste/conferência `...`
**Entrega para as próximas:** <nomes exatos, caminhos, formatos que outras tarefas usam>
**Pronto quando:** <prova objetiva: comando de teste e o resultado esperado, foto conferida, arquivo com X>
- [ ] passos de 2 a 5 minutos cada (teste que falha → código mínimo → teste passa → anotar)
```

Tamanho certo: a menor unidade que tem a sua própria prova de pronto e que um revisor poderia recusar sozinha.
Tarefas pequenas do MESMO tipo (o mesmo ajuste em 6 arquivos) viram UMA tarefa.

**Proibido no plano:** "TBD", "depois", "tratar erros", "fazer os testes" sem dizer quais, "igual à T2", nome de
função que nenhuma tarefa cria. Plano vago = especialista chutando.

**Autoconferência do plano (você mesmo):** cada pedido da pessoa tem tarefa? Algum nome muda entre tarefas?
Alguma tarefa contradiz as Regras globais? Corrija no próprio plano.

## 2. O diário (o que salva o trabalho da compactação)

Crie `.fenix/planos/<nome>.progresso.md`; a 1ª linha diz o plano: `# Diário — plano: <arquivo do plano>`.
A memória da conversa NÃO sobrevive à compactação; o diário sim. Ao retomar, confie no diário e no `git log`,
nunca na lembrança: tarefa com `T<N>: pronta` não é refeita.

Linhas do diário (uma por evento):
- `T<N>: entregue a <agente> (modelo <x>)`
- `T<N>: correção <R>/3 (<k> resolvidos, <j> abertos — <resumo>)`
- `T<N>: pronta (<prova: teste X 12/12 | foto conferida | arquivo Y>)`
- `T<N>: menor (adiado): <resumo>`
- `Decisão: <o que decidi> — <por quê> — <quanto custa se eu errei>`

## 3. Quem faz o quê (especialistas do Fênix)

| Tipo de tarefa | Especialista | Revisor independente |
|---|---|---|
| Código do app/ferramenta, refatorar | general-purpose ou o do assunto | revisor-codigo |
| Estrutura, débito técnico | arquiteto-sistemas (só lê; devolve plano) | — |
| Jogo Godot | engenheiro-godot | qa-tester + revisor-codigo |
| Online, Supabase, ranking | arquiteto-multiplayer | revisor-codigo + skill revisao-seguranca |
| Tela, visual, UX | designer-telas / designer-ui-ux | qa-tester (foto conferida) |
| Site estático (página, ferramenta, SEO técnico) | general-purpose com as skills `sites-estaticos` + `seguranca-web` | qa-tester (fotos) + skill `revisao-seguranca`; publicar só com o "pode" |
| Anúncios AdMob/AdSense | especialista-admob | revisor-codigo |
| Vídeo do canal (pauta → publicado) | diretor-video | o próprio diretor-video confere a folha de contato; a pessoa aprova |
| Imagem/sprite/vídeo de IA (Flow, Mídia HUB) | flow-midia | conferência visual (contactSheet / previewStrip) |
| Roteiro, falas, textos de tela | redator-conteudo (só lê e devolve o texto; VOCÊ grava o arquivo) | tradutor-revisor ou diretor-video |
| Título, descrição, loja, SEO | marketing-seo | redator-conteudo |
| Canal novo no YouTube | criador-canais | a pessoa (logada) |
| Marca, identidade | designer-marca | designer-ui-ux |
| Pesquisa com fontes | pesquisador | — (fontes conferidas por você) |
| Planilhas, números | analista-dados | — |
| Documentação | documentador | — |
| Testes, tentar quebrar | qa-tester | — |

**Modelo (regra da pessoa, 27/11/2026 — não rebaixar):**
- Tudo que **cria conteúdo de canal ou de jogo** (vídeo, roteiro, falas, títulos, descrições, prompts de imagem/vídeo,
  arte) e toda **revisão final**: `inherit` (Opus). Qualidade dos canais vem antes de economia.
- Só tarefa **mecânica** (o código inteiro já está no plano; mesma troca em vários arquivos; formatar; mover) pode ir em
  `sonnet`. Na dúvida, `inherit`.
- Passe o modelo SEMPRE explícito ao chamar o especialista.

**No Antigravity:** o NEON é o coordenador; o Hydrogen pega só as tarefas mecânicas. Os especialistas são os subagentes
do plugin do Fênix. Nunca automatize o chat do Antigravity (termos do Google).

## 4. Entregar uma tarefa (o briefing)

O especialista NÃO herda a conversa. O briefing leva SÓ:
1. uma linha de onde a tarefa se encaixa no projeto;
2. o texto da tarefa (copie a seção `### T<N>` do plano, inteira) e as Regras globais;
3. o que tarefas anteriores entregaram (nomes, caminhos) e decisões suas que ele precisa saber;
4. onde gravar o relatório: `.fenix/planos/<nome>.T<N>.relatorio.md`;
5. o contrato de volta: `FEITO | FEITO_COM_DÚVIDAS | PRECISA_DE_CONTEXTO | TRAVADO` + prova (comando e resultado) +
   dúvidas, em no máximo 10 linhas (o detalhe fica no relatório);
6. "Não chame outros agentes nem revisores; a revisão vem de mim."

Nunca cole o histórico de tarefas anteriores no briefing. Arquivos grandes vão por caminho, não colados.

## 5. Paralelo ou em fila

- **Em paralelo** (várias chamadas na MESMA resposta): tarefas que não dividem arquivo nem recurso — projetos
  diferentes, pesquisa + texto + tela de áreas separadas.
- **Em fila:** tarefas que mexem nos mesmos arquivos; qualquer coisa de GPU (**uma tarefa pesada de GPU por vez** —
  Mídia HUB 3050, ComfyUI 8189, Sala); dependências (T3 usa o que T2 cria).
- Ao voltarem: leia cada resumo, veja se dois mexeram no mesmo lugar, rode a bateria de testes inteira.

## 6. Conferir cada tarefa (revisão independente)

- Antes de entregar a tarefa, anote no diário o commit de partida: `T<N>: início <git rev-parse HEAD>` (o git
  automático pode fazer commits no meio; a diferença sempre parte daí, nunca de `HEAD~1`).
- `FEITO`: **você** (o coordenador) grava a diferença em arquivo — `git diff <início> -- <arquivos da tarefa>` mais
  `git diff` do que ainda não tem commit, em `.fenix/planos/<nome>.T<N>.diff` — porque vários revisores só leem (não têm
  terminal). Mande o **revisor** da tabela conferir com 3 caminhos: o texto da tarefa, o relatório e o `.diff`.
  Dois vereditos obrigatórios: **fez o que a tarefa pede?** e **está bem feito?**
- `FEITO_COM_DÚVIDAS`: leia as dúvidas antes; se forem de acerto/escopo, resolva antes da revisão.
- `PRECISA_DE_CONTEXTO`: dê o que falta e entregue de novo.
- `TRAVADO`: mais contexto → modelo mais forte → quebrar a tarefa → corrigir o plano (com `Decisão:` no diário).
  Nunca mande repetir igual.
- Não diga ao revisor o que "não apontar". Não peça para ele rodar de novo testes que o relatório já provou.

**Correções:** até **3 rodadas** por tarefa (o mesmo especialista corrige; o revisor confere SÓ a correção).
Na 3ª sem acordo: você decide cada ponto aberto — o revisor errou (fica, com `Decisão:`), é real mas não trava nada
(adiado, com `Decisão:`), ou é real e trava as próximas (menor mudança que destrava, com `Decisão:`). Nunca descarte em
silêncio. Achados menores vão para o diário como `menor (adiado)` e não abrem rodada.

Não corrija você mesmo no papel de coordenador: correção sem revisão é como os erros entram.

## 7. Quando parar e chamar a pessoa (só estes)

1. algo irreversível ou que apaga dados;
2. segurança (contas, chaves, servidor — `ssh`/`scp` só com o "pode" da pessoa);
3. publicar, postar, gastar crédito pago, push em ramo compartilhado, mexer no servidor do jogo;
4. o plano está tão errado que todo caminho é chute.

O resto você decide, anota `Decisão:` no diário e segue. Não pergunte "posso continuar?" entre tarefas: a pessoa já
pediu para executar.

## 8. Fechar

1. Revisão final do conjunto pelo **revisor-codigo** (código) ou **diretor-video** (vídeo), modelo `inherit`,
   com a diferença inteira desde o começo do plano (gravada por você em `.fenix/planos/<nome>.final.diff`, a partir do
   commit anotado na 2ª linha do diário: `Início do plano: <git rev-parse HEAD>`) e a lista de `menor (adiado)`. Achados: UMA rodada de correção para
   todos juntos + uma conferência só da correção.
2. Rode a bateria de testes do projeto e mostre o resultado real (skill `verification-before-completion`).
3. Atualize `.fenix/TAREFAS.md` (marque `[x]` com a data) e `.fenix/ESTADO.md` (só o que mudou). O que depende da
   pessoa vai para a seção **"Aguardando decisão da pessoa"** do ESTADO.md (aparece na aba "O que falta de você" do HUB).
4. Na mensagem final, em português simples: o que ficou pronto (com a prova), o que ficou para a pessoa, e a lista
   **"Decisões que tomei por você"** — TODAS as linhas `Decisão:` do diário, cada uma com o custo se estiver errada.
5. Commit: é automático (git-auto a cada 30 min). Não faça commit à mão nem push forçado.

## Desculpas comuns

| Desculpa | Realidade |
|---|---|
| "É rápido, eu mesmo corrijo" | Correção do coordenador não passa por revisão. Devolva ao especialista. |
| "Quase cumpre a tarefa" | Revisor achou falta = não está pronto. |
| "Sonnet serve para esse roteiro" | Conteúdo de canal é sempre `inherit`. Regra da pessoa. |
| "Anotar no diário é burocracia" | O diário é o que sobrevive à compactação; sem ele, tarefas prontas são refeitas. |
| "Roda tudo em paralelo, é mais rápido" | Dois especialistas no mesmo arquivo = conflito; dois na GPU = travamento. |
