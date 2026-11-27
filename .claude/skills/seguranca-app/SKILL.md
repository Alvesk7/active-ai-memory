---
name: seguranca-app
description: Use ao criar ou mudar login, cadastro, dados de usuário, pagamentos, chaves de API, armazenamento, rede, permissões ou anúncios no app, e sempre que a pessoa pedir auditoria de segurança. Baseada no OWASP MASVS (padrão de segurança de apps móveis) e na LGPD.
---

# Segurança do app (OWASP MASVS + LGPD)

Objetivo: o app não vaza dados, não guarda segredo no código e não confia no que vem do celular.

## Regras que nunca quebram

1. **Nenhum segredo no app.** Chave de API privada, senha de banco, token de servidor e chave de pagamento NUNCA vão para o código do app (qualquer pessoa extrai do APK). Só chaves públicas feitas para isso (ex.: chave anônima do Supabase com regras de acesso ligadas, ID do AdMob).
2. **Login e dados de usuário sempre num serviço com regras de acesso** (Supabase com Row Level Security, ou Firebase com Security Rules). Cada usuário só lê e grava o que é dele. Nunca uma tabela aberta.
3. **Token e dado sensível só em `expo-secure-store`**, nunca em AsyncStorage, arquivo comum ou log.
4. **Só HTTPS.** Nenhum endereço `http://` fora de desenvolvimento local.
5. **Pagamento:** compras digitais pelo Google Play Billing. O app nunca vê nem guarda dados de cartão. Liberar conteúdo pago só depois de o SERVIDOR confirmar a compra com o Google (nunca confiar no "comprei" vindo do app).
6. **Validar toda entrada** (formato, tamanho, tipo) no app para usabilidade e no servidor para segurança.
7. **Permissões mínimas.** Só pedir câmera, localização, contatos etc. se o app usa, com explicação em português.
8. **Logs sem dados pessoais.** Nada de `console.log` com senha, token, CPF, e-mail ou cartão.
9. **WebView:** só abrir sites confiáveis; nunca `originWhitelist={['*']}` com JavaScript ligado para conteúdo de terceiros.
10. **LGPD:** coletar só o necessário, explicar para que serve, pedir consentimento (inclusive para anúncios personalizados) e permitir apagar a conta e os dados.

## Auditoria (quando pedirem "auditoria de segurança")

1. Leia `.fenix/seguranca.json` se existir (resultado do verificador automático do Fênix) e comece pelos itens marcados como ALTO.
2. Percorra as categorias do MASVS: armazenamento, criptografia, autenticação, rede, plataforma (permissões, WebView, links), código (dependências, entradas), resiliência, privacidade.
3. Para cada problema: onde está, por que é perigoso em uma frase simples, e a correção.
4. Corrija o que for seguro corrigir sem mudar o comportamento. Se a correção exigir decisão (ex.: criar servidor de login), pergunte antes.
5. Termine com uma tabela: problema, gravidade (alta, média, baixa), situação (corrigido ou pendente).

## O que exige servidor (explique à pessoa quando aparecer)

Login de verdade, dados compartilhados entre usuários, pagamento com validação e qualquer chave secreta precisam de um servidor. Opções com plano gratuito: Supabase ou Firebase. O app conversa com o servidor; o segredo fica só no servidor.

Versão web do app ou site: use também `seguranca-web` (CSP, cabeçalhos, SRI, Caddy). Revisão do que mudou antes de publicar: `revisao-seguranca`.
