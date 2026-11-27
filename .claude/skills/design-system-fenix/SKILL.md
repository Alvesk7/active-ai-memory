---
name: design-system-fenix
description: Use ao criar ou polir telas, sites, painéis e componentes da Fênix Nexa (web, app ou painel do servidor) e sempre que pedirem "mais bonito", "mais profissional", "sem cara de IA", micro-interações, animações de interface ou padronizar o visual. Aplica a marca (tokens --fn-*), componentes, movimento e um checklist anti-visual-genérico, conferido por fotos. Em tarefas visuais, esta skill tem prioridade sobre regras de economia de código.
---

# Design system da Fênix Nexa

Fonte da verdade da marca: `F:/FenixStudio/Marca Fenix Nexa/` (`guia-da-marca.html`, `tokens.css`, `logo-final/`).
Complementa: `sites-estaticos` (estrutura, SEO, desempenho de site), `frontend-design` (direção visual geral),
`game-ui-ux` (HUD e menus de jogo). Esta skill cuida de **consistência e polimento**.

## 1. Marca (nunca improvisar)
- Cores, fontes, raios e sombras **só** pelas variáveis `--fn-*` (copie o `tokens.css` para o projeto). Cor fixa no CSS é
  erro, exceto em gradientes da própria marca.
- Brasa Nascente (`#FF8A3D → #F25A1D`) é o destaque: um elemento principal por tela (botão primário, número-chave).
  Turquesa Nexo (`--fn-nexo-*`) para estado "ok/ativo" e apoio. Neutros grafite para o resto.
- Tipografia: Onest (títulos 700, texto 400–500), JetBrains Mono só para código, números técnicos e rótulos curtos.
  Mínimo 16 px no texto corrido; rótulos pequenos nunca abaixo de 12,5 px.
- Logo: símbolo da fênix + "FÊNIX NEXA"; nunca esticar, recolorir fora do guia ou pôr sobre fundo que reduza o contraste.
- Claro e escuro: os dois definidos nos tokens; `body` sempre com fundo explícito.

## 2. Layout
- Grade de 4/8 px; espaço generoso entre seções (64–112 px no desktop, metade no celular).
- Largura de leitura ≤ 70 caracteres; cartões com respiro interno 20–32 px.
- Hierarquia: 1 título principal por tela, 1 ação principal, ações secundárias com menos peso.
- Responsivo de 360 a 1440 px sem rolagem horizontal; no celular, conteúdo antes de decoração.

## 3. Componentes padrão
Botão (primário Brasa, secundário contorno, link), cartão, chip/selo, campo de formulário com rótulo visível e erro em
texto, aviso (info/ok/atenção/perigo), tabela responsiva (rolagem própria), medidor/indicador, abas, modal, toast.
Cada componente tem: estado normal, **hover**, **foco visível** (anel de 2 px `--fn-foco`), ativo, desabilitado e carregando.

## 4. Movimento e micro-interações
- Duração: 120–200 ms (hover, toque), 200–320 ms (modal, menu, troca de aba). Curva padrão `cubic-bezier(.2,.7,.2,1)`.
- Só `transform` e `opacity` (não animar `width/height/top`). Nada piscando ou em laço infinito chamativo.
- Feedback em toda ação: botão pressionado, carregando com indicador, sucesso/erro com mensagem clara.
- Modais e menus entram com leve deslocamento + opacidade; fecham com Esc e clique fora; o foco volta ao botão de origem.
- `@media (prefers-reduced-motion: reduce)`: desliga animações decorativas.

## 5. Checklist anti-"cara de IA" (antes de entregar)
- [ ] Usa arte e conteúdo **reais** do projeto (personagens, telas, números verdadeiros), não ilustração genérica.
- [ ] Nada de gradiente roxo-azul genérico, emojis como ícones principais, sombras exageradas ou cartões todos iguais.
- [ ] Ícones de um único estilo (traço ou preenchido), mesmo peso e tamanho.
- [ ] Textos curtos e específicos ("Conheça os 16 heróis"), nunca frases vagas ("Transforme sua experiência").
- [ ] Alinhamentos e espaçamentos consistentes (confira as bordas esquerdas das seções).
- [ ] Contraste WCAG AA (texto 4,5:1; elementos gráficos 3:1).
- [ ] Estados de hover/foco/vazio/erro/carregando existem.

## 6. Conferência por fotos (obrigatória)
Tire fotos headless em **1440 px e 390 px**, claro e escuro, e **olhe** cada uma antes de dizer que terminou. Compare
com a versão anterior quando for ajuste. Salve em `conferencia/` do projeto.

## 7. Segurança visual
Nunca escreva dado vindo de fora com `innerHTML`; use `textContent`/criação de elementos. Sem script ou estilo inline
(a CSP dos projetos bloqueia).
