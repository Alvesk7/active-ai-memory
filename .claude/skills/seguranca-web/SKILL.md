---
name: seguranca-web
description: Use em sites e páginas web do Fênix (site estático, landing page, versão web do app ou do jogo) ao mexer em cabeçalhos, CSP, scripts de terceiros, formulários, cookies, segredos, dependências, servidor Caddy ou publicação, e sempre que pedirem "auditoria de segurança do site". Base OWASP Top 10, MDN e LGPD. Só defesa.
---

# Segurança web (OWASP Top 10 + cabeçalhos + LGPD)

Objetivo: nada de segredo no site, nada executa que não seja nosso, o navegador recebe regras rígidas e a publicação não
deixa porta aberta. Complementa: `seguranca-app` (app no celular), `servidor-seguro` (Supabase), `revisao-seguranca`
(revisão do diff), `testar-e-quebrar` (testes). Esta skill é só de defesa: nada de ferramentas de ataque.

## Regras que nunca quebram

1. **Tudo em `dist/` é público.** Nenhuma chave de API privada, senha, token, `.env`, `.git`, backup ou mapa de código
   (`.map`) vai para o servidor. ID do GA4 e chave pública de site (reCAPTCHA, AdSense) podem.
2. **Só código nosso executa.** Sem `<script>` inline, sem `on...=`, sem `eval`/`new Function`, sem `innerHTML` com texto
   que veio de fora (use `textContent` ou crie os elementos). Script de outro domínio só se indispensável, com SRI.
3. **HTTPS sempre**, com HSTS. Nada de `http://` em links, imagens ou formulários.
4. **Dependência mínima.** O modelo do Fênix não tem nenhuma. Se aparecer uma, justifique, fixe a versão e rode `npm audit`.
5. **LGPD:** medição e marketing só com consentimento; política de privacidade atualizada; formulário pede o mínimo.

## OWASP Top 10 aplicado a site estático

| Risco | O que conferir aqui |
|---|---|
| Controle de acesso | Nenhuma página "secreta" por URL; área restrita exige servidor com login de verdade. Pastas sem listagem. |
| Falhas de criptografia | HTTPS + HSTS; nada sensível em `localStorage`; cookies próprios com `Secure`. |
| Injeção / XSS | CSP estrita; sem `innerHTML` com dado externo; parâmetros da URL nunca viram HTML. |
| Design inseguro | Formulário sem backend próprio: serviço confiável ou `mailto:`; limite e antispam (campo isca). |
| Configuração errada | Cabeçalhos abaixo; sem `Server`/versão; sem listagem de pasta; 404 própria; `.well-known/security.txt`. |
| Componentes vulneráveis | Sem dependências; se houver, `npm audit --omit=dev` limpo e versões fixas (lockfile). |
| Identificação/autenticação | Site estático não tem login; se precisar, use o servidor (skill `servidor-seguro`). |
| Integridade de software | SRI em script externo; publicação só do `dist/` conferido (o painel do Fênix compara antes de enviar). |
| Registro e monitoramento | Log de acesso do Caddy com rotação; sem dado pessoal em log. |
| SSRF | Não se aplica a site estático; vale para qualquer função de servidor que busque URL vinda do usuário. |

## Cabeçalhos de segurança (no servidor; o `<meta>` da página não cobre tudo)

- `Content-Security-Policy`: `default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:;
  font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none';
  upgrade-insecure-requests`. Com GA4, acrescente só: `script-src https://www.googletagmanager.com`;
  `img-src` e `connect-src https://*.google-analytics.com https://*.analytics.google.com https://*.googletagmanager.com`.
- `Strict-Transport-Security: max-age=31536000; includeSubDomains` (só ponha `preload` quando TODOS os subdomínios
  tiverem HTTPS; sair da lista de preload demora meses).
- `X-Content-Type-Options: nosniff` · `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()` (libere só o que o site usa).
- `frame-ancestors 'none'` na CSP + `X-Frame-Options: DENY` (navegadores antigos). `Cross-Origin-Opener-Policy: same-origin`.
- Teste: DevTools > Rede > cabeçalhos da resposta, e o console sem "Refused to load…". Ferramentas públicas de leitura de
  cabeçalhos (ex.: securityheaders.com, Mozilla Observatory) só olham o que o site já mostra para todos.
- Modelo pronto para Caddy: `F:/FenixApps/config/conhecimento/sites/caddy-seguro-proposta.md`. Cloudflare Pages: `dist/_headers`.

## SRI (script ou CSS de outro domínio)

`<script src="https://…/lib.min.js" integrity="sha384-…" crossorigin="anonymous" defer></script>`. Calcule o hash do
arquivo exato da versão fixa (ex.: `node -e "const c=require('crypto'),f=require('fs');console.log('sha384-'+c.createHash('sha384').update(f.readFileSync(process.argv[1])).digest('base64'))" lib.min.js`).
Script que muda sozinho (GA4, gtag) não aceita SRI: compense com CSP restrita ao domínio e consentimento.

## Cookies e armazenamento

- O site estático do Fênix não cria cookies próprios; o GA4 cria só depois do "Aceitar".
- Se precisar de cookie próprio (no servidor): `Secure; HttpOnly; SameSite=Lax; Path=/`, prefixo `__Host-`, prazo curto.
- Nunca guarde token, e-mail ou dado pessoal em `localStorage` (qualquer script da página lê).

## Segredos

- Antes de publicar: procure no projeto por `AIza`, `sk-`, `ghp_`, `PRIVATE KEY`, `senha`, `password`, `token` — o painel
  "Publicar site" já recusa `dist/` com isso. Chave vazada: troque a chave (apagar do código não basta: ela está no histórico).
- `.gitignore` com `.env*`, `dist/`, `.fenix/logs/`.

## Caddy endurecido (VPS)

- HTTPS automático do Caddy; redirecione `www` para o domínio principal (ou o contrário), sempre o mesmo.
- `header -Server`; `file_server` sem `browse`; bloqueie arquivos ocultos exceto `/.well-known/`
  (`@ocultos path /.* /*/.*` + `not path /.well-known/*` → `respond 404`); só `GET`/`HEAD` em site estático.
- Logs com rotação (`roll_size`, `roll_keep`). Atualize o Caddy e o sistema.
- SSH do servidor: só chave (sem senha), sem login direto do root, usuário próprio para publicar com permissão só na pasta do site.

## Checklist antes de publicar

- [ ] `node construir.js` sem erro (ele recusa inline) e `dist/` sem segredo, `.map`, `.env` ou `.git`.
- [ ] Console da prévia sem violação de CSP; links externos com `rel="noopener noreferrer"`.
- [ ] `config.js`: `url` https e `email` preenchidos (security.txt e sitemap dependem deles).
- [ ] Faixa de cookies funcionando (Recusar = nenhum pedido ao Google na aba Rede).
- [ ] Cabeçalhos do servidor conferidos depois de publicar. Versão anterior guardada ("Voltar versão").
- [ ] `revisao-seguranca` no diff desde a última publicação.
