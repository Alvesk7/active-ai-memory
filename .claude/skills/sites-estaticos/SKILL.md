---
name: sites-estaticos
description: Use ao criar ou melhorar um site estático (HTML, CSS e JS puro) do Fênix — páginas, visual com a marca, responsivo, acessibilidade WCAG AA, SEO e Open Graph, desempenho (Core Web Vitals, WebP, lazy), GA4 com consentimento LGPD, deploy estático (Caddy ou Cloudflare Pages) e conferência por fotos headless.
---

# Sites estáticos bonitos e rápidos

Objetivo: um site que carrega em menos de 2 s no 4G, funciona sem JavaScript para ler o conteúdo, é bonito com a marca e
passa em acessibilidade, SEO e segurança. Para segurança use também `seguranca-web`; antes de publicar, `revisao-seguranca`.

## Estrutura do projeto do Fênix (não mude)

- `src/` = páginas `.html`, `css/`, `js/`, `img/`. `config.js` = nome, url, e-mail, GA4, redes. `node construir.js` → `dist/`.
- O `construir.js` preenche `{{NOME}}`, `{{DESCRICAO}}`, `{{URL}}`, `{{CANONICO}}`, `{{CSP}}`, `{{ANO}}`, `{{IDIOMA}}`, `{{EMAIL}}`;
  gera `robots.txt`, `sitemap.xml`, `/.well-known/security.txt`, `_headers` e `js/config.js`; recusa script/estilo inline.
- Página nova = arquivo novo em `src/` (copie o `<head>` do `index.html`, troque título e descrição). Endereço limpo:
  `src/contato.html` vira `/contato`.
- Nunca edite `dist/`. Nunca acrescente dependência, framework, CDN ou fonte do Google Fonts (a fonte da marca já vem local).

## Visual com a marca

1. Cores, fontes, raios: só `var(--fn-*)` de `css/marca.css` (tokens Fênix Nexa: Brasa `--fn-marca`, Nexo `--fn-destaque`,
   Grafite nos neutros, fonte Onest). Tema escuro automático por `prefers-color-scheme`; teste os dois.
2. Hierarquia: um `h1` por página, títulos curtos, parágrafos de até 3 linhas no celular, largura de leitura ~65 caracteres.
3. Respiro generoso (seções com 48–96 px), grade com `grid`/`flex`, cantos `--fn-raio`, sombras leves. Um único botão
   principal por seção, com verbo ("Pedir orçamento"), alvo de toque ≥ 44×44 px.
4. Imagens próprias ou geradas pelo Fênix (ferramenta `fenix-midia`, pasta `assets/`); nunca personagens ou marcas de terceiros.
5. Responsivo de 360 px a 1440 px, mobile first; `clamp()` para tamanhos de fonte; nada de rolagem horizontal.

## Acessibilidade (WCAG 2.2 AA)

- Contraste: texto ≥ 4,5:1, texto grande e ícones ≥ 3:1 (os tokens já foram calculados; não invente cores).
- HTML semântico: `header`, `nav`, `main`, `footer`, `section` com título, listas de verdade, `button` para ação e `a` para navegação.
- `lang` certo, link "Pular para o conteúdo", foco visível (`:focus-visible`), ordem de tabulação natural.
- Toda imagem com `alt` (decorativa: `alt=""`); formulário com `label` ligado ao campo, erro em texto (não só cor).
- Respeite `prefers-reduced-motion`. Nada que pisque mais de 3 vezes por segundo.

## SEO e compartilhamento

- `title` (≤ 60 caracteres) e `meta description` (≤ 155) únicos por página; `link rel="canonical"`.
- Open Graph (`og:title`, `og:description`, `og:url`, `og:image` 1200×630 em `src/img/og.png`) e `twitter:card`.
- Dados estruturados JSON-LD (`<script type="application/ld+json">`, permitido pela CSP porque não executa): `Organization`
  ou `LocalBusiness` com nome, url, logo e redes — só dados que a pessoa confirmou.
- `config.js` com `url` preenchida antes de publicar (sitemap e canonical dependem dela). 404 com `noindex`.
- Textos reais, sem "lorem ipsum" e sem números ou depoimentos inventados (skill `textos-de-marketing`).

## Desempenho (Core Web Vitals: LCP < 2,5 s, INP < 200 ms, CLS < 0,1)

- Imagens em WebP (ou AVIF) no tamanho exibido, com `width` e `height` (evita CLS) e `loading="lazy"` + `decoding="async"`
  abaixo da dobra; a imagem principal do topo SEM lazy e com `fetchpriority="high"`.
- `srcset`/`sizes` para telas diferentes. SVG para ícones e logo.
- CSS num arquivo, JS com `defer`, nada que bloqueie a renderização. Fonte local com `font-display: swap` e `preload`.
- Página inicial com menos de 500 KB no total. Sem vídeo de fundo pesado; se tiver vídeo, `preload="none"` e capa.

## GA4 e consentimento (LGPD)

- `config.js` → `ga4: ''` = nada do Google carrega e a faixa de cookies não aparece.
- Com ID (`G-…`): o modelo já faz Consent Mode v2 com tudo **negado** por padrão; o `gtag.js` só é baixado depois do
  "Aceitar"; "Recusar" não carrega nada; o link "Cookies" do rodapé reabre a escolha. Anúncios ficam negados.
- O `construir.js` libera na CSP só os domínios do Google Analytics quando há ID. Não cole o snippet do Google no HTML
  (é inline e a CSP bloqueia). Atualize `privacidade.html` se mudar o que é coletado.

## Conferência por fotos (antes de dizer que terminou)

1. `node construir.js` sem erro.
2. Pelo MCP `playwright`, na prévia (`.fenix/previa.json`): fotos em 390×844 e 1280×800, claro e escuro; percorra todos os
   links; leia o console (zero erros, zero violação de CSP).
3. Teclado: Tab do começo ao fim, foco sempre visível. Zoom de 200% sem cortar texto.
4. Diga o que conferiu e o que não deu para conferir.

## Deploy estático

- **Fênix:** painel "Publicar site" (envia para `<pasta>.novo`, confere, troca e guarda `<pasta>.antigo`; você confirma os
  comandos). A IA não roda ssh/scp.
- **Caddy:** `file_server` com `try_files {path} {path}.html {path}/index.html`, `handle_errors` servindo `/404.html`,
  `encode zstd gzip` e o bloco `header` da skill `seguranca-web`. Cache longo para `css/js/img` com nome versionado;
  HTML com `Cache-Control: no-cache`.
- **Cloudflare Pages:** pasta de saída `dist`, comando `node construir.js`; o `_headers` gerado já leva os cabeçalhos.
