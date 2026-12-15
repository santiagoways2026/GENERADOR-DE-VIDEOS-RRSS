#!/usr/bin/env python3
"""Shorts verticales de Hilary 2 (Portuguese Camino from Tui), cortados del BRUTO.

Uso: hilary2_shorts.py <id> [<id> ...]   (o "todos")

Es el mismo esquema que hilary_shorts2.py (Hilary 1); lo que cambia es el
bruto, el encuadre de Hilary, las correcciones de la transcripción y la lista
de shorts. El bruto son los cinco archivos del Drive (c1 a c5) unidos sin
recodificar (concat de ffmpeg con -c copy); las palabras de cada uno llevan
sumado el desfase de los anteriores.

Diferencias con hilary_shorts.py (que cortaba del limpio horizontal):
  - Se corta directamente del bruto (Script 1 - Raw.MOV): cada trozo con su
    imagen y su voz en el mismo trim, y todos los trozos en un solo ffmpeg con
    el filtro concat, así la voz no puede desincronizarse (ver CLAUDE.md).
  - Las tomas buenas se eligen por frase y segundo del bruto (`desde`), y las
    repeticiones dentro de un tramo se quitan con `quitar`.
  - Las pausas largas dentro de un tramo se acortan a 0,35 s.
  - Color: el tono de la cara se lleva al de las tomas neutras (R/B 1,50).
  - Voz: paso alto, reducción de ruido y viento, -14 LUFS.
  - Recursos: clips verticales propios (carpeta "Vertical"), elegidos por
    palabra clave en cada short.

Necesita (fuera del repositorio):
  /home/user/trabajo/s2/h2/bruto2.mov           c1.mov a c5.mov unidos
  /home/user/trabajo/s2/h2/palabras_bruto2.json c1.json a c5.json con el desfase sumado
  video/public/cesar-v/Vertical/                Drive 1dGy2sBgYdsvf68Ho4k8KJiAx5ctOUggn
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PUBLIC = os.path.join(RAIZ, "video/public")
BRUTO = "/home/user/trabajo/s2/h2/bruto2.mov"
PALABRAS = "/home/user/trabajo/s2/h2/palabras_bruto2.json"
SALIDA_JSON = os.path.join(RAIZ, "video/src/paula/hilary2_shorts.json")
FPS = 30
V = "cesar-v/Vertical/"
# Hilary está hacia x = 950 en el plano 1920x1080 (se mueve entre 920 y 980).
RECORTE = "crop=608:1080:646:0,scale=1080:1920:flags=lanczos,setsar=1"
VOZ = "highpass=f=100:poles=2,afftdn=nr=12:nf=-40:tn=1,anlmdn=s=4:p=0.002:r=0.006,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000"
PAUSA_MAX, PAUSA_DEJA = 0.7, 0.35
CTA = 4.0   # cartela final blanca: logo, "Follow us" y el vídeo completo en YouTube
# Sin mapas verticales de la ruta de Tui: no se ponen.
MAPAS_VEL = {}
MAPAS = {}
# Clips del Camino para cubrir los tramos largos de Hilary a cámara.
# Solo peregrinos caminando, sin ningún sitio reconocible: un relleno no puede
# contradecir lo que se dice (antes salían la capilla, la Puerta Santa, el mojón
# de 53,8 km o la casa rural en frases que hablaban de otra cosa).
RELLENO = ["112", "v113", "v100", "v101", "v183", "v174", "v182", "v192", "v193", "v135", "v136", "v137", "v141", "v142", "v184",
           "v196", "v40", "v42", "v44", "v46", "v47", "v48", "v49", "v50", "v58", "v67", "v68", "v69", "v70", "v120", "v121", "v107"]
# Palabras que el relleno no puede tapar: nombran algo concreto que un clip de
# gente andando contradice (el barco, el viento, el mar, una ciudad, el vino...).
BLOQUEO = ["boat", "tide", "river", "miño", "wind", "beach", "beaches", "ocean", "sea", "atlantic", "sunset", "sunsets", "coast", "port", "wine",
           "cellars", "douro", "vigo", "city", "europe", "airport", "airports", "remains", "james", "legend", "monastery", "oia", "silleiro",
           "cíes", "santa", "luzia", "basilica", "funicular", "cathedral", "towers", "porto", "baiona", "redondela", "bridge", "food",
           "tui", "spain", "portugal", "lisbon", "oysters", "peppers", "rooster", "gallows", "hotel", "hotels", "albergues", "airports",
           "francesinha", "octopus", "pontevedra", "padrón", "caldas", "santiago", "compostela", "credential", "stamps", "shoes", "socks"]
# Clips propios en horizontal pasados a vertical (video/public/hilary1v, Drive del vídeo largo).
H1V = "hilary1v/"


# Frases sin puntuar en la transcripción.
PUNTOS = [
    ("a week's or porto the full experience", "a week's holiday. Or Porto, the full experience"),
]

ARREGLOS = [
    ("well i get lost", "Will I get lost?"),
    ("oporino", "O Porriño"), ("arcad", "Arcade"), ("the arcad", "Arcade"), ("rondandella", "Redondela"), ("ronde dalla", "Redondela"),
    ("ponteverdre's", "Pontevedra's"), ("ponteverdre", "Pontevedra"), ("ponte vedra", "Pontevedra"), ("sempayo", "Sampaio"),
    ("cala de re", "Caldas de Reis"), ("calda", "Caldas"), ("spot", "spa"), ("badran", "Padrón"), ("padron", "Padrón"),
    ("per john", "Padrón"), ("parada de franco", "Parada de Francos"), ("praça do olga d 'airo", "Praza do Obradoiro"),
    ("it's out of the home", "It's also the home"),
    ("porto de velarino", "Porto to Vilarinho"), ("velarino", "Vilarinho"), ("barcelos de ponte de lima", "Barcelos to Ponte de Lima"),
    ("panta de lima", "Ponte de Lima"), ("ponte de lima de hoveance", "Ponte de Lima to Rubiães"), ("hoveance", "Rubiães"), ("hubeance", "Rubiães"),
    ("saya de la bruzia", "Serra da Labruja"), ("séa de la bruzia", "Serra da Labruja"), ("minho", "Miño"), ("loro", "Louro"),
    ("iberge", "Albergues."), ("first serve", "first served"), ("parway", "Partway"),
    ("finistere", "Finisterre"), ("francaçinha", "francesinha"), ("francacinha", "francesinha"), ("balacao", "bacalao"),
    ("vino verde", "vinho verde"), ("inglesia", "In Galicia,"), ("tarte", "tarta"), ("pilgrims menu", "pilgrim's menu"),
    ("most walled", "most-walked"), ("a most car", "almost car"), ("tui", "Tui"), ("rooftops", "rooftop"),
]

ETAPAS = [
    ("1", "Tui → O Porriño", "16 km"), ("2", "O Porriño → Arcade", "22 km"), ("3", "Arcade → Pontevedra", "12 km"),
    ("4", "Pontevedra → Caldas de Reis", "21 km"), ("5", "Caldas de Reis → Padrón", "19 km"), ("6", "Padrón → Santiago", "24 km"),
]
NUM = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6"}
B = "s2/b/"
# Clips horizontales cuya gente no está en el centro: dónde recortar el vertical.
ENCUADRES = {B + "pareja-sendero.mp4": "79% 50%"}

# Cada short: tramos = [(frase inicio, frase fin, segundo del bruto desde el que buscar, [quitar])],
# recursos = [(palabra clave, clip, duración)], cartelas = [(clave, dur, antetítulo, texto)].
# Las frases se buscan tal como las escribió Whisper (las correcciones van en ARREGLOS).
SHORTS = {
    "j01-tui-o-porto": dict(
        tramos=[("the portuguese camino actually begins", "northern portugal too", 35)],
        titulo=["Tui or Porto?", "[Where to start]"],
        cartelas=[("border", 4.0, "From Tui", "120 km · 6 days walking"), ("experience", 4.0, "From Porto", "240 km · 11 or 12 days")],
        recursos=[("border", B + "tui-1.jpeg", 2.4), ("experience", H1V + "oporto-ribeira", 2.6)]),
    "j02-primer-dia-rio": dict(
        tramos=[("stage one tui to oporino around 16", "take the river", 168)],
        titulo=["Day 1 from Tui:", "[take the river]"], etapas=True,
        cartelas=[("left,", 4.0, "The turning", "The river path, only 500 m longer")],
        recursos=[("quiet", B + "sendero-rio-louro", 1.7)]),
    "j03-compostela": dict(
        tramos=[("new to the camino", "very first time", 72), ("walk at least the last 100 kilometers", "credential is included", 121)],
        titulo=["How to get", "[the Compostela]"],
        cartelas=[("100", 4.0, "The Compostela", "Last 100 km, 2 stamps a day")],
        recursos=[("stamps", B + "sellando-credencial", 2.4), ("compostela", B + "compostela-sellada", 2.4)]),
    "j04-etapas-2-3": dict(
        tramos=[("stage two oporino to arcad", "car free old town", 194)],
        titulo=["From Tui:", "[stages 2 and 3]"], etapas=True,
        recursos=[("bridge", B + "ponte-sampaio.jpg", 2.4), ("beautiful", B + "pontevedra.jpg", 2.4)]),
    "j05-caldas-padron": dict(
        tramos=[("stage four pontevedra to cala", "that's the fun", 225)],
        titulo=["Hot springs and", "[Padrón peppers]"], etapas=True,
        recursos=[("fountains", B + "fuentes-caldas.jpg", 2.6), ("peppers", B + "pimientos-d-epadron", 2.6)]),
    "j06-ultima-etapa": dict(
        tramos=[("stage 6 padron to santiago", "for you 24 7", 259)],
        titulo=["The last stage", "[into Santiago]"], etapas=True,
        recursos=[("finally", B + "santiago-plaza-obradoiro-gente-abrazandose", 2.6), ("hotels", B + "hotel", 2.2)]),
    "j07-desde-oporto": dict(
        tramos=[("starting in porto then you walk", "oldest town in portugal", 282)],
        titulo=["From Porto:", "[the first 3 days]"],
        cartelas=[("rooster", 4.0, "Day 2", "Barcelos and its rooster")],
        recursos=[("cobbled", H1V + "oporto-ribeira", 2.6), ("rooster", B + "gallo-barcelos.jpg", 2.6), ("roman", B + "ponte-de-lima.jpg", 2.6)]),
    "j08-subida-dura": dict(
        tramos=[("day 4 ponte de lima de hoveance", "dinner reservation", 347)],
        titulo=["The hardest climb", "[from Porto]"],
        cartelas=[("350", 4.0, "Serra da Labruja", "350 m up in just over 4 km"), ("ahead", 3.5, "Remember", "Spain is 1 hour ahead")],
        recursos=[("bridge", B + "puente-mino.jpg", 2.6)]),
    "j09-donde-dormir": dict(
        tramos=[("so where do you sleep iberge the pilgrim", "find one", 390), ("if you'd rather not think about that", "every night", 417),
                ("you leave your suitcase", "surviving it", 430)],
        titulo=["Where to sleep", "[on the Camino]"],
        cartelas=[("serve", 4.0, "Public albergues", "First come, first served"), ("own", 4.0, "Book ahead", "Your own room and bathroom")],
        recursos=[("dormitories", B + "litera-albergue", 2.4), ("hotel", B + "hotel", 2.4), ("suitcase", "v01", 2.4), ("small", "v178", 2.2)]),
    "j10-parte-dura": dict(
        tramos=[("the honest part from porto barcelos", "if you need to", 528)],
        titulo=["The honest part", "[of this Camino]"],
        cartelas=[("33", 4.0, "Barcelos → Ponte de Lima", "A long day: around 33 km")],
        recursos=[("pilgrims", "v135", 2.4)]),
    "j11-cuantos-dias": dict(
        tramos=[("let's make it simple from tui", "meets the atlantic", 554, [("you can visit the cathedral rooftop", "you can visit the cathedral rooftops", 581)])],
        titulo=["How many days", "[do you need?]"],
        cartelas=[("eight", 4.0, "From Tui", "8 days in total"), ("weeks", 3.5, "From Porto", "About 2 weeks")],
        recursos=[("rooftop", B + "catedral-berenguela", 2.4)]),
    "j12-como-llegar": dict(
        tramos=[("for porto fly straight into", "private transfers for you", 603)],
        titulo=["How to get", "[to Tui]"],
        cartelas=[("vigo", 4.5, "Starting in Tui", "Vigo Airport, 30 min away")],
        recursos=[], sinRelleno=True),
    "j13-preguntas": dict(
        tramos=[("well i get lost", "an extra night", 625)],
        titulo=["4 questions", "[everyone asks]"],
        recursos=[("scallop", "v140", 2.4), ("kilometers", "v16", 2.4), ("locals", "v135", 2.2), ("extra", B + "pontevedra.jpg", 2.2)]),
    "j14-mejor-consejo": dict(
        tramos=[("and my best tip start early", "every single one", 661)],
        titulo=["My best tip", "[for the Camino]"],
        cartelas=[("early", 4.0, "Best tip", "Start early")],
        recursos=[("afternoons", B + "plaza-peregrinos", 2.4)]),
    "j15-dificultad": dict(
        tramos=[("from tui the difficulty is moderate", "you'll be fine", 703)],
        titulo=["Is the Camino", "[from Tui hard?]"],
        cartelas=[("moderate", 4.0, "Difficulty", "Moderate: no big mountains")],
        recursos=[("shoes", B + "atando-botas", 2.4)]),
    "j16-que-llevar": dict(
        tramos=[("never walk in new shoes", "less is more", 723)],
        titulo=["What to pack", "[for the Camino]"],
        recursos=[("walking", B + "botas", 2.4), ("rain", B + "atando-botas", 2.2), ("small", "v178", 2.4)]),
    "j17-cuando-y-comida": dict(
        tramos=[("spring and autumn are ideal", "pack well", 742), ("as for food in portugal try a francacinha in porto", "very good price", 769)],
        titulo=["When to go", "[and what to eat]"], sinRelleno=True,
        cartelas=[("spring", 3.5, "Best time", "Spring and autumn")],
        recursos=[("francesinha", B + "francesinha.jpg", 2.2), ("octopus", B + "pulpo", 2.2), ("padr", B + "pimientos-d-epadron", 2.0)]),
    "j18-para-quien": dict(
        tramos=[("if it's your first camino this is one", "feel accompanied", 789)],
        titulo=["Who is this", "[Camino for?]"],
        recursos=[("coffee", B + "terraza-casa-piedra", 2.2), ("couples", B + "pareja-sendero", 2.4)]),
    "j19-gancho": dict(
        tramos=[("on one side of the river", "places to start any camino", 0)],
        titulo=["Portugal on one side,", "[Spain on the other]"],
        recursos=[("kilometers", B + "puente-mino.jpg", 2.6), ("tui", B + "tui-2.jpeg", 2.4)]),
}


def sh(*a, **k):
    return subprocess.run(["nice", "-n", "19", *a], check=True, **k)


W = json.load(open(PALABRAS))
NORM = [re.sub(r"[^\w']", "", w[2].lower()) for w in W]


def buscar(frase, desde_t=0.0, desde_i=0):
    p = [re.sub(r"[^\w']", "", x) for x in frase.lower().split()]
    for i in range(desde_i, len(W) - len(p) + 1):
        if W[i][0] >= desde_t - 0.05 and NORM[i:i + len(p)] == p:
            return i
    raise SystemExit(f"no encuentro '{frase}' desde {desde_t}")


_R = None


def energia():
    """Energía del bruto cada 10 ms (dB)."""
    global _R
    if _R is None:
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", BRUTO, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(pcm, np.int16).astype(float) / 32768
        n = len(x) // 160
        _R = 20 * np.log10(np.sqrt((x[: n * 160].reshape(n, 160) ** 2).mean(1)) + 1e-9)
    return _R


# Arranques fijados a mano: borde_ini retrocede hasta un silencio de 60 ms y a
# veces se trae un titubeo que Whisper no transcribe ("Spe-" antes del
# "Spectacular," repetido de la etapa 6, short 10).
INI_FIJO = {}


def borde_ini(t):
    if round(t, 2) in INI_FIJO:
        return INI_FIJO[round(t, 2)]
    r, um = energia(), -42.0
    i = int(t * 100)
    lim = max(0, i - 40)
    while i > lim and not (r[max(0, i - 6):i] < um).all():
        i -= 1
    return max(0.0, i / 100 - 0.05)


# Finales fijados a mano cuando la siguiente palabra va pegada: "every single
# one" deja solo 80 ms antes de "and" (short 15).
FIN_FIJO = {}


def borde_fin(t, extra):
    if round(t, 2) in FIN_FIJO:
        return FIN_FIJO[round(t, 2)]
    r, um = energia(), -42.0
    j = int(t * 100)
    lim = min(len(r) - 10, j + 80)
    while j < lim and not (r[j:j + 10] < um).all():
        j += 1
    return j / 100 + extra


def trozos_de(tramo):
    """Lista de (ini, fin, [índices de palabra]) en segundos del bruto."""
    fa, fb, desde = tramo[0], tramo[1], tramo[2]
    quitar = tramo[3] if len(tramo) > 3 else []
    ia = buscar(fa, desde)
    ib = buscar(fb, 0, ia) + len(fb.split()) - 1
    fuera = set()
    for qa, qb, qd in quitar:
        a = buscar(qa, max(qd, W[ia][0]))
        b = buscar(qb, 0, a + 1)
        if a < ia or b > ib:
            continue
        fuera.update(range(a, b))
    idx = [i for i in range(ia, ib + 1) if i not in fuera]
    grupos, g = [], [idx[0]]
    for prev, i in zip(idx, idx[1:]):
        if i != prev + 1 or W[i][0] - W[prev][1] > PAUSA_MAX:
            grupos.append(g)
            g = [i]
        else:
            g.append(i)
    grupos.append(g)
    out = []
    for k, g in enumerate(grupos):
        ini = borde_ini(W[g[0]][0])
        fin = borde_fin(W[g[-1]][1], 0.25 if k == len(grupos) - 1 else PAUSA_DEJA / 2)
        if out and ini < out[-1][1]:
            ini = out[-1][1]
        out.append((ini, fin, g))
    # Silencios largos medidos en el audio (Whisper a veces estira una palabra
    # por encima de la pausa y no se ve en los tiempos de palabra).
    r, um = energia(), -42.0
    final = []
    for ini, fin, g in out:
        cortes, i, top = [], int(ini * 100) + 5, int(fin * 100) - 5
        while i < top:
            if r[i] < um:
                j = i
                while j < top and r[j] < um:
                    j += 1
                if (j - i) / 100 > PAUSA_MAX:
                    cortes.append((i / 100 + PAUSA_DEJA / 2, j / 100 - PAUSA_DEJA / 2))
                i = j
            else:
                i += 1
        a = ini
        for c0, c1 in cortes:
            final.append((a, c0, [w for w in g if a - 0.05 <= W[w][0] < c0]))
            a = c1
        final.append((a, fin, [w for w in g if a - 0.05 <= W[w][0] < fin]))
    return [t for t in final if t[2]]


def arreglar(pal):
    out, i = [], 0
    while i < len(pal):
        hecho = False
        for mal, bien in ARREGLOS:
            m = mal.split()
            seq = [re.sub(r"[^\w'é]", "", p["t"].lower()) for p in pal[i:i + len(m)]]
            if seq == m:
                cola = re.sub(r"^.*?([.,?!:;]*)$", r"\1", pal[i + len(m) - 1]["t"])
                if bien[-1:] in ".,?!:;":
                    cola = ""
                # Cada palabra en su placa; solo los nombres de lugar van juntos.
                ud = re.findall(r"O Porriño|[A-ZÁÉÍÓÚ][\wñáéíóúãç']*(?: (?:de|do|da) [A-ZÁÉÍÓÚ][\wñáéíóúãç']*)+|\S+", bien)
                ud[-1] += cola
                orig = pal[i:i + len(m)]
                if len(ud) == len(orig):
                    out += [{"t": u, "en": o["en"], "fin": o["fin"]} for u, o in zip(ud, orig)]
                else:
                    a, b = orig[0]["en"], orig[-1]["fin"]
                    tot = sum(len(u) for u in ud)
                    t = a
                    for u in ud:
                        f = t + (b - a) * len(u) / tot
                        out.append({"t": u, "en": round(t, 3), "fin": round(f, 3)})
                        t = f
                i += len(m)
                hecho = True
                break
        if not hecho:
            out.append(pal[i])
            i += 1
    # Whisper separa los compuestos ("family -run", "last -minute"): se juntan.
    junto = []
    for p in out:
        if junto and p["t"].startswith("-"):
            junto[-1] = {"t": junto[-1]["t"] + p["t"], "en": junto[-1]["en"], "fin": p["fin"]}
        else:
            junto.append(dict(p))
    out = junto
    # Palabra repetida al cambiar de frase ("waiting for you You just"): le falta el punto.
    for a, b in zip(out, out[1:]):
        if a["t"].lower() == b["t"].lower() and b["t"][:1].isupper() and a["t"][-1:].isalpha():
            a["t"] += "."
    for p in out:
        if re.sub(r"[^\w]", "", p["t"].lower()) == "camino":
            p["t"] = "C" + p["t"][1:]
    # Puntuación que Whisper no puso: sin ella los subtítulos juntan frases
    # distintas en la misma línea ("split it in two and fifth"). Misma cantidad
    # de palabras a cada lado; solo cambia el texto.
    norm = [re.sub(r"[^\w'é]", "", p["t"].lower()) for p in out]
    for mal, bien in PUNTOS:
        m, b = mal.split(), bien.split()
        for i in range(len(out) - len(m) + 1):
            if norm[i:i + len(m)] == m:
                for k, txt in enumerate(b):
                    out[i + k]["t"] = txt
    return out


def color(trozos):
    """Ganancias R, G, B para llevar el tono de la cara al de las tomas neutras."""
    vals = []
    for ini, fin, _ in trozos[:6]:
        t = (ini + fin) / 2
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", BRUTO, "-frames:v", "1", "-vf", "crop=120:160:890:150,scale=30:40",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if raw:
            vals.append(np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(float).mean(0))
    R, G, B = np.mean(vals, 0)
    if R / B < 1.58:
        return None
    k = 0.75
    gG = 1 + k * ((R / 1.39) / G - 1)
    gB = 1 + k * ((R / 1.50) / B - 1)
    L0 = 0.299 * R + 0.587 * G + 0.114 * B
    s = L0 / (0.299 * R + 0.587 * G * gG + 0.114 * B * gB)
    return s, gG * s, gB * s


def duracion(src):
    if re.search(r"\.(jpe?g|png)$", src):
        return 99.0   # una foto dura lo que haga falta
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(PUBLIC, src)],
                                capture_output=True, text=True).stdout)


def construir(sid):
    s = SHORTS[sid]
    trozos = []
    for tr in s["tramos"]:
        trozos += trozos_de(tr)
    # Cada trozo, en fotogramas enteros: la voz y las palabras caen en su sitio.
    partes, pal, en = [], [], 0.0
    for ini, fin, g in trozos:
        n = max(1, round((fin - ini) * FPS))
        d = n / FPS
        partes.append((ini, d))
        pal += [{"t": W[i][2].strip(), "en": round(W[i][0] - ini + en, 2), "fin": round(min(W[i][1], ini + d) - ini + en, 2)} for i in g]
        en += d
    total = round(en, 3)
    os.makedirs(os.path.join(PUBLIC, "hshorts3"), exist_ok=True)
    src = f"hshorts3/{sid}.mp4"
    dst = os.path.join(PUBLIC, src)
    if not os.path.exists(dst) or os.environ.get("RECORTAR") == "1":
        c = color(trozos)
        mezcla = f",colorchannelmixer=rr={c[0]:.3f}:gg={c[1]:.3f}:bb={c[2]:.3f}" if c else ""
        fc, entradas = [], []
        for k, (ini, d) in enumerate(partes):
            # Una entrada por trozo con -ss (búsqueda exacta): imagen y voz del mismo punto.
            entradas += ["-ss", f"{ini:.3f}", "-t", f"{d + 0.2:.3f}", "-i", BRUTO]
            fc.append(f"[{k}:v]trim=duration={d:.4f},setpts=PTS-STARTPTS,fps={FPS}[v{k}]")
            fc.append(f"[{k}:a]atrim=duration={d:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={max(0, d - 0.02):.4f}:d=0.02[a{k}]")
        fc.append("".join(f"[v{k}][a{k}]" for k in range(len(partes))) + f"concat=n={len(partes)}:v=1:a=1[vc][ac]")
        fc.append(f"[vc]{RECORTE}{mezcla},format=yuv420p[v]")
        fc.append(f"[ac]{VOZ}[a]")
        sh("ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-c:a", "aac", "-b:a", "192k", "-threads", "3", "-movflags", "+faststart", dst)
    pal = arreglar(pal)
    # Recursos: en la primera aparición de la palabra clave tras el titular, sin pisarse.
    recursos = []
    # Primero los mapas (mandan), luego los clips por palabra clave.
    for clave, mapa, dur in s.get("mapas", []):
        csrc = MAPAS[mapa]
        m = [p for p in pal if re.sub(r"[^\w']", "", p["t"].lower()).startswith(clave.lower()) and p["en"] >= 3.8]
        if not m:
            print(f"  ! {sid}: mapa sin palabra '{clave}'")
            continue
        t0 = m[0]["en"] - 0.15
        # Se ve el tramo final del mapa: la ruta terminando y el título con los km, que se lea
        d = round(min(dur, duracion(csrc) - 0.3, total - t0 - 0.4), 2)
        # El mapa de la costa se para un segundo antes del zoom final: se ve a doble velocidad.
        vel = MAPAS_VEL.get(mapa, 1.0)
        desde = round(max(0.0, duracion(csrc) - d * vel - 0.05), 2)
        recursos.append({"en": round(t0, 2), "dur": d, "src": csrc, "desde": desde, "mapa": True, **({"velocidad": vel} if vel != 1.0 else {})})
    mapas = list(recursos)
    for clave, clip, dur in s.get("recursos", []):
        csrc = (clip if "/" in clip else V + clip) + ("" if re.search(r"\.(jpe?g|png)$", clip) else ".mp4")
        dmax = 99.0 if re.search(r"\.(jpe?g|png)$", clip) else duracion(csrc) - 0.1
        m = [p for p in pal if re.sub(r"[^\w']", "", p["t"].lower()).startswith(clave.lower()) and p["en"] >= 3.8]
        if not m:
            print(f"  ! {sid}: recurso sin palabra '{clave}'")
            continue
        t0 = m[0]["en"] - 0.15
        d = round(min(dur, dmax, total - t0 - 0.4), 2)
        choca = [r for r in recursos if t0 < r["en"] + r["dur"] + 0.3 and r["en"] < t0 + d + 0.3]
        # Dos sitios seguidos ("the monastery of Oia, Cabo Silleiro"): el anterior se corta donde se nombra el siguiente.
        if len(choca) == 1 and not choca[0].get("mapa") and t0 - choca[0]["en"] >= 0.6:
            choca[0]["dur"] = round(t0 - choca[0]["en"], 2)
        elif choca:
            continue
        if d >= 1.2:
            recursos.append({"en": round(t0, 2), "dur": d, "src": csrc, "desde": 0.0,
                             **({"encuadre": ENCUADRES[csrc]} if csrc in ENCUADRES else {})})
    recursos.sort(key=lambda r: r["en"])
    # Relleno: que Hilary no esté más de ~5 s seguidos a cámara. Clips del
    # Camino que no se repitan dentro del short, en el inicio de una frase.
    usados = {r["src"] for r in recursos}
    pool = [] if s.get("sinRelleno") else [V + c + ".mp4" for c in RELLENO if V + c + ".mp4" not in usados]
    k = (sum(map(ord, sid)) % len(pool)) if pool else 0
    pool = pool[k:] + pool[:k]
    inicio_frase = [p["en"] for i, p in enumerate(pal) if i == 0 or p["en"] - pal[i - 1]["fin"] > 0.15 or pal[i - 1]["t"][-1:] in ".,?!"]
    t = 4.0
    while t < total - 3.5 and pool:
        cubre = [r for r in recursos if r["en"] < t + 5.0 and r["en"] + r["dur"] > t]
        if cubre:
            t = max(r["en"] + r["dur"] for r in cubre) + 0.1
            continue
        cand = [x for x in inicio_frase if t + 2.5 <= x <= t + 5.0]
        t0 = cand[0] - 0.1 if cand else t + 4.0
        if t0 > total - 3.0:
            break
        relleno = pool.pop(0)
        d = round(min(2.4, duracion(relleno) - 0.1, total - t0 - 1.2), 2)
        tapa = [p for p in pal if p["en"] < t0 + d + 0.2 and p["fin"] > t0 - 0.2 and re.sub(r"[^\wíñ]", "", p["t"].lower()) in BLOQUEO]
        if tapa:
            pool.insert(0, relleno)
            t = tapa[-1]["fin"] + 0.3
            continue
        if d >= 1.4:
            recursos.append({"en": round(t0, 2), "dur": d, "src": relleno, "desde": 0.0})
        t = t0 + d + 0.1
    recursos.sort(key=lambda r: r["en"])
    # Sin fogonazos de Hilary de medio segundo: entre dos recursos casi pegados,
    # el primero se alarga hasta el siguiente; y el último, si acaba poco antes
    # de la cartela final, se alarga hasta ella (frenándolo si el clip no da más).
    for k, r in enumerate(recursos):
        hasta = recursos[k + 1]["en"] if k + 1 < len(recursos) else total + 0.1
        hueco = hasta - (r["en"] + r["dur"])
        limite = 1.2 if k + 1 < len(recursos) else 1.5
        if 0 < hueco < limite and r.get("mapa") and k + 1 < len(recursos):
            # Un mapa no se alarga: el recurso siguiente se adelanta hasta él.
            sig = recursos[k + 1]
            sig["en"] = round(r["en"] + r["dur"], 2)
            sig["dur"] = round(sig["dur"] + hueco, 2)
            disp = duracion(sig["src"]) - sig.get("desde", 0) - 0.05
            if sig["dur"] > disp:
                sig["velocidad"] = round(max(0.6, disp / sig["dur"]), 3)
            continue
        if 0 < hueco < limite:
            nueva = round(hasta - r["en"] + (0.05 if k + 1 < len(recursos) else 0), 2)
            disp = duracion(r["src"]) - r.get("desde", 0) - 0.05
            if nueva > disp:
                r["velocidad"] = round(max(0.6, disp / nueva), 3)
            r["dur"] = nueva
    cartelas = []
    if s.get("etapas"):
        for i, p in enumerate(pal):
            if re.sub(r"[^\w]", "", p["t"].lower()) == "stage" and i + 1 < len(pal):
                num = re.sub(r"[^\w]", "", pal[i + 1]["t"].lower())
                num = NUM.get(num, num)
                e = next((x for x in ETAPAS if x[0] == num), None)
                if e and not any(c["secundaria"].startswith(f"Stage {num} ") for c in cartelas):
                    cartelas.append({"en": round(max(p["en"], 3.8), 2), "dur": 3.2 if s.get("cortas") else 4.5, "principal": e[1], "secundaria": f"Stage {e[0]} · {e[2]}"})
        for a, b in zip(cartelas, cartelas[1:]):
            a["dur"] = round(min(a["dur"], b["en"] - a["en"] - 0.1), 2)
    for clave, dur, ante, principal in s.get("cartelas", []):
        m = [p for p in pal if clave.lower() in p["t"].lower()]
        if not m:
            print(f"  ! {sid}: cartela sin palabra '{clave}'")
            continue
        t0 = max(m[0]["en"], 3.8)   # si lo dice durante el titular, entra cuando este se va
        if cartelas and t0 < cartelas[-1]["en"] + cartelas[-1]["dur"]:
            t0 = cartelas[-1]["en"] + cartelas[-1]["dur"] + 0.1
        cartelas.append({"en": round(t0, 2), "dur": round(min(dur, total - t0 - 0.3), 2), "principal": principal, "secundaria": ante})
    for c in cartelas:
        for mp in mapas:
            if c["en"] < mp["en"] + mp["dur"] and mp["en"] < c["en"] + c["dur"]:
                if c["en"] < mp["en"]:
                    c["dur"] = round(mp["en"] - 0.1 - c["en"], 2)   # empezó antes: se retira al entrar el mapa
                else:
                    fin = c["en"] + c["dur"]
                    c["en"] = round(mp["en"] + mp["dur"] + 0.1, 2)   # entra al acabar el mapa
                    c["dur"] = round(min(max(fin - c["en"], 2.5), total - c["en"] - 0.3), 2)
    cartelas = [c for c in cartelas if c["dur"] > 1.5]
    entrada = {
        "id": sid,
        "titulo": [l.replace("[", "").replace("]", "") for l in s["titulo"]],
        "tituloCaja": s["titulo"],
        "tituloCentrado": True,
        "duracion": round(total + CTA, 3),
        "finVoz": total,
        "ctaFinal": CTA,
        "ctaYoutube": "@santiagoways-EN", "subtitulosSinBorde": True,
        "planos": [{"src": src, "desde": 0, "dur": total, "en": 0.0, "zoom": 1.0}],
        "recursos": recursos,
        # Sin subtítulos mientras está un mapa en pantalla.
        "palabras": [dict(p, t=p["t"] + ",") if any(abs(p["en"] - c) < 0.06 for c in s.get("comas", [])) and not p["t"].endswith(",") else p
                     for p in pal if not any(p["fin"] > mp["en"] - 0.3 and p["en"] < mp["en"] + mp["dur"] for mp in mapas)],
        "cartelas": cartelas,
        "musica": {"src": "musica/chill_Backbay_Lounge.mp3", "vol": 0},
        "sinCierre": True,
        "cartelasTop": 230,
    }
    datos = json.load(open(SALIDA_JSON)) if os.path.exists(SALIDA_JSON) else []
    datos = [e for e in datos if e["id"] != sid] + [entrada]
    datos.sort(key=lambda e: e["id"])
    json.dump(datos, open(SALIDA_JSON, "w"), ensure_ascii=False, indent=1)
    print(f"{sid}: {total:.1f} s, {len(trozos)} trozos, {len(recursos)} recursos, {len(cartelas)} cartelas")


if __name__ == "__main__":
    ids = list(SHORTS) if sys.argv[1:] == ["todos"] else sys.argv[1:]
    for i in ids:
        construir(i)
