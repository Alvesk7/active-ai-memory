---
name: online-competitivo
description: Use em jogos e apps do Fênix com partidas online ranqueadas, fila de partidas, nível (Elo), temporadas, ranking competitivo, duelo entre jogadores ou multijogador em tempo real pelo Supabase. O servidor é o juiz.
---

# Online competitivo (Supabase)

## O que já existe (não refaça)
- Banco: servidor/002_competitivo.sql (fila, partidas, nível Elo, temporadas, ranking, denúncias, abandono e suspensão) e servidor/004_ajustes.sql (ajustes escolhidos no Fênix). Não mude esses arquivos.
- Cliente pronto: jogo Godot usa o autoload `FenixOnline` (fenix/fenix_online.gd); app Expo usa `criarFenixOnline(supabase)` de lib/fenix-online.ts. Não edite: o Fênix grava de novo.

## Regra de ouro: o servidor é o juiz
- Nunca calcule nível, vencedor, prêmio ou ranking no jogo. Mostre o que o servidor devolve.
- Cada jogador informa só o que viu: a PRÓPRIA pontuação e/ou "venci", "perdi", "empate". Versões diferentes viram disputa (o nível não muda): isso é proposital.
- Mensagens do canal em tempo real servem só para mostrar a outra pessoa jogando. O resultado que vale é sempre enviar_resultado.

## Fluxo da partida
1. Conta: convidado (`entrar_como_convidado`) para começar rápido; ofereça vincular e-mail depois para não perder o progresso.
2. Apelido (`definir_apelido`): 3 a 20 letras, números ou _.
3. Procurar partida: chame `entrar_na_fila(modo)` a cada 3 segundos enquanto vier "esperando" (cada chamada amplia a faixa de nível). Mostre o tempo de espera e um Cancelar (`sair_da_fila`). Nunca chame mais de 1 vez por segundo.
4. Partida formada: use a `semente` para gerar a mesma fase, os mesmos inimigos e os mesmos sorteios dos dois lados (Godot: `var rng := RandomNumberGenerator.new(); rng.seed = semente`; nunca `randi()` global nas partes que precisam ser iguais).
5. Fim: `enviar_resultado`. Se vier "aguardando_adversario", mostre a espera e, passado o prazo, o botão Reivindicar vitória (`reivindicar_vitoria`).
6. Ao abrir o jogo, `minha_partida`: se houver partida em andamento, ofereça voltar a ela.
7. Tela de resultado com a mudança de nível; Ranking da temporada (`ranking`); Denunciar e Desistir.

## Tipos de partida
- Por pontuação (padrão, mais seguro): os dois jogam a mesma fase separados; vence a maior pontuação. Funciona com conexão ruim.
- Duelo por turnos: jogadas pelo canal privado `partida:<id>`; cada jogada validada pelas regras do jogo nos dois lados.
- Tempo real leve: posições e ações pelo canal, no máximo 10 mensagens por segundo, com interpolação. Não serve para jogo de reflexo com dinheiro ou prêmio em jogo: aí é preciso servidor dedicado (Godot sem tela num servidor, ou Nakama). Diga isso à pessoa se ela pedir.

## Canal em tempo real
- App: `online.canalDaPartida(partida, aoReceber)` devolve `enviar` e `sair`. Saia do canal ao terminar.
- Godot: autoload `FenixTempoReal` (já pronto): `await FenixTempoReal.entrar(partida)`, `enviar(evento, dados)`, sinal `recebeu(evento, dados)`, `caiu(motivo)` e `sair()`. Ele cuida do batimento, da reconexão, do token renovado e do limite de 10 mensagens por segundo. Não escreva outro cliente de WebSocket.
- No painel do Supabase: Realtime > Settings > desligar "Allow public access" (assim só os dois jogadores entram no canal).

## Anti-trapaça (o que o jogo deve fazer)
- Não confie no relógio do celular; o servidor mede o tempo de partida.
- Não guarde nível nem pontos em arquivo local como verdade; é só cache.
- Trate erro do servidor mostrando a mensagem (já vem em português).

## Entrega
Termine dizendo: tipo de partida usado, onde estão as telas, e o que ligar no Supabase (convidado, Realtime privado, temporada).
