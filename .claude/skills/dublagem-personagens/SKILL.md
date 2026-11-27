---
name: dublagem-personagens
description: Use quando pedirem vozes, dublagem, falas, gritos ou bordões de personagens de jogo ou app (japonês, inglês ou português). Cria vozes próprias por descrição no Voice Studio local (VoxCPM2, uso comercial liberado), gera falas curtas em OGG para o Godot e segue as regras de licença.
---

# Dublagem de personagens (vozes próprias, uso comercial)

## Licença primeiro (não negocie)
- Só o motor **VoxCPM2** (Apache-2.0, uso comercial liberado). As ferramentas de voz do `fenix-midia` já recusam o resto.
- **Proibido** em assets de jogo/app: OmniVoice (motor padrão do Voice Studio, licença **não comercial** CC-BY-NC),
  vozes **Edge/Microsoft** (não licenciadas para redistribuir), ElevenLabs/serviços sem licença de redistribuição,
  e **clone de pessoa real**, de dublador ou de personagem de terceiros.
- Falas **originais**: nada de bordão de anime, filme, jogo ou personagem famoso.
- Detalhe e fontes: `F:/FenixApps/ferramentas/voicestudio/LICENCA-USO-COMERCIAL.md`. Nos créditos do jogo:
  "Vozes geradas por IA com VoxCPM2 (OpenBMB, Apache-2.0)".

## Ferramentas (MCP `fenix-midia`)
1. `voz_status` — liga o Voice Studio e diz se o VoxCPM2 está pronto. Se não estiver, **pare e pergunte à pessoa**
   (instalar = ~5 GB pelo Model Manager do Voice Studio, ~8 GB de VRAM). Nunca troque de motor por conta própria.
2. `criar_voz_personagem` — nome + **descrição de atributos** (de preferência em inglês) + idioma da amostra + `personagem`
   (em jogo, o nome do sprite). Grava a amostra em `.fenix/vozes/<id>/referencia.wav` e o perfil que fixa o timbre.
3. `gerar_fala` — texto já no idioma, voz, idioma (`ja`|`en`|`pt`), `estilo` (emoção, em inglês) e `tipo`.
   Sai em `assets/vozes/<personagem>/<idioma>/<id>.ogg` (silêncio cortado, volume -16 LUFS, OGG Vorbis mono 44,1 kHz)
   e entra em `assets/vozes/<personagem>/falas.json`.
4. `listar_vozes` — o que já existe no projeto.

## Como descrever uma voz (coerente com o personagem)
Use: gênero, idade aproximada, timbre (grave/agudo, rouco, limpo), energia, ritmo, atitude. Ligue ao elemento/arquétipo.
- Herói jovem de fogo: `young man around 18, bright energetic tenor, confident, playful, slight rasp when shouting`.
- Guerreira calma de gelo: `woman in her late 20s, low cool mezzo voice, calm, precise, few words`.
- Gigante de pedra: `big middle-aged man, very deep slow bass voice, warm, heavy breathing`.
Nunca escreva "soa como X", "imitando Y", "voz do dublador Z". Teste 2–3 seeds e deixe a **pessoa escolher** ouvindo.

## Falas de luta (curtas: 0,5 a 2 s)
| tipo | quando toca | exemplo de estilo |
|---|---|---|
| `provocacao` | botão de provocar | `cocky teasing laugh`, `calm taunting` |
| `comemoracao` | acerto bom, combo | `excited cheer` |
| `golpe` | golpe especial | `shouting with full power` |
| `dano` | levou golpe forte | `short pained grunt, out of breath` |
| `vitoria` | fim da luta, venceu | `proud, relieved` |
| `derrota` | perdeu | `exhausted, frustrated` |
- Mesmo sentido nos dois idiomas, mas **escrito por quem fala o idioma**: japonês natural de jogo (curto, com ！),
  inglês curto e direto. Evite nomes próprios difíceis de pronunciar.
- **Japonês: o motor lê kanji errado** (爆ぜろ virou "bakuzero"). Mande ao `gerar_fala` o texto com **kana** nas
  palavras difíceis (ex.: ほのおよ、はぜろ！) e mostre o kanji só na tela. Japonês sai mais longo: escreva curto.
- Confira cada fala antes de pôr no jogo: duração, volume e uma transcrição (Whisper do Voice Studio,
  `/v1/audio/transcriptions`) no idioma certo; no japonês compare a LEITURA em hiragana, não a grafia.
  Ruim: refaça com outra `seed` (no máximo 2 vezes); continuou ruim: reescreva a frase.
- Exemplo pronto de linha de produção (roteiro → vozes → conferência → tabela → página para ouvir):
  `F:/FenixApps/projetos/fenix-heroes/tools/vozes/` (produzir.py, montar_tabela.py).
- 2 variações por tipo já evitam repetição; mais que 4 só pesa o APK.
- Gere as falas de um personagem em sequência (mesma voz, mesmo seed).

## No Godot 4
- Barramento próprio `Voz` (Project › Audio Buses, ou `AudioServer.add_bus` em código) e a música abaixa ~8 dB durante a fala (ducking).
- Um `AudioStreamPlayer` de voz por cena de luta; nova fala corta a anterior do mesmo personagem.
- Botão de provocação com **recarga** (ex.: 4 s) para não virar spam; no online, a fala é só local (não manda áudio pela rede).
- Configuração `Voz: Japonês / Inglês / Os dois (alternando) / Desligada`, salva em `ConfigFile` (`user://`).
- Carregue pelo `falas.json` (ou uma tabela `.tres`) por `tipo` e `idioma`; `load()` dos OGG só quando a luta começa.
- OGG Vorbis já vem pronto (`loop` desligado na importação). Peso típico: 10–25 KB por fala.

## Antes de dizer que terminou
- `listar_vozes` conferido; os caminhos usados no código são exatamente os devolvidos por `gerar_fala`.
- A pessoa ouviu e aprovou as vozes antes de gerar para o elenco inteiro (comece por 2–3 personagens).
- Créditos com a linha do VoxCPM2; nada de Edge/OmniVoice em `assets/`.
