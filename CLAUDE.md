# video-factory — instruções para o Claude

Sistema de edição de vídeos curtos do Abraão. Responder em português do Brasil.

## Regras
- Todo vídeo vira `projetos/<nome>.json`. Ajuste pedido pelo usuário = editar o JSON e re-renderizar, não reescrever código.
- Código novo só quando faltar um recurso; se criar, deixe genérico (parâmetro no JSON), nunca específico de um vídeo.
- Padrões por tipo de projeto em `tipos.json` (prioridade: tipo < perfil < projeto).
- Perfis de canal em `perfis/` (ex.: `bufaclips`): `"perfil": "nome"` no projeto.json aplica os padrões; o projeto sobrescreve.
- Looks em `looks/`, estilos em `estilos/` (ganchos/CTAs por editoria em `estilos/ganchos.json`). Os aprovados são base mínima, não limite: proponha novos quando o vídeo pedir, e salve como preset se o usuário aprovar.
- Medir antes de ajustar cor (`analisar.py`). Não clarear vídeo claro.
- Vídeos/músicas nunca entram no git. No projeto.json, `entrada`/`musica.arquivo` apontam para o anexo da sessão.
- Não fazer espelhamento/ruído pra driblar direitos autorais em vídeo de terceiros.
- Commit ao fim de cada entrega aprovada (projeto.json + presets novos).

## Narração (ElevenLabs, pelo conector Elevenlabs_MCP — sem chave de API)
1. Voz: apelido em `vozes.json` (voice_id só de lá ou do `creative_list_voices`). Modelo `eleven_v4`.
2. Gerar: `creative_generate_speech` (texto exato do roteiro). Pegar a versão escolhida com `creative_get_generations` → baixar o `preview_url`/`full_res_url` com curl para `saida/<nome>/narracao.mp3`.
3. Legenda: `python3 pipeline/narracao.py saida/<nome>/narracao.mp3 "<mesmo texto>" saida/<nome>/narracao_palavras.json`.
4. No projeto.json: `"narracao": {"arquivo": ..., "texto": ..., "voz": "fabiano", "palavras": ...}`. Com imagem ou áudio original desligado, o vídeo dura o tamanho da narração (curto repete em loop); a música faz ducking sob a voz.
5. Créditos: conferir com `account_get_usage` antes de lote. Plano grátis não permite uso comercial (avisar antes de postar).

## Vídeo ilustrado (tipo "criar", skill /criar)
1. Roteiro em `cenas` (texto exato + prompt + destaque + movimento) → aprovação do usuário antes de gastar crédito.
2. Narração do texto completo (seção acima) → `narracao_palavras.json`.
3. Imagens: `creative_generate_image`, prompt = `estilos/imagem/<estilo>.json` prefixo + cena + sufixo, 9:16, mesmo flow_id, 1 por cena; baixar para `saida/<nome>/cenas/NN.png`.
4. `python3 pipeline/cenas.py projetos/<nome>.json saida/<nome>/` → `cenas.mp4` + `cenas_tempos.json` (cada cena dura o trecho da narração dela).
5. `entrada` = `saida/<nome>/cenas.mp4` → `base.py` → `render.py` (destaques viram letreiros sozinhos).
   Padrões do tipo `criar` em `tipos.json`: **velocidade 1.75** (narração acelera junto, mantendo o tom), tela cheia, sem áudio original. Só mude se o usuário pedir.
6. Sem texto dentro das imagens; pessoas reais só em silhueta; fatos com fonte.

## Ordem
1. `bash setup.sh` (1x por sessão; `--sem-whisper` se o vídeo não tem fala)
2. `python3 pipeline/analisar.py <video> saida/<nome>/` -> ler analise.json e folha.jpg
3. `python3 pipeline/transcrever.py <video> saida/<nome>/palavras_orig.json` (se tem fala)
4. Montar `projetos/<nome>.json` (ver exemplos em projetos/ e docstrings de base.py/render.py)
5. `python3 pipeline/base.py projetos/<nome>.json saida/<nome>/`
6. `python3 pipeline/render.py projetos/<nome>.json saida/<nome>/ --quadros 2,15,30` -> conferir
7. `python3 pipeline/render.py projetos/<nome>.json saida/<nome>/` -> entregar com SendUserFile
8. Após o ok do usuário: salvar no Drive (regras em `drive.json`).
   - `.drive.env` não está no git: peça `VF_DRIVE_URL` e `VF_DRIVE_KEY` ao usuário (ou leia das instruções do projeto) e crie o arquivo.
   - `python3 pipeline/drive.py nomes --tema "..." [--cortes "a|b"] [--modelo]` -> nomes com o número certo.
   - `python3 pipeline/drive.py enviar <arquivo> --pasta originais|modelos|editados --nome "Video NN - tema.mp4"` (ajuste de vídeo já salvo: `--substituir`).
   - Guardar `"drive": "Video NN"` no projeto.json e fazer o commit.
