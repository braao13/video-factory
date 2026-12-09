# Como usar o video-factory

Sistema de edição de vídeos curtos (TikTok, Reels, Shorts) operado pelo **Claude** (claude.ai). Você manda o vídeo no chat, o Claude analisa, corta, colore, legenda e devolve o MP4 pronto — e pode salvar tudo organizado no seu Google Drive.

Dois fluxos:

- **`/corte`** — cortes de um vídeo longo (podcast, live, entrevista). Você escolhe quantos cortes, a duração e, se quiser, os minutos exatos.
- **`/edicao`** — edição de um vídeo seu: limpeza de erros e pausas, cor, áudio, legenda, música, texto na tela.

---

## 1. O que você precisa

1. Conta no **Claude** com execução de código (o Claude precisa rodar comandos).
2. Conta no **GitHub**.
3. (Opcional) **Google Drive**, se quiser salvar os vídeos automaticamente.

---

## 2. Instalação (uma vez só, ~15 min)

### Passo 1 — Faça um fork do repositório

No topo desta página, clique em **Fork**. Você ganha uma cópia sua (ex.: `seu-usuario/video-factory`) onde o Claude vai guardar o histórico das suas edições.

> Dá pra usar sem fork (o repo é público e o Claude consegue baixar), mas aí ele não consegue salvar seus projetos — o passo de commit falha. Com fork, tudo fica no seu histórico.

### Passo 2 — Aponte as skills para o seu fork

Na pasta [`skills/`](skills/) estão os 3 arquivos que ensinam o Claude a usar o sistema:

| Skill | Para que serve |
|---|---|
| `video-toolkit` | o motor: baixa o repo, instala tudo, roda o pipeline |
| `corte` | o comando `/corte` |
| `edicao` | o comando `/edicao` |

No **seu fork**, abra cada `SKILL.md`, clique no lápis (editar) e troque `braao13/video-factory` por `seu-usuario/video-factory`. Salve (commit).

### Passo 3 — Instale as skills no Claude

Baixe os 3 `SKILL.md` do seu fork e suba cada um no Claude em **Configurações → Capacidades → Skills**.

### Passo 4 — Libere o Claude

No Claude, em **Configurações**:

1. **Conectores → GitHub**: conecte sua conta (precisa ter acesso ao seu fork).
2. **Capacidades → Permitir acesso de rede externo**: ligado, com **Todos os domínios** (ou pelo menos npm, PyPI e GitHub).

### Passo 5 (opcional) — Google Drive

Pra o Claude salvar original, modelo e editado com numeração ligada (`Video 05 - tema.mp4` em cada pasta):

1. No Drive, crie uma pasta com 3 subpastas: **VIDEOS ORIGINAIS**, **VIDEOS MODELOS**, **VIDEOS EDITADOS**. Copie o ID de cada uma (é o código no fim do link da pasta).
2. No seu fork, troque os 3 IDs em [`drive.json`](drive.json) e em [`drive/apps_script.gs`](drive/apps_script.gs) (bloco `PASTAS`).
3. Abra **script.google.com** → **Novo projeto** → cole o conteúdo de `drive/apps_script.gs` → salve (Ctrl+S).
4. **Configurações do projeto** (engrenagem) → **Propriedades do script** → adicione `CHAVE` com uma senha longa qualquer.
5. No editor, escolha a função **`autorizar`** → **Executar** → aceite as permissões (*Avançado → Acessar → Permitir*; o aviso aparece porque o script é seu e não foi verificado pelo Google).
6. **Implantar → Nova implantação → App da Web** — *Executar como: Eu*, *Quem pode acessar: Qualquer pessoa* → copie a URL que termina em `/exec`.
7. Guarde URL e chave **fora do GitHub** — nas instruções de um Projeto no Claude:

   ```
   DRIVE: VF_DRIVE_URL=<sua url /exec> | VF_DRIVE_KEY=<sua chave>
   ```

> Quem tiver a URL + a chave consegue gravar nessas 3 pastas. Nunca coloque os dois no repositório.

### Passo 6 (recomendado) — Crie um Projeto no Claude

Crie um Projeto (ex.: "Cortes") e cole nas instruções:

```
Projeto de edição de vídeos curtos (TikTok, Reels, Shorts).
- Toda edição usa o repositório <seu-usuario>/video-factory através das skills video-toolkit, /corte e /edicao. Sempre clone o repo e siga o CLAUDE.md dele.
- Se eu mandar um vídeo sem comando, pergunte em 1 linha se é /corte ou /edicao.
- Antes do render final, mostre os quadros e a comparação antes/depois da cor.
- Commit no repositório só depois do meu ok.
- Respostas curtas e diretas, em português.

DRIVE: VF_DRIVE_URL=... | VF_DRIVE_KEY=...
```

Faça seus cortes em chats **dentro desse Projeto**.

---

## 3. Uso no dia a dia

### Cortes de vídeo longo

Anexe o vídeo e mande:

```
/corte 3 60s polêmico
```

Ou só `/corte` para receber o checklist completo:

```
/corte
CORTES: 3          quantos cortes gerar
DURAÇÃO: 60s
MINUTOS: 4:20-5:15, 9:30      (opcional — trechos que você quer)
PERFIL: bufaclips             (opcional — padrões de um canal)
TOM: informativo | polêmico | humor | motivacional
OBS: título, look, estilo de legenda, fotos: 1ª = Nome, 2ª = Nome
```

- **MINUTOS**: intervalo (`4:20-5:15`) usa exatamente esse trecho; minuto solto (`9:30`) monta um corte em volta dele. Os cortes que faltarem o Claude escolhe.
- **Fotos**: anexe 2 fotos junto com o vídeo para ter o cabeçalho **versus** (2 fotos redondas + VS).

### Edição de vídeo seu

Anexe o vídeo (e a música, se tiver) e mande:

```
/edicao reels 30s vendas
```

Ou só `/edicao` para o checklist (plataforma, formato, duração, velocidade, texto na tela, música, CTA).

### Como o Claude trabalha

1. Analisa o vídeo (luz, áudio, se tem fala) e transcreve.
2. Mostra o plano / os trechos escolhidos.
3. Mostra **quadros** do resultado (rápido) antes do render final.
4. Renderiza e envia o MP4.
5. Ajustes: você pede ("tira o emoji do 0:24", "mais escuro"), ele muda o `projeto.json` e renderiza de novo.
6. Com seu ok: salva no Drive e faz commit do projeto.

### Baixar vídeo do YouTube

O ambiente do Claude não acessa o YouTube. Baixe o MP4 em **br.vidssave.com** (ou ssyoutube.com) e anexe no chat.

---

## 4. Personalizar

Tudo é configuração — não precisa programar:

| Pasta | O que mudar |
|---|---|
| [`looks/`](looks/) | presets de cor (`berlim`, `natural-escuro`, `gamer`...). Guia em `looks/LEIAME.md` |
| [`estilos/legenda/`](estilos/legenda/) | fonte, tamanho, cores, contorno da legenda |
| [`estilos/titulo/`](estilos/titulo/) | etiqueta do título e do CTA final |
| [`estilos/versus/`](estilos/versus/) | cabeçalho com 2 fotos |
| [`estilos/ganchos.json`](estilos/ganchos.json) | ganchos e CTAs por editoria |
| [`perfis/`](perfis/) | padrões de um canal inteiro (ex.: `bufaclips.json`) |
| [`projetos/`](projetos/) | um JSON por vídeo editado — exemplos e histórico |

O jeito mais fácil: peça ao Claude ("cria um look mais quente", "faz um perfil pro meu canal com legenda verde") e aprove — ele salva como preset.

---

## 5. Bom saber

- **Tempo**: setup ~1–2 min por conversa; render final ~3–5 min por minuto de vídeo (sem placa de vídeo). Os quadros de conferência saem em segundos.
- **Vídeos e músicas não entram no git** — só código, presets e os JSON dos projetos.
- **Direitos autorais**: para cortar conteúdo de outras pessoas, tenha autorização do criador. O sistema não faz espelhamento/ruído para driblar detecção.
- **No PC com Claude Code** o mesmo repo funciona (o Claude lê o `CLAUDE.md` sozinho), e lá o yt-dlp baixa direto do YouTube.

Detalhes técnicos de cada script: [`README.md`](README.md) e [`CLAUDE.md`](CLAUDE.md).
