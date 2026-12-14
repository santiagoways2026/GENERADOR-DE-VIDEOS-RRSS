#!/usr/bin/env python3
"""Shorts verticales de Hilary 1 (Portuguese Coastal Camino), cortados del BRUTO.

Uso: hilary_shorts2.py <id> [<id> ...]   (o "todos")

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
  /home/user/trabajo/hil1/rawdl/raw.mov         Drive 1bKZss39H84pN83q-x1RViYt-U02Rabh3
  /home/user/trabajo/hil1/palabras_raw.json     faster-whisper medium.en del bruto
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
BRUTO = "/home/user/trabajo/hil1/rawdl/raw.mov"
PALABRAS = "/home/user/trabajo/hil1/palabras_raw.json"
SALIDA_JSON = os.path.join(RAIZ, "video/src/paula/hilary_shorts.json")
FPS = 30
V = "cesar-v/Vertical/"
# Hilary está hacia x = 1040 en el plano 1920x1080.
RECORTE = "crop=608:1080:736:0,scale=1080:1920:flags=lanczos,setsar=1"
VOZ = "highpass=f=100:poles=2,afftdn=nr=12:nf=-40:tn=1,anlmdn=s=4:p=0.002:r=0.006,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000"
PAUSA_MAX, PAUSA_DEJA = 0.7, 0.35
CTA = 4.0   # cartela final blanca: logo, "Follow us" y el vídeo completo en YouTube
# Mapas verticales (configurador, en español; los que hay en el Drive de Script 1).
MAPAS_VEL = {"costa": 2.0}
MAPAS = {"costa": "hilary1/mapas-v/costa-porto-260-bb27-en.mp4", "baiona": "hilary1/mapas-v/costa-baiona-bb27-en.mp4", "central": "hilary1/mapas-v/central-porto-limpio.mp4"}   # sin el crédito de imágenes de abajo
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
           "cíes", "santa", "luzia", "basilica", "funicular", "cathedral", "towers", "porto", "baiona", "redondela", "bridge", "food", "funicular"]
# Clips propios en horizontal pasados a vertical (video/public/hilary1v, Drive del vídeo largo).
H1V = "hilary1v/"

# Frases sin puntuar en la transcripción (short 4, nota de diciembre).
PUNTOS = [
    ("thinking of going we answer", "thinking of going. We answer"),   # short 15
    ("wind itself the coast", "wind itself. The coast"),
    ("inland route third the", "inland route. Third, the"),
    ("weather so planned around it fourth", "weather, so plan around it. Fourth,"),
    ("kilometers if that's too much we can split it in two and fifth rain it will rain at some point this is",
     "kilometers. If that's too much, we can split it in two. And fifth, rain. It will rain at some point. This is"),
]

ARREGLOS = [
    ("we're the most popular", "Or the most popular"),
    ("and a galicia", "and in Galicia"),
    ("bayano", "Baiona"),
    ("pavua de verzime", "Póvoa de Varzim"), ("esposand", "Esposende"), ("viana de castello", "Viana do Castelo"),
    ("viana do castello", "Viana do Castelo"), ("villa pria da ancora", "Vila Praia de Âncora"), ("via praia da ancora", "Vila Praia de Âncora"),
    ("aguarda", "A Guarda"), ("aguada de bayona", "A Guarda to Baiona"), ("aguada", "A Guarda"), ("camina", "Caminha"), ("camino depends", "Caminha depends"),
    ("oya", "Oia"), ("cabo cie rho", "Cabo Silleiro"), ("theas", "Cíes"), ("biona", "Baiona"), ("bayona", "Baiona"), ("vio", "Vigo"), ("vo", "Vigo"),
    ("arca day", "Arcade"), ("arcadé", "Arcade"), ("redon de la", "Redondela"), ("redondella", "Redondela"), ("ponte sempayo", "Ponte Sampaio"),
    ("calda de rey", "Caldas de Reis"), ("calle de re", "Caldas de Reis"), ("calda", "Caldas"), ("padron", "Padrón"), ("prada do obra dara", "Praza do Obradoiro"),
    ("preta do obra d'orva", "Praza do Obradoiro"), ("santa luizia", "Santa Luzia"), ("mino", "Miño"), ("minho", "Miño"), ("balacao", "bacalao"),
    ("tartar", "tarta"), ("albarino", "Albariño"), ("albert", "albergues"), ("waze", "Ways"), ("tui", "Tui"), ("buen cominos", "Buen Caminos"),
    ("one camino", "Buen Camino"), ("center of river", "the Douro River"), ("sieges", "stages"), ("daypack", "day pack"),
]

ETAPAS = [
    ("1", "Porto → Póvoa de Varzim", "31 km"), ("2", "Póvoa de Varzim → Esposende", "20 km"),
    ("3", "Esposende → Viana do Castelo", "25 km"), ("4", "Viana do Castelo → Vila Praia de Âncora", "18 km"),
    ("5", "Vila Praia de Âncora → A Guarda", "13 km"), ("6", "A Guarda → Baiona", "31 km"),
    ("7", "Baiona → Vigo", "25 km"), ("8", "Vigo → Arcade", "23 km"), ("9", "Arcade → Pontevedra", "12 km"),
    ("10", "Pontevedra → Caldas de Reis", "22 km"), ("11", "Caldas de Reis → Padrón", "19 km"), ("12", "Padrón → Santiago", "25 km"),
]
NUM = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10", "eleven": "11", "twelve": "12"}

# Tramos de las etapas, con las tomas buenas y las repeticiones quitadas.
ETAPA_1_2 = [("stage 1 porto to pavua", "flat and easy to follow", 740, [("stage 1 porto to pavua", "stage 1 porto to pavua", 740)]), ("stage two of to around", "right next to the ocean", 764)]
ETAPAS_3_6 = ("stage three esposand", "split it in two for you", 0,
              [("spectacular the monastery of oya cabo cie", "spectacular the monastery", 49), ("it's long so if you'd like you can split", "it's long so if you'd like we can", 63)])
# Acaba en el Obradoiro: en "Most people just sit down..." se equivoca al empezar (nota de diciembre).
ETAPAS_7_12 = ("and this is where the short route begins", "finally the prada do obra dara", 83,
               [("stage 8 vio to our", "stage 8 vo to arca day around 23", 99), ("stage 11 calle de re", "stage 11 calle de re", 150),
                ("the first glimpse of the cathedral", "the first glimpse of the cathedral", 201)])

# Cada short: tramos = [(frase inicio, frase fin, segundo del bruto desde el que buscar, [quitar])],
# recursos = [(palabra clave, clip, duración)], cartelas = [(clave, dur, antetítulo, texto)].
SHORTS = {
    "h01-error-albergue": dict(
        tramos=[("a lot of people think", "really feel looked after", 227)],
        titulo=["The #1 mistake on", "the [Coastal Camino]"],
        cartelas=[("served", 4.5, "Public albergues", "First come, first served"), ("advance", 4.5, "The other way", "Hotels booked in advance")],
        recursos=[("25", "v183", 2.6), ("bunk", "s2/b/litera-albergue", 2.4), ("rural", "v09", 2.6), ("own", "v04", 2.4), ("family", "v27", 2.2), ("backpack", "v178", 2.4)]),
    "h02-porto-o-baiona": dict(
        tramos=[("so you really have two options", "not a race", 668)],
        titulo=["Porto or Baiona?", "[Two ways] to walk it"],
        mapas=[("260", "costa", 5.0), ("120", "baiona", 5.0)],
        cartelas=[],   # los mapas ya dan la ruta y los km
        recursos=[("coastal", H1V + "costa-dron", 2.6), ("santiago", "v190", 2.6), ("compostela", "v186", 2.4), ("rest", "112", 2.6)]),
    "h03-compostela": dict(
        tramos=[("new to the camino", "receive the compostela", 705), ("if you can walk four", "you can do this", 406)],
        titulo=["Your first Camino?", "[You can do this]"],
        cartelas=[("100", 4.5, "To get the Compostela", "Last 100 km, 2 stamps a day")],
        recursos=[("50", "v138", 2.6), ("stamps", "v186", 2.4), ("hours", "v113", 2.6)]),
    "h04-lo-que-nadie-cuenta": dict(
        tramos=[("now the honest part", "part of the story", 334, [("fourth aguada de bayona", "fourth aguada to bayano", 334)])],
        titulo=["5 honest things about", "the [Coastal Camino]"],
        cartelas=[("stronger", 2.2, "First", "The sun"), ("second", 3.0, "Second", "The wind"), ("boat", 3.5, "Third", "The boat at Caminha"),
                  ("31", 3.5, "Fourth", "A Guarda to Baiona, 31 km"), ("rain", 3.0, "Fifth", "The rain")],
        recursos=[("wind", H1V + "costa-dron", 2.6), ("jacket", "v188", 2.4)]),
    "h05-zapatillas-nuevas": dict(
        tramos=[("walk a little in the weeks", "adapted to your pace", 406)],
        titulo=["Never walk the Camino", "in [brand new shoes]"],
        cartelas=[("socks", 5.0, "Pack", "Socks, blister kit, rain jacket")],
        recursos=[("shoes", "179", 2.4), ("boots", "v187", 2.4), ("jacket", "v188", 2.2), ("adapted", "v183", 2.4)]),
    "h06-sin-mochila": dict(
        tramos=[("in the morning you leave", "knees will thank you", 288)],
        titulo=["Walk the Camino", "[without the backpack]"],
        cartelas=[("reception", 4.5, "Luggage transfer", "Hotel to hotel")],
        recursos=[("backpack", "v178", 2.2), ("suitcase", "v01", 2.4), ("waiting", "v02", 2.4), ("snack", "v142", 2.4)],
        comas=[3.17, 10.13, 10.59]),   # "water" sola y "when" separado de "reception" (notas de diciembre)
    "h07-mejor-epoca": dict(
        tramos=[("spring is the most beautiful", "the time that fits you", 457)],
        titulo=["The best time to", "walk [the Camino]"],
        cartelas=[("spring", 3.0, "Spring", "Green and mild"), ("summer", 3.0, "Summer", "Lively, long days"), ("autumn", 3.0, "Autumn", "Quieter, softer"), ("winter", 3.0, "Winter", "Real peace")],
        recursos=[("green", "v111", 2.4), ("sunsets", H1V + "playas-acantilados", 2.6), ("authentic", "v193", 2.4), ("peace", "v118", 2.6)]),
    # Comida de Galicia: solo los clips reales que hay (pulpo y pimientos de Padrón); el pan no es empanada.
    "h08-comida": dict(
        tramos=[("as for food", "very fair price", 450)],
        titulo=["What to eat on the", "[Portuguese Camino]"],
        sinRelleno=True,   # en la comida, solo planos de comida
        cartelas=[("portugal", 4.0, "Portugal", "Bacalao, sardines, pastel de nata"), ("galicia", 4.0, "Galicia", "Octopus, empanada, Albariño")],
        recursos=[("seafood", "s2/b/arroz-plato", 1.3), ("pastel", "s2/b/nata-plato", 1.6), ("octopus", "v185", 2.2)]),   # solo pulpo, arroz y nata (nota de diciembre)
    "h09-dudas": dict(
        # Solo las señales: acaba en "a lovely feeling" (nota de diciembre: sin lo del español ni el pago).
        tramos=[("will i get lost", "is a lovely feeling", 541, [("and watching that number and", "watching that number go", 541)])],
        titulo=["Will I get [lost]", "on the Camino?"],
        cartelas=[("yellow", 4.5, "Follow", "Yellow arrows and markers")],
        recursos=[("scallop", "v140", 2.4), ("kilometers", "v16", 2.4)]),
    "h10-barco-a-espana": dict(
        tramos=[("stage 5 via praia", "split it in two for you", 19, ETAPAS_3_6[3])],
        titulo=["Crossing into Spain", "[by boat]"],
        cartelas=[("tide", 4.5, "Tip", "Check the boat times the day before")],
        recursos=[("monastery", H1V + "monasterio-oia", 1.7), ("cabo", H1V + "cabo-silleiro", 1.8), ("cíes", H1V + "playas-acantilados", 2.4), ("split", "v113", 2.4)]),
    "h11-las-12-etapas": dict(
        # Mini intro con el mapa entero antes de ir etapa por etapa (nota de diciembre).
        tramos=[("this is the portuguese coastal camino", "portuguese coastal camino", 640),
                ("the full coastal camino from porto", "around 260 kilometers", 665)] + ETAPA_1_2 + [ETAPAS_3_6, ETAPAS_7_12],
        titulo=["All [12 stages]", "of the Coastal Camino"], etapas=True,
        mapas=[("260", "costa", 5.0)],
        recursos=[("boardwalks", H1V + "costa-dron", 2.4), ("ocean", H1V + "playas-acantilados", 2.4), ("santa", H1V + "santa-luzia", 2.6), ("pine", "v116", 2.4),
                  ("monastery", H1V + "monasterio-oia", 1.7), ("cabo", H1V + "cabo-silleiro", 1.8), ("beaches", H1V + "playas-acantilados", 2.4),
                  ("promenades", H1V + "costa-dron", 2.4), ("pilgrims", "v135", 2.4), ("villages", "v111", 2.4), ("towers", "v190", 2.6),
                  ("stones", "v191", 2.8)]),
    "h12-baiona-santiago": dict(
        tramos=[ETAPAS_7_12],
        titulo=["Baiona to Santiago:", "[the last 120 km]"], etapas=True,
        mapas=[("here", "baiona", 5.0)],
        recursos=[("beaches", H1V + "playas-acantilados", 2.4), ("promenades", H1V + "costa-dron", 2.4), ("pilgrims", "v135", 2.4), ("villages", "v111", 2.4),
                  ("towers", "v190", 2.6), ("stones", "v191", 2.8)]),
    "h13-12-etapas-60s": dict(
        tramos=[("this is the portuguese coastal camino", "portuguese coastal camino", 640),
                ("stage 1 porto to pavua", "around 31 kilometers", 749), ("stage two of to", "around 20 kilometers", 764),
                ("stage three esposand", "around 25 kilometers", 0), ("stage four", "around 18 kilometers", 19), ("stage 5", "around 13 kilometers", 19),
                ("stage 6", "around 31 kilometers", 49), ("stage 7", "around 25 kilometers", 83), ("stage 8 vo to arca day", "around 23 kilometers", 120),
                ("stage 9", "around 12 kilometers", 138), ("stage 10", "around 22 kilometers", 149), ("stage 11", "around 19 kilometers", 181),
                ("stage 12", "the most emotional day", 197)],
        titulo=["12 stages of the Coastal Camino", "[in under 2 minutes]"], etapas=True, cortas=True,
        mapas=[("around", "costa", 4.5)],
        recursos=[("emotional", "v190", 2.4)]),
    "h14-llegar-al-inicio": dict(
        tramos=[("getting to the start is easy", "buses or trains", 378)],
        titulo=["How to get", "to the start of", "[the Camino]"],
        cartelas=[("airport", 4.5, "Starting in Porto", "Porto Airport, then the metro"), ("vigo", 4.5, "Starting in Baiona", "Vigo Airport, 40 min away")],
        # Nota de diciembre: solo Hilary hablando, sin vídeos de stock.
        recursos=[], sinRelleno=True),
    "h15-costa-o-central": dict(
        # Nota de diciembre: de "shorter distance" salta a "tell us in the comments" y acaba en "every single one".
        tramos=[("coastal or central choose the coast", "and shorter distance", 567), ("tell us in the comments", "every single one", 602), ("buen camino", "buen camino", 628)],   # cierra con la despedida: acababa en seco (nota de diciembre)
        titulo=["Coastal or Central?", "[Porto or Baiona?]"],   # sin mapa: no aportaba (nota de diciembre)
        cartelas=[("sea", 4.0, "The coast", "Sea views, a bit more wind"), ("forests", 4.0, "The central route", "Forests, villages, shorter distance")],
        recursos=[("sea", H1V + "playas-acantilados", 2.4), ("forests", "v111", 2.4)]),
    "h16-etapa-12": dict(
        # "Most people..." de la segunda toma (227): en la primera se traba antes (nota de diciembre).
        tramos=[("stage 12 padron to santiago", "finally the prada do obra dara", 197, [("the first glimpse of the cathedral", "the first glimpse of the cathedral", 201)]),
                ("most people just sit down", "stay there for a while", 227)],
        titulo=["The last day", "[into Santiago]"],
        cartelas=[("emotional", 4.0, "Stage 12", "The most emotional day")],
        recursos=[("tired", "v183", 2.4), ("towers", "v190", 2.6), ("old", "v24", 2.4), ("finally", "v22", 2.4), ("stones", "v191", 2.8)]),
    "h17-que-incluye": dict(
        tramos=[("your pilgrims credential", "completely free", 288, [("if you like us to organize every", "if you like us to organize everything", 288)])],
        titulo=["What's included", "[when you walk with us]"],
        cartelas=[("credential", 4.5, "Included", "Credential, 24h help, assistance vehicle")],
        recursos=[("credential", "v186", 2.2), ("phone", "v117", 2.2), ("bed", "v04", 2.2), ("luggage", "v01", 2.2)]),
    "h18-oporto": dict(
        tramos=[("the coastal camino officially begins in porto", "walks with you for days", 727)],
        titulo=["Porto: where the", "[Coastal Camino] begins"],
        cartelas=[("cobbled", 4.5, "Porto", "Cobbled streets, the Douro, port wine")],
        recursos=[("cobbled", H1V + "oporto-ribeira", 3.9), ("atlantic", H1V + "playas-acantilados", 2.6)]),
    "h19-es-seguro": dict(
        tramos=[("will i get lost", "very few of them feel lonely", 541, [("and watching that number and", "watching that number go", 541)])],
        titulo=["Is the Camino safe", "[to walk alone?]"],
        cartelas=[("alone", 4.0, "Walking alone?", "Very safe, rarely lonely")],
        recursos=[("scallop", "v140", 2.4), ("kilometers", "v16", 2.4), ("pilgrims", "v135", 2.2), ("alone", "v174", 2.4)]),
}


def sh(*a, **k):
    return subprocess.run(["nice", "-n", "19", *a], check=True, **k)


W = json.load(open(PALABRAS))
# En 747,1 Whisper pega "Stage" a un balbuceo; el "Stage 1" bueno empieza en 749,3 (short 11 y 13).
for _w in W:
    if abs(_w[0] - 747.1) < 0.15 and _w[2].strip().lower() == "stage":
        _w[0], _w[1] = 749.3, 749.5
    # En 120,5 Whisper estira "stage" sobre un empalme del bruto (silencio digital
    # y chasquido); la palabra suena en 122,5 (shorts 11 y 12, nota de diciembre).
    if abs(_w[0] - 120.5) < 0.15 and _w[2].strip().lower() == "stage":
        _w[0], _w[1] = 122.5, 122.7
    # Whisper adelanta "coastal" en 570,9 y el corte se traía el final de "lonely" (short 15).
    if abs(_w[0] - 570.88) < 0.15 and _w[2].strip().lower() == "coastal":
        _w[0] = 571.4
    # "tell us in the comments" suena en 615,25, no en 614,8 (si no, se cuela "Bayona"; short 15).
    if abs(_w[0] - 614.8) < 0.15 and _w[2].strip().lower() == "tell":
        _w[0] = 615.25
    # El "fourth" bueno suena en 360,82, tras un empalme del bruto con silencio digital (short 4).
    if abs(_w[0] - 359.94) < 0.15 and _w[2].strip().lower() == "fourth":
        _w[0] = 360.84
    # "the full coastal Camino" empieza en 670,68; antes se colaba el final de "options" (short 11).
    if abs(_w[0] - 670.46) < 0.15 and _w[2].strip().lower() == "the":
        _w[0] = 670.68
    # "In the morning" empieza en 291,5; Whisper lo pega a "backpack" (short 6).
    if abs(_w[0] - 291.1) < 0.15 and _w[2].strip().lower() == "in":
        _w[0] = 291.5
# Short 4: tiempos medidos de nuevo con faster-whisper (medium.en) en 333-377 s.
# La transcripción general adelantaba hasta 0,6 s algunas palabras y los
# subtítulos iban por delante de la voz (nota de diciembre).
RETIEMPOS = {343.50: 343.82, 346.62: 347.22, 347.46: 347.72, 354.04: 354.52, 358.20: 358.62,
             364.22: 364.58, 365.54: 366.00, 367.46: 367.80, 368.14: 368.52, 368.60: 369.10, 374.22: 374.78}
for _w in W:
    if round(_w[0], 2) in RETIEMPOS:
        _w[0] = RETIEMPOS[round(_w[0], 2)]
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
INI_FIJO = {63.06: 62.97, 360.84: 360.82, 291.5: 291.47, 670.68: 670.6}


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
FIN_FIJO = {623.12: 623.22}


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
                out.append({"t": bien + cola, "en": pal[i]["en"], "fin": pal[i + len(m) - 1]["fin"]})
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
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", BRUTO, "-frames:v", "1", "-vf", "crop=160:200:880:330,scale=40:50",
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
    os.makedirs(os.path.join(PUBLIC, "hshorts2"), exist_ok=True)
    src = f"hshorts2/{sid}.mp4"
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
        csrc = (clip if "/" in clip else V + clip) + ".mp4"
        dmax = duracion(csrc) - 0.1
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
            recursos.append({"en": round(t0, 2), "dur": d, "src": csrc, "desde": 0.0})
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
