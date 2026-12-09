"""Monta o video de fundo de um video ilustrado (tipo "criar"): uma imagem por cena, com movimento
(Ken Burns) e transicao, cada cena durando exatamente o trecho da narracao que fala dela.

Uso: python3 pipeline/cenas.py <projeto.json> <pasta_saida>
Precisa: narracao.palavras (saida do narracao.py) e cenas[].imagem ja baixadas.
Saida: cenas.mp4 (sem audio, 1080x1920) e cenas_tempos.json ([{"de","ate","destaque"}] no tempo final).
Depois: no projeto, "entrada" = cenas.mp4 e roda base.py + render.py normalmente.

Bloco "cenas" do projeto.json:
  "cenas": [
    {"texto": "Em 1947, o mundo se dividiu em dois blocos.",   <- trecho EXATO da narracao, na ordem
     "prompt": "...", "imagem": "cenas/01.png",
     "movimento": "zoom-in" | "zoom-out" | "pan-esq" | "pan-dir" | "parado",
     "destaque": "1947"}                                         <- opcional: letreiro na tela durante a cena
  ]
  "transicao": 0.35   (segundos de crossfade entre cenas; 0 = corte seco)
A narracao.texto deve ser a juncao dos textos das cenas (o sistema confere).
"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from projeto import carregar
from narracao import norm

W, H, FPS = 1080, 1920, 30


def tokens(t):
    return [x for x in re.sub(r"\[[^\]]*\]", " ", t).split() if norm(x)]


def clipe(img, dur, mov, out):
    n = max(int(round(dur * FPS)), 1)
    # escala grande antes do zoompan evita tremedeira
    base = f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2}"
    z = {"zoom-in": f"zoom='1+0.12*on/{n}'", "zoom-out": f"zoom='1.12-0.12*on/{n}'",
         "pan-esq": "zoom=1.12", "pan-dir": "zoom=1.12", "parado": "zoom=1.0"}.get(mov, f"zoom='1+0.12*on/{n}'")
    x = {"pan-esq": f"x='(iw-iw/zoom)*(1-on/{n})'", "pan-dir": f"x='(iw-iw/zoom)*on/{n}'"}.get(mov, "x='(iw-iw/zoom)/2'")
    y = "y='(ih-ih/zoom)/2'"
    vf = f"{base},zoompan={z}:{x}:{y}:d={n}:s={W}x{H}:fps={FPS},format=yuv420p"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", img, "-vf", vf, "-frames:v", str(n),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", out], check=True)


def main():
    proj, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    P = carregar(proj)
    base_dir = os.path.dirname(os.path.abspath(proj))
    rel = lambda p: p if os.path.isabs(p) else os.path.join(base_dir, p)
    C, N = P["cenas"], P["narracao"]
    ws = json.load(open(rel(N["palavras"])))
    total_tok = sum(len(tokens(c["texto"])) for c in C)
    if total_tok != len(ws):
        print(f"AVISO: cenas somam {total_tok} palavras e a narracao tem {len(ws)}. "
              f"Confira se narracao.texto = juncao dos textos das cenas.", file=sys.stderr)
    atraso, folga = N.get("atraso", 0.3), N.get("folga", 0.8)
    narr_fim = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                     rel(N["arquivo"])], capture_output=True, text=True).stdout)
    fim_total = atraso + narr_fim + folga

    # inicio de cada cena = tempo da 1a palavra dela; a 1a cena comeca no zero
    inicios, i = [], 0
    for c in C:
        inicios.append(0.0 if not inicios else atraso + ws[min(i, len(ws) - 1)]["s"])
        i += len(tokens(c["texto"]))
    fins = inicios[1:] + [fim_total]
    tr = float(P.get("transicao", 0.35))

    partes, tempos = [], []
    for k, (c, a, b) in enumerate(zip(C, inicios, fins)):
        dur = (b - a) + (tr if k < len(C) - 1 else 0)  # sobra pra sobrepor na transicao
        arq = os.path.join(out, f"cena{k + 1:02d}.mp4")
        clipe(rel(c["imagem"]), dur, c.get("movimento", ["zoom-in", "zoom-out", "pan-dir", "pan-esq"][k % 4]), arq)
        partes.append((arq, dur))
        tempos.append({"de": round(a, 3), "ate": round(b, 3), "destaque": c.get("destaque")})

    if len(partes) == 1 or tr <= 0:
        lst = os.path.join(out, "cenas.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p, _ in partes))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        os.path.join(out, "cenas.mp4")], check=True)
    else:
        ins = sum([["-i", p] for p, _ in partes], [])
        fc, prev, acum = [], "[0:v]", 0.0
        for k in range(1, len(partes)):
            acum += partes[k - 1][1] - tr
            lab = f"[x{k}]" if k < len(partes) - 1 else "[v]"
            fc.append(f"{prev}[{k}:v]xfade=transition=fade:duration={tr}:offset={acum:.3f}{lab}")
            prev = lab
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[v]",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                        os.path.join(out, "cenas.mp4")], check=True)
    json.dump(tempos, open(os.path.join(out, "cenas_tempos.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"cenas": len(C), "duracao": round(fim_total, 2)}))


if __name__ == "__main__":
    main()
