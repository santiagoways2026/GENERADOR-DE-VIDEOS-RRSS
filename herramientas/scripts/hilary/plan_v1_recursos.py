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
def rec(en, d, src, desde=0.0, vel=1.0, ventana=False, mapa=False, encuadre=None):
    desde, d = encajar(src, desde, d, vel)
    disp = (dur(src) - desde) / vel
    assert d <= disp + 0.05, f'{src} desde {desde}: pide {d:.2f}s y hay {disp:.2f}s'
    p = {'tipo': 'recurso', 'en': round(en, 2), 'dur': round(d, 2), 'src': src, 'desde': desde}
    if vel != 1.0: p['velocidad'] = vel
    if ventana: p['ventana'] = True
    if mapa: p['mapa'] = True
    if encuadre: p['encuadre'] = encuadre
    piezas.append(p)
def mapa(en, src, desde, hasta, vel):
    rec(en, (hasta - desde) / vel, src, desde, vel, mapa=True)
M = 'hilary1/mapas/'; B = 'hilary1/b/'; PR = B + 'servicios/PLANOS-RECURSO.mp4'

# 0:00 gancho
rec(t('wooden boardwalks') - 0.3, 3.0, B + 'servicios/PLANOS-RECURSO-1.mp4', 0.0)            # río y bosque
mapa(t('this is the portuguese coastal') - 0.2, M + 'costa-completa.mp4', 0.3, 8.0, 1.0)     # mapa rápido entero
# 0:32 Porto: mapa lento entero, acelerado
mapa(t('the full coastal camino from porto') - 0.1, M + 'costa-seguimiento.mp4', 2.3, 19.9, 1.9)
# 0:58 a tu ritmo
rec(t('more days shorter stages'), 4.0, B + 'hoteles/habitacion-alojamiento.mp4', 0.0, 0.8, ventana=True)
# 1:05 nuevo en el Camino
rec(t('many pilgrims are over'), 3.0, PR, 33.0)                                               # grupo de peregrinos
# credencial: vídeo vertical de peregrinos sellando, en la ventana lateral
rec(t('walk at least the last'), t('receive the compostela') - t('walk at least the last'), B + 'credencial/sello-credencial.mp4', 0.0, ventana=True)
rec(t('receive the compostela'), 2.0, B + 'servicios/PLANOS-RECURSO-4.mp4', 1.25)             # compostelas
rec(t('your pilgrims credential', 300), 3.6, B + 'credencial/sello-credencial.mp4', 9.5, ventana=True)
# 1:38 el Atlántico / etapas de Portugal
rec(t('the atlantic walks with you'), 3.0, PR, 3.0)
rec(t('flat and easy to follow') - 0.2, 2.6, B + 'peregrinos/pareja-sendero.mp4', 0.0, 0.9)
rec(t('the route turns inland'), 3.0, B + 'servicios/PLANOS-RECURSO-1.mp4', 4.5)             # bosque
rec(t('sea pine forest'), 3.0, B + 'servicios/PLANOS-RECURSO-1.mp4', 7.5)
rec(t('you can feel spain getting'), 3.2, B + 'peregrinos/mojon-sendero.mp4', 0.0, 0.5)
# 3:03 la ruta corta empieza en Baiona: mapa lento entero, acelerado
mapa(t('this is where the short route') - 0.1, M + 'costa-baiona.mp4', 2.3, 19.9, 1.9)
# 3:24 Redondela: más peregrinos
rec(t('from this point'), 3.0, PR, 9.0)
rec(t('many more buen caminos'), 2.4, B + 'peregrinos/grupo-calle.mp4', 0.0)
rec(t('green rural galicia'), 3.0, B + 'servicios/PLANOS-RECURSO-2.mp4', 0.0, 0.8)            # puente de piedra y río
rec(t('forest in small villages'), 3.0, B + 'servicios/PLANOS-RECURSO-3.mp4', 0.0)
rec(t('according to legend'), 3.3, B + 'santiago/capilla-piedra.mp4', 0.0, ventana=True)
rec(t('the most emotional day'), 4.0, B + 'peregrinos/sendero-peregrinos.mp4', 0.0)
rec(t('city getting closer') + 1.0, 3.0, B + 'servicios/PLANOS-RECURSO-4.mp4', 3.0)          # torres de la catedral
rec(t('people just sit down') - 2.2, 2.2, B + 'santiago/plaza-obradoiro.mp4', 0.0)
rec(t('people just sit down'), 1.7, B + 'peregrinos/plaza-peregrinos.mp4', 0.0)
# 4:37 albergues
rec(t('shared dormitories'), 3.0, B + 'hoteles/habitacion-camas-a.mp4', 0.0, 0.7, ventana=True)
rec(t('you can walk 25'), 4.0, B + 'peregrinos/sendero-pareja.mp4', 0.0, 0.52)
# 5:08 hoteles y equipaje
rec(t('rural houses booked'), 9.6, B + 'hoteles/HOTELES.mp4', 0.0)
rec(t('family run places'), 4.3, B + 'hoteles/jardin-alojamiento.mp4', 0.0, ventana=True)
rec(t('your suitcase at reception') - 0.4, 7.5, B + 'servicios/TRANSPORTE-EQUIPAJE.mp4', 0.0)
# 7:08 forma y calzado
rec(t('if you can walk four'), 3.0, PR, 115.5)
rec(t('wear trail shoes'), 2.7, B + 'servicios/PLANOS-RECURSO-2.mp4', 5.5)                   # pies caminando
rec(t('so many people come back'), 2.5, PR, 69.0)                                            # brindis
# 7:48 estaciones
rec(t('everything green'), 3.0, PR, 105.0)
rec(t('summer is the liveliest'), 3.0, B + 'servicios/PLANOS-RECURSO-1.mp4', 12.5)
rec(t('autumn is quieter'), 3.0, PR, 3.0 + 0.1)
# 8:12 comida
rec(t('as for food'), 10.4, B + 'comida/COMIDA.mp4', 0.0)
rec(t('look out for the pilgrims'), 2.2, B + 'comida/terraza-comida.mp4', 0.0)
# 8:33 señalización y seguridad
rec(t('marked with yellow arrows'), 3.0, B + 'servicios/PLANOS-RECURSO-1.mp4', 9.5)
rec(t('stone markers'), 3.0, PR, 124.5)
rec(t('watching that number go'), 3.2, B + 'peregrinos/mojon-sendero.mp4', 0.0, 0.5)
rec(t('other pilgrims wishing you'), 3.0, PR, 81.0)
rec(t('many people walk it alone'), 3.0, PR, 120.5)
# 9:02 costa o interior: mapa de todos los Caminos, entero y acelerado
mapa(t('choose the coast') - 0.1, M + 'caminos-sin-titulo.mp4', 0.3, 16.0, 1.9)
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
# Recursos casi pegados (menos de 1 s entre uno y otro, a pantalla completa):
# el siguiente arranca justo cuando acaba el anterior y se corta en seco.
for a, b in zip(piezas, piezas[1:]):
    if a.get('ventana') or b.get('ventana'): continue
    hueco = b['en'] - (a['en'] + a['dur'])
    if -0.05 <= hueco < 1.0:
        # encadenado: el siguiente empieza 0,4 s antes de que acabe el anterior
        b['en'] = round(a['en'] + a['dur'] - 0.4, 2)
        a['sinSalida'] = True
        print('PEGADOS', a['src'].split('/')[-1], '->', b['src'].split('/')[-1], f'hueco {hueco:.2f}', f"en {int(b['en']//60)}:{b['en']%60:04.1f}")
ed = {'id': 'v1-recursos', 'intro': 0, 'total': TOTAL, 'titulo': ['Portuguese', 'Coastal Camino'], 'piezas': piezas}
json.dump(ed, open('/home/user/GENERADOR-DE-VIDEOS-RRSS/video/src/hilary/v1-recursos.json', 'w'), ensure_ascii=False, indent=1)
cub = sum(p['dur'] for p in piezas)
print(len(piezas), 'piezas,', round(cub), 's cubiertos de', round(TOTAL))
for p in piezas: print(f"{int(p['en']//60)}:{p['en']%60:04.1f} {p['dur']:5.2f} {'MAPA ' if p.get('mapa') else 'VENT ' if p.get('ventana') else '     '}{p['src'].split('/')[-1]} @{p['desde']}")
