---
name: testar-e-quebrar
description: Use quando pedirem para testar o app, tentar quebrar, achar erros ou verificar antes de publicar. Testa como um usuário apressado e como um atacante, corrige e confirma a correção.
---

# Testar e tentar quebrar o app

Pense em três pessoas: o usuário distraído, o usuário apressado e alguém mal-intencionado.

## Roteiro

1. **Caminho feliz:** abra a prévia (MCP playwright), percorra todas as telas e faça a tarefa principal do app do começo ao fim.
2. **Entradas ruins** em todo campo: vazio, só espaços, texto enorme (5.000 caracteres), emoji, acentos, números negativos, datas impossíveis, e-mail sem @, HTML (`<script>alert(1)</script>`), aspas e ponto e vírgula.
3. **Toques ruins:** tocar duas vezes rápido no mesmo botão, voltar no meio de um salvamento, girar a tela, recarregar a página.
4. **Estados vazios e extremos:** lista vazia, lista com 1.000 itens, sem internet (se usar rede), servidor respondendo erro.
5. **Ataque:** procurar chave ou senha no código, dados de outro usuário acessíveis, conteúdo pago liberado sem confirmação do servidor, dado sensível em AsyncStorage ou log. Use a skill `seguranca-app`.
6. **Erros do console** e `.fenix/logs/metro.log` depois de cada teste.

## Regras

- Corrija a causa, não o sintoma (use `systematic-debugging` quando o erro não for óbvio).
- Depois de corrigir, refaça o teste que quebrou para provar que passou (`verification-before-completion`). Nunca diga "corrigido" sem testar de novo.
- Relatório final em português simples: o que testou, o que quebrou, o que corrigiu, o que ficou pendente e por quê.
- Site estático: teste em 390 px e 1280 px, teclado (Tab) e console sem violação de CSP; checklist da `seguranca-web` e revisão do diff com `revisao-seguranca` antes de publicar.
