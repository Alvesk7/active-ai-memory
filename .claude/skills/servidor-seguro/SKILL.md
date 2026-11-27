---
name: servidor-seguro
description: "Use em apps e jogos do Fênix com servidor (Supabase): login, cadastro, perfil, carteira de moedas, loja dentro do app, compras com dinheiro, ranking, salvar na nuvem e exclusão de conta. Segurança profissional no padrão OWASP MASVS (app) e OWASP ASVS (servidor), com LGPD."
---

# Servidor seguro (Supabase)

## Arquitetura obrigatória
- O app usa SÓ a URL e a chave pública (anon) de constants/fenix-servidor.ts. A chave de serviço (service_role) NUNCA vai para o app: só existe nos segredos das funções do Supabase.
- O banco já tem regras de acesso por usuário (Row Level Security) no arquivo servidor/001_base.sql. Toda tabela nova precisa de RLS ligada e políticas explícitas. Nunca desligue RLS para "fazer funcionar".
- **O servidor é a autoridade:** moedas, compras, inventário e pontos só mudam por funções do servidor (comprar_com_moedas, registrar_pontos, função validar-compra). O app pede; o servidor decide.

## Contas
- Login com e-mail e senha (ou link mágico) pelo Supabase Auth. Sessão guardada com expo-secure-store (adaptador de storage do supabase-js), nunca AsyncStorage.
- Tela de cadastro com validação; mensagens de erro genéricas (não dizer se o e-mail existe).
- Botão "Apagar minha conta" chamando apagar_minha_conta (LGPD), com confirmação.

## Loja
- Itens com moedas: chamar comprar_com_moedas e mostrar o saldo devolvido pelo servidor.
- Itens com dinheiro: Google Play Billing (expo-iap). Depois da compra, enviar o token para a função validar-compra; só liberar o item quando ela responder ok. Mostrar estado "validando...".
- Nunca dar o item antes da confirmação; nunca confiar em valor ou preço vindo do app.

## Proteções extras (nível profissional)
- Limite de tentativas no login (o Supabase já tem; não contornar) e nas funções.
- Play Integrity API para conferir que é o app original antes de operações de valor (quando a pessoa pedir publicação).
- Validar tipos e tamanhos de tudo que chega nas funções; responder erros sem detalhes internos.
- Registrar compras e alterações de carteira (tabela compras) para auditoria.
- Antes de lançar com dinheiro real: rodar a skill testar-e-quebrar focando em trapaça (pontos, moedas, compras repetidas) e recomendar auditoria externa.
