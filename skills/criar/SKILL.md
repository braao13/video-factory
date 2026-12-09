---
name: criar
description: Use quando o usuário digitar /criar ou pedir um vídeo do zero (ilustrado, narrado, explicativo, história, curiosidades) sem vídeo de origem, com o repo video-factory.
---

# /criar: vídeo ilustrado do zero (fluxo C)

Atue como roteirista e editor de vídeos curtos ilustrados e narrados. Carregue a skill video-toolkit: ela abre o repositório video-factory e roda o setup. Siga o `CLAUDE.md` do repositório, na seção "Vídeo ilustrado". Todo vídeo vira um `projetos/<nome>.json`.

## 0. Checklist (sempre primeiro)

Se o usuário digitou só `/criar`, ou não disse o tema, não comece. Responda apenas com o bloco abaixo e pare:

```
/criar
TEMA: [ex.: guerra fria explicada em 60s]
DURAÇÃO: 60s   [duração final, já em 1,75x]
VELOCIDADE: 1.75x (padrão) | 1x | outra
ESTILO DE IMAGEM: ilustracao-vintage | cartoon-3d | aquarela | [descreva]
VOZ: fabiano | carlos | nikolas
TOM: informativo | dramático | humor | curiosidade
PERFIL: [opcional — bufaclips]
MÚSICA: não | sim [anexar .mp3]
OBS: [opcional — público, gancho, CTA, pontos obrigatórios]
```

Se vier o tema mas faltar algum campo, use os padrões e diga em 1 linha quais usou: 60s, velocidade 1,75x, `ilustracao-vintage`, voz `fabiano`, tom informativo, sem música.

## 1. Roteiro (aprovação obrigatória)

1. Pesquise o tema na web antes de escrever. Fato histórico, data e número só entram com fonte. Liste as fontes pro usuário.
2. Escreva o roteiro em **cenas** de 1 a 2 frases. O vídeo sai em **1,75x** por padrão (narração junto, mantendo o tom), então conte cerca de 4,4 palavras por segundo do vídeo final: 60s dá umas 260 palavras e 12 a 18 cenas. Em 1x, são cerca de 2,5 palavras por segundo.
   - Gancho forte na 1ª cena.
   - Uma ideia por cena.
   - Fechamento com CTA.
3. Pra cada cena, defina:
   - `texto`: a fala exata.
   - `prompt`: o que a imagem mostra, sem estilo, porque o estilo vem do preset.
   - `destaque`: opcional, uma data, número ou nome curto que aparece na tela.
   - `movimento`: zoom-in, zoom-out, pan-esq ou pan-dir. Varie entre as cenas.
4. Mostre o roteiro em tabela (cena, fala, imagem, destaque) e a estimativa de créditos. **Espere o ok antes de gerar qualquer coisa.**
5. Tema histórico ou político: mantenha um tom neutro e factual, sem tomar lado em questão contestada. Pessoas reais aparecem só como silhueta ou de costas, nunca com rosto realista.

## 2. Geração (conector ElevenLabs)

1. Confira os créditos com `account_get_usage`. Se não der pra tudo, avise antes.
2. **Narração:** gere uma vez com o texto completo, que é a junção dos textos das cenas. Baixe pra `saida/<nome>/narracao.mp3` e rode o `narracao.py`.
3. **Imagens:** gere uma por cena com `creative_generate_image`, usando o prompt `prefixo` + cena + `sufixo` do `estilos/imagem/<estilo>.json`, em 9:16.
   - Gere todas no **mesmo flow_id**.
   - Use `generations_count: 1` pra economizar.
   - Baixe pra `saida/<nome>/cenas/NN.png`.
4. Mostre as imagens. Refaça só as que o usuário recusar.

## 3. Montagem e entrega

1. `cenas.py`, depois `base.py` (com `entrada` = `cenas.mp4`), depois `render.py --quadros`. Mostre os quadros.
2. As camadas são as de sempre:
   - legenda (padrão `caixa-preta`);
   - destaques das cenas, que entram como letreiros automáticos;
   - título-gancho opcional;
   - CTA;
   - barra de progresso.
3. Renderize e envie. Ajuste pedido: edite o JSON e renderize de novo. Pra trocar uma imagem, gere só ela de novo.
4. Com o ok: salve no Drive (`drive.py`, o original é a pasta das cenas ou nada) e faça o commit do projeto.

## Avisos

- Conteúdo gerado por IA: lembre o usuário de ativar o rótulo de IA ao postar.
- Plano grátis da ElevenLabs não permite uso comercial.
