---
name: achar-skills
description: "Use quando faltar uma habilidade para a tarefa (ex.: \"existe uma skill para edição de vídeo?\", \"como faço X com qualidade de especialista?\") ou quando a pessoa pedir para procurar, comparar ou instalar skills. Busca no catálogo aberto skills.sh pelo Fênix, escolhe a mais confiável e pede a instalação com segurança."
---

# Achar skills (catálogo aberto, com segurança)

Inspirada na find-skills (Vercel Labs, licença MIT). No Fênix, nada é instalado direto: toda skill passa pela revisão de segurança da biblioteca e pela aprovação da pessoa.

## Quando usar
- A tarefa pede um conhecimento especializado que você não tem com segurança (ex.: motion graphics em código, testes de um framework, SEO técnico, acessibilidade).
- A pessoa pergunta se existe uma skill para algo, ou pede para "deixar o agente melhor" num assunto.
- Antes de inventar um processo longo do zero: talvez já exista uma skill madura.

## Passo a passo
1. Diga em uma frase qual habilidade falta e por quê.
2. Primeiro olhe as skills que já existem no Fênix (biblioteca e as do próprio Fênix). Se uma servir, use-a.
3. Busque no catálogo com a ferramenta `buscar_skills` (fenix-agentes), com 2 a 4 palavras, de preferência em inglês ("video editing", "react testing").
4. Escolha com critério, nesta ordem:
   - origem oficial (empresa ou mantenedor do próprio assunto);
   - repositório com muitas estrelas (1.000+ é bom; menos de 100, desconfie);
   - instalações altas, MAS cuidado: a mesma skill repetida em várias contas com números parecidos é sinal de cópia ou número inflado — prefira a original;
   - licença clara (MIT, Apache-2.0...).
5. Mostre à pessoa até 3 opções: nome, origem, por que serve, sinais de confiança.
6. Se uma for claramente útil, peça a instalação com `pedir_skill` explicando o motivo. A pessoa aprova no Fênix; a revisão de segurança remove scripts e bloqueia textos perigosos.
7. Depois de instalada, peça para ligar a skill no projeto (Skills) e siga a tarefa usando-a.

## Critérios de qualidade
- Nunca instale nem rode comandos de instalação por conta própria (`npx skills add` etc.): sempre `pedir_skill`.
- Nunca recomende skill de origem duvidosa só pelo número de instalações.
- Se nada servir, diga isso, faça a tarefa com o que já existe e sugira criar uma skill própria com `/skill` no chat do Fênix.

## Armadilhas comuns
- Buscar com frase longa: use palavras-chave.
- Confundir a skill original com cópias de mesmo nome.
- Esquecer de ligar a skill no projeto depois de instalar.
