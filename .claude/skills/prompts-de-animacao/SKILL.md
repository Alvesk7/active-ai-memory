---
name: prompts-de-animacao
description: Use quando for preciso escrever prompts de vídeo ou imagem para o Google Flow (Veo, Nano Banana) ou outro gerador, mantendo o mesmo personagem e estilo em todas as cenas.
---

# Prompts de animação consistentes

Objetivo: cada cena gerada parece parte do mesmo filme: mesmo personagem, mesma paleta, mesma câmera.

## 1. Ficha fixa (escreva uma vez e repita igual em todo prompt)

- **Personagem:** espécie ou idade, corpo, roupa, cores exatas, um detalhe marcante.
- **Estilo:** ex.: "3D cartoon, soft lighting, pastel palette, Pixar-like shading" (descreva, não cite estúdio ou marca).
- **Cenário base:** lugar, hora do dia, clima.

## 2. Um prompt por bloco de 8 s, em inglês

Ordem: `[ficha do personagem], [ação concreta], [cenário], [câmera], [luz], [estilo], 8 seconds, no text, no subtitles`

- **Ação:** um verbo principal por cena ("jumps into the puddle", não "plays and runs and laughs").
- **Câmera:** close-up, medium shot, wide shot, slow dolly in, low angle.
- **Continuidade:** quando a cena continua a anterior, comece com "Continuing from the previous shot,".

## 3. Imagem inicial (opcional, Nano Banana)

Gere primeiro o quadro inicial de cada cena com a mesma ficha. Use-o como imagem de partida do vídeo para travar o visual.

## Checklist

- [ ] A ficha está idêntica em todos os prompts.
- [ ] Sem texto, logotipo ou legenda pedidos na imagem.
- [ ] Sem nomes de personagens, marcas ou artistas reais.
- [ ] Cada prompt cabe em 8 segundos de ação.
