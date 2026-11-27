---
name: adsense-web
description: Use quando pedirem AdSense, anúncios no site, anúncios na versão web do app ou anúncios em jogo HTML5/web (Anúncios para jogos H5, API Ad Placement, adBreak). Não use para anúncios no celular (isso é AdMob, skill monetizacao).
---

# AdSense na web

## Onde vale
- Só na versão web: site, app Expo aberto no navegador, jogo Godot exportado para a web.
- No APK nunca: AdSense dentro de app (WebView) fere a política do Google. No celular, anúncio é AdMob.
- Site estático do Fênix (tipo site): a CSP estrita bloqueia o AdSense. Ligar anúncios exige liberar os domínios do Google na CSP, consentimento antes de carregar e revisar `privacidade.html`: combine com a pessoa antes e siga `seguranca-web`.

## O que já existe (não refaça nem edite)
- App: components/fenix/FenixAdSense(.web).tsx com `<FenixAdSense formato="display|infeed|artigo|multiplex" />` e `<FenixAdSenseScript />`; códigos em constants/fenix-adsense.ts; ads.txt em public/; bloco fenix:adsense no app/+html.tsx.
- Jogo: autoload `FenixAdSense` (fenix/fenix_adsense.gd); o script do Google vai na página pela exportação web do Fênix.

## Regras do AdSense (contas são banidas por isso)
- Anúncio só em tela com conteúdo de verdade. Nunca em tela vazia, de login, de erro, de carregamento, pop-up ou tela "obrigado".
- Longe de botões, links e controles do jogo (clique acidental). No celular, nunca grudado no rodapé de navegação.
- No máximo 3 blocos por tela, e o conteúdo precisa ser maior que os anúncios.
- Nunca peça, incentive ou recompense clique em anúncio. Nunca chame o anúncio de outra coisa. Rótulo "Anúncio" acima do bloco.
- Nunca clique nos próprios anúncios; teste com data-adtest (modo teste do Fênix).

## Jogo na web (API Ad Placement)
- Pausar: conecte `pausar_jogo` e `continuar_jogo` para `get_tree().paused` e o som.
- Intervalo: `FenixAdSense.intervalo("nome")` só em pausas naturais (fim de fase, game over, voltar ao menu). Pode não aparecer anúncio: o jogo segue normal. Quem decide a frequência é o Google.
- Premiado: `preparar_premiado("nome")` ao abrir a tela; mostre o botão "Assistir para ganhar ..." só no sinal `premiado_disponivel`; no toque `mostrar_premiado()`; dê o prêmio só em `recompensa_ganha`; em `premiado_cancelado`, não dê nada e esconda o botão.
- Exige inscrição aprovada em "Anúncios para jogos H5" no AdSense.

## Aprovação do site (diga à pessoa)
Domínio próprio, conteúdo original, política de privacidade citando os cookies do Google, mensagem de consentimento ligada no AdSense (Privacidade e mensagens; obrigatória para visitantes da Europa e boa para a LGPD) e ads.txt na raiz do domínio.
