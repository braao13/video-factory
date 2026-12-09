"""Prepara a narracao (mp3 da ElevenLabs) para legenda: transcreve e alinha ao texto original.

Uso: python3 pipeline/narracao.py <narracao.mp3> "<texto exato enviado pra voz>" <saida_palavras.json> [--lang pt]
Saida: lista de {"w","s","e"} com a GRAFIA do texto original e os tempos do Whisper (sem erro de transcricao).
Tags de direcao de voz entre colchetes ([laughs], [whispering]...) sao ignoradas.
"""
import argparse, difflib, json, os, re, subprocess, sys, tempfile, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w]", "", w)


def alinhar(texto, ws):
    alvo = re.sub(r"\[[^\]]*\]", " ", texto).split()
    a, b = [norm(x) for x in alvo], [norm(w["w"]) for w in ws]
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            out += [{"w": alvo[i1 + k], "s": ws[j1 + k]["s"], "e": ws[j1 + k]["e"]} for k in range(i2 - i1)]
        elif op in ("replace", "insert", "delete") and i2 > i1:
            if j2 > j1:
                s0, e0 = ws[j1]["s"], ws[j2 - 1]["e"]
            else:  # palavra do texto sem par no audio: encaixa entre vizinhos
                s0 = out[-1]["e"] if out else 0.0
                e0 = ws[j1]["s"] if j1 < len(ws) else s0 + 0.3 * (i2 - i1)
            passo = max((e0 - s0) / (i2 - i1), 0.05)
            out += [{"w": alvo[i1 + k], "s": round(s0 + k * passo, 3), "e": round(s0 + (k + 1) * passo, 3)}
                    for k in range(i2 - i1)]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mp3"); ap.add_argument("texto"); ap.add_argument("saida"); ap.add_argument("--lang", default="pt")
    a = ap.parse_args()
    tmp = tempfile.mktemp(suffix=".json")
    subprocess.run([sys.executable, os.path.join(AQUI, "transcrever.py"), a.mp3, tmp, "--lang", a.lang], check=True,
                   stdout=subprocess.DEVNULL)
    ws = json.load(open(tmp))
    out = alinhar(a.texto, ws)
    json.dump(out, open(a.saida, "w"), ensure_ascii=False)
    print(f"{len(out)} palavras alinhadas -> {a.saida}")


if __name__ == "__main__":
    main()
