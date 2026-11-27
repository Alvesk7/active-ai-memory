---
name: apps-expo
description: Use em projetos de app do Fênix (Expo / React Native, pasta com app.json ou app.config) para criar telas, navegação, estado, dados offline, formulários, desempenho, acessibilidade, testes e preparar a publicação na Google Play. Complementa design-system-fenix (visual), seguranca-app (segurança), monetizacao (anúncios e compras) e servidor-seguro (login e dados na nuvem).
---

# Apps com Expo (React Native) no Fênix

As regras do projeto ficam no `CLAUDE.md` ("Regras do Fênix Apps"): pacotes só com `npx expo install`, a prévia já
roda sozinha (não inicie nem pare o Expo), o app precisa funcionar na prévia web. Esta skill é o "como fazer bem".

## 1. Estrutura
- **Expo Router** (pastas em `app/`): uma rota por tela, `_layout.tsx` para pilha/abas. Nomes de arquivo em minúsculas.
- Componentes reutilizáveis em `components/`, lógica sem tela em `lib/`, constantes de tema em `theme/` (cores e fontes
  da marca a partir dos tokens `--fn-*`, ver `design-system-fenix`).
- TypeScript: tipos para dados que vêm de fora (API, armazenamento). Nada de `any` em dado de usuário.

## 2. Telas e navegação
- Toda tela trata 4 estados: **carregando**, **vazio**, **erro** (com "tentar de novo") e **com dados**.
- Área segura (`SafeAreaView`/`useSafeAreaInsets`), teclado (`KeyboardAvoidingView`) e botão voltar do Android.
- Alvos de toque ≥ 44×44 pt; texto ≥ 16 pt; contraste AA; `accessibilityLabel` em ícones e imagens que importam.
- Listas longas com `FlatList` (nunca `map` dentro de `ScrollView` para centenas de itens), `keyExtractor` estável.

## 3. Estado e dados
- Estado local com `useState`/`useReducer`; compartilhado com Context ou Zustand (pequeno). Sem biblioteca pesada sem
  necessidade.
- Dados do servidor: busca com tratamento de erro e tempo limite; cache simples; nunca travar a tela esperando a rede.
- **Offline primeiro** quando fizer sentido: `AsyncStorage` para preferências, `expo-sqlite` para listas grandes.
  Dado sensível (token, senha) **só** em `expo-secure-store`.
- Gravação segura: grave o novo valor completo e só então troque; nunca apague o antigo antes de o novo estar salvo.

## 4. Formulários
- Rótulo visível, teclado certo (`keyboardType`), validação ao sair do campo e no envio, mensagem de erro em texto.
- Botão de enviar desabilitado durante o envio; evitar duplo toque.

## 5. Desempenho
- Imagens no tamanho de exibição (`expo-image` com cache); evitar recriar funções e objetos em listas
  (`useCallback`/`useMemo` só onde medir que ajuda).
- Animações com `react-native-reanimated` (rodam fora da thread de JS); evitar `setState` em laço por quadro.
- Confira na prévia e no Expo Go num celular real antes de dizer que está pronto.

## 6. Testes e conferência
- Rode a checagem de tipos e o lint do projeto. Para lógica em `lib/`, testes pequenos (Jest) quando existirem no projeto.
- Siga `testar-e-quebrar` antes de publicar: rede caindo, campo vazio, texto enorme, rotação, modo escuro.
- Foto da prévia em 390 px (celular) para conferir o visual.

## 7. Publicação na Google Play
- `app.json`: `name`, `slug`, `version`, `android.package` (não mude depois de publicado), `android.versionCode`
  crescente a cada envio, ícone adaptativo e splash da marca.
- O Fênix gera o AAB/APK (botão "Gerar APK ou AAB"). Política de privacidade com link público e formulário de
  Segurança de Dados coerente com o que o app coleta (`googleplay` do Fênix confere a lista).
- Anúncios e compras: skill `monetizacao` (compras de itens digitais pelo Google Play Billing).
- Conta da empresa (CNPJ) no Play Console: precisa do número D-U-N-S.

## 8. Segurança (resumo; detalhes em seguranca-app)
Nenhuma chave secreta no app (o código do app pode ser lido); só HTTPS; login, pagamento e regras de negócio
validados no servidor; não logar dados pessoais; permissões do Android só as necessárias, pedidas na hora do uso.
