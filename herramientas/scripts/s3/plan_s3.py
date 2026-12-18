"""Plan del guion 3 (Camino Inglés: Ferrol or A Coruña?, Hilary).

Mismo esquema que el Script 4 (plan_s4.py): base limpia de Hilary hablando
(video/public/s3/base.mp4, de base_s3.py) y, encima, piezas colocadas por
palabras de la transcripción (/home/user/trabajo/s3/palabras_v1.json).
Genera video/src/hilary/v3-ingles.json (composición HilaryYT-v3-ingles).

No hay metraje propio de Ferrol, Pontedeume, Neda, Betanzos ni Bruma: cuando
nombra esos sitios no se pone otro pueblo haciéndose pasar por ellos; va el
mapa, la ficha de etapa o Hilary. Los recursos genéricos solo ilustran lo que
es genérico (el mar, un sendero, unas botas, comida que sí tenemos).
"""
import json, re, subprocess, sys
sys.path.insert(0, '/home/user/GENERADOR-DE-VIDEOS-RRSS/herramientas/scripts/hilary')
import extras_yt as X

W = json.load(open('/home/user/trabajo/s3/palabras_v1.json'))
P = '/home/user/GENERADOR-DE-VIDEOS-RRSS/video/public/'
TOTAL = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', P + 's3/base.mp4'], capture_output=True, text=True).stdout or 461.53)
toks = [re.sub(r"[^a-z0-9]", "", w[2].lower()) for w in W]


def t(frase, desde=0.0):
    f = [re.sub(r"[^a-z0-9]", "", x) for x in frase.lower().split()]
    for i in range(len(toks)):
        if W[i][0] < desde: continue
        if toks[i:i + len(f)] == f: return W[i][0]
    raise SystemExit(f'no encuentro: {frase}')


def info(src):
    if src.lower().endswith(('.jpg', '.jpeg', '.png')): return 1e9, False
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'format=duration:stream=width,height', '-of', 'json', P + src], capture_output=True, text=True).stdout
    j = json.loads(o)
    s = j['streams'][0]
    return float(j['format']['duration']), s['height'] > s['width']


def dur(src): return info(src)[0]


piezas = []
def rec(en, d, src, desde=0.0, vel=1.0, ventana=False, mapa=False, **kw):
    total, vertical = info(src)
    if vertical and not ventana: ventana = True   # los verticales, en ventana a la izquierda
    disp = (total - desde) / vel
    if d > disp + 0.05:
        vel = round(max(0.65, (total - desde - 0.05) / d), 3)
        d = min(d, (total - desde - 0.05) / vel)
        print('AJUSTE', src.split('/')[-1], 'vel', vel, 'dur', round(d, 2))
    p = {'tipo': 'recurso', 'en': round(en, 2), 'dur': round(d, 2), 'src': src, 'desde': desde}
    if vel != 1.0: p['velocidad'] = vel
    if ventana: p['ventana'] = ventana
    if mapa: p['mapa'] = True
    p.update(kw)
    piezas.append(p)


def mapa(en, hasta_en, nombre, desde=0.0):
    src = f's3/m/{nombre}.mp4' if nombre.endswith('sin-km') else f's4/m/{nombre}.mp4'
    d = hasta_en - en
    vel = round(max(1.0, (dur(src) - desde - 0.05) / d), 3)
    rec(en, d, src, desde, vel, mapa=True)


R, B, BR, XS, V = 's4/r/', 's2/b/', 'brutos/', 'xacobeo/stock/', 'hilary1v/'

# ---------------------------------------------------------------- recursos
# Gancho: el mar por el que llegaban, y el Camino tranquilo frente a las rutas llenas
rec(t('sailed across the sea'), t('today its one of') - 0.2 - t('sailed across the sea'), V + 'costa-dron.mp4', ventana='h', tamano=0.8, fijo=True)
rec(t('far quieter than'), t('this is the english way') - 0.15 - t('far quieter than'), B + '211.mp4')
# Dos salidas: el mapa del Camino Inglés
mapa(t('this is the english way') - 0.1, t('from farol its') - 0.15, 'ingles-sin-km')  # sin contador: el mapa marca 120 km y Hilary dice 115
rec(t('collect two stamps'), 2.4, B + 'sellando-credencial.mp4')
rec(t('in your pilgrims credential'), 2.2, BR + 'credencial.mp4')
rec(t('help you plan your stages'), 3.0, R + 'yt-mapa-papel.mp4')
# Por qué "inglés"
rec(t('in the middle ages'), 3.0, B + 'capiteles-portico.mp4')
rec(t('came by sea instead'), 2.8, V + 'peregrino-olas.mp4', ventana=True)
rec(t('walking on to santiago'), 2.6, BR + 'catedral-a.mp4')
# Nuevo en el Camino
rec(t('new to the camino'), 2.6, BR + 'catedral-b.mp4')
rec(t('you just need comfortable'), 2.6, B + 'botas.mp4')
rec(t('are over 50'), 3.4, R + 'yt-pareja-mayor.mp4')
# Etapas (sin pueblos ajenos haciéndose pasar por los suyos)
rec(t('the longest day'), 3.0, R + 'yt-sendero.mp4')
rec(t('the toughest stage'), 3.2, R + 'yt-subida.mp4')
rec(t('go at your own pace'), 2.4, BR + 'piernas.mp4')
rec(t('on quiet tracks'), 3.4, XS + 'bosque-peregrinos.mp4')
rec(t('the final walk into'), t('when you arrive take') - t('the final walk into'), B + 'llegada-a-santiago.mp4', 2.0)
rec(t('visit pilgrims office'), 2.6, B + 'compostela-sellada.mp4')
rec(t('walk into the cathedral'), 2.4, B + 'catedral-berenguela.mp4')
# Clip de cliente llegando a Santiago
rec(t('its something youll never'), 3.6, B + 'santiago-plaza-obradoiro-gente-abrazandose.mp4')
# Tres razones
rec(t('small villages local bars'), 3.2, BR + 'terraza.mp4')
rec(t('often become friends'), 3.2, BR + 'brindis.mp4')
# Dónde dormir
rec(t('there are fewer auberges'), 3.4, B + 'litera-albergue.mp4', ventana=True)
rec(t('a hotel or a rural'), 2.2, BR + 'casa-rural.mp4', sinSalida=True)
rec(t('a private room with'), 2.4, B + '35.mp4', sinEntrada=True)
rec(t('and your bag waiting'), 2.6, B + '185.mp4')
# Cómo ayudamos
rec(t('move your luggage every'), 2.4, B + '188.mp4')
rec(t('give you a navigation'), 3.0, B + 'app.mp4')
# Lo duro
rec(t('carry water and some'), 2.6, R + 'yt-mochila.mp4')
# Forma física y equipaje
rec(t('walk regularly before'), 2.6, R + 'yt-piernas-baston.mp4')
rec(t('wear trail shoes'), 3.0, B + 'atando-botas.mp4')
rec(t('a small day pack'), 3.0, B + 'chciha-poneidno-mochila-con-logo-snatiagoways.mp4')
# Cuándo ir
rec(t('spring and autumn are'), 3.0, BR + 'campo-flores.mp4')
rec(t('summer is warm'), 3.0, BR + 'contraluz.mp4')
rec(t('in winter expect'), 3.6, B + 'fuego.mp4', 0.5)
# Comida: plato a plato, cortes secos (no hay tortilla ni queso grabados: esos van en la lista)
rec(t('galician soup') - 0.35, t('octopus') - t('galician soup') + 0.35, B + 'caldo-gallego.mp4', sinSalida=True)
rec(t('octopus'), t('and of course a slice') - t('octopus'), B + 'pulpo.mp4', sinEntrada=True)
rec(t('ask for the pilgrims'), 2.8, B + 'pan.mp4')
# Para quién es
rec(t('already walked a camino'), 3.0, R + 'yt-sendero-grupo.mp4')
rec(t('peace and quiet over'), 3.0, R + 'yt-sendero-monte.mp4')
rec(t('a lovely option for couples'), 2.6, R + 'yt-pareja-contraluz.mp4')
# Preguntas
rec(t('locals are very welcoming'), 2.6, B + 'plaza-peregrinos.mp4')
rec(t('yellow arrows'), 2.4, BR + 'flecha.mp4')
rec(t('stone markers'), 2.6, B + 'pareja-mayor-mojon.mp4')
# Tu turno
rec(t('if youd like us to organize'), TOTAL - t('if youd like us to organize'), R + 'yt-atardecer-grupo.mp4')

# ---------------------------------------------------------------- cartelas
RUTA = 'English Way'
CART = [
    {'tipo': 'dos', 'en': t('from farol its'), 'dur': t('and remember the rule') - 0.3 - t('from farol its'), 'opciones': [
        {'titulo': 'Ferrol', 'lineas': ['Around 115 km', 'Enough for the Compostela']},
        {'titulo': 'A Coruña', 'lineas': ['About 75 km', 'Not enough']}]},
    {'tipo': 'dato', 'en': t('walk at least the last'), 'dur': 6.0, 'antetitulo': 'The Compostela', 'cifra': '100 km', 'texto': 'the minimum on foot, with two stamps a day'},
    {'tipo': 'banda', 'en': t('thats how it got'), 'dur': 6.5, 'antetitulo': 'Why “English”?', 'titulo': 'Pilgrims came by sea', 'texto': 'From the British Isles and Northern Europe'},
    {'tipo': 'etapa', 'en': t('stage one'), 'dur': t('our tip split') - 0.3 - t('stage one'), 'ruta': RUTA, 'num': 'Stage 1', 'antetitulo': 'The longest day', 'tramo': 'Ferrol to Pontedeume', 'datos': [['Distance', '~30 km'], ['Climb', '+380 m'], ['Terrain', 'Easy']]},
    {'tipo': 'consejo', 'en': t('our tip split'), 'dur': t('stage two') - 0.4 - t('our tip split'), 'antetitulo': 'Our tip', 'titulo': 'Split it with a night in Neda'},
    {'tipo': 'etapa', 'en': t('stage two'), 'dur': t('betantos has a') - t('stage two') + 2.0, 'ruta': RUTA, 'num': 'Stage 2', 'antetitulo': 'Medieval Betanzos', 'tramo': 'Pontedeume to Betanzos', 'datos': [['Distance', '~20 km'], ['Climb', '+510 m'], ['Terrain', 'Moderate']]},
    {'tipo': 'banda', 'en': t('youll want to try'), 'dur': t('stage three') - 0.4 - t('youll want to try'), 'antetitulo': 'In Betanzos', 'titulo': 'Try the tortilla', 'texto': 'Soft and runny in the middle'},
    {'tipo': 'etapa', 'en': t('stage three'), 'dur': t('extreme just start') - t('stage three'), 'ruta': RUTA, 'num': 'Stage 3', 'antetitulo': 'The toughest stage', 'tramo': 'Betanzos to Bruma', 'datos': [['Distance', '~24 km'], ['Climb', '+630 m'], ['Terrain', 'High']]},
    {'tipo': 'consejo', 'en': t('extreme just start'), 'dur': t('four bruma') - 0.4 - t('extreme just start'), 'antetitulo': 'One climb of ~300 m', 'titulo': 'Start early, go at your pace'},
    {'tipo': 'etapa', 'en': t('four bruma') - 0.4, 'dur': t('this is where you really') - t('four bruma') + 0.4, 'ruta': RUTA, 'num': 'Stage 4', 'antetitulo': 'An easier day', 'tramo': 'Bruma to Sigüeiro', 'datos': [['Distance', '~25 km'], ['Climb', '+220 m'], ['Terrain', 'Easy']]},
    {'tipo': 'etapa', 'en': t('stage five'), 'dur': t('when you arrive take') - t('stage five'), 'ruta': RUTA, 'num': 'Stage 5', 'antetitulo': 'Into the city', 'tramo': 'Sigüeiro to Santiago', 'datos': [['Distance', '~16 km'], ['Climb', '+230 m'], ['Terrain', 'Easy']]},
    {'tipo': 'lista', 'en': t('reasons its short'), 'dur': t('so where do you sleep') - 0.3 - t('reasons its short'), 'titulo': 'Why the English Way?', 'items': [
        ['Short: it fits into one week', 0.4],
        ['Quiet: 6 in 100 pilgrims', t('its quiet only') - t('reasons its short')],
        ['Real Galicia', t('and its real galicia') - t('reasons its short')]]},
    {'tipo': 'aviso', 'en': t('public elbows cant'), 'dur': t('if youd rather not think') - 0.3 - t('public elbows cant'), 'antetitulo': 'Albergues', 'titulo': 'First come, first served', 'texto': 'Most public ones can’t be booked'},
    {'tipo': 'servicio', 'en': t('book ahead a hotel') - 0.4, 'dur': 4.0, 'icono': 'casa', 'antetitulo': 'Book ahead', 'titulo': 'Your own room', 'texto': 'Private bathroom, every night'},
    {'tipo': 'lista', 'en': t('thats what we do at'), 'dur': t('if youd like a hand') - 0.3 - t('thats what we do at'), 'titulo': 'What we do for you', 'items': [
        ['Rooms booked', t('we book the rooms') - t('thats what we do at')],
        ['Luggage moved every day', t('move your luggage every') - t('thats what we do at')],
        ['Navigation app', t('give you a navigation') - t('thats what we do at')],
        ['24-hour support', t('a phone call') - t('thats what we do at')]]},
    {'tipo': 'banda', 'en': t('if youd like a hand'), 'dur': 4.0, 'antetitulo': 'Free quote', 'titulo': 'Link in the description'},
    {'tipo': 'lista', 'en': t('honest version'), 'dur': t('and if those distances') - 0.3 - t('honest version'), 'titulo': 'The honest version', 'items': [
        ['30 km on day one', t('the first day is around') - t('honest version')],
        ['The climb to Bruma', t('the biggest climb') - t('honest version')]]},
    {'tipo': 'lista', 'en': t('plan for seven days'), 'dur': t('if youd like it more relaxed') - 0.3 - t('plan for seven days'), 'titulo': 'One week in total', 'items': [
        ['Day 1: arrive in Ferrol', t('arrive in farol walk') - t('plan for seven days')],
        ['Days 2 to 6: walk', t('walk for five days') - t('plan for seven days')],
        ['Day 7: Santiago, home', t('spend your last night') - t('plan for seven days')]]},
    {'tipo': 'dato', 'en': t('if youd like it more relaxed'), 'dur': t('the closest airports') - 0.3 - t('if youd like it more relaxed'), 'antetitulo': 'More relaxed', 'cifra': '8 days', 'texto': 'A night in Neda or an extra night in Santiago'},
    {'tipo': 'dos', 'en': t('the closest airports'), 'dur': t('the nice thing is') - 0.2 - t('the closest airports'), 'opciones': [
        {'titulo': 'A Coruña', 'lineas': ['Airport', 'About 45 min to Ferrol']},
        {'titulo': 'Santiago', 'lineas': ['Airport', 'Just over 1 hour']}]},
    {'tipo': 'banda', 'en': t('the nice thing is'), 'dur': t('and if you want we can') - 0.3 - t('the nice thing is'), 'antetitulo': 'Going home', 'titulo': '20 min to Santiago airport'},
    {'tipo': 'servicio', 'en': t('a private transfer'), 'dur': 4.2, 'icono': 'maleta', 'antetitulo': 'On request', 'titulo': 'Private transfer', 'texto': 'From Santiago to Ferrol'},
    {'tipo': 'lista', 'en': t('wear trail shoes'), 'dur': t('you can walk it all year') - 0.3 - t('wear trail shoes'), 'titulo': 'What to pack', 'items': [
        ['Trail shoes, broken in', 0.3],
        ['Good walking socks', t('bring good walking') - t('wear trail shoes')],
        ['A rain jacket', t('dont forget the rain') - t('wear trail shoes')],
        ['Daypack, water, a snack', t('a small day pack') - t('wear trail shoes')]]},
    {'tipo': 'banda', 'en': t('spring and autumn are'), 'dur': t('summer is warm') - 0.3 - t('spring and autumn are'), 'antetitulo': 'Spring and autumn', 'titulo': 'The most comfortable', 'texto': 'Mild and green'},
    {'tipo': 'banda', 'en': t('summer is warm'), 'dur': t('in winter expect') - 0.3 - t('summer is warm'), 'antetitulo': 'Summer', 'titulo': 'Warm, still quiet'},
    {'tipo': 'banda', 'en': t('in winter expect'), 'dur': t('as for food') - 0.3 - t('in winter expect'), 'antetitulo': 'Winter', 'titulo': 'Some rain, a lot of peace'},
    {'tipo': 'lista', 'en': t('as for food'), 'dur': t('this route is ideal') - 0.3 - t('as for food'), 'titulo': 'What to eat', 'items': [
        ['Tortilla in Betanzos', t('the tortilla de') - t('as for food')],
        ['Galician soup', t('galician soup') - t('as for food')],
        ['Octopus and local cheese', t('octopus') - t('as for food')],
        ['Tarta de Santiago', t('and of course a slice') - t('as for food')],
        ['The pilgrim’s menu', t('ask for the pilgrims') - t('as for food')]]},
    {'tipo': 'lista', 'en': t('in galicia lunch is'), 'dur': t('can i do it in a week') - 0.3 - t('in galicia lunch is'), 'titulo': 'Good to know', 'items': [
        ['Lunch: 1 to 4', 0.3],
        ['Dinner: from 8 or 9', t('and dinner rarely') - t('in galicia lunch is')],
        ['Emergencies: 112', t('in an emergency') - t('in galicia lunch is')],
        ['Check the forecast', t('and check the weather') - t('in galicia lunch is')]]},
    {'tipo': 'pregunta', 'en': t('can i do it in a week'), 'dur': t('is it too quiet') - 0.3 - t('can i do it in a week'), 'antetitulo': 'Your questions', 'titulo': 'Can I do it in a week?', 'texto': 'Yes, that’s why so many choose it'},
    {'tipo': 'pregunta', 'en': t('is it too quiet'), 'dur': t('do i need to speak') - 0.3 - t('is it too quiet'), 'antetitulo': 'Your questions', 'titulo': 'Too quiet to walk alone?', 'texto': 'Quiet, but never empty'},
    {'tipo': 'pregunta', 'en': t('do i need to speak'), 'dur': t('will i get lost') - 0.3 - t('do i need to speak'), 'antetitulo': 'Your questions', 'titulo': 'Do I need Spanish?', 'texto': 'No, but a “gracias” always helps'},
    {'tipo': 'pregunta', 'en': t('will i get lost'), 'dur': t('can someone plan') - 0.3 - t('will i get lost'), 'antetitulo': 'Your questions', 'titulo': 'Will I get lost?', 'texto': 'Very unlikely: yellow arrows all the way'},
    {'tipo': 'pregunta', 'en': t('can someone plan'), 'dur': t('have you ever heard') - 0.3 - t('can someone plan'), 'antetitulo': 'Your questions', 'titulo': 'Can someone plan it all?', 'texto': 'Yes: rooms, luggage and daily support'},
    {'tipo': 'pregunta', 'en': t('have you ever heard'), 'dur': t('we answer every one') + 1.5 - t('have you ever heard'), 'antetitulo': 'Your turn', 'titulo': 'Heard of the English Way?', 'texto': 'Tell us where you’re from, and how many days'},
]
for c in CART:
    c['en'] = round(c['en'], 2)
    c['dur'] = round(c['dur'], 2)
    if c['tipo'] == 'lista':
        c['items'] = [[a, round(max(0.2, b), 2)] for a, b in c['items']]

piezas.sort(key=lambda p: p['en'])
for a, b in zip(piezas, piezas[1:]):
    if a['en'] + a['dur'] > b['en'] + 0.05 and not (a.get('ventana') or b.get('ventana')):
        print('SOLAPE', a['src'], a['en'], '->', b['src'], b['en'])
        a['dur'] = round(b['en'] - a['en'], 2)
for a, b in zip(piezas, piezas[1:]):
    if a.get('ventana') != b.get('ventana') or a.get('fijo') or b.get('fijo'): continue
    if a.get('sinSalida') or b.get('sinEntrada'): continue
    hueco = b['en'] - (a['en'] + a['dur'])
    if -0.05 <= hueco < 1.3:
        if b.get('mapa'): a['dur'] = round(b['en'] - a['en'] + 0.4, 2)
        else: b['en'] = round(a['en'] + a['dur'] - 0.4, 2)
        a['sinSalida'] = True
        print('PEGADOS', a['src'].split('/')[-1], '->', b['src'].split('/')[-1], f'hueco {hueco:.2f}')

choca = X.choca
IZQ = {'rotulo', 'dos', 'aviso', 'consejo', 'lista', 'banda', 'pregunta', 'servicio', 'dato', 'etapa'}
limpias = []
for p in piezas:
    if p.get('ventana') is True and any(choca(p, c) for c in CART if c['tipo'] in IZQ):
        print('FUERA (vertical choca con cartela)', p['src'].split('/')[-1], p['en']); continue
    limpias.append(p)
MAPAS = [p for p in limpias if p.get('mapa')]
for c in CART:
    for m in MAPAS:
        if not choca(m, c): continue
        fin_c, fin_m = c['en'] + c['dur'], m['en'] + m['dur']
        if c['en'] >= m['en']:
            c['en'] = round(fin_m + 0.15, 2); c['dur'] = round(max(fin_c - c['en'], 3.0), 2)
        else:
            c['dur'] = round(m['en'] - 0.1 - c['en'], 2)
        if c['dur'] < 2.5: c['quitar'] = True
        print('CARTELA FUERA DEL MAPA', c['tipo'], c.get('titulo', c.get('cifra', '')), c['en'], c['dur'])
CART = [c for c in CART if not c.get('quitar')]
CART.sort(key=lambda c: c['en'])
for a, b in zip(CART, CART[1:]):
    if a['en'] + a['dur'] > b['en'] - 0.2:
        a['dur'] = round(b['en'] - 0.2 - a['en'], 2)
        print('CARTELA RECORTADA', a['tipo'], a.get('titulo', a.get('tramo', a.get('cifra', ''))), a['dur'])
        if a['dur'] < 2.0: a['quitar'] = True
CART = [c for c in CART if not c.get('quitar')]
for p in limpias:
    if p.get('ventana') == 'h' and any(c['tipo'] in IZQ and choca(p, c) for c in CART):
        p['lado'] = 'der'; p['tamano'] = min(p.get('tamano', 1), 0.68)
X.cerrar_huecos(limpias, dur)

FR = X.frases([
    ('far quieter than', 2.6, 'Far [quieter]'),
    ('could cost you your', 3.0, 'It could cost you [your Compostela]'),
    ('long and dangerous', 2.6, 'Long and [dangerous]'),
    ('your name on it', 2.4, 'Your [name] on it'),
    ('a bit of curiosity', 2.4, 'A bit of [curiosity]'),
    ('soft and runny', 2.0, 'Soft and [runny]'),
    ('feel the silence', 2.8, 'Feel [the silence]'),
    ('no crowds no queues', 2.6, 'No crowds, [no queues]'),
    ('often become friends', 3.0, 'Strangers become [friends]'),
    ('a phone call away', 3.0, 'A call away, [24 hours a day]'),
    ('isnt a hard camino', 3.0, 'Not hard, [but long]'),
    ('every day is shorter', 2.4, 'Shorter [days]'),
    ('going home is easy', 2.4, 'Going home is [easy]'),
    ('this is galicia after', 2.2, 'This is [Galicia]'),
    ('and youre ready', 2.0, 'You’re [ready]'),
    ('a lot of peace', 2.6, 'A lot of [peace]'),
    ('simple homemade', 2.8, 'Simple, homemade, [great value]'),
    ('time to think', 2.4, 'Time [to think]'),
    ('it can change quickly', 2.4, 'It can [change quickly]'),
    ('never empty', 2.2, 'Quiet, [never empty]'),
    ('we answer every one', 2.4, 'We answer [every one]'),
], t, CART, MAPAS)

piezas = limpias + CART + FR
SFX = []
for p in piezas:
    if p.get('mapa'): SFX.append({'tipo': 'sonido', 'en': round(max(0, p['en'] - 0.15), 2), 'dur': 1.5, 'src': 'sfx/whoosh.wav', 'vol': 0.6})
    elif p['tipo'] in IZQ or p['tipo'] == 'frase': SFX.append({'tipo': 'sonido', 'en': round(p['en'] + 0.05, 2), 'dur': 0.8, 'src': 'sfx/pop.wav', 'vol': 0.3})
piezas += SFX
piezas.sort(key=lambda p: p['en'])

usados = [p['src'] for p in piezas if p['tipo'] == 'recurso']
rep = {s for s in usados if usados.count(s) > 1}
if rep: print('REPETIDOS:', rep)

vis = sorted([(p['en'], p['en'] + p['dur']) for p in piezas if p['tipo'] != 'sonido'])
ult, huecos = 0.0, []
for a, b in vis:
    if a - ult > 15: huecos.append((round(ult, 1), round(a, 1)))
    ult = max(ult, b)
if TOTAL - ult > 15: huecos.append((round(ult, 1), TOTAL))
print('HUECOS > 15 s:', huecos)

TROZOS = json.load(open('/home/user/trabajo/s3/trozos.json'))
CORTES, ZOOMS = X.ritmo([x['en'] for x in TROZOS[1:]], W, FR)

ed = {'id': 'v3-ingles', 'cortes': CORTES, 'zooms': ZOOMS, 'cara': '50% 30%', 'base': 's3/base.mp4', 'intro': 3, 'total': round(TOTAL, 3), 'cola': 5.0,
      'titulo': ['Camino Inglés', 'Ferrol or A Coruña?'], 'piezas': piezas}
json.dump(ed, open('/home/user/GENERADOR-DE-VIDEOS-RRSS/video/src/hilary/v3-ingles.json', 'w'), ensure_ascii=False, indent=1)
print(len(piezas), 'piezas,', len(CART), 'cartelas,', len(SFX), 'efectos')
for p in piezas:
    if p['tipo'] != 'sonido':
        print(f"{int(p['en']//60)}:{p['en']%60:04.1f} {p['dur']:5.2f} {p['tipo']:8} {p.get('src', p.get('titulo', p.get('tramo', p.get('cifra', p.get('texto', ''))))).split('/')[-1]} {p.get('ventana', '')} {p.get('lado', '')}")
