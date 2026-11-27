---
name: despejo
description: Use quando a pessoa mandar VÁRIOS assuntos numa mensagem só (ideias, pedidos, dúvidas, links, reclamações de vários projetos misturados), quando escrever /despejo, "anota tudo isso", "organiza isso" ou "faz tudo isso". Separa a mensagem em itens numerados, descobre o projeto e o especialista de cada um, guarda tudo numa caixa de entrada que não se perde, executa em paralelo o que não depende da pessoa e devolve um quadro do que ficou pronto, do que está andando e do que espera por ela.
---

# Despejo: tudo de uma vez, nada se perde

A pessoa raciocina vários assuntos ao mesmo tempo e manda tudo junto para não esquecer. **Isso é o jeito certo de ela
trabalhar** — nunca peça para mandar um assunto por vez nem diga para ela "focar". Quem separa, organiza e fecha é você.
Ela trabalha bem com várias frentes; o seu trabalho é fazer cada frente **terminar** e ela VER terminando.

## 1. Separar

Leia a mensagem inteira e quebre em itens com código `D-AAAAMMDD-N`. Cada pedido, pergunta, ideia, reclamação ou link
é 1 item. Frase solta que parece pensamento alto também vira item (tipo **ideia**): ela mandou para não esquecer.
Frase que só resume as outras ("segue e executa tudo") **não** vira item: vale como "pode executar" para os outros
itens — mas **nunca** como "pode" para publicar, postar, gastar ou mexer em servidor.

| Campo | Como |
|---|---|
| **Projeto** | o `id` do mapa `F:/FenixApps/config/conhecimento/HUB-PROJETOS.md`. Assunto que toca todos os projetos (regra geral, IA, memória, ferramentas) = `fenix-hub`. Sem projeto claro: o mais provável com "(?)". |
| **Tipo** | fazer · corrigir · pergunta · avaliar (link/ferramenta) · ideia · **regra** (algo que ela decidiu e vale daqui para a frente) · **confirmação** (ela repete algo já decidido) |
| **Tamanho** | **P** = 1 arquivo ou resposta direta · **M** = 2 a 6 etapas · **G** = projeto novo ou mudança grande |
| **Especialista** | tabela "Quem faz o quê" da skill `plano-e-equipe` |
| **Depende dela?** | sim se precisar de login dela, dinheiro, aprovação de conteúdo, decisão de produto, "pode" para publicar/servidor |
| **Prioridade** | **Alta** = aproxima receita (canais publicando, Shorts ≥ 60 s, anúncios em tools/play, loja do jogo) ou destrava outro item · **Média** = melhoria ou correção · **Baixa** = ideia sem pedido de execução |

## 2. Conferir antes de registrar (o que já existe)

Para cada item, procure no `ESTADO.md` e no `TAREFAS.md` do projeto (e, se tocar outro projeto, no dele):
- **Já feito** → status ✅ "já feito" e diga onde está. Nunca cobre de novo o que ela já fez — isso irrita e faz ela
  perder a confiança no quadro. Nada de pendência de segurança, login ou backup sem conferir antes.
- **Já registrado e igual** → não duplica; use a linha que existe.
- **Registrado mas DIFERENTE do que ela diz agora** (ex.: o arquivo diz 5 canais, ela diz 6; o arquivo diz "agendado",
  ela diz "não criado") → **vale o que ela disse agora**, mas mostre a diferença em 1 linha no quadro e ponha 1 pergunta
  curta em "espera você". Não apague a linha antiga: escreva ao lado `(revisto em AAAA-MM-DD: <o novo>)`.
- **Tarefa antiga que contradiz uma regra/decisão nova** → risque a antiga (`~~…~~ substituída por D-… em AAAA-MM-DD`).
  Decisão dela é decisão: não reabra a discussão; se enxergar um risco real que ela talvez não saiba, cite-o em 1 linha
  no fim do quadro, uma vez só.

## 3. Caixa de entrada primeiro (nada se perde, nada se suja)

Antes de mexer em qualquer projeto, grave a separação inteira em **um arquivo só**:
`F:/00_Fenix/FenixApps/FenixApps_2.3.0_programa_completo/Fenix Apps 2.3.0/.fenix/despejos/AAAA-MM-DD-HHMM.md`
— a mensagem original no topo (citada) e a tabela dos itens. Isso sobrevive à compactação e não espalha nada errado
pelos projetos.

Depois mostre o quadro curto:

```
| Item | O quê (até 8 palavras) | Projeto | Tam. | Quem | Status |
| D-…-1 | ... | fenix-heroes | P | engenheiro-godot | ▶ fazendo |
| D-…-2 | ... | site-fenix-tools | M | plano-e-equipe | ▶ fazendo (publicar: ⏸ espera você) |
| D-…-3 | ... | nexa-studio | — | a pessoa | ⏸ espera você |
| D-…-4 | ideia: ... | fenix-hub | G | — | 💡 guardada |
| D-…-5 | regra: ... | fenix-hub | — | — | 📌 registrada |
```

Só então grave nos projetos, **apenas os itens que você vai tocar ou que esperam por ela**:
- `.fenix/TAREFAS.md`, na seção da prioridade (`## Alta`, `## Média`, `## Baixa`), no formato do arquivo usando o
  código D no lugar do `Txx`:
  `- [ ] D-…-N · área · descrição · pronto quando · dono`
- O que depende dela → `.fenix/ESTADO.md`, seção `## Aguardando decisão da pessoa` (**crie a seção** antes de
  "## NÃO FAZER" se não existir), uma linha `- [ ] D-…-N · <o que ela precisa fazer ou decidir, em 1 frase>`.
  É essa seção que aparece na aba **"O que falta de você"** do Fênix HUB (a do TAREFAS.md não aparece).
- **Regra** → `.fenix/ESTADO.md`, seção `## Decisões que valem` (1 linha com a data) e, se o projeto tiver,
  `.fenix/memoria/decisoes.md`.
- **Confirmação** → nada novo; só ✅ no quadro com o lugar onde a decisão já está.
- Ideia sem pedido de execução → só na caixa de entrada e em `## Baixa` com "(ideia)".

Respeite o dono dos arquivos: em projeto com fila de outro agente (linhas com `(pegou: …)`), só **acrescente** linhas
no fim da seção; nunca edite nem reordene as linhas dos outros.

## 4. Executar (paralelo onde dá)

Ordem: **Alta primeiro** (dinheiro e o que destrava), depois Média.

- **P** → faça direto ou chame o especialista; prove que funcionou (teste, foto, arquivo).
- **M** → skill `plano-e-equipe`.
- **G que ela mandou fazer** → comece pelo que não depende dela (diagnóstico do arquiteto-sistemas, pesquisa) e
  ponha em "⏸ espera você" uma conversa curta de `brainstorming` (10 min) para decidir o formato; depois `plano-e-equipe`.
  **G sem pedido de execução** → 💡 guardada.
- **pergunta / avaliar** → responda com fonte (skill `pesquisa-com-fontes`); vários "avaliar" independentes vão em
  paralelo, um pesquisador por item.
- **Paralelo:** itens de projetos ou arquivos diferentes vão na MESMA resposta (várias chamadas de agente). Em fila:
  mesmo arquivo, dependência, GPU (uma tarefa pesada de GPU por vez).
- Conteúdo de canal/jogo e revisão final: modelo `inherit` (Opus). Nunca rebaixar.
- Pare só nos 4 casos da `plano-e-equipe` (irreversível, segurança/servidor, publicar/gastar, plano sem saída).
  O item travado vira "⏸ espera você"; os outros continuam.

## 5. Fechar (o quadro final)

- ✅ **Pronto** — cada item com a prova em 1 linha (teste X ok, arquivo Y, foto conferida).
- ▶ **Andando** — onde parou e o próximo passo (no TAREFAS.md / diário do plano: outra IA continua de lá).
- ⏸ **Espera você** — a lista exata do que ela precisa fazer, a mais rápida primeiro.
- 💡 **Ideias guardadas** e 📌 **regras registradas** — onde ficaram.
- **Decisões que tomei por você** — se tomou alguma, com o custo se estiver errada.

Atualize a caixa de entrada (status de cada item), marque `[x]` com a data no TAREFAS.md do que ficou pronto e
atualize o ESTADO.md de cada projeto tocado (só o que mudou). Português do Brasil, simples, sem jargão.
Commit é automático (git-auto): não faça à mão.

## Desculpas comuns

| Desculpa | Realidade |
|---|---|
| "Ela mandou coisa demais, vou pedir para priorizar" | Priorizar é seu trabalho: dinheiro primeiro. Pergunte só o que for decisão dela. |
| "Esse trecho era só pensamento" | Vira item tipo ideia. Ela mandou para não esquecer. |
| "Vou fazer o item 1 inteiro e depois vejo o resto" | Grave a caixa de entrada antes de começar; senão os itens somem na compactação. |
| "Lembro que faltava X" | Confira o ESTADO antes. Cobrar o que já foi feito faz ela perder a confiança no quadro. |
| "Ela disse 'executa', então posso publicar" | "Executa" não é "pode" para publicar, postar, gastar ou mexer em servidor. |
