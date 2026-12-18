"""Ritmo de los vídeos largos de YouTube (lo aprobado en el Script 4).

Se aplica al final de cada plan (plan_tui.py, plan_s3.py, plan_s4.py...):

- cierra los huecos de menos de 1,6 s entre dos recursos a pantalla completa,
  para que la persona no aparezca un instante entre dos planos;
- frases clave a la derecha (texto sobre vídeo con subrayado SW), nunca con
  las dos opciones (ocupan los dos lados) ni con un mapa;
- encuadre que alterna abierto / cerrado en cada unión de tomas y, en tramos
  largos solo de la persona, cada 7 s al empezar frase;
- acercamiento suave en cada frase clave.
"""


def choca(p, c):
    return p['en'] < c['en'] + c['dur'] and c['en'] < p['en'] + p['dur']


def cerrar_huecos(limpias, dur):
    full = sorted([p for p in limpias if p['tipo'] == 'recurso' and not p.get('ventana')], key=lambda p: p['en'])
    for a, b in zip(full, full[1:]):
        hueco = b['en'] - (a['en'] + a['dur'])
        if 0.02 < hueco < 1.6 and ('planos-recurso' in a['src'] or 'planos-recurso' in b['src']):
            print('HUECO SIN CERRAR (montaje de recursos: no se parte una toma)', round(a['en'] + a['dur'], 2))
            continue
        if 0.02 < hueco < 1.6:
            resto = (dur(a['src']) - a.get('desde', 0)) / a.get('velocidad', 1.0) - a['dur']
            if resto > hueco + 0.05:
                a['dur'] = round(a['dur'] + hueco, 2)
            else:
                b['dur'] = round(b['dur'] + hueco, 2)
                b['en'] = round(a['en'] + a['dur'], 2)
            print('HUECO CERRADO', a['src'].split('/')[-1], '->', b['src'].split('/')[-1], round(hueco, 2))


def frases(lista, t, cart, mapas):
    fr = []
    for frase, d, texto in lista:
        try:
            en = t(frase)
        except SystemExit:
            print('FRASE NO ENCONTRADA', frase)
            continue
        c = {'tipo': 'frase', 'en': round(en, 2), 'dur': d, 'texto': texto}
        if any(choca(c, x) for x in cart if x['tipo'] == 'dos') or any(choca(c, m) for m in mapas):
            print('FRASE FUERA (dos opciones o mapa)', texto)
            continue
        if any(choca(c, x) for x in fr):
            print('FRASE FUERA (otra frase)', texto)
            continue
        fr.append(c)
    print(len(fr), 'frases clave')
    return fr


def ritmo(uniones, palabras, fr, cada=7.0):
    """Cambios de encuadre (uniones de tomas + inicios de frase en tramos largos) y acercamientos."""
    cortes = [round(x, 2) for x in uniones]
    inicios = [palabras[i][0] for i in range(1, len(palabras)) if palabras[i - 1][2].strip().endswith(('.', '?', '!'))]
    for x in inicios:
        if all(abs(x - c) > cada for c in cortes):
            cortes.append(round(x - 0.05, 2))
    cortes.sort()
    zooms = [[c['en'], round(c['en'] + c['dur'], 2)] for c in fr]
    print(len(cortes), 'cambios de encuadre,', len(zooms), 'acercamientos')
    return cortes, zooms
