---
name: mercado-jogadores
description: Use em jogos e apps do Fênix com compra e venda entre jogadores, mercado, leilão, anúncios de itens, trocas diretas, economia de moedas do jogo, pacotes de moedas pagos ou itens negociáveis. Segue Google Play, LGPD e Código de Defesa do Consumidor.
---

# Mercado entre jogadores

## O que já existe (não refaça)
- Banco: servidor/003_mercado.sql (anúncios com garantia, compra numa transação, taxa, trocas com garantia, limites, bloqueio depois de compra paga, reembolsos, registro de auditoria) e servidor/004_ajustes.sql (taxa, prazos e itens).
- Cliente pronto: `FenixOnline` (Godot) ou `criarFenixOnline` (app). Funções: mercado_do_item, anunciar, cancelar_anuncio, comprar_anuncio, propor_troca, responder_troca, cancelar_troca, carteira, inventario.

## Regras que não mudam (diga à pessoa se ela pedir o contrário)
- Moeda do jogo nunca vira dinheiro de verdade: sem saque, sem Pix, sem venda de conta. Isso viola a política de pagamentos do Google Play e pode virar atividade financeira regulada.
- Moedas e itens pagos com dinheiro só pelo Google Play Billing, entregues pela função validar-compra.
- Troca precisa de item dos dois lados (moedas só como complemento). Não crie "presente de moedas".
- Sem caixa de surpresa paga sem mostrar as chances de cada item (exigência do Google Play).
- O servidor é a autoridade: o jogo nunca soma moedas nem dá itens sozinho.

## Telas
- Mercado: busca por item, lista do mais barato para o mais caro, preço médio dos últimos 7 dias, Comprar com confirmação mostrando total e saldo depois da compra.
- Vender: escolher do inventário, quantidade, preço dentro da faixa do item (mostre mínimo e máximo), mostrar a taxa que o vendedor paga e quanto vai receber.
- Meus anúncios: ativos, vendidos e vencidos, com Cancelar (o item volta).
- Trocas: propor (montar os dois lados), recebidas com Aceitar e Recusar, enviadas com Cancelar. Mostre o prazo (2 dias).
- Mensagens do servidor (idade mínima da conta, limite diário, mercado travado depois de comprar moedas, conta bloqueada) aparecem como vêm.

## Economia saudável
- A taxa por venda tira moedas do jogo e segura a inflação. Explique na tela de vender.
- Faixa de preço por item impede lavagem de moedas (vender pedra por 1 milhão).
- Itens permanentes comprados com dinheiro normalmente não devem ser negociáveis.

## Compras com dinheiro
- Godot: plugin oficial GodotGooglePlayBilling (exige AAB com Gradle; o Fênix gera em Gerar AAB do jogo). App: expo-iap.
- Envie o id do usuário como obfuscatedAccountId; depois da compra mande o token para validar-compra e só entregue quando ela responder ok.
- Pacote de moedas é consumido pelo servidor. No app, finishTransaction depois do ok, dentro de try/catch.
- Os reembolsos tiram de volta o que foi entregue (função reembolsos de hora em hora).

## Entrega
Termine dizendo onde estão as telas, a taxa e os limites atuais, e o que falta configurar (segredos das funções, pg_cron dos reembolsos, produtos no Play Console com os mesmos códigos dos itens).
