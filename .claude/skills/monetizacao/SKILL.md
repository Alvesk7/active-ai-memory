---
name: monetizacao
description: Use quando pedirem anúncios, AdMob, AdSense, compras dentro do app, assinatura, versão paga ou monetização, em apps Expo ou jogos Godot. Segue as regras do Google Play, do AdMob e da LGPD.
---

# Monetização segura (AdMob, compras e assinaturas)

## Antes de tudo (diga isso à pessoa)
- Anúncio só gera receita relevante com muitos usuários ativos. Para apps de nicho, assinatura ou venda costuma render mais.
- Para receber de verdade: conta de desenvolvedor do Google Play (taxa única) e conta AdMob (gratuita) com dados fiscais e bancários. O Fênix não cria essas contas.

## Anúncios (AdMob)
- App Expo: `react-native-google-mobile-ads` (instalar com `npx expo install`, configurar o plugin no app.json com o App ID). Anúncios NÃO aparecem na prévia web nem no Expo Go: testar só no APK.
- Jogo Godot: plugin AdMob da comunidade para Godot 4 (instalar só com aprovação da pessoa).
- Durante o desenvolvimento, use SEMPRE os IDs de teste oficiais do Google. Nunca clique nos próprios anúncios reais (o AdMob bane a conta).
- Formatos: banner (discreto), tela cheia só em pausas naturais (fim de fase), recompensado (o usuário escolhe ver para ganhar algo). Nunca anúncio na abertura do app nem a cada toque.
- LGPD: consentimento antes de anúncios personalizados, com a plataforma de mensagens de privacidade do Google (UMP). Sem consentimento, só anúncios não personalizados.

- Projetos do Fênix: cada formato só aparece se FenixAnuncios.ativos.<formato> for true (a pessoa liga e desliga pelo Fênix sem IA). Nunca ignore essa chave.

## AdSense (web)
- AdSense só na versão web (site, app no navegador, jogo exportado para a web). No APK, sempre AdMob. Detalhes na skill adsense-web.

## Compras e assinaturas
- Bens digitais (moedas, fases, remover anúncios, assinatura) só pelo Google Play Billing. O app nunca vê o cartão.
- Liberar o que foi comprado só depois de um SERVIDOR confirmar a compra com o Google (nunca confiar no app). Servidor gratuito: Supabase ou Firebase com funções.
- Guardar o direito de compra no servidor, ligado à conta do usuário; o app só consulta.
- Compra e venda entre jogadores: skill mercado-jogadores (moeda do jogo nunca vira dinheiro).
- Bens ou serviços físicos (produto entregue, consulta) podem usar outro meio de pagamento por checkout web; nunca guardar cartão no app.

## Entrega
- Termine com: o que foi configurado, o que a pessoa precisa fazer nas contas do Google (lista curta), e como testar com IDs de teste.
