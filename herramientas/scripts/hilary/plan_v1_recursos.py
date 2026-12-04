import json, re, subprocess
W = json.load(open('/home/user/trabajo/hil1/palabras_final.json'))
TOTAL = 591.1666666666667
P = '/home/user/GENERADOR-DE-VIDEOS-RRSS/video/public/'
toks = [re.sub(r"[^a-z0-9]", "", w[2].lower()) for w in W]
def t(frase, desde=0.0):
    f = [re.sub(r"[^a-z0-9]", "", x) for x in frase.lower().split()]
    for i in range(len(toks)):
        if W[i][0] < desde: continue
        if toks[i:i + len(f)] == f: return W[i][0]
    raise SystemExit(f'no encuentro: {frase}')
def dur(src):
    if src.lower().endswith(('.jpg', '.png')): return 1e9
    return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',P+src],capture_output=True,text=True).stdout)
PL = {}
for l in open('/home/user/trabajo/hil1/plan/planos.txt'):
    f, a, b = l.split(); PL.setdefault(f + '.mp4', []).append((float(a[:-1]), float(b[:-1])))
def encajar(src, desde, d, vel):
    """En los montajes, el trozo empieza al principio de un plano y acaba al final de otro."""
    pl = PL.get(src.split('/')[-1])
    if not pl: return desde, d
    a = next(x for x, y in pl if x <= desde + 0.3 < y + 0.3)
    fin = a + d * vel
    ends = [y for x, y in pl if y > a + 0.9]
    b = min(ends, key=lambda y: abs(y - fin))
    return a, (b - a - 0.04) / vel
piezas = []
def rec(en, d, src, desde=0.0, vel=1.0, ventana=False, mapa=False, encuadre=None, completo=False):
    desde, d = encajar(src, desde, d, vel)
    disp = (dur(src) - desde) / vel
    assert d <= disp + 0.05, f'{src} desde {desde}: pide {d:.2f}s y hay {disp:.2f}s'
    if src.lower().endswith(('.jpg', '.png')) and not ventana:
        ventana = 'h'  # las fotos, siempre en pequeño a su lado
    p = {'tipo': 'recurso', 'en': round(en, 2), 'dur': round(d, 2), 'src': src, 'desde': desde}
    if vel != 1.0: p['velocidad'] = vel
    if ventana: p['ventana'] = ventana
    if mapa: p['mapa'] = True
    if encuadre: p['encuadre'] = encuadre
    if completo: p['completo'] = True
    piezas.append(p)
def mapa(en, src, desde, hasta, vel):
    rec(en, (hasta - desde) / vel, src, desde, vel, mapa=True)
M = 'hilary1/mapas/'; B = 'hilary1/b/'; PR = B + 'servicios/PLANOS-RECURSO.mp4'; N = B + 'nuevos/'

# 0:00 gancho: costa portuguesa
rec(0.0, t('the ocean beside you') + 0.4, N + 'portugal-cmaino-costa.mp4', 0.0)
rec(t('the ocean beside you'), t('little fishing villages') - t('the ocean beside you') + 0.4, N + '569400-sea-bridge-rocks-ocean-by-jmg-visuals-artlist-4k.mp4', 0.0)
rec(t('little fishing villages'), t('this is the portuguese coastal') - t('little fishing villages') + 0.2, N + 'pueblo-pesquero.mp4', 2.0)
mapa(t('this is the portuguese coastal') - 0.2, M + 'costa-completa.mp4', 0.3, 8.0, 1.0)
mapa(t('the full coastal camino from porto') - 0.1, M + 'costa-seguimiento.mp4', 2.3, 19.9, 1.9)
rec(t('more days shorter stages'), 4.2, N + 'chicha-acostada-mirando-movil.mp4', 0.0)
# nuevo en el Camino y credencial
rec(t('many pilgrims are over'), 2.6, N + 'pareja-mayor-encima-de-mojon.mp4', 0.0)
rec(t('walk at least the last'), 2.4, PR, 10.0)   # peregrinos caminando
rec(t('collect two stamps'), 2.0, B + 'credencial/sellando-credencial-2.mp4', 0.0)   # credencial sellada
rec(t('receive the compostela'), 2.3, N + 'senor-ensenando-compostela-sellada.mp4', 0.0)
# Oporto y primeras etapas por la costa
# Oporto: el plano de la ribera, a cámara lenta, de "begins in Porto" a "a night in Porto"
rec(t('officially begins in porto'), t('old trams') - t('officially begins in porto'), N + '6644883-porto-autumn-river-boats-historic-architecture-by-chelsea-abbott-artlist-4k.mp4', 0.0, 0.8)   # corto: antes duraba casi 10 s
rec(t('the atlantic walks with you'), 4.0, N + 'perosna-con-mochila-cmaianndo-por-playa-arnea.mp4', 3.0)
rec(t('beaches and wooden boardwalks'), 3.5, N + 'playas-de-protugal.mp4', 10.0)
rec(t('wooden boardwalks small coastal paths'), 4.5, N + 'portugal-cmaino-costa.mp4', 7.0)
rec(t('the route turns inland'), 3.0, B + 'servicios/PLANOS-RECURSO-1.mp4', 4.5)
rec(t('take the funicular'), 4.0, N + 'basilics-santa-lucia.jpg', 0.0)
rec(t('sea pine forest'), 3.0, B + 'servicios/PLANOS-RECURSO-1.mp4', 7.5)
rec(t('you can feel spain getting'), 3.2, B + 'peregrinos/mojon-sendero.mp4', 0.0, 0.5)
# etapa 6: Oia, Silleiro, Cíes
rec(t('the monastery of') + 0.8, 2.4, N + 'monasterio-de-oia.jpg', 0.0)   # algo más tarde: la última tapa el salto de toma del 3:02
rec(t('the monastery of') + 3.2, 2.2, N + 'cabo-silleiro.jpg', 0.0)
rec(t('the monastery of') + 5.4, 3.0, N + 'islas-cies.jpg', 0.0)   # a pantalla completa: en ventana chocaba con la cartela y se caía
mapa(t('starting in bayona') - 0.2, M + 'costa-baiona.mp4', 2.3, 19.9, 1.9)
rec(t('this is where the short route'), 3.5, N + 'playas-de-protugal.mp4', 18.0)
rec(t('beaches seaside'), 3.5, N + 'perosn-con-mocihila-en-plata-portugal.mp4', 0.0)   # otro plano: el de la playa ya salió antes
rec(t('from this point'), 3.0, PR, 9.0)
rec(t('many more buen caminos'), 3.3, N + 'perosna-spro-el-cmaino-sonriendo.mp4', 0.0)
rec(t('green rural galicia'), 3.0, B + 'servicios/PLANOS-RECURSO-2.mp4', 0.0, 0.8)
rec(t('forest in small villages'), 3.0, B + 'servicios/PLANOS-RECURSO-3.mp4', 0.0)
rec(t('thermal waters'), 3.0, N + 'fuentes-termales.jpg', 0.0)
rec(t('thermal waters') + 2.6, 2.7, N + '121.mp4', 0.0)
rec(t('according to legend'), 3.3, B + 'santiago/capilla-piedra.mp4', 0.0, ventana=True)
# llegada a Santiago
rec(t('the most emotional day'), 4.4, N + 'perosna-cmqaiando-llegad-snatiago.mp4', 0.0)
rec(t('city getting closer') + 0.6, 4.0, N + 'basilica-snatiago-plaza-obradoiro.mp4', 0.0)
rec(t('people just sit down') - 2.6, 2.6, N + 'llegada-a-santiago.mp4', 3.0)
rec(t('people just sit down'), 1.8, N + 'santiago-plaza-obradoiro-gente.mp4', 0.0)
# albergues
rec(t('shared dormitories'), 3.0, B + 'albergue/literas.mp4', 0.0)   # literas de albergue, no habitación de hotel
rec(t('you can walk 25'), 4.0, B + 'peregrinos/sendero-pareja.mp4', 0.0, 0.52)
# hoteles y equipaje
# Hoteles: secuencia seguida a pantalla completa, encadenada, con todos los planos bonitos
H = B + 'hoteles/'
rec(t('hotels and rural houses'), 3.0, H + 'HOTELES.mp4', 0.0, completo=True)                     # casa de piedra por fuera
rec(t('with your own room'), 2.8, H + 'habitacion-piedra.mp4', 0.0, 0.6, completo=True)          # habitación cálida
rec(t('your own bathroom'), 2.45, H + 'HOTELES.mp4', 7.25, completo=True)                       # habitación con vistas al lago
rec(t('chosen personally') - 0.6, 2.7, H + 'habitacion-buhardilla.mp4', 0.0, 0.6, completo=True) # buhardilla de madera
rec(t('family run places') - 0.4, 3.6, N + 'hotel.mp4', 0.0, completo=True)                      # casa rural por fuera
rec(t('your suitcase at reception') - 0.4, 7.5, B + 'servicios/TRANSPORTE-EQUIPAJE.mp4', 0.0)
rec(t('with a small day pack'), 3.6, B + 'peregrinos/sendero-peregrinos.mp4', 0.0)   # mochila pequeña de verdad
rec(t('your pilgrims credential', 300), 2.4, N + 'sellando-credencial.mp4', 0.0)
rec(t('your pilgrims credential', 300) + 2.0, 5.0, N + 'app.mp4', 1.0)
rec(t('the hotels luggage'), 4.0, N + 'v60.mp4', 0.0, ventana=True)
piezas[-1]['tamano'] = 0.55  # la etiqueta de la maleta no debe leerse
# parte honesta
rec(t('by the sea is stronger'), 4.0, N + '569400-sea-bridge-rocks-ocean-by-jmg-visuals-artlist-4k.mp4', 0.8)
# forma y calzado
rec(t('if you can walk four'), 2.7, PR, 115.5)
rec(t('walk a little in the weeks'), 3.9, N + 'hombre-atando-botas.mp4', 0.0)
rec(t('never walk the camino in brand'), 3.0, N + 'botas.mp4', 0.0)
rec(t('every stage can be adapted'), 2.3, B + 'peregrinos/pareja-sendero.mp4', 0.0)   # el grupo sonriendo ya salió al principio
rec(t('so many people come back'), 2.4, N + 'santiago-plaza-obradoiro-gente-abrazandose.mp4', 0.0)   # peregrinos con la Compostela (antes una cena: comida solo al hablar de comida)
# estaciones
rec(t('everything green'), 3.0, PR, 105.0)
rec(t('summer is the liveliest'), 3.0, B + 'servicios/PLANOS-RECURSO-1.mp4', 12.5)
rec(t('autumn is quieter'), 3.0, PR, 3.1)
rec(t('winter brings'), 4.0, N + 'encendiendo-fuego-chimenea.mp4', 0.5)
# más peregrinos caminando donde solo salía ella
rec(t('villa prea de ancora', 150), 2.45, PR, 72.75)
rec(t('the coast has more of it'), 3.2, N + 'portugal-cmaino-costa.mp4', 11.5)
rec(t('aguada de bayona is around'), 2.95, PR, 112.5)
rec(t('a good rain jacket and a positive'), 2.8, B + 'peregrinos/horreo-peregrinos.mp4', 0.0)
rec(t('you dont need to be a great athlete'), 1.95, PR, 120.5)
rec(t('last minute stress'), 3.4, B + 'hoteles/jardin-alojamiento.mp4', 0.0)   # tapa el salto de toma del 5:59
# comida: solo los tres clips que mandó Paula (pulpo, pimientos, caldo), en
# pequeño a la izquierda como las ventanas de la intro, cada uno cuando lo nombra.
_cv = B + 'comida/'
for _en, _d, _src, _desde, _sal in [
        (t('octopus') - 0.2, 2.25, 'usuaria-pulpo.mp4', 0.2, True),
        (t('padron', 400) - 0.4, 3.0, 'usuaria-pimientos.mp4', 0.1, False),
        (t('look out for the pilgrims'), 3.3, 'usuaria-caldo.mp4', 0.0, False)]:
    rec(_en, _d, _cv + _src, _desde, ventana='h')
    piezas[-1].update(tamano=0.8, fijo=True)
    if _sal: piezas[-1]['sinSalida'] = True
# señalización, seguridad, soledad
rec(t('marked with yellow arrows'), 3.0, B + 'servicios/PLANOS-RECURSO-1.mp4', 9.5)
rec(t('stone markers'), 3.0, PR, 124.5)
rec(t('watching that number go'), 3.2, B + 'peregrinos/mojon-sendero.mp4', 0.0, 0.5)
rec(t('other pilgrims wishing you'), 3.0, PR, 81.0)
rec(t('many people walk it alone'), 2.9, N + 'v68.mp4', 0.0, ventana=True)
# 9:10 costa o central: sin mapa; a su izquierda, primero costa y luego bosque
for _en, _d, _src, _desde, _sal in [
        (t('choose the coast'), 4.3, N + 'playas-de-protugal.mp4', 21.0, True),
        (t('choose the central route') - 0.2, 2.0, PR, 110.5, True),
        (t('choose the central route') + 1.6, 2.45, PR, 17.25, False)]:
    rec(_en, _d, _src, _desde, ventana='h')
    piezas[-1].update(tamano=0.8, fijo=True)
    if _sal: piezas[-1]['sinSalida'] = True
rec(t('hola or gracias'), 4.6, N + 'v69.mp4', 0.0, ventana=True)
rec(t('carry a little cash'), 3.2, B + 'santiago/soportales-obradoiro.mp4', 0.0, ventana=True)

piezas.sort(key=lambda p: p['en'])
for a, b in zip(piezas, piezas[1:]):
    if a['en'] + a['dur'] > b['en'] + 0.05 and not (a.get('ventana') or b.get('ventana')):
        print('SOLAPE', a['src'], a['en'], '->', b['src'], b['en'])
        a['dur'] = round(b['en'] - a['en'], 2)
        pl = PL.get(a['src'].split('/')[-1])
        if pl:  # que el recorte acabe en un final de plano
            v = a.get('velocidad', 1.0)
            fin = a['desde'] + a['dur'] * v
            ok = [y for x, y in pl if a['desde'] < y <= fin + 0.02]
            if ok: a['dur'] = round((max(ok) - a['desde'] - 0.04) / v, 2)
# La intro es ella: nada encima hasta que plantea las dos opciones.
INTRO = t('so you really have two options')
piezas = [p for p in piezas if p['en'] >= INTRO - 0.1]
# Excepción en la intro: "the ocean beside you, wooden boardwalks, little
# fishing villages", tres clips pequeños a su izquierda, encadenados.
_v = N
_a, _b, _c, _fin = t('the ocean beside you') - 0.1, t('wooden boardwalks') - 0.15, t('little fishing villages') - 0.15, t('little fishing villages') + 1.75
for _en, _hasta, _src, _desde, _ent, _sal in [
        (_a, _b + 0.4, 'playas-de-protugal.mp4', 2.0, False, True),
        (_b, _c + 0.4, '569400-sea-bridge-rocks-ocean-by-jmg-visuals-artlist-4k.mp4', 0.5, False, True),
        (_c, _fin, 'pueblo-pesquero.mp4', 2.0, False, False)]:
    rec(_en, _hasta - _en, _v + _src, _desde, ventana='h')
    piezas[-1]['tamano'] = 0.8
    if _sal: piezas[-1]['sinSalida'] = True
    if _ent: piezas[-1]['sinEntrada'] = True
# Alternar: un recurso a pantalla completa, el siguiente en ventana lateral
# horizontal (sin tapar la cara). Los que van seguidos comparten modo.
k = 0; prev = None
for p in piezas:
    if p.get('mapa') or p.get('ventana') or p.get('completo'):
        prev = p; continue
    if prev and not prev.get('mapa') and p['en'] - (prev['en'] + prev['dur']) < 1.0 and prev.get('ventana') in (None, 'h'):
        if prev.get('ventana') == 'h': p['ventana'] = 'h'
    else:
        if k % 2 == 1: p['ventana'] = 'h'
        k += 1
    prev = p
# Recursos casi pegados (menos de 1 s entre uno y otro, a pantalla completa):
# el siguiente arranca justo cuando acaba el anterior y se corta en seco.
for a, b in zip(piezas, piezas[1:]):
    if a.get('ventana') != b.get('ventana'): continue
    if a.get('completo') and b.get('completo') and a.get('sinSalida'): continue
    hueco = b['en'] - (a['en'] + a['dur'])
    if -0.05 <= hueco < 1.3:
        # encadenado: el siguiente empieza 0,4 s antes de que acabe el anterior
        # (si lo siguiente es un mapa, el mapa no se adelanta: el anterior se alarga por debajo)
        if b.get('mapa') and not PL.get(a['src'].split('/')[-1]):
            a['dur'] = round(b['en'] - a['en'] + 0.4, 2)
        else:
            b['en'] = round(a['en'] + a['dur'] - 0.4, 2)
        a['sinSalida'] = True
        print('PEGADOS', a['src'].split('/')[-1], '->', b['src'].split('/')[-1], f'hueco {hueco:.2f}', f"en {int(b['en']//60)}:{b['en']%60:04.1f}")
# Plano de Hilary con ritmo: uniones entre tomas (alterna encuadre) y frases clave (acercamiento)
T = json.load(open('/home/user/trabajo/hil1/final-1080.mp4.tramos.json'))
cortes, o = [], 0.0
for a_, b_ in T[:-1]:
    o += max(1, round((b_ - a_) * 30)) / 30
    cortes.append(round(o, 3))
def fin_de(frase, desde=0.0):
    i0 = t(frase, desde)
    f = [re.sub(r"[^a-z0-9]", "", x) for x in frase.lower().split()]
    i = next(k for k in range(len(W)) if W[k][0] == i0)
    return W[i + len(f) - 1][1]
def z(a, b, desde=0.0):
    ini = t(a, desde); return [round(ini, 2), round(max(fin_de(b, desde), ini + 2.0), 2)]
zooms = [
    z('the one mistake that ruins', 'easy one to avoid'),
    z('its your camino not a race', 'not a race'),
    z('spectacular', 'spectacular'),
    z('the most emotional day', 'the most emotional day'),
    z('now the mistake i promised', 'now the mistake i promised'),
    z('your back and your knees', 'will thank you'),
    z('the golden rule', 'brand new shoes'),
    z('almost everyone finishes', 'something special'),
    z('we answer every single one', 'every single one'),
    z('buen camino', 'buen camino', 580),
]
# Cartelas de la primera edición, llevadas a esta línea de tiempo por las palabras
CART = [c for c in json.load(open('/home/user/trabajo/hil1/plan/cartelas_mapeadas.json')) if c['en'] is not None and c.get('titulo') != 'Coastal or Central?']
for c in CART:
    c['dur'] = round(min(c['dur'], TOTAL - c['en'] - 0.05), 2)
IZQ = {'rotulo', 'dos', 'aviso', 'consejo', 'lista', 'banda', 'pregunta', 'servicio', 'dato', 'etapa'}
def choca(p, c):
    return p['en'] < c['en'] + c['dur'] and c['en'] < p['en'] + p['dur']
# Todo el recurso en grande (voz en off), salvo las tres ventanas pequeñas de la intro
for p in piezas:
    if p.get('ventana') == 'h' and p['en'] > 15 and not p.get('fijo'):   # las verticales siguen en ventana: a pantalla completa se recortan
        p.pop('ventana'); p.pop('tamano', None)
limpias = []
for p in piezas:
    if p.get('ventana') and not p.get('fijo') and any(choca(p, c) for c in CART if c['tipo'] in IZQ):
        if p['ventana'] is True:      # vertical: no cabe a pantalla completa, fuera
            print('FUERA (choca con cartela)', p['src'].split('/')[-1], p['en']); continue
        del p['ventana']; p.pop('tamano', None)   # horizontal: a pantalla completa con la cartela encima
        print('A COMPLETA (cartela encima)', p['src'].split('/')[-1], p['en'])
    limpias.append(p)
# Ninguna cartela encima de un mapa: si entra durante el mapa, espera a que acabe;
# si empezó antes, se retira cuando entra el mapa.
MAPAS = [p for p in limpias if p.get('mapa')]
for c in CART:
    if c['tipo'] == 'cierre': continue
    for m in MAPAS:
        if not choca(m, c): continue
        fin_c, fin_m = c['en'] + c['dur'], m['en'] + m['dur']
        if c['en'] >= m['en']:
            c['en'] = round(fin_m + 0.15, 2); c['dur'] = round(max(fin_c - c['en'], 3.0), 2)
        else:
            c['dur'] = round(m['en'] - 0.1 - c['en'], 2)
        if c['dur'] < 2.5: c['quitar'] = True   # tan corta sería un fogonazo: fuera
        print('CARTELA FUERA DEL MAPA', c['tipo'], c.get('titulo', ''), c['en'], c['dur'])
CART = [c for c in CART if not c.get('quitar')]
piezas = limpias + CART
# Efectos de sonido, discretos: whoosh al entrar un mapa, whoosh corto en las bandas, pop en etapas y preguntas
SFX = []
for p in piezas:
    if p.get('mapa'): SFX.append({'tipo': 'sonido', 'en': round(max(0, p['en'] - 0.15), 2), 'dur': 1.5, 'src': 'sfx/whoosh.wav', 'vol': 0.6})
    # (sin whoosh en las bandas: sonaba encima de la voz)
    elif p['tipo'] in ('etapa', 'pregunta', 'consejo', 'aviso', 'servicio', 'dato', 'dos', 'lista'): SFX.append({'tipo': 'sonido', 'en': round(p['en'], 2), 'dur': 0.8, 'src': 'sfx/pop.wav', 'vol': 0.3})
    elif p['tipo'] == 'cierre': SFX.append({'tipo': 'sonido', 'en': round(p['en'], 2), 'dur': 1.5, 'src': 'sfx/rise.wav', 'vol': 0.5})
# Acompañar algunas frases, pocas: error en "mistake", caja al pagar con tarjeta, algún ding
def _sfx(en, src, vol, d=1.3): SFX.append({'tipo': 'sonido', 'en': round(en, 2), 'dur': d, 'src': 'sfx/' + src, 'vol': vol})
_w = lambda frase, palabra, desde=0: next(w[0] for w in W if w[0] >= t(frase, desde) and re.sub(r"[^a-z]", "", w[2].lower()) == palabra)
_sfx(_w('the one mistake that ruins', 'mistake'), 'error.wav', 0.35, 0.8)
_sfx(_w('now the mistake i promised', 'mistake'), 'error.wav', 0.3, 0.8)
_sfx(_w('can i pay by card', 'card'), 'caja.wav', 0.4)
_sfx(t('spectacular'), 'ding.wav', 0.3)
_sfx(t('not at all'), 'ding.wav', 0.3)
_sfx(t('we answer every single one'), 'ding.wav', 0.3)
piezas += SFX
piezas.sort(key=lambda p: p['en'])
print(len(CART), 'cartelas,', len(SFX), 'efectos')
# sin zooms en la cara (a Paula no le gustan): ni cortes ni zooms
ed = {'id': 'v1-recursos', 'base': 'hilary1/base/limpio.mp4', 'intro': 3, 'total': TOTAL, 'titulo': ['Portuguese', 'Coastal Camino'], 'piezas': piezas}
json.dump(ed, open('/home/user/GENERADOR-DE-VIDEOS-RRSS/video/src/hilary/v1-recursos.json', 'w'), ensure_ascii=False, indent=1)
cub = sum(p['dur'] for p in piezas)
print(len(piezas), 'piezas,', round(cub), 's cubiertos de', round(TOTAL))
for p in piezas: print(f"{int(p['en']//60)}:{p['en']%60:04.1f} {p['dur']:5.2f} {p['tipo']:8} {p.get('src','').split('/')[-1]} @{p.get('desde','')}")

# Versión con el cierre del brandbook: sin la cartela de cierre encima de
# ella; tras la última palabra, 5 s de pantalla blanca con logo y un solo CTA.
bb = dict(ed, id='v1-recursos-brandbook', cola=5.0,
          piezas=[p for p in piezas if p['tipo'] != 'cierre' and not (p['tipo'] == 'sonido' and 'rise' in p.get('src', '') and p['en'] > TOTAL - 15)])
json.dump(bb, open('/home/user/GENERADOR-DE-VIDEOS-RRSS/video/src/hilary/v1-recursos-brandbook.json', 'w'), ensure_ascii=False, indent=1)
print('brandbook', len(bb['piezas']), 'piezas')
