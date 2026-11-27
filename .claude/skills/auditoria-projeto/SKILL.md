---
name: auditoria-projeto
description: "Use quando pedirem \"auditoria do projeto\", \"revisão geral\", \"o que está errado no projeto\", antes de um lançamento ou na revisão mensal. Lê o projeto INTEIRO (não só o que mudou) atrás de bugs, risco de perder dados, falhas de segurança, lentidão e código morto, e entrega um relatório priorizado. Só leitura: não corrige nada sem a pessoa aprovar. Não use em tarefas de tela/visual (para isso, design-system-fenix e sites-estaticos)."
---

# Auditoria do projeto (o projeto inteiro, com prioridade)

Diferença para as outras: `revisao-seguranca` olha só o que **mudou** (diff); esta olha o projeto **todo**. Testes e
caça a erros pontuais: `testar-e-quebrar` e `systematic-debugging`. Esta skill **não altera arquivos**: ela investiga e
entrega um relatório; a correção é outra rodada, com aprovação da pessoa.

## Jeito de trabalhar (pragmático)
- **Investigue antes de opinar.** Leia a memória (`.fenix/ESTADO.md`, `.fenix/memoria/INDICE.md` e a área certa) e o
  código real. Nada de suposição: cada achado aponta arquivo e linha.
- **Mapa primeiro, depois o detalhe.** Liste pastas, pontos de entrada, onde ficam os dados, o que fala com a internet
  e o que roda sozinho (timers, filas, serviços). Só então desça nos arquivos de maior risco.
- **Sem invenção de trabalho.** Não proponha reescrever, trocar biblioteca ou "modernizar" sem um problema concreto.
- **Poucas palavras.** Relatório direto; sem repetir o código lido.

## O que procurar (nesta ordem de prioridade)
1. **Perda de dados** — gravação sem arquivo temporário + troca (`.tmp` → `rename`), apagar antes de copiar, backup que
   nunca foi testado, dado de jogador/compra só num lugar, migração sem volta, limpeza que pode apagar o que não deve.
2. **Segurança** — segredo no código ou no git, entrada sem validação (caminho de arquivo, comando, SQL, HTML),
   autorização faltando (IDs de outro usuário acessíveis), porta aberta sem necessidade, dependência sem versão fixa,
   serviço rodando como administrador, CSP/cabeçalhos ausentes em web.
3. **Bugs prováveis** — erro engolido em silêncio (`except: pass`, `catch {}` sem registrar), condição de corrida,
   recurso que não fecha (arquivo, conexão, stream), fuso/data, texto/encoding, caminho do Windows × Linux.
4. **Desempenho** — trabalho repetido em laço, arquivo grande lido inteiro, consulta sem índice, imagem pesada, polling
   apertado, algo que trava a interface ou o jogo.
5. **Código morto e dívida** — arquivos não usados, funções sem chamada, cópias divergentes da mesma lógica, TODO antigo.

## Regras de confiança
- Reporte só o que tem **caminho concreto** para dar errado. "Poderia ser melhor" vai para uma lista curta de melhorias,
  separada e sem prioridade.
- Diga o nível de confiança (alta/média). Se não conseguir confirmar, escreva "não confirmado" e o que faltou.
- Não rode nada destrutivo para "provar" um problema. Teste só em pasta temporária ou leitura.

## Formato do relatório (em português simples)
```
# Auditoria — <projeto> — <data>
Resumo: N achados (X críticos, Y altos, Z médios). O mais urgente: <uma frase>.

## 1. [CRÍTICO] <título curto> — `caminho/arquivo.ext:linha`
O que pode acontecer: <cenário concreto, para leigo>
Por quê: <causa no código>
Como corrigir: <passo objetivo>
Confiança: alta

## Melhorias (sem urgência)
- ...
```
Gravidade: **CRÍTICO** (perde dados ou abre o sistema), **ALTO** (quebra uma função importante), **MÉDIO** (incomoda ou
deixa lento). Ordene do mais grave para o menos grave.

## Depois do relatório
- Pergunte quais achados corrigir. Corrija um por vez, com teste, e registre cada um na memória
  (`bug → causa → correção → arquivo`).
- Se a lição vale para outros projetos do mesmo tipo, registre também nas lições do tipo
  (`F:/FenixApps/config/conhecimento/<tipo>/LICOES-*.md`).
