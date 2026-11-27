---
name: analise-de-planilhas
description: "Use ao analisar planilhas, CSV, exportações de sistema ou tabelas: limpar dados, calcular indicadores, comparar períodos, achar padrões e sugerir gráficos. Cuidado com dados pessoais (LGPD)."
---

# Análise de planilhas e CSV

Objetivo: responder a pergunta da pessoa com números conferidos e explicados, sem expor dados pessoais.

## Antes de calcular

1. Escreva a pergunta de negócio em uma frase (ex.: "qual produto vendeu mais em outubro?").
2. Abra o arquivo e descreva: linhas, colunas, tipo de cada coluna, período coberto.
3. Procure problemas: linhas vazias, duplicadas, datas em formatos diferentes, vírgula/ponto decimal, totais misturados com detalhe.
4. Diga como tratou cada problema. Nunca altere o arquivo original: salve a versão limpa com outro nome.

## Dados pessoais (LGPD)

- Nome, CPF, e-mail, telefone, endereço: não copie para a resposta. Use agregados ou identificadores anônimos.
- Não envie os dados para serviço externo sem a pessoa pedir.

## Passos de análise

1. Totais e médias básicas por grupo relevante.
2. Comparação entre períodos (variação absoluta e percentual).
3. Destaques: maiores, menores, fora do padrão.
4. Para cada número da resposta, diga a conta (coluna, filtro, fórmula). Se usar script, deixe o script salvo no projeto.

## Gráfico sugerido

| Pergunta | Gráfico |
|---|---|
| Evolução no tempo | Linha |
| Comparar categorias | Barras |
| Parte do todo (até 5 partes) | Barras empilhadas ou rosca |
| Relação entre duas medidas | Dispersão |

Descreva eixos, filtro e ordenação; não invente valores.

## Formato de saída

```
## Resposta
## Como calculei
## Destaques
## Cuidados com os dados
## Gráficos sugeridos
```

## Checklist final

- [ ] Arquivo original intacto
- [ ] Toda conta explicada
- [ ] Nenhum dado pessoal exposto
