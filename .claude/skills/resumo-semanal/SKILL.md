---
name: resumo-semanal
description: Use quando a pessoa pedir um resumo da semana, status do projeto, relatório de andamento, ou ao rodar uma rotina periódica de acompanhamento. Baseado no que mudou de verdade (commits, tarefas, arquivos), não em suposições.
---

# Resumo semanal do projeto

Objetivo: em 2 minutos a pessoa sabe o que andou, o que travou e o que vem a seguir.

## Onde buscar (só o que existir)

1. Commits do período: `git log --since="7 days ago" --oneline`.
2. Tarefas e quadro do Fênix: `.fenix/mesa/quadro.md`, `.fenix/openbot/`, `.fenix/fluxos/execucoes/`.
3. Entregas: `entregas-ia/`, resultados de rotinas.
4. Arquivos de planejamento: roteiro, TODO, issues mencionadas.

Se uma fonte não existir, siga com as outras e diga quais faltaram.

## Formato de saída

```
# Resumo da semana (DD/MM a DD/MM)

## Feito
- Item (evidência: commit abc123 / arquivo / tarefa)

## Em andamento
- Item — o que falta

## Travado
- Item — motivo e quem decide

## Próxima semana
1. Prioridade 1
2. Prioridade 2

## Números
- Commits: N · Tarefas concluídas: N · Falhas em fluxos: N
```

## Regras

- Cada item "Feito" tem evidência. Sem evidência, vai para "Em andamento" ou sai.
- Linguagem de quem não programa: o que mudou para o usuário, não o nome da função.
- No máximo 10 itens por seção; agrupe o resto.

## Checklist final

- [ ] Período certo
- [ ] Evidência em cada item feito
- [ ] Próximos passos em ordem de prioridade
