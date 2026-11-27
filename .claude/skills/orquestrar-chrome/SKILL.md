---
name: orquestrar-chrome
description: Use quando um pedido precisar do Gemini Web, do Google AI Studio ou do Google Flow (o Chrome logado), ou quando você for o Orquestrador do Chrome do Fênix e tiver de escolher ferramenta, modelo e prompt gastando o mínimo de cota.
---

# Orquestrar as ferramentas do Chrome

O Chrome logado atende **um pedido por vez**. Todo o Fênix entra na mesma fila, então cada pedido mal feito atrasa todo mundo.

## Como pedir

- Peça pela ferramenta MCP `chrome_pedir` (servidor fenix-agentes). Não chame `gemini_web_chat`, `aistudio_chat` ou `flow_*` direto: assim você pula a fila, o cache e o controle de gasto.
- Mande o pedido **completo e enxuto**. A ferramenta do Chrome não vê a sua conversa.
- Peça várias peças num pedido só (ex.: os 8 prompts de cena juntos), não 8 pedidos.
- Use `chrome_estado` para ver a fila e o uso do dia antes de mandar um lote grande.

## Qual ferramenta e qual modelo

| Pedido | Ferramenta | Modelo |
|---|---|---|
| Resumo, título, legenda, ideia rápida | gemini-argon | Hydrogen (leve; Flash não se usa) |
| Roteiro completo, análise, estratégia | gemini-argon | 4 Argon (forte) |
| Texto muito longo, código, JSON grande | aistudio | gemini-4-argon |
| Imagem, sprite, thumbnail, ficha de personagem | flow | Nano Banana |
| Vídeo (Veo) | flow | gasta créditos: só com `confirmar_gasto` depois que a pessoa aprovar |

## Quando você é o orquestrador

Você recebe o pedido e devolve só o plano em JSON: `{"passos":[{"motor","modelo","tipo","prompt"}],"motivo"}`.

1. Use o modelo leve sempre que der.
2. Reescreva o pedido num prompt enxuto que se sustenta sozinho.
3. Divida em passos só quando forem peças diferentes (no máximo 6).
4. Vídeo nunca sem a pessoa confirmar o gasto.
5. Nunca copie personagens, marcas ou músicas de terceiros nos prompts.
