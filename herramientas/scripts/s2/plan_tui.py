"""Plan del guion 2 (Portuguese Camino from Tui), con el esquema de Hilary 1.

Base limpia de Hilary hablando y, encima, piezas colocadas por palabras de la
transcripción (/home/user/trabajo/s2/palabras.json). Genera
video/src/hilary/v2-tui.json (composición HilaryYT-v2-tui).
"""
import json, re, subprocess
W = json.load(open('/home/user/trabajo/s2/palabras_v6.json'))   # v3: base sin el tropiezo de 0:36, el golpe de 2:44, el 'Porto de...' ni el 'Day one' repetido de 3:25, el fotograma suelto de 5:37 ni el primer plano mudo de 4:42; con la frase de 5:44 entera
# Whisper se inventó una lista de nombres (el prompt) entre 59,4 y 60,0: fuera
W = [w for w in W if not (59.3 <= w[0] < 60.0)]
TOTAL = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', '/home/user/GENERADOR-DE-VIDEOS-RRSS/video/public/s2/base.mp4'], capture_output=True, text=True).stdout)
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

B = 's2/b/'
# Tomas de los dos montajes de recurso (planos.py): no partir una toma por la mitad
PL = {
    'planos-recurso-3.mp4': [(0, .75), (.75, 2.25), (2.25, 3.75), (3.75, 6), (6, 8.25), (8.25, 10), (10, 11), (11, 12.75), (12.75, 14)],
    'planos-recurso-4.mp4': [(0, 1.25), (1.25, 3.25), (3.25, 5.25), (5.25, 7.25), (7.25, 9.25), (9.25, 10.5), (10.5, 11.5), (11.5, 12.75), (12.75, 14.25), (14.5, 16), (16, 17.25), (17.25, 18.75), (18.75, 21.17)],
}
PR3, PR4 = B + 'planos-recurso-3.mp4', B + 'planos-recurso-4.mp4'

def encajar(src, desde, d, vel):
    pl = PL.get(src.split('/')[-1])
    if not pl: return desde, d
    a = next(x for x, y in pl if x <= desde + 0.3 < y + 0.3)
    fin = a + d * vel
    ends = [y for x, y in pl if y > a + 0.9]
    b = min(ends, key=lambda y: abs(y - fin))
    return a, (b - a - 0.04) / vel

piezas = []
def rec(en, d, src, desde=0.0, vel=1.0, ventana=False, mapa=False, **kw):
    desde, d = encajar(src, desde, d, vel)
    disp = (dur(src) - desde) / vel
    if d > disp + 0.05:   # clip corto: se ralentiza un poco (hasta 0,65) y, si no llega, se acorta
        vel = round(max(0.65, (dur(src) - desde - 0.05) / d), 3)
        d = min(d, (dur(src) - desde - 0.05) / vel)
        print('AJUSTE', src.split('/')[-1], 'vel', vel, 'dur', round(d, 2))
    if src.lower().endswith(('.jpg', '.jpeg', '.png')) and not ventana:
        ventana = 'h'   # las fotos, siempre en pequeño en una esquina (como en Hilary 1)
    p = {'tipo': 'recurso', 'en': round(en, 2), 'dur': round(d, 2), 'src': src, 'desde': desde}
    if vel != 1.0: p['velocidad'] = vel
    if ventana: p['ventana'] = ventana
    if mapa: p['mapa'] = True
    p.update(kw)
    piezas.append(p)

def mapa(en, src, desde, hasta, vel):
    rec(en, (hasta - desde) / vel, src, desde, vel, mapa=True)

# ---------------------------------------------------------------- recursos
# Gancho: tres cosas seguidas (el río, Santiago): ventanas pequeñas a la izquierda
rec(0.0, t('and around 120') + 0.2, B + 'puente-mino.jpg', ventana='h', tamano=0.8, fijo=True, sinSalida=True)
rec(t('and around 120') - 0.1, t('this is the portuguese') - t('and around 120') + 0.1, B + 'basilica-obradoiro.mp4', 0.0, 0.74, ventana='h', tamano=0.8, fijo=True)
# Tui, uno de los inicios más populares: la villa sobre el Miño, también en pequeño
rec(t('and tui is one of') - 0.1, t('ill take you through') - t('and tui is one of') + 0.2, B + 'tui-1.jpeg', ventana='h', tamano=0.8, fijo=True)
# Tui u Oporto: el mapa del Camino Portugués desde Lisboa
mapa(t('actually begins in lisbon') - 0.3, B + 'mapa-portugues.mp4', 0.3, 17.0, 2.2)
# El mapa de Tui, una sola vez y al principio (nota de la persona): en "From Tui, it's around 120 km",
# sin el título del arranque (0-3,6 s) y el resto entero, acelerado para que acabe al empezar la etapa 1
TUI0, TUI1 = t('from tui its around') - 0.2, t('stage one tui') - 0.3
mapa(TUI0, B + 'camino-portuguestui-bb27-h-en.mp4', 3.6, 20.55, round(16.95 / (TUI1 - TUI0), 3))
# Nuevo en el Camino y credencial
rec(t('many pilgrims are over'), 2.9, B + '209.mp4', 0.0)
rec(t('collect two stamps'), 2.0, B + 'sellando-credencial.mp4', 0.0)
rec(t('receive the compostela'), 2.3, B + 'compostela-sellada.mp4', 0.0)
# (la credencial llena de sellos se quita: ese tramo es del mapa de Tui, entero)
# Etapa 1: el mapa de Tui hasta O Porriño
rec(t('a sign on the left'), 3.0, B + 'panel-camino.mp4', 0.0)
rec(t('a quiet path follows'), 7.0, PR3, 10.0)                  # sendero junto al río
# Etapa 2: Redondela, muchos más peregrinos
rec(t('and from here youll meet'), 2.2, PR3, 3.75)
# Etapa 3: el puente de Ponte Sampaio y luego Pontevedra, cada uno cuando lo nombra
rec(t('you cross the historic'), t('its a short day') + 0.3 - t('you cross the historic'), B + 'ponte-sampaio.jpg')
rec(t('its a short day') + 0.3, 4.5, B + 'pontevedra.jpg')
# Etapa 4: viñedos y bosques
rec(t('vineyards forests'), 3.0, B + 'pareja-sendero.mp4', 0.0)
rec(t('famous for its hot'), 4.0, B + 'fuentes-caldas.jpg')   # las fuentes termales de Caldas
# Etapa 5: pimientos de Padrón (comida solo cuando habla de comida)
rec(t('famous padron peppers'), 3.0, B + 'pimientos-d-epadron.mp4', 0.0)
# Etapa 6: la llegada a la plaza del Obradoiro
# Las estatuas solo hasta que nombra la plaza; en "Praza do Obradoiro", las chicas abrazándose (nota de la persona)
PLAZA = t('the prazza') + 0.3   # el fundido (0,4 s) empieza justo en "the"
rec(t('and then finally'), PLAZA - t('and then finally'), B + 'llegada-a-santiago.mp4', 2.0)
rec(PLAZA, t('these six stages') + 0.1 - PLAZA, B + 'santiago-plaza-obradoiro-gente-abrazandose.mp4', 0.0)
# Desde Oporto: mapa de Oporto hasta Tui
mapa(t('starting in porto') - 0.2, B + 'mapa-oporto.mp4', 0.3, 9.0, 1.6)
rec(t('you leave the city'), 2.6, B + '218.mp4', 0.0)
rec(t('green countryside'), 3.0, B + 'perosna-spro-el-cmaino-sonriendo.mp4', 0.0)
rec(t('barcelos is the home'), 5.5, B + 'gallo-barcelos.jpg', encuadre='50% 18%')   # foto cuadrada: arriba, para no cortar la cresta
rec(t('with its part'), min(6.0, t('day four') - 0.2 - t('with its part')), B + 'ponte-de-lima.jpg')   # el puente medio romano
rec(t('enjoy the views'), 3.0, B + 'caminando-llegada.mp4', 0.0)
rec(t('you cross the bridge over'), 4.0, B + 'tui-2.jpeg', 0.0)
# Dónde dormir
rec(t('theyre shared dormitories'), 3.0, B + 'habitacion-camas-a.mp4', 0.0, ventana=True)
rec(t('a hotel or a rural house'), 3.0, B + 'hotel.mp4', 0.0, completo=True)
rec(t('with your own room'), 3.0, B + '35.mp4', 0.0, completo=True)
rec(t('your bag waiting for you'), 3.0, B + '185.mp4', 0.0, completo=True)
# Equipaje
rec(t('you leave your suitcase'), 2.4, B + '188.mp4', 0.0)
rec(t('waiting at your next hotel'), 2.6, B + '186.mp4', 0.0)
rec(t('you only carry a small'), 3.6, B + 'chciha-poneidno-mochila-con-logo-snatiagoways.mp4', 0.0)
rec(t('enjoy the walk instead'), 3.0, B + '212.mp4', 0.0)
# Cuántos días: Santiago, catedral
rec(t('santiago deserves more'), 3.0, PR4, 3.25)
rec(t('visit the cathedral rooftops'), 2.0, PR4, 7.25)
# Forma física y qué llevar
rec(t('gentle up and downs'), 3.0, PR3, 0.0)
rec(t('walk a little in the weeks'), 3.9, B + 'atando-botas.mp4', 0.0)
rec(t('never walk in new shoes'), 3.0, B + 'botas.mp4', 0.0)
# Estaciones
rec(t('spring and autumn are ideal'), 3.0, B + '219.mp4', 0.0)
rec(t('winter is quiet'), 4.0, B + 'fuego.mp4', 0.5)
# Comida: plato a plato, cortes secos
rec(t('try a') - 0.2, t('balacao') - t('try a'), B + 'francesinha.jpg', encuadre='50% 55%')
rec(t('octopus'), 2.2, B + 'pulpo.mp4', 0.0)
rec(t('look for the pilgrims menu'), 3.2, B + 'caldo-gallego.mp4', 0.0)
# Para quién
rec(t('it has lots of services'), 3.0, B + '213.mp4', 0.0)
rec(t('its perfect for couples'), 1.8, B + 'v69.mp4', 0.0, ventana=True)
rec(t('for groups of friends'), 2.6, B + '201.mp4', 0.0)
rec(t('people walking alone'), 3.5, B + 'v68.mp4', 0.0, ventana=True)
# Preguntas
rec(t('yellow arrows and stone'), 3.0, B + 'pareja-mayor-mojon.mp4', 0.0)   # mojón con la concha
rec(t('pilgrims and locals around'), 3.0, B + '211.mp4', 0.0)
rec(t('enjoy the town in the afternoon'), 3.0, B + 'plaza-peregrinos.mp4', 0.0)

# ---------------------------------------------------------------- cartelas
E = lambda n, tramo, km, nivel, desnivel, ruta='From Tui', tot='06': {
    'tipo': 'etapa', 'ruta': ruta, 'num': f'{n:02d} / {tot}', 'antetitulo': ('Stage' if ruta == 'From Tui' else 'Day') + f' {n:02d}',
    'tramo': tramo, 'datos': [['Distance', km]] + ([['Level', nivel]] if nivel else []) + ([['Climb', desnivel]] if desnivel else [])}
CART = [
    {'tipo': 'dos', 'en': t('tui right on the border'), 'dur': 17.0, 'opciones': [
        {'titulo': 'Tui', 'lineas': ['Around 120 km', '6 walking days', '8 days / 7 nights']},
        {'titulo': 'Porto', 'lineas': ['Around 240 km', '11 to 12 walking days', 'About two weeks']}]},
    {'tipo': 'dato', 'en': t('walk at least the last'), 'dur': 7.0, 'antetitulo': 'Good to know', 'cifra': '100 km', 'texto': 'the minimum for the Compostela, with two stamps a day', 'lado': 'izq'},
    {'tipo': 'servicio', 'en': t('when you travel with us'), 'dur': 4.0, 'icono': 'casa', 'antetitulo': 'Included', 'titulo': "Pilgrim's credential", 'texto': 'Your Camino passport'},
    dict(E(1, 'Tui → O Porriño', '16 km', 'Easy', '+150 m'), en=t('its an easy first day'), dur=5.5),
    {'tipo': 'dos', 'en': t('straight on the old route'), 'dur': 13.2, 'opciones': [
        {'titulo': 'Straight on', 'lineas': ['Industrial estate']},
        {'titulo': 'To the left', 'lineas': ['River Louro path', '500 m longer, much nicer']}]},
    dict(E(2, 'O Porriño → Arcade', '22 km', 'Moderate', '+300 m'), en=t('stage two'), dur=6.5),
    dict(E(3, 'Arcade → Pontevedra', '12 km', 'Easy', '+150 m'), en=t('stage three'), dur=6.5),
    dict(E(4, 'Pontevedra → Caldas de Reis', '21 km', 'Moderate', '+218 m'), en=t('stage four'), dur=6.5),
    dict(E(5, 'Caldas de Reis → Padrón', '19 km', 'Moderate', '+260 m'), en=t('stage five'), dur=6.5),
    dict(E(6, 'Padrón → Santiago', '24 km', 'Moderate', '+300 m'), en=t('stage six'), dur=4.0),
    {'tipo': 'consejo', 'en': t('if that feels long'), 'dur': 3.8, 'antetitulo': 'Stage 06', 'titulo': 'Split it in Parada de Francos'},
    {'tipo': 'lista', 'en': t('these six stages'), 'dur': 8.0, 'titulo': 'What we organise', 'items': [['Hotels booked', 2.3], ['Your bag moved every day', 3.6], ['Someone there for you 24/7', 5.6]]},
    dict(E(1, 'Porto → Vilarinho', '27 km', None, None, 'From Porto', '05'), en=t('day one porto'), dur=6.5),
    dict(E(2, 'Vilarinho → Barcelos', '28 km', None, None, 'From Porto', '05'), en=t('day two'), dur=6.5),
    dict(E(3, 'Barcelos → Ponte de Lima', '33 km', 'The longest day', None, 'From Porto', '05'), en=t('day three'), dur=6.5),
    dict(E(4, 'Ponte de Lima → Rubiães', '18 km', None, '+315 m in 4.2 km', 'From Porto', '05'), en=t('day four'), dur=8.0),
    dict(E(5, 'Rubiães → Tui', '20 km', None, None, 'From Porto', '05'), en=t('day five'), dur=4.4),
    {'tipo': 'consejo', 'en': t('remember spain is one hour'), 'dur': 5.0, 'antetitulo': 'Good to know', 'titulo': 'Spain is one hour ahead', 'texto': "Don't miss your dinner reservation"},
    {'tipo': 'aviso', 'en': t('most public ones work'), 'dur': 7.0, 'antetitulo': 'Albergues', 'titulo': 'First come, first served', 'texto': 'In spring and summer the beds go quickly'},
    {'tipo': 'servicio', 'en': t('book ahead'), 'dur': 6.5, 'icono': 'casa', 'antetitulo': 'Book ahead', 'titulo': 'Hotels and rural houses', 'texto': 'Your own room and bathroom every night'},
    {'tipo': 'servicio', 'en': t('you leave your suitcase'), 'dur': 5.5, 'icono': 'maleta', 'antetitulo': 'Included', 'titulo': 'Luggage transfer', 'texto': 'Your suitcase waits at the next hotel'},
    {'tipo': 'lista', 'en': t('and if anything comes up'), 'dur': 4.0, 'titulo': 'Also included', 'items': [["Pilgrim's credential", 0.3], ['24/7 support', 1.2]]},
    {'tipo': 'banda', 'en': t('if youd like us to plan'), 'dur': 7.5, 'antetitulo': 'Free quote', 'titulo': 'Ask for yours: link below', 'texto': 'It only takes a couple of minutes'},
    {'tipo': 'lista', 'en': t('the honest part'), 'dur': 22.0, 'titulo': 'The honest part', 'items': [
        ['33 km to Ponte de Lima', t('barcelos to ponte de lima', 330) - t('the honest part')],
        ['The Labruja climb', t('toughest climb of the route') - t('the honest part')],
        ['Busy from Redondela', t('from tui and especially') - t('the honest part')],
        ['24 km on the last day', t('and the last day') - t('the honest part')]]},
    {'tipo': 'lista', 'en': t('from tui plan for eight'), 'dur': 8.0, 'titulo': '8 days from Tui', 'items': [
        ['Day 1: arrive', t('one day to arrive') - t('from tui plan for eight')],
        ['Days 2 to 7: walk', t('six days walking') - t('from tui plan for eight')],
        ['Day 8: Santiago', t('and the last morning') - t('from tui plan for eight')]]},
    {'tipo': 'consejo', 'en': t('leave one day free'), 'dur': 4.0, 'antetitulo': 'Tip', 'titulo': 'Leave one day free at the end'},
    {'tipo': 'lista', 'en': t('for porto fly straight'), 'dur': 20.0, 'titulo': 'Getting there', 'items': [
        ['Porto airport', 0.3],
        ['Vigo airport, 30 min from Tui', t('vigo airport') - t('for porto fly straight')],
        ['Santiago airport', t('santiago has its own') - t('for porto fly straight')],
        ['Private transfers', t('private transfers') - t('for porto fly straight')]]},
    {'tipo': 'banda', 'en': t('from tui the difficulty'), 'dur': 6.0, 'antetitulo': 'From Tui', 'titulo': 'Moderate', 'texto': 'No big mountains, just gentle ups and downs'},
    {'tipo': 'lista', 'en': t('wear trail shoes'), 'dur': 15.0, 'titulo': 'The essentials', 'items': [
        ['Broken-in trail shoes, never new', 0.2],
        ['2 or 3 pairs of walking socks', t('two or three pairs') - t('wear trail shoes')],
        ['Blister plasters', t('blister plasters') - t('wear trail shoes')],
        ['Light rain jacket', t('light rain jacket') - t('wear trail shoes')],
        ['Hat and sunscreen', t('sunscreen') - t('wear trail shoes') - 0.4],
        ['Small daypack', t('and a small day pack') - t('wear trail shoes')]]},
    {'tipo': 'banda', 'en': t('spring and autumn are ideal'), 'dur': 4.4, 'antetitulo': 'Spring and autumn', 'titulo': 'Ideal', 'texto': 'Mild temperatures and green landscapes'},
    {'tipo': 'banda', 'en': t('summer is lively'), 'dur': 3.1, 'antetitulo': 'Summer', 'titulo': 'Lively', 'texto': 'But hotter and busier'},
    {'tipo': 'banda', 'en': t('winter is quiet'), 'dur': 4.6, 'antetitulo': 'Winter', 'titulo': 'Quiet', 'texto': 'Beautiful, but rainy: pack well'},
    {'tipo': 'lista', 'en': t('as for food'), 'dur': 12.0, 'titulo': 'What to eat', 'items': [
        ['Francesinha in Porto', t('try a') - t('as for food')],
        ['Bacalhau and vinho verde', t('balacao') - t('as for food')],
        ['Octopus and empanada', t('octopus') - t('as for food')],
        ['Padrón peppers', t('padron peppers', 460) - t('as for food')],
        ['Tarta de Santiago', t('tarte de santiago') - t('as for food')]]},
    {'tipo': 'banda', 'en': t('look for the pilgrims menu'), 'dur': 5.5, 'antetitulo': 'Look out for', 'titulo': "The pilgrim's menu", 'texto': 'Three courses and wine'},
    {'tipo': 'pregunta', 'en': t('honestly its very hard'), 'dur': 5.0, 'titulo': 'Will I get lost?', 'texto': "Honestly, it's very hard"},
    {'tipo': 'pregunta', 'en': t('is it safe to walk'), 'dur': 7.5, 'titulo': 'Is it safe to walk alone?', 'texto': 'Yes, a very safe route'},
    {'tipo': 'pregunta', 'en': t('do i need to speak'), 'dur': 5.6, 'titulo': 'Do I need Spanish?', 'texto': "No, you'll manage in English"},
    {'tipo': 'pregunta', 'en': t('can i take a rest'), 'dur': 6.2, 'titulo': 'Can I take a rest day?', 'texto': 'Pontevedra is perfect for it'},
    {'tipo': 'consejo', 'en': t('and my best tip'), 'dur': 4.0, 'antetitulo': 'My best tip', 'titulo': 'Start early'},
    {'tipo': 'pregunta', 'en': t('so tui or porto'), 'dur': 7.5, 'titulo': 'Tui or Porto?', 'texto': 'Tell us in the comments'},
]
for c in CART:
    c['en'] = round(c['en'], 2)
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
        print('CARTELA FUERA DEL MAPA', c['tipo'], c.get('titulo', c.get('tramo', '')), c['en'], c['dur'])
CART = [c for c in CART if not c.get('quitar')]
# Dos cartelas a la vez a la izquierda no: la primera se recorta
CART.sort(key=lambda c: c['en'])
for a, b in zip(CART, CART[1:]):
    if a['en'] + a['dur'] > b['en'] - 0.2:
        a['dur'] = round(b['en'] - 0.2 - a['en'], 2)
        print('CARTELA RECORTADA', a['tipo'], a.get('titulo', a.get('tramo', '')), a['dur'])
        if a['dur'] < 2.5: a['quitar'] = True   # un fogonazo no se deja
CART = [c for c in CART if not c.get('quitar')]
# Foto en esquina con una cartela a la izquierda: la foto pasa a la esquina derecha
for p in limpias:
    if p.get('ventana') == 'h' and p['src'].lower().endswith(('.jpg', '.jpeg', '.png')):
        cs = [c for c in CART if c['tipo'] in IZQ and choca(p, c)]
        if cs:
            p['lado'] = 'der'
            if any(c['tipo'] == 'dos' for c in cs): print('OJO foto con cartela doble', p['src'].split('/')[-1], p['en'])
# Dos fotos encadenadas, en la misma esquina
fotos = [p for p in limpias if p.get('ventana') == 'h']
for a, b in zip(fotos, fotos[1:]):
    if a.get('sinSalida') and a.get('lado') != b.get('lado'): a['lado'] = b['lado'] = 'der'
# A la derecha la ventana es más pequeña: Hilary está algo a la derecha del centro y no se le puede tocar el pelo
for p in fotos:
    if p.get('lado') == 'der': p['tamano'] = min(p.get('tamano', 1), 0.68)
# Ritmo aprobado en el Script 4 (extras_yt.py): sin destellos, frases clave, encuadre alterno y acercamientos
import sys
sys.path.insert(0, '/home/user/GENERADOR-DE-VIDEOS-RRSS/herramientas/scripts/hilary')
import extras_yt as X
X.cerrar_huecos(limpias, dur)
FR = X.frases([
    ('its the favorite for first', 3.0, 'The favourite for [first-timers]'),
    ('you dont need to be religious', 3.2, 'No need to be [an athlete]'),
    ('its an easy first day', 2.4, 'An [easy] first day'),
    ('take the river', 2.0, 'Take [the river]'),
    ('famous for its oysters', 2.4, 'Famous for its [oysters]'),
    ('the perfect place to rest', 2.6, 'Rest your [tired feet]'),
    ('some are hot and some', 2.2, 'Some hot, [some not]'),
    ('a lovely legend', 3.0, 'A lovely [legend]'),
    ('take it slowly', 2.6, 'Take it slowly, [enjoy the views]'),
    ('spain is one hour ahead', 2.6, 'Spain: [one hour ahead]'),
    ('thats how you enjoy', 3.2, 'Enjoy it, [don’t just survive it]'),
    ('leave one day free', 2.2, 'Leave [one day free]'),
    ('santiago deserves more', 2.8, 'Santiago deserves [more]'),
    ('if you can walk four', 3.6, '4 or 5 hours a day? [You can do this]'),
    ('less is more', 1.8, 'Less [is more]'),
    ('and look for the pilgrims', 3.0, 'Look for the [pilgrim’s menu]'),
    ('its very hard to get lost', 2.4, 'Very hard to [get lost]'),
    ('start early', 2.0, 'Start [early]'),
    ('the camino isnt only walking', 3.2, 'It’s also [those afternoons]'),
    ('we answer every single', 2.2, 'We answer [every one]'),
], t, CART, [p for p in limpias if p.get('mapa')])
UNIONES = [float(x) for x in open('/home/user/trabajo/s2/uniones_base.txt').read().split()]
CORTES, ZOOMS = X.ritmo(UNIONES, W, FR)
piezas = limpias + CART + FR
# Efectos: whoosh solo al entrar un mapa; pop suave (30 %) al entrar cada cartela
SFX = []
for p in piezas:
    if p.get('mapa'): SFX.append({'tipo': 'sonido', 'en': round(max(0, p['en'] - 0.15), 2), 'dur': 1.5, 'src': 'sfx/whoosh.wav', 'vol': 0.6})
    elif p['tipo'] in IZQ or p['tipo'] == 'frase': SFX.append({'tipo': 'sonido', 'en': round(p['en'] + 0.05, 2), 'dur': 0.8, 'src': 'sfx/pop.wav', 'vol': 0.3})
piezas += SFX
piezas.sort(key=lambda p: p['en'])

# Peregrinos caminando: ningún tramo de más de 15 s con solo Hilary hablando
vis = sorted([(p['en'], p['en'] + p['dur']) for p in piezas if p['tipo'] != 'sonido'])
ult, huecos = 3.0, []
for a, b in vis:
    if a - ult > 15: huecos.append((round(ult, 1), round(a, 1)))
    ult = max(ult, b)
if TOTAL - ult > 15: huecos.append((round(ult, 1), TOTAL))
print('HUECOS > 15 s:', huecos)

ed = {'id': 'v2-tui', 'cortes': CORTES, 'zooms': ZOOMS, 'cara': '55% 30%', 'base': 's2/base.mp4', 'intro': 3, 'total': TOTAL, 'cola': 5.0,
      'titulo': ['Portuguese Camino', 'from Tui'], 'piezas': piezas}
json.dump(ed, open('/home/user/GENERADOR-DE-VIDEOS-RRSS/video/src/hilary/v2-tui.json', 'w'), ensure_ascii=False, indent=1)
print(len(piezas), 'piezas,', len(CART), 'cartelas,', len(SFX), 'efectos')
for p in piezas:
    if p['tipo'] != 'sonido':
        print(f"{int(p['en']//60)}:{p['en']%60:04.1f} {p['dur']:5.2f} {p['tipo']:8} {p.get('src', p.get('titulo', p.get('tramo', ''))).split('/')[-1]} {p.get('ventana', '')} {p.get('lado', '')}")
