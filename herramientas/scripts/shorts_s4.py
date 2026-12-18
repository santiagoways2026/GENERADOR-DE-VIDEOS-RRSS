"""Shorts del Script 4 (Complete guide to the Camino de Santiago). Los usa hilary_yt_shorts.py s4.

tramos = [(frase inicio, frase fin, segundo de la base desde el que buscar, [quitar])],
recursos = [(palabra clave, clip, duración)], cartelas = [(clave, dur, antetítulo, texto)].
Sin mapas: los verticales marcan otros km que los que dice Hilary (763 frente a 780).
"""
B, BR, R, XS, V = "s2/b/", "brutos/", "s4/r/", "xacobeo/stock/", "hilary1v/"

ETAPAS = []

ARREGLOS_VIDEO = [
    ("saint -jean -pia de port", "Saint-Jean-Pied-de-Port"), ("saint jean pia de port", "Saint-Jean-Pied-de-Port"),
    ("bugou", "Burgos"), ("lyon", "León"), ("biona", "Baiona"), ("farol", "Ferrol"), ("orenz", "Ourense"), ("mirxia", "Muxía"),
    ("confederatea", "Ponferrada"), ("french wave", "French Way"), ("portuguese wave", "Portuguese Way"), ("tui", "Tui"),
    ("porto de santiago", "Porto to Santiago"), ("full year", "Holy Year"), ("albaic", "Albergues,"), ("wear a phone", "we're a phone"),
    ("compostala", "Compostela"), ("falls into sunday", "falls on a Sunday"), ("st", "St."),
]

SHORTS = {
    "g01-que-es-el-camino": dict(
        tramos=[("the camino de santiago is a network", "walking it for the first time", 30)],
        titulo=["What is", "[the Camino?]"],
        recursos=[("thousand", B + "capiteles-portico", 2.4), ("cathedral", BR + "catedral-a", 2.4), ("holiday", BR + "grupo-mimosas", 2.2),
                  ("cultural", R + "yt-gaiteros", 2.2), ("over", R + "yt-pareja-mayor", 2.4)]),
    "g02-compostela": dict(
        tramos=[("when you arrive in santiago you can", "about the journey", 77)],
        titulo=["How to get", "[the Compostela]"],
        cartelas=[("100", 4.0, "The Compostela", "Last 100 km, 2 stamps a day")],
        recursos=[("certificate", B + "compostela-sellada", 2.4), ("stamps", B + "sellando-credencial", 2.4), ("journey", BR + "piernas", 2.2)]),
    "g03-camino-frances": dict(
        tramos=[("the french way is the most famous", "perfect for a first camino", 128)],
        titulo=["The French Way:", "[where to start]"],
        cartelas=[("763", 4.0, "From Saint-Jean", "Around 763 km, a month"), ("111", 4.0, "From Sarria", "Around 111 km, a week")],
        recursos=[("burgos", R + "yt-burgos", 2.4), ("busiest", B + "211", 2.4)]),
    "g04-camino-portugues": dict(
        tramos=[("the portuguese way is the second", "this is your route", 162)],
        titulo=["Portuguese Way:", "[inland or coast?]"],
        cartelas=[("240", 4.0, "From Porto", "Around 240 km"), ("120", 4.0, "From Tui", "Around 120 km")],
        recursos=[("ocean", V + "costa-dron", 2.6), ("fishing", V + "pueblo-pesquero", 2.4)]),
    "g05-ingles-y-norte": dict(
        tramos=[("the english way starts in", "in about a week", 197)],
        titulo=["Two Caminos", "[in the north]"],
        cartelas=[("115", 4.0, "English Way", "From Ferrol, around 115 km"), ("824", 4.0, "Northern Way", "From Irún, around 824 km")],
        recursos=[("cliffs", V + "playas-acantilados", 2.4), ("food", BR + "vieiras", 2.2)]),
    "g06-primitivo-y-plata": dict(
        tramos=[("the primitive way is the very first", "a hidden gem for a short camino", 238)],
        titulo=["Two hidden", "[Caminos]"],
        cartelas=[("316", 4.0, "Primitive Way", "From Oviedo, around 316 km"), ("six", 4.0, "Vía de la Plata", "From Ourense, 5 or 6 days")],
        recursos=[("mountain", R + "yt-sendero-monte", 2.4), ("villages", R + "yt-puente-pueblo", 2.4)]),
    "g07-que-camino-elegir": dict(
        tramos=[("so which one would you choose", "adapted to your pace", 303)],
        titulo=["Which Camino", "[should you walk?]"],
        cartelas=[("week,", 4.0, "One week", "100 to 160 km"), ("20", 4.0, "Most stages", "About 20 km a day")],
        recursos=[("sea", V + "peregrino-olas", 2.2), ("adventure", R + "yt-subida", 2.2)]),
    "g08-cuando-ir": dict(
        tramos=[("spring has mild temperatures", "the perfect balance", 355)],
        titulo=["When to walk", "[the Camino?]"],
        cartelas=[("balance", 3.5, "Best time", "Spring and early autumn")],
        recursos=[("spring", BR + "campo-flores", 2.4), ("summer", XS + "multitud-calle", 2.4), ("autumn", B + "219", 2.4), ("winter", B + "fuego", 2.4)],
        sinRelleno=True),
    "g09-ano-santo-2027": dict(
        tramos=[("and one more thing when the", "book early", 383)],
        titulo=["2027 is", "[a Holy Year]"],
        cartelas=[("2027", 4.0, "Holy Year", "2027, then not until 2032"), ("door", 4.0, "The Holy Door", "Open for the whole year")],
        recursos=[("door", BR + "catedral-b", 2.4), ("atmosphere", B + "santiago-plaza-obradoiro-gente", 2.4)]),
    "g10-donde-dormir": dict(
        tramos=[("there are different ways to sleep", "which you can book ahead", 420), ("with luggage transfer your suitcase", "any medication you need", 450)],
        titulo=["Where to sleep", "[on the Camino]"],
        cartelas=[("served", 4.0, "Public albergues", "First come, first served"), ("ahead", 4.0, "Book ahead", "Your own room and bathroom")],
        recursos=[("hostels", B + "litera-albergue", 2.4), ("rural", BR + "casa-rural", 2.4), ("suitcase", R + "yt-maletas", 2.4),
                  ("small", B + "chciha-poneidno-mochila-con-logo-snatiagoways", 2.4)]),
    "g11-errores": dict(
        tramos=[("here are the mistakes we see", "that's where the magic is", 487)],
        titulo=["5 Camino", "[mistakes]"],
        recursos=[("lunch", BR + "brindis", 2.4)]),
    "g12-regla-de-oro": dict(
        tramos=[("the golden rule never walk", "use on the camino", 527)],
        titulo=["Golden rule:", "[no new shoes]"],
        cartelas=[("10", 4.0, "Your backpack", "10% of your body weight, at most")],
        recursos=[("shoes", B + "botas", 2.4), ("broken", B + "atando-botas", 2.2), ("regularly", R + "yt-piernas-baston", 2.4)]),
    "g13-en-bici": dict(
        tramos=[("by bike the rule is different", "can be transferred too", 563)],
        titulo=["The Camino", "[by bike]"],
        cartelas=[("200", 4.0, "By bike", "The last 200 km at least"), ("60", 3.5, "By bike", "50 to 60 km a day")],
        recursos=[("transferred", B + "186", 2.4)]),
    "g14-precio": dict(
        tramos=[("there's no single price", "exactly what's included", 609)],
        titulo=["How much does", "[the Camino cost?]"],
        recursos=[("accommodation", B + "hotel", 2.4), ("luggage", R + "yt-maletas", 2.2)]),
    "g15-mayores-y-seguridad": dict(
        tramos=[("am i too old to walk", "the number in spain is 112", 637)],
        titulo=["Am I too old", "[for the Camino?]"],
        cartelas=[("112", 3.5, "Emergencies", "112 in Spain")],
        recursos=[("60s", R + "yt-peregrinas-mayores", 2.4), ("surrounded", R + "yt-sendero-grupo", 2.4)]),
    "g16-preguntas": dict(
        tramos=[("will i get lost", "carry some cash for small villages", 683)],
        titulo=["4 questions", "[everyone asks]"],
        recursos=[("arrows", BR + "flecha", 2.2), ("markers", B + "pareja-mayor-mojon", 2.4), ("welcome", B + "plaza-peregrinos", 2.2)]),
}
