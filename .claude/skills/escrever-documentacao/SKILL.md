---
name: escrever-documentacao
description: Use ao criar ou atualizar README, guia de uso, guia de instalação, changelog ou documentação técnica a partir do código do projeto. A documentação descreve o que o código faz hoje, não o que deveria fazer.
---

# Escrever documentação

Objetivo: alguém que nunca viu o projeto consegue instalar, rodar e usar só lendo o documento.

## Passos

1. **Leia antes de escrever:** package.json (ou equivalente), ponto de entrada, scripts, pastas principais e a documentação que já existe. Não descreva função que você não encontrou no código.
2. Descubra o público: quem usa o app (passo a passo simples) ou quem desenvolve (comandos e arquitetura).
3. Escreva na ordem em que a pessoa precisa: o que é → requisitos → instalar → rodar → usar → problemas comuns.
4. Todo comando vai num bloco de código, copiável, testado ou marcado como "não testado".
5. Atualize, não duplique: se já existe README, edite as seções desatualizadas e mantenha o resto.

## Changelog

- Uma seção por versão, a mais nova em cima: `## 2.3.0 — 2026-11-06`.
- Grupos: Novidades, Melhorias, Correções. Uma linha por mudança, do ponto de vista de quem usa.
- Fonte: commits e diferenças de código. Nada que não esteja no código.

## Modelo de README

```
# Nome
Uma frase dizendo o que é e para quem.

## Requisitos
## Instalar
## Rodar
## Como usar
## Problemas comuns
## Licença
```

## Checklist final

- [ ] Todo comando existe no projeto (script, binário, arquivo)
- [ ] Nenhum segredo, senha ou caminho pessoal no texto
- [ ] Links internos apontam para arquivos que existem
