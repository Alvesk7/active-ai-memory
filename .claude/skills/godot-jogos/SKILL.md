---
name: godot-jogos
description: Use em projetos de jogo Godot 4 do Fênix Apps (project.godot na pasta) para criar mecânicas, cenas, controles por toque, fases, pontuação, sons e otimização para celular.
---

# Jogos leves e otimizados no Godot 4 (celular)

## Antes de tudo: memória
- Lições de TODOS os jogos do Fênix: `F:/FenixApps/config/conhecimento/jogos/LICOES-JOGOS.md`. Leia antes de começar, porque ali estão erros que já custaram caro (escala de sprite, fundo do recorte, online dessincronizando, balanceamento, peso do APK).
- Memória deste projeto, em camadas: sempre `.fenix/ESTADO.md` e `.fenix/memoria/INDICE.md`; das áreas (`codigo.md`, `arte.md`, `animacao.md`, `online.md`, `testes.md`, `decisoes.md`), só a que a tarefa toca. Tarefas em `.fenix/TAREFAS.md`. O Fênix cria o que faltar (`node core/memoria-projeto.js garantir <pasta>`).
- Ao terminar: atualize o ESTADO.md e ponha 1 linha na área certa (`bug → causa → correção → arquivo`). Se a lição serve para outro jogo, acrescente-a também no LICOES-JOGOS.md ("lição → por quê → de onde veio").

## Estrutura
- Uma cena por coisa reaproveitável (jogador, inimigo, item, fase, menu). Cena principal em `res://main.tscn`.
- Scripts GDScript 4 com tipos (`var vida: int = 3`). Sinais para comunicar cenas, nada de buscar nós por caminho longo.
- Dados do jogo (pontos, fases liberadas) salvos com `ConfigFile` em `user://`.

## Controles por toque
- `InputEventScreenTouch` para tocar e soltar, `InputEventScreenDrag` para arrastar. Botões na tela com `TouchScreenButton`.
- Área de toque grande (no mínimo 96 px na base 720x1280). Sempre funcionar também com mouse (já emulado no projeto).

## Desempenho (prioridade em celular)
- Renderizador Mobile (já ligado). Prefira 2D; 3D só com poucos objetos e sem sombras em tempo real.
- Reaproveite objetos (pool) para tiros, moedas e partículas; não crie e destrua a cada quadro.
- Física em `_physics_process`; lógica pesada fora de `_process`. Desligue processamento de nós fora da tela (`VisibleOnScreenEnabler2D`).
- Texturas em potência de 2 e pequenas; atlas para sprites; áudio em .ogg.
- Meta: 60 quadros por segundo num celular intermediário.

## Arte sem custo
- Formas desenhadas em código (`_draw`) e Polygon2D para protótipo; depois sprites próprios. Nunca usar arte com direitos de terceiros.

## Antes de dizer que terminou
- Rode a conferência (`godot --headless --path . --quit-after 30`) e corrija todo SCRIPT ERROR. Explique como testar no botão "Rodar o jogo".

## Índice: skills de aprofundamento (biblioteca do Fênix)
Para o detalhe técnico, leia a skill certa (no máximo 2 ou 3 por pedido). Ficam na biblioteca do Fênix
(`<pasta do Fênix>/skills/<nome>/SKILL.md`) e, quando ligadas no projeto, em `.claude/skills/<nome>/`. São de
[awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) (Apache-2.0, em inglês, Godot 4.7).
- Linguagem e estrutura: `godot-gdscript`, `godot-nodes-scenes`, `godot-signals-groups`, `godot-resources` (cartas, heróis e itens como `.tres`).
- Tela e toque: `godot-ui-control`, `game-ui-ux` (áreas seguras, escala), `input-systems`.
- Movimento e mundo: `godot-2d-movement`, `godot-physics`, `godot-tilemap`, `godot-animation`, `godot-shaders`, `game-feel`.
- Som: `godot-audio`, `audio-design`. Vozes e falas dos personagens (JP/EN, licença comercial): `dublagem-personagens` (ferramentas de voz do `fenix-midia`). Salvar: `save-systems`. IA de inimigos: `game-ai`.
- Gênero: `card-game` (cartas e baralho), `rpg` (atributos e progressão), `puzzle`.
- Desempenho, testes e entrega: `performance-optimization`, `godot-gdscript-headless-testing`, `godot-export`.
- Online por LAN/ENet: `godot-multiplayer`. Online com ranking e moedas segue `online-competitivo` e `servidor-seguro` (o servidor é o juiz).
- Planejar: `prototype-fast`, `game-docs`. Arte: `create-game-assets` (para gerar a imagem use a ferramenta `fenix-midia`).

Regras do Fênix valem acima delas: celular em pé, toque primeiro, sem C#, sem plugins sem perguntar. Os scripts `.py` e os
`.gd` de exemplo dessas skills foram retirados na revisão de segurança: onde a skill mandar rodar um deles, faça a conferência
com o `godot --headless` acima.
