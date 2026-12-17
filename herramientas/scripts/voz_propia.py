"""Prepara una locución propia (nota de voz) para un vertical de enero.

Uso: python3 voz_propia.py audio.ogg salida_sin_extension bloques.json

bloques.json: lista de {"texto": "...", "clave": ["..."]} con el guion por bloques.
- Transcribe por palabra con faster-whisper (dos pasadas: con y sin el guion como
  pista) y se queda con la que más palabras del guion reconoce.
- Alinea esas palabras con el guion: el texto de los subtítulos sale del guion
  (ortografía correcta) y cada bloque acaba donde acaba su frase.
- Corta solo pausas entre frases que sean silencio de verdad, con fundido corto.
- Repara saturación y normaliza. Escribe salida.mp3 y salida.json.
"""
import difflib, json, os, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

audio, salida, bloques_f = sys.argv[1:4]
bloques = json.load(open(bloques_f))
SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", str(SR),
                      "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32).copy()
norm = lambda s: re.sub(r"[^\w]", "", s.lower())
IDIOMA = os.environ.get("VOZ_IDIOMA", "en")
num = {"1": "uno", "2": "dos", "3": "tres", "4": "cuatro", "5": "cinco"} if IDIOMA == "es" else {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five"}
clave_n = lambda s: num.get(norm(s), norm(s))

G = []  # palabras del guion: (texto, bloque)
for k, b in enumerate(bloques):
    G += [(t, k) for t in b["texto"].split()]
gn = [clave_n(t) for t, _ in G]

m = WhisperModel("small", device="cpu", compute_type="int8")
mejor = None
libre = None  # pasada sin guion: no se inventa palabras del guion
for pista in (None, " ".join(b["texto"] for b in bloques)):
    segs, _ = m.transcribe(a[::3].copy(), language=IDIOMA, word_timestamps=True,
                           initial_prompt=pista, condition_on_previous_text=False)
    W = [[w.start, w.end, w.word.strip()] for s in segs for w in s.words if w.word.strip()]
    sm = difflib.SequenceMatcher(None, [clave_n(w[2]) for w in W], gn, autojunk=False)
    ok = sum(bl.size for bl in sm.get_matching_blocks())
    if pista is None:
        libre = (W, sm)
    if mejor is None or ok > mejor[0]:
        mejor = (ok, W, sm)
ok, W, sm = mejor
print(f"palabras del guion reconocidas: {ok}/{len(G)}")

# Cada palabra del guion recibe tiempos: las reconocidas, los suyos; las que
# Whisper no oyó, repartidas entre las vecinas.
T = [None] * len(G)
oido = [False] * len(G)
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "equal":
        for d in range(i2 - i1):
            T[j1 + d] = (W[i1 + d][0], W[i1 + d][1])
            oido[j1 + d] = True
    elif op == "replace" and i2 > i1:
        ini, fin = W[i1][0], W[i2 - 1][1]
        paso = (fin - ini) / (j2 - j1)
        for d in range(j2 - j1):
            T[j1 + d] = (ini + d * paso, ini + (d + 1) * paso)
conocidos = [i for i, t in enumerate(T) if t]
for i in range(len(T)):
    if T[i] is None:
        antes = max([j for j in conocidos if j < i], default=None)
        despues = min([j for j in conocidos if j > i], default=None)
        t0 = T[antes][1] if antes is not None else max(0, T[despues][0] - 0.5)
        t1 = T[despues][0] if despues is not None else T[antes][1] + 0.5
        huecos = (despues if despues is not None else len(T)) - (antes if antes is not None else -1)
        pos = i - (antes if antes is not None else -1)
        paso = (t1 - t0) / huecos
        T[i] = (t0 + (pos - 1) * paso, t0 + pos * paso)

env = np.sqrt(np.convolve(a ** 2, np.ones(480) / 480, "same"))
voz_nivel = np.percentile(env, 75)
# Pausa = casi toda por debajo de una quinta parte del nivel de la voz (aguanta respiraciones).
silencio = lambda x, y: np.percentile(env[int(x * SR):int(y * SR)], 90) < 0.2 * voz_nivel if y - x > 0.05 else True

# Límites reales de la voz por volumen: Whisper a veces marca tarde el arranque
# de una palabra y el corte se comería su primera consonante.
bajo = 0.12 * voz_nivel
def arranque(t):
    i = int(t * SR)
    while i > 0 and env[max(0, i - 240):i].max() > bajo:
        i -= 240
    return i / SR
def final(t):
    i = int(t * SR)
    while i < len(env) - 240 and env[i:i + 240].max() > bajo:
        i += 240
    return i / SR

# Sin cortes por dentro: el audio se usa tal cual, solo sin el silencio
# del principio y del final.
keep = [(max(0, arranque(T[0][0]) - 0.15), min(len(a) / SR, final(T[-1][1]) + 0.35))]

def mapa(t):
    acc = 0
    for x, y in keep:
        if t <= y:
            return round(acc + max(0, t - x), 3)
        acc += y - x
    return round(acc, 3)

# Las palabras del guion que no están en el audio (cortadas en la edición)
# no salen en los subtítulos: solo se muestra lo que suena.
W0, sm0 = libre
oido0 = set()
for op, i1, i2, j1, j2 in sm0.get_opcodes():
    if op == "equal":
        oido0.update(range(j1, j2))
def suena(i):
    x, y = T[i]
    sig = gn[i + 1] if i + 1 < len(G) else None
    tapa = any(w[0] < y - 0.05 and w[1] > x + 0.05 and clave_n(w[2]) != sig for w in W0)
    if i not in oido0 and not tapa and any(abs(w[0] - x) < 2 for w in W0):
        return False  # la pasada libre oye alrededor y en ese hueco no hay nada
    if oido[i]:
        return True
    x, y = T[i]
    return y - x > 0.08 and not silencio(x, y) and any(oido[j] for j in range(max(0, i - 3), min(len(G), i + 4)))
borrar = {i for i in range(len(G)) if not suena(i)}
print("fuera de subtítulos:", [G[i][0] for i in sorted(borrar)])
out = []
for k, b in enumerate(bloques):
    pal = [{"t": G[i][0], "ini": mapa(T[i][0]), "fin": mapa(T[i][1])} for i in range(len(G)) if G[i][1] == k and i not in borrar]
    out.append({"voz": b["texto"], "clave": b.get("clave", []),
                "ini": pal[0]["ini"], "fin": pal[-1]["fin"], "palabras": pal})
dur = round(sum(y - x for x, y in keep), 3)
json.dump({"duracion": dur, "segmentos": out}, open(salida + ".json", "w"), ensure_ascii=False, indent=1)

f = int(0.02 * SR); trozos = []
for x, y in keep:
    p = a[int(x * SR):int(y * SR)].copy()
    p[:f] *= np.linspace(0, 1, f); p[-f:] *= np.linspace(1, 0, f); trozos.append(p)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                "-af", "loudnorm=I=-16:TP=-1.5",
                "-b:a", "192k", salida + ".mp3"], input=np.concatenate(trozos).astype(np.float32).tobytes(), check=True)
print(dur)
for s in out:
    print(f'{s["ini"]:6.2f} {s["fin"]:6.2f}  {s["voz"][:70]}')
