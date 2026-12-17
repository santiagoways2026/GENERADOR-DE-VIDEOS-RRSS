"""Plan del guion 4 (Complete guide to the Camino de Santiago, Hilary).

Mismo esquema que Hilary 1 y 2 (plan_tui.py): base limpia de Hilary hablando
(video/public/s4/base.mp4, de base_s4.py) y, encima, piezas colocadas por
palabras de la transcripción (/home/user/trabajo/s4/palabras_v1.json).
Genera video/src/hilary/v4-guia.json (composición HilaryYT-v4-guia).
"""
import json, re, subprocess
W = json.load(open('/home/user/trabajo/s4/palabras_v1.json'))
TOTAL = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', '/home/user/GENERADOR-DE-VIDEOS-RRSS/video/public/s4/base.mp4'], capture_output=True, text=True).stdout or 749.03)
P = '/home/user/GENERADOR-DE-VIDEOS-RRSS/video/public/'
toks = [re.sub(r"[^a-z0-9]", "", w[2].lower()) for w in W]


def t(frase, desde=0.0):
    f = [re.sub(r"[^a-z0-9]", "", x) for x in frase.lower().split()]
    for i in range(len(toks)):
        if W[i][0] < desde: continue
        if toks[i:i + len(f)] == f: return W[i][0]
    raise SystemExit(f'no encuentro: {frase}')


def dur(src):
    if src.lower().endswith(('.jpg', '.jpeg', '.png')): return 1e9
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', P + src], capture_output=True, text=True).stdout)


piezas = []
def rec(en, d, src, desde=0.0, vel=1.0, ventana=False, mapa=False, **kw):
    disp = (dur(src) - desde) / vel
    if d > disp + 0.05:   # clip corto: se ralentiza un poco (hasta 0,65) y, si no llega, se acorta
        vel = round(max(0.65, (dur(src) - desde - 0.05) / d), 3)
        d = min(d, (dur(src) - desde - 0.05) / vel)
        print('AJUSTE', src.split('/')[-1], 'vel', vel, 'dur', round(d, 2))
    p = {'tipo': 'recurso', 'en': round(en, 2), 'dur': round(d, 2), 'src': src, 'desde': desde}
    if vel != 1.0: p['velocidad'] = vel
    if ventana: p['ventana'] = ventana
    if mapa: p['mapa'] = True
    p.update(kw)
    piezas.append(p)


def mapa(en, hasta_en, nombre, desde=0.0):
    """Mapa a pantalla completa de en a hasta_en, acelerado para que se vea entero."""
    src = f's4/m/{nombre}.mp4'
    d = hasta_en - en
    vel = round(max(1.0, (dur(src) - desde - 0.05) / d), 3)
    rec(en, d, src, desde, vel, mapa=True)


R, B, BR, X, V = 's4/r/', 's2/b/', 'brutos/', 'xacobeo/stock/', 'hilary1v/'

# ---------------------------------------------------------------- recursos
# Gancho: la plaza del Obradoiro al decir "Santiago de Compostela"
rec(t('walk the same place'), t('some walk for a week') - t('walk the same place'), B + 'santiago-plaza-obradoiro-gente-abrazandose.mp4')
# Varias cosas seguidas (fe, aventura, desconectar): ventanas pequeñas a la izquierda
rec(t('some for faith'), t('some for adventure') - t('some for faith'), BR + 'interior-velas.mp4', ventana='h', tamano=0.8, fijo=True, sinSalida=True)
rec(t('some for adventure'), t('some to switch off') - t('some for adventure'), R + 'yt-subida.mp4', ventana='h', tamano=0.8, fijo=True, sinEntrada=True, sinSalida=True)
rec(t('some to switch off'), 1.9, BR + 'contraluz.mp4', ventana='h', tamano=0.8, fijo=True, sinEntrada=True)
# Qué es el Camino
rec(t('network of pilgrimage routes'), 3.6, R + 'yt-grupo-amanecer.mp4')
rec(t('more than a thousand years'), 2.4, B + 'capiteles-portico.mp4')
rec(t('buried in the cathedral'), 2.6, BR + 'catedral-a.mp4')
rec(t('in galicia in the northwest'), 3.0, BR + 'camino-abierto.mp4')
rec(t('since the middle ages'), 3.0, BR + 'iglesia-exterior.mp4')
# Cuatro cosas seguidas: plano a plano, cortes secos
rec(t('its a walking holiday'), t('a personal challenge') - t('its a walking holiday'), BR + 'grupo-mimosas.mp4', sinSalida=True)
rec(t('a personal challenge'), t('a cultural journey') - t('a personal challenge'), BR + 'escaleras.mp4', sinEntrada=True, sinSalida=True)
rec(t('a cultural journey'), t('and for many people') - t('a cultural journey'), R + 'yt-gaiteros.mp4', sinEntrada=True, sinSalida=True)
rec(t('and for many people'), t('you dont need to be') - t('and for many people'), BR + 'brazos-alto.mp4', sinEntrada=True)
rec(t('are over 50'), 3.6, R + 'yt-pareja-mayor.mp4')
# La Compostela y la credencial
rec(t('receive the compostela'), 3.0, BR + 'compostela.mp4')
rec(t('show your pilgrims credential'), 2.6, BR + 'credencial.mp4')
rec(t('you need two stamps'), 2.4, B + 'sellando-credencial.mp4')
rec(t('which you collect in'), 2.6, BR + 'manos-sellando.mp4')
rec(t('its about the journey'), 2.2, BR + 'piernas.mp4')
# No hay un solo Camino: el mapa de todas las rutas
mapa(t('there isnt just one'), t('the french way is') - 0.15, 'generico')
mapa(t('the french way is') - 0.1, t('many people start in') - 0.15, 'frances')
rec(t('pamplona'), 3.0, R + 'yt-burgos.mp4')
# arranque de toma con Hilary pegada a la cámara: se tapa con un plano del Camino
rec(t('but most people start in sarria') - 0.6, 3.2, B + 'perosna-spro-el-cmaino-sonriendo.mp4')
rec(t('its the busiest route'), 3.2, B + '211.mp4')
mapa(t('the portuguese way is the second') - 0.1, t('its green gentle') - 0.15, 'portugues')
mapa(t('the portuguese coastal way is') - 0.1, t('if you love the sea this') - 0.15, 'costa')
mapa(t('the english way starts') - 0.1, t('short quiet and') - 0.15, 'ingles')
rec(t('short quiet and'), 3.0, BR + 'tunel-vegetacion.mp4')
mapa(t('the northern way runs') - 0.1, t('with cliffs') - 0.15, 'norte')
rec(t('with cliffs'), t('amazing food') - t('with cliffs'), V + 'playas-acantilados.mp4', ventana=True)
rec(t('amazing food'), 2.2, BR + 'vieiras.mp4')
mapa(t('the primitive way is') - 0.1, t('mountain landscapes') - 0.15, 'primitivo')
rec(t('mountain landscapes'), 3.6, R + 'yt-sendero-monte.mp4')
mapa(t('the via de la plata') - 0.1, t('hot springs') - 0.15, 'plata')
rec(t('quiet villages'), 3.0, R + 'yt-puente-pueblo.mp4')
mapa(t('and finisterre') - 0.1, t('another 114') - 0.15, 'finisterre', desde=6.0)
rec(t('watching the sunset'), 3.8, X + 'atardecer.mp4')
# Cuántos días y cuándo ir
rec(t('with several weeks'), 3.0, R + 'yt-mapa-papel.mp4')
rec(t('spring has mild'), 3.0, BR + 'campo-flores.mp4')
rec(t('summer has long days'), 3.0, X + 'multitud-calle.mp4')
rec(t('autumn is quieter'), 3.0, B + '219.mp4')
rec(t('and winter is the most'), 4.0, B + 'fuego.mp4', 0.5)
# Año Santo
rec(t('the cathedrals holy door'), 3.0, BR + 'catedral-b.mp4')
rec(t('pilgrim numbers keep'), 3.0, R + 'yt-grupo-calle.mp4')
rec(t('a very special atmosphere'), 2.6, B + 'santiago-plaza-obradoiro-gente.mp4')
# Dónde dormir
rec(t('the pilgrim hostels'), t('first come first') - 0.3 - t('the pilgrim hostels'), B + 'litera-albergue.mp4', ventana=True)
rec(t('rural houses'), 2.4, BR + 'casa-rural.mp4')
rec(t('with your own room'), 3.0, B + '35.mp4')
# Equipaje y lo que hacemos
rec(t('your suitcase travels'), 3.0, R + 'yt-maletas.mp4')
rec(t('a small day pack'), 3.0, B + 'chciha-poneidno-mochila-con-logo-snatiagoways.mp4')
rec(t('water a snack'), 3.0, R + 'yt-mochila.mp4')
rec(t('you can really rest'), 3.0, B + 'chicha-acostada-mirando-movil.mp4')
# Errores
rec(t('to enjoy a long lunch'), 2.6, BR + 'brindis.mp4')
rec(t('thats where the magic'), 2.6, B + '201.mp4')
# Calzado y preparación
rec(t('never walk in new shoes'), 2.8, B + 'botas.mp4')
rec(t('use trail shoes'), 3.4, B + 'atando-botas.mp4')
rec(t('walk regularly in the weeks'), 3.4, R + 'yt-piernas-baston.mp4')
rec(t('wearing the same shoes'), 3.0, R + 'yt-botas-hierba.mp4')
# En bici
rec(t('to receive your'), 2.6, B + 'compostela-sellada.mp4')
rec(t('your luggage can be transferred'), 2.8, B + '186.mp4')
# Solo, en pareja o en grupo
rec(t('many people walk alone'), 3.4, R + 'yt-sendero.mp4')
rec(t('couples love sharing'), 3.0, R + 'yt-pareja-contraluz.mp4')
rec(t('groups of friends'), 3.0, B + '217.mp4')
# Preguntas
rec(t('people in their 60s'), 3.4, R + 'yt-peregrinas-mayores.mp4')
rec(t('surrounded by people'), 3.0, R + 'yt-sendero-grupo.mp4')
rec(t('yellow arrows'), 2.4, BR + 'flecha.mp4')
rec(t('stone markers'), 2.6, B + 'pareja-mayor-mojon.mp4')
rec(t('everyone is welcome'), 2.4, B + 'plaza-peregrinos.mp4')
# Tu turno
rec(t('there isnt one camino'), t('so which one would you', 700) - t('there isnt one camino'), R + 'yt-atardecer-grupo.mp4')

# ---------------------------------------------------------------- cartelas
CART = [
    {'tipo': 'lista', 'en': t('ill help you choose'), 'dur': t('the camino de santiago is') - 0.4 - t('ill help you choose'), 'titulo': 'In this guide', 'items': [
        ['Choosing your route', 0.4],
        ['How many days you need', t('tell you how many') - t('ill help you choose')],
        ['The 2027 Holy Year', t('what changes in') - t('ill help you choose')],
        ['Common mistakes', t('show you the most') - t('ill help you choose')]]},
    {'tipo': 'dato', 'en': t('walk at least the last'), 'dur': 6.0, 'antetitulo': 'The Compostela', 'cifra': '100 km', 'texto': 'the minimum on foot, with two stamps a day'},
    {'tipo': 'dos', 'en': t('but most people start in sarria'), 'dur': 7.5, 'opciones': [
        {'titulo': 'Saint-Jean', 'lineas': ['Around 763 km', 'Just over a month']},
        {'titulo': 'Sarria', 'lineas': ['Around 111 km', 'About a week']}]},
    {'tipo': 'dos', 'en': t('its green gentle'), 'dur': 5.8, 'opciones': [
        {'titulo': 'Porto', 'lineas': ['Around 240 km', 'Or from Lisbon']},
        {'titulo': 'Tui', 'lineas': ['Around 120 km', 'On the Spanish border']}]},
    {'tipo': 'banda', 'en': t('if you love the sea this'), 'dur': 2.8, 'antetitulo': 'Portuguese Coastal Way', 'titulo': 'Porto or Baiona', 'texto': 'Beaches and fishing villages'},
    {'tipo': 'dato', 'en': t('ideal if you only'), 'dur': 3.8, 'antetitulo': 'English Way', 'cifra': '115 km', 'texto': 'From Ferrol: short and quiet'},
    {'tipo': 'dato', 'en': t('its more demanding'), 'dur': 8.0, 'antetitulo': 'Northern Way', 'cifra': '824 km', 'texto': 'From Irún: coast and mountains'},
    {'tipo': 'dato', 'en': t('a route for people'), 'dur': 3.8, 'antetitulo': 'Primitive Way', 'cifra': '316 km', 'texto': 'From Oviedo: mountains'},
    {'tipo': 'dato', 'en': t('hot springs'), 'dur': 7.0, 'antetitulo': 'Vía de la Plata', 'cifra': '100 km', 'texto': 'From Ourense: 5 or 6 days'},
    {'tipo': 'dato', 'en': t('another 114'), 'dur': 4.8, 'antetitulo': 'Finisterre and Muxía', 'cifra': '114 km', 'texto': 'more, on the Atlantic coast'},
    {'tipo': 'lista', 'en': t('so which one would you'), 'dur': t('it depends on your time') - 0.3 - t('so which one would you'), 'titulo': 'Which Camino is for you?', 'items': [
        ['First time: French Way', t('if its your first') - t('so which one would you')],
        ['Green and gentle: Portuguese', t('if you want something green') - t('so which one would you')],
        ['The sea: Coastal Way', t('you love the sea the', 310) - t('so which one would you')],
        ['A quiet week: English Way', t('if you want peace') - t('so which one would you')],
        ['Adventure: Northern, Primitive', t('a real adventure') - t('so which one would you')]]},
    {'tipo': 'lista', 'en': t('it depends on your time'), 'dur': t('most stages are') - 0.3 - t('it depends on your time'), 'titulo': 'How many days?', 'items': [
        ['1 week: 100 to 160 km', t('with one week') - t('it depends on your time')],
        ['8 to 15 days: longer sections', t('with eight to') - t('it depends on your time')],
        ['Several weeks: a full route', t('with several weeks') - t('it depends on your time')]]},
    {'tipo': 'banda', 'en': t('most stages are'), 'dur': 6.5, 'antetitulo': 'Most stages', 'titulo': 'About 20 km a day', 'texto': 'Always adapted to your pace'},
    {'tipo': 'banda', 'en': t('spring has mild'), 'dur': 5.8, 'antetitulo': 'Spring', 'titulo': 'Mild and green', 'texto': 'But the weather can change'},
    {'tipo': 'banda', 'en': t('summer has long days'), 'dur': 4.4, 'antetitulo': 'Summer', 'titulo': 'Long days', 'texto': 'Hotter and busier'},
    {'tipo': 'banda', 'en': t('autumn is quieter'), 'dur': 6.8, 'antetitulo': 'Autumn', 'titulo': 'Quieter', 'texto': 'Beautiful colours, shorter days'},
    {'tipo': 'banda', 'en': t('and winter is the most'), 'dur': 5.0, 'antetitulo': 'Winter', 'titulo': 'The most peaceful', 'texto': 'Colder, and some services close'},
    {'tipo': 'banda', 'en': t('for most people spring'), 'dur': 4.5, 'antetitulo': 'The perfect balance', 'titulo': 'Spring and early autumn'},
    {'tipo': 'dato', 'en': t('falls into sunday'), 'dur': t('the cathedrals holy door') - 0.3 - t('falls into sunday'), 'antetitulo': 'Holy Year', 'cifra': '2027', 'texto': '25 July, St James’ Day, is a Sunday. Next: 2032'},
    {'tipo': 'aviso', 'en': t('the cathedrals holy door'), 'dur': 6.8, 'antetitulo': 'The Holy Door', 'titulo': 'Opens on 31 December 2026', 'texto': 'On the Quintana side of the cathedral'},
    {'tipo': 'banda', 'en': t('if youre planning to walk in'), 'dur': 3.4, 'antetitulo': 'Holy Year 2027', 'titulo': 'Book early'},
    {'tipo': 'aviso', 'en': t('first come first'), 'dur': 7.5, 'antetitulo': 'Albergues', 'titulo': 'First come, first served', 'texto': 'Most public ones can’t be booked'},
    {'tipo': 'servicio', 'en': t('which you can book ahead') - 1.0, 'dur': 4.0, 'icono': 'casa', 'antetitulo': 'Book ahead', 'titulo': 'Your own room', 'texto': 'Guesthouses, rural houses and hotels'},
    {'tipo': 'lista', 'en': t('thats what we do'), 'dur': t('so after a long day') - 0.3 - t('thats what we do'), 'titulo': 'What we do for you', 'items': [
        ['Hotels we chose ourselves', t('we book places') - t('thats what we do')],
        ['Your luggage moved daily', t('move your luggage') - t('thats what we do')],
        ['Navigation app', t('give you a navigation') - t('thats what we do')],
        ['24/7 support', t('a phone call') - t('thats what we do')]]},
    {'tipo': 'banda', 'en': t('if youd like a hand'), 'dur': 5.0, 'antetitulo': 'Free quote', 'titulo': 'Link in the description'},
    {'tipo': 'lista', 'en': t('here are the mistakes'), 'dur': t('and our favorite piece') - 0.3 - t('here are the mistakes'), 'titulo': 'Five common mistakes', 'items': [
        ['Planning only by km', t('one planning') - t('here are the mistakes')],
        ['Choosing by days, not by wish', t('two choosing') - t('here are the mistakes')],
        ['Carrying too much', t('three carrying') - t('here are the mistakes')],
        ['Expecting services everywhere', t('four assuming') - t('here are the mistakes')],
        ['First and last day logistics', t('and five forgetting') - t('here are the mistakes')]]},
    {'tipo': 'consejo', 'en': t('and our favorite piece'), 'dur': t('to enjoy a long') - 0.2 - t('and our favorite piece'), 'antetitulo': 'Our favourite advice', 'titulo': 'Don’t look for the perfect Camino'},
    {'tipo': 'lista', 'en': t('bring good socks'), 'dur': 5.6, 'titulo': 'What to bring', 'items': [
        ['Good socks', 0.2],
        ['Something for blisters', t('something for blisters') - t('bring good socks')],
        ['A rain jacket', t('a rain jacket') - t('bring good socks')],
        ['Hat and sunscreen', t('a hat and') - t('bring good socks')]]},
    {'tipo': 'dato', 'en': t('and if you carry your own'), 'dur': 5.2, 'antetitulo': 'Your backpack', 'cifra': '10%', 'texto': 'of your body weight, at most'},
    {'tipo': 'pregunta', 'en': t('yes you can'), 'dur': 3.8, 'antetitulo': 'Your questions', 'titulo': 'Can I do it by bike?', 'texto': 'Yes, you can'},
    {'tipo': 'dato', 'en': t('you need to cycle'), 'dur': 5.6, 'antetitulo': 'By bike', 'cifra': '200 km', 'texto': 'the minimum for the Compostela'},
    {'tipo': 'banda', 'en': t('usually 50 to 60'), 'dur': 4.4, 'antetitulo': 'By bike', 'titulo': '50 to 60 km a day'},
    {'tipo': 'pregunta', 'en': t('all three work'), 'dur': t('many people walk alone') - 0.2 - t('all three work'), 'antetitulo': 'Your questions', 'titulo': 'Alone or in a group?', 'texto': 'All three work beautifully'},
    {'tipo': 'pregunta', 'en': t('theres no single price'), 'dur': 2.4, 'antetitulo': 'Your questions', 'titulo': 'How much does it cost?'},
    {'tipo': 'lista', 'en': t('it depends on how many'), 'dur': t('the best way to know') - 0.3 - t('it depends on how many'), 'titulo': 'It depends on', 'items': [
        ['How many days', 0.3],
        ['Type of accommodation', t('the type of accommodation') - t('it depends on how many')],
        ['Dinner included or not', t('whether you want dinner') - t('it depends on how many')],
        ['Luggage transfer', t('luggage transfer', 600) - t('it depends on how many')],
        ['Getting there and back', t('and how you travel') - t('it depends on how many')]]},
    {'tipo': 'banda', 'en': t('the best way to know'), 'dur': 9.0, 'antetitulo': 'Free quote', 'titulo': 'Your personalised quote', 'texto': 'Link in the description'},
    {'tipo': 'pregunta', 'en': t('am i too old'), 'dur': 6.8, 'titulo': 'Am I too old?', 'texto': 'No: people in their 60s, 70s and 80s walk it'},
    {'tipo': 'pregunta', 'en': t('which is the best camino'), 'dur': 10.0, 'titulo': 'Best Camino for beginners?', 'texto': 'Sarria or Tui, in about a week'},
    {'tipo': 'pregunta', 'en': t('is it safe to walk'), 'dur': 6.8, 'titulo': 'Safe to walk alone?', 'texto': 'Widely considered a safe route'},
    {'tipo': 'consejo', 'en': t('you can also download'), 'dur': t('will i get lost') - 0.3 - t('you can also download'), 'antetitulo': 'Safety', 'titulo': 'AlertCops app', 'texto': 'Emergencies in Spain: 112'},
    {'tipo': 'pregunta', 'en': t('will i get lost'), 'dur': 2.2, 'titulo': 'Will I get lost?', 'texto': 'Very unlikely'},
    {'tipo': 'pregunta', 'en': t('do i need to speak'), 'dur': 5.8, 'titulo': 'Do I need Spanish?', 'texto': 'No, you’ll manage in English'},
    {'tipo': 'pregunta', 'en': t('do i have to be'), 'dur': 4.0, 'titulo': 'Do I have to be religious?', 'texto': 'Not at all'},
    {'tipo': 'pregunta', 'en': t('can i pay by card'), 'dur': 6.0, 'titulo': 'Can I pay by card?', 'texto': 'Almost everywhere: carry some cash'},
    {'tipo': 'pregunta', 'en': t('and what if i get'), 'dur': 7.2, 'titulo': 'Injured or tired?', 'texto': 'Rest day, shorter stage or a taxi'},
    {'tipo': 'pregunta', 'en': t('so which one would you', 700), 'dur': t('then pick your') - t('so which one would you', 700), 'antetitulo': 'Your turn', 'titulo': 'Which one would you choose?', 'texto': 'Tell us in the comments'},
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
# Recursos casi pegados: el siguiente entra 0,4 s antes de que acabe el anterior
for a, b in zip(piezas, piezas[1:]):
    if a.get('ventana') != b.get('ventana') or a.get('fijo') or b.get('fijo'): continue
    if a.get('sinSalida') or b.get('sinEntrada'): continue   # cortes secos ya decididos
    hueco = b['en'] - (a['en'] + a['dur'])
    if -0.05 <= hueco < 1.3:
        if b.get('mapa'): a['dur'] = round(b['en'] - a['en'] + 0.4, 2)
        else: b['en'] = round(a['en'] + a['dur'] - 0.4, 2)
        a['sinSalida'] = True
        print('PEGADOS', a['src'].split('/')[-1], '->', b['src'].split('/')[-1], f'hueco {hueco:.2f}')

def choca(p, c): return p['en'] < c['en'] + c['dur'] and c['en'] < p['en'] + p['dur']
IZQ = {'rotulo', 'dos', 'aviso', 'consejo', 'lista', 'banda', 'pregunta', 'servicio', 'dato', 'etapa'}
limpias = []
for p in piezas:
    if p.get('ventana') is True and any(choca(p, c) for c in CART if c['tipo'] in IZQ):
        print('FUERA (vertical choca con cartela)', p['src'].split('/')[-1], p['en']); continue
    limpias.append(p)
# Ninguna cartela encima de un mapa
MAPAS = [p for p in limpias if p.get('mapa')]
for c in CART:
    for m in MAPAS:
        if not choca(m, c): continue
        fin_c, fin_m = c['en'] + c['dur'], m['en'] + m['dur']
        if c['en'] >= m['en']:
            c['en'] = round(fin_m + 0.15, 2); c['dur'] = round(max(fin_c - c['en'], 3.0), 2)
            if c['tipo'] == 'lista': c['items'] = [[a, round(max(0.2, b - (c['en'] - m['en'])), 2)] for a, b in c['items']]
        else:
            c['dur'] = round(m['en'] - 0.1 - c['en'], 2)
        if c['dur'] < 2.5: c['quitar'] = True
        print('CARTELA FUERA DEL MAPA', c['tipo'], c.get('titulo', c.get('cifra', '')), c['en'], c['dur'])
CART = [c for c in CART if not c.get('quitar')]
# Dos cartelas a la vez a la izquierda no: la primera se recorta
CART.sort(key=lambda c: c['en'])
for a, b in zip(CART, CART[1:]):
    if a['en'] + a['dur'] > b['en'] - 0.2:
        a['dur'] = round(b['en'] - 0.2 - a['en'], 2)
        print('CARTELA RECORTADA', a['tipo'], a.get('titulo', a.get('cifra', '')), a['dur'])
        if a['dur'] < 2.0: a['quitar'] = True   # un fogonazo no se deja
CART = [c for c in CART if not c.get('quitar')]
# Las ventanas pequeñas del gancho, a la derecha si hay cartela a la izquierda
for p in limpias:
    if p.get('ventana') == 'h' and any(c['tipo'] in IZQ and choca(p, c) for c in CART):
        p['lado'] = 'der'; p['tamano'] = min(p.get('tamano', 1), 0.68)
# Sin destellos de Hilary entre dos recursos a pantalla completa: el hueco se cierra
full = sorted([p for p in limpias if p['tipo'] == 'recurso' and not p.get('ventana')], key=lambda p: p['en'])
for a, b in zip(full, full[1:]):
    hueco = b['en'] - (a['en'] + a['dur'])
    if 0.02 < hueco < 1.6:
        resto = (dur(a['src']) - a['desde']) / a.get('velocidad', 1.0) - a['dur']
        if resto > hueco + 0.05: a['dur'] = round(a['dur'] + hueco, 2)
        else: b['dur'] = round(b['dur'] + hueco, 2); b['en'] = round(a['en'] + a['dur'], 2)
        print('HUECO CERRADO', a['src'].split('/')[-1], '->', b['src'].split('/')[-1], round(hueco, 2))

# Frases clave a la derecha (texto sobre vídeo, subrayado SW); nunca con las dos opciones ni con un mapa
FRASES = [
    ('this ones for you', 2.6, "This one’s [for you]"),
    ('more than a thousand years', 3.0, 'More than [1,000 years]'),
    ('a turning point', 2.4, 'A [turning point]'),
    ('you just need to want', 2.8, 'You just need [to want it]'),
    ('the official certificate', 3.0, 'Your [Compostela]'),
    ('its about the journey', 2.4, 'It’s about [the journey]'),
    ('very social with lots', 3.4, 'Very social, [lots of services]'),
    ('perfect for a first camino', 2.6, 'Perfect for a [first Camino]'),
    ('a great choice for a first', 2.2, 'Great for [first-timers]'),
    ('short quiet and', 2.8, 'Short, quiet, [authentic]'),
    ('one of the most beautiful', 2.6, 'One of the [most beautiful]'),
    ('a hidden gem', 2.4, 'A [hidden gem]'),
    ('the end of the world', 3.0, 'The [end of the world]'),
    ('something youll never forget', 3.0, 'You’ll [never forget] it'),
    ('thats exactly what', 3.0, 'That’s what [we’re here for]'),
    ('you dont have to carry', 3.0, 'Don’t carry [everything]'),
    ('you can really rest', 2.6, 'You can [really rest]'),
    ('thats where the magic is', 2.6, 'That’s where [the magic] is'),
    ('the golden rule never', 3.2, 'Golden rule: [no new shoes]'),
    ('every gram counts', 2.2, 'Every [gram] counts'),
    ('you cover more distance', 2.4, 'More distance, [less time]'),
    ('youre never really alone', 2.6, 'Never [really alone]'),
    ('the important thing is', 3.6, 'Choose what makes you [comfortable]'),
    ('its free and', 3.0, 'It’s [free]'),
    ('the key is choosing', 3.6, 'The right route, [the right pace]'),
    ('use common sense', 2.4, 'Use [common sense]'),
    ('everyone is welcome', 2.2, 'Everyone is [welcome]'),
    ('its your camino', 2.4, 'It’s [your Camino]'),
    ('theres yours', 2.0, 'There’s [yours]'),
    ('we answer every single', 2.6, 'We answer [every one]'),
]
FR = []
for frase, d, texto in FRASES:
    try:
        en = t(frase)
    except SystemExit:
        print('FRASE NO ENCONTRADA', frase); continue
    c = {'tipo': 'frase', 'en': round(en, 2), 'dur': d, 'texto': texto}
    # a la derecha convive con las cartelas de la izquierda; no con las dos opciones (ocupan los dos lados) ni con un mapa
    if any(choca(c, x) for x in CART if x['tipo'] == 'dos') or any(choca(c, m) for m in MAPAS):
        print('FRASE FUERA (dos opciones o mapa)', texto); continue
    FR.append(c)
print(len(FR), 'frases clave')
piezas = limpias + CART + FR
# Efectos: whoosh solo al entrar un mapa; pop suave (30 %) al entrar cada cartela
SFX = []
for p in piezas:
    if p.get('mapa'): SFX.append({'tipo': 'sonido', 'en': round(max(0, p['en'] - 0.15), 2), 'dur': 1.5, 'src': 'sfx/whoosh.wav', 'vol': 0.6})
    elif p['tipo'] in IZQ or p['tipo'] == 'frase': SFX.append({'tipo': 'sonido', 'en': round(p['en'] + 0.05, 2), 'dur': 0.8, 'src': 'sfx/pop.wav', 'vol': 0.3})
piezas += SFX
piezas.sort(key=lambda p: p['en'])

# Ningún clip repetido
usados = [p['src'] for p in piezas if p['tipo'] == 'recurso']
rep = {s for s in usados if usados.count(s) > 1}
if rep: print('REPETIDOS:', rep)

# Peregrinos caminando: ningún tramo de más de 15 s con solo Hilary hablando
vis = sorted([(p['en'], p['en'] + p['dur']) for p in piezas if p['tipo'] != 'sonido'])
ult, huecos = 0.0, []
for a, b in vis:
    if a - ult > 15: huecos.append((round(ult, 1), round(a, 1)))
    ult = max(ult, b)
if TOTAL - ult > 15: huecos.append((round(ult, 1), TOTAL))
print('HUECOS > 15 s:', huecos)

# Encuadre que alterna en cada unión de tomas y, en tramos largos solo de Hilary, cada 7 s al empezar frase
TROZOS = json.load(open('/home/user/trabajo/s4/trozos.json'))
cortes = [round(x['en'], 2) for x in TROZOS[1:]]
inicios = [W[i][0] for i in range(1, len(W)) if W[i - 1][2].strip().endswith(('.', '?', '!'))]
for x in inicios:
    if all(abs(x - c) > 7 for c in cortes): cortes.append(round(x - 0.05, 2))
cortes.sort()
# Acercamiento suave en cada frase clave
zooms = [[c['en'], round(c['en'] + c['dur'], 2)] for c in FR]
print(len(cortes), 'cambios de encuadre,', len(zooms), 'acercamientos')

ed = {'id': 'v4-guia', 'cortes': cortes, 'zooms': zooms, 'cara': '50% 30%', 'base': 's4/base.mp4', 'intro': 3, 'total': round(TOTAL, 3), 'cola': 5.0,
      'titulo': ['Camino de Santiago', 'the complete guide'], 'piezas': piezas}
json.dump(ed, open('/home/user/GENERADOR-DE-VIDEOS-RRSS/video/src/hilary/v4-guia.json', 'w'), ensure_ascii=False, indent=1)
print(len(piezas), 'piezas,', len(CART), 'cartelas,', len(SFX), 'efectos')
for p in piezas:
    if p['tipo'] != 'sonido':
        print(f"{int(p['en']//60)}:{p['en']%60:04.1f} {p['dur']:5.2f} {p['tipo']:8} {p.get('src', p.get('titulo', p.get('cifra', ''))).split('/')[-1]} {p.get('ventana', '')} {p.get('lado', '')}")
