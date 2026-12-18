"""Shorts del Script 3 (Camino Inglés: Ferrol or A Coruña?). Los usa hilary_yt_shorts.py s3.

tramos = [(frase inicio, frase fin, segundo de la base desde el que buscar, [quitar])],
recursos = [(palabra clave, clip, duración)], cartelas = [(clave, dur, antetítulo, texto)].
Sin mapa: el vertical del Camino Inglés marca 120 km y Hilary dice "around 115".
No hay metraje de Ferrol, Pontedeume, Betanzos ni Bruma: no se pone otro pueblo en su lugar.
"""
B, BR, R, XS, V = "s2/b/", "brutos/", "s4/r/", "xacobeo/stock/", "hilary1v/"

ETAPAS = [
    ("1", "Ferrol → Pontedeume", "~30 km"), ("2", "Pontedeume → Betanzos", "~20 km"), ("3", "Betanzos → Bruma", "~24 km"),
    ("4", "Bruma → Sigüeiro", "~25 km"), ("5", "Sigüeiro → Santiago", "~16 km"),
]

ARREGLOS_VIDEO = [
    ("farol", "Ferrol"), ("feral", "Ferrol"), ("ferrell", "Ferrol"), ("alcaruna", "A Coruña"), ("acuna", "A Coruña"), ("acaruna", "A Coruña"),
    ("al caruña", "A Coruña"), ("cominos", "Caminos"), ("ponte de may", "Pontedeume."), ("ponte de me", "Pontedeume"),
    ("betantos", "Betanzos"), ("betenzos", "Betanzos"), ("gruma", "Bruma."), ("siguero", "Sigüeiro"), ("knight", "night"),
    ("pata da obra dai row", "Praza do Obradoiro."), ("butafumai roll", "botafumeiro,"), ("compostala", "Compostela,"),
    ("public elbows", "public albergues"), ("auberges", "albergues,"), ("next bag", "next bed"), ("when you were right", "when you arrive."),
    ("santiago waits", "Santiago Ways."), ("tartar de", "tarta de"), ("tortilla de betenzos", "tortilla in Betanzos,"),
    ("reasons", "Three reasons."), ("four", "Stage four,"), ("we've already", "you've already"), ("extreme", "Nothing extreme,"),
]

SHORTS = {
    "k01-ferrol-o-coruna": dict(
        tramos=[("there are two places to start", "help you plan your stages", 18)],
        titulo=["Ferrol or", "[A Coruña?]"],
        cartelas=[("115", 4.0, "From Ferrol", "Around 115 km: enough"), ("75", 4.0, "From A Coruña", "About 75 km: not enough")],
        recursos=[("stamps", B + "sellando-credencial", 2.4), ("credential", BR + "credencial", 2.0)]),
    "k02-por-que-ingles": dict(
        tramos=[("centuries ago pilgrims from england", "this is the english way", 0), ("in the middle ages the journey", "your name on it", 57)],
        titulo=["Why is it called", "[the English Way?]"],
        recursos=[("sea", V + "costa-dron", 2.6), ("busy", B + "211", 2.2), ("dangerous", B + "capiteles-portico", 2.2)]),
    "k03-etapas-1-y-2": dict(
        tramos=[("stage one ferrol to", "runny in the middle", 96)],
        titulo=["English Way:", "[stages 1 and 2]"], etapas=True,
        recursos=[("estuary", R + "yt-sendero", 2.4)]),
    "k04-etapas-3-a-5": dict(
        tramos=[("stage three betantos to", "never forget", 128)],
        titulo=["English Way:", "[stages 3 to 5]"], etapas=True,
        cartelas=[("bruma", 4.0, "Stage 4 · ~25 km", "Bruma → Sigüeiro")],
        recursos=[("toughest", R + "yt-subida", 2.4), ("forests", XS + "bosque-peregrinos", 2.4), ("city", B + "llegada-a-santiago", 2.4),
                  ("office", B + "compostela-sellada", 2.2)]),
    "k05-por-que-elegirlo": dict(
        tramos=[("reasons it's short", "for the rest of the camino", 180), ("this route is ideal", "time to think", 368)],
        titulo=["Why walk", "[the English Way?]"],
        cartelas=[("six", 4.0, "Quiet", "About 6 in 100 pilgrims")],
        recursos=[("bars", BR + "terraza", 2.4), ("friends", BR + "brindis", 2.4), ("couples", R + "yt-pareja-contraluz", 2.4)]),
    "k06-donde-dormir": dict(
        tramos=[("so where do you sleep", "the link is in the description", 200)],
        titulo=["Where to sleep", "[on the English Way]"],
        cartelas=[("served", 4.0, "Public albergues", "First come, first served"), ("ahead", 4.0, "Book ahead", "Your own room and bathroom")],
        recursos=[("albergues", B + "litera-albergue", 2.4), ("rural", BR + "casa-rural", 2.2), ("luggage", B + "188", 2.2), ("navigation", B + "app", 2.4)]),
    "k07-la-parte-dura": dict(
        tramos=[("honest version", "every day is shorter", 246)],
        titulo=["The honest part", "[of this Camino]"],
        cartelas=[("30", 4.0, "Day one", "Around 30 km"), ("climb", 4.0, "The biggest climb", "On the way to Bruma")],
        recursos=[("water", R + "yt-mochila", 2.4)]),
    "k08-cuantos-dias": dict(
        tramos=[("english way is perfect if", "start the camino relaxed", 272)],
        titulo=["How many days", "[do you need?]"],
        cartelas=[("seven", 4.0, "In total", "7 days: 5 of walking"), ("45", 4.0, "Closest airports", "A Coruña and Santiago")],
        recursos=[("walk", R + "yt-sendero", 2.4), ("spend", BR + "catedral-a", 2.4), ("going", B + "llegada-a-santiago", 2.4)]),
    "k09-que-llevar": dict(
        tramos=[("basic preparation is enough", "a lot of peace", 314)],
        titulo=["What to pack", "[and when to go]"],
        recursos=[("trail", B + "atando-botas", 2.4), ("pack", B + "chciha-poneidno-mochila-con-logo-snatiagoways", 2.4),
                  ("spring", BR + "campo-flores", 2.4), ("winter", B + "fuego", 2.4)]),
    "k10-comida-y-consejos": dict(
        tramos=[("as for food", "a great value", 350), ("in galicia lunch is usually", "it can change quickly", 385)],
        titulo=["Food and tips", "[for Galicia]"], sinRelleno=True,
        cartelas=[("112", 3.5, "Emergencies", "112 in Spain")],
        recursos=[("soup", B + "caldo-gallego", 2.0), ("octopus", B + "pulpo", 2.0), ("menu", B + "pan", 2.0)]),
    "k11-preguntas": dict(
        tramos=[("can i do it in a week", "the link is in the description", 401)],
        titulo=["5 questions", "[about this Camino]"],
        recursos=[("locals", B + "plaza-peregrinos", 2.2), ("arrows", BR + "flecha", 2.2), ("markers", B + "pareja-mayor-mojon", 2.4)]),
}
