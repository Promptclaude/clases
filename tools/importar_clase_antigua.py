#!/usr/bin/env python3
"""
importar_clase_antigua.py — convierte una clase del FORMATO ANTIGUO (archivo único con `const SL = [...]`) al formato de datos actual,
conservando el contenido de la semana, y la construye con el motor vigente. Así deja de ser una clase «huérfana» y pasa a actualizarse sola.

Uso:
  python3 tools/importar_clase_antigua.py CLASE.html                  → muestra el informe, no escribe nada
  python3 tools/importar_clase_antigua.py CLASE.html --escribir       → reemplaza la clase por la versión convertida (si pasa todas las verificaciones)
  python3 tools/importar_clase_antigua.py CARPETA --escribir          → todas las clases antiguas de CARPETA (semanaN_*.html sin bloque de datos)
  opciones: --salida ARCHIVO   (una sola clase) escribe ahí en vez de reemplazar · --informe ARCHIVO.md · --datos ARCHIVO.json (solo guarda los datos convertidos)

Qué conserva: intro, textos de lectura (tarjetas, listas, tablas, imágenes y desplegables, como `info` enriquecido), quizzes y evaluación final (con su
retroalimentación), completar, clasificar, enlazar, sopa de letras, la ruleta (como carrera de preguntas), el explorador (como desplegables) y la
práctica guiada. Conserva las piezas del sitio (Aula, minijuegos, estilos) y el título de la pestaña. Qué NO conserva: el chat de ARIA antiguo, el
glosario flotante, los cuadernos y las cartas sorpresa (el motor actual trae los suyos). El avance guardado de los estudiantes en la versión
antigua no se traslada (los formatos de guardado son distintos): la clase convertida empieza limpia.
Cada clase se verifica (auditor + prueba de humo con los scripts del sitio cargados); si algo falla queda como estaba y se explica el motivo.
"""
import base64, copy, glob, json, mimetypes, os, re, subprocess, sys, tempfile, unicodedata
from html.parser import HTMLParser
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import actualizar_clases as ac, migraciones

EMOJI = re.compile(r'^[\W_]+', re.U)
def sin_emoji(t): return EMOJI.sub('', t).strip() or t.strip()
def limpia(t): return re.sub(r'\s+', ' ', re.sub(r'^[❓✅💡🔍🕵️\s]+', '', t or '')).strip()

# ───────────────────────── HTML → bloques ─────────────────────────
class Nodo:
    def __init__(s, tag, attrs): s.tag, s.attrs, s.hijos = tag, dict(attrs), []
class Arbol(HTMLParser):
    VACIAS = {'br', 'img', 'hr', 'input', 'meta', 'link'}
    def __init__(s): super().__init__(convert_charrefs=True); s.raiz = Nodo('root', []); s.pila = [s.raiz]
    def handle_starttag(s, t, a):
        n = Nodo(t, a); s.pila[-1].hijos.append(n)
        if t not in s.VACIAS: s.pila.append(n)
    def handle_startendtag(s, t, a): s.pila[-1].hijos.append(Nodo(t, a))
    def handle_endtag(s, t):
        for i in range(len(s.pila) - 1, 0, -1):
            if s.pila[i].tag == t: del s.pila[i:]; break
    def handle_data(s, d): s.pila[-1].hijos.append(d)

IGNORAR = {'script', 'style', 'button', 'input', 'select', 'textarea', 'canvas', 'svg', 'iframe', 'noscript'}
def clases(n): return (n.attrs.get('class') or '').split()
def estilo(n): return n.attrs.get('style') or ''

def inline(n):
    if isinstance(n, str): return re.sub(r'\s+', ' ', n)
    if n.tag in IGNORAR or n.tag == 'img': return ''
    if n.tag == 'br': return '\n'
    s = ''.join(inline(h) for h in n.hijos)
    if n.tag in ('strong', 'b') and s.strip(): return '**' + s.strip() + '**'
    if n.tag in ('div', 'p', 'li') and s.strip(): return s + ' '
    return s
def texto(n):
    t = inline(n); t = re.sub(r'[ \t]*\n[ \t]*', '\n', t); t = re.sub(r' {2,}', ' ', t); return t.strip(' \n')

class Importador:
    def __init__(s, carpeta): s.carpeta, s.bloques, s.avisos, s.imgs = carpeta, [], [], 0
    def imagen(s, n):
        src = n.attrs.get('src', ''); alt = n.attrs.get('alt', '')
        if src.startswith('data:image/'): s.imgs += 1; return {'t': 'img', 'src': src, 'alt': alt or 'Imagen de apoyo'}
        p = os.path.normpath(os.path.join(s.carpeta, src.split('?')[0]))
        if os.path.exists(p) and re.match(r'^(?:\.\./)+recursos/imagenes/[\w/.-]+\.(?:webp|png|jpe?g|gif|svg)$', src.split('?')[0]):   # archivo compartido del sitio: se referencia, no se duplica
            s.imgs += 1; return {'t': 'img', 'src': src.split('?')[0], 'alt': alt or 'Imagen de apoyo'}
        if os.path.exists(p):
            mime = mimetypes.guess_type(p)[0] or 'image/webp'; s.imgs += 1
            return {'t': 'img', 'src': f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode(), 'alt': alt or 'Imagen de apoyo'}
        s.avisos.append(f'imagen no encontrada: {src[-40:]}'); return None
    def conv(s, n):
        if isinstance(n, str):
            t = n.strip()
            if t: s.bloques.append({'t': 'p', 'x': re.sub(r'\s+', ' ', t)})
            return
        t, c, st = n.tag, clases(n), estilo(n)
        if t in IGNORAR: return
        if t == 'img': b = s.imagen(n); s.bloques.append(b) if b else None; return
        if 'slide-title' in c: return
        if 'ttag' in c: x = texto(n); s.bloques.append({'t': 'tag', 'x': x}) if x else None; return
        if 'mapa-titulo' in c: x = texto(n); s.bloques.append({'t': 'h', 'x': x}) if x else None; return
        if t in ('h1', 'h2', 'h3', 'h4'): x = texto(n); s.bloques.append({'t': 'h', 'x': x}) if x else None; return
        if t in ('ul', 'ol'):
            items = [texto(li) for li in n.hijos if not isinstance(li, str) and li.tag == 'li']; items = [i for i in items if i]
            if items: s.bloques.append({'t': t, 'items': items})
            return
        if t == 'table': s.tabla(n); return
        if t == 'details':
            sm = next((h for h in n.hijos if not isinstance(h, str) and h.tag == 'summary'), None)
            cuerpo = '\n'.join(texto(h) for h in n.hijos if h is not sm and not isinstance(h, str)).strip() or ''
            s.bloques.append({'t': 'detalle', 'titulo': texto(sm) if sm else 'Ver más', 'x': cuerpo}); return
        if t == 'p' or t == 'summary':
            for h in n.hijos:
                if not isinstance(h, str) and h.tag == 'img': b = s.imagen(h); s.bloques.append(b) if b else None
            x = texto(n); s.bloques.append({'t': 'p', 'x': x}) if x else None; return
        hijos_bloque = [h for h in n.hijos if not isinstance(h, str) and h.tag in ('div', 'p', 'ul', 'ol', 'table', 'details', 'img', 'h1', 'h2', 'h3', 'h4')]
        if hijos_bloque:
            for h in n.hijos: s.conv(h)
            return
        x = texto(n)
        if x:
            if 'background' in st and 'var(--primary)' in st and len(x) < 60: s.bloques.append({'t': 'tag', 'x': x})
            elif 'background' in st and 'border' in st: s.bloques.append({'t': 'destacado', 'x': x})
            else: s.bloques.append({'t': 'p', 'x': x})
    def tabla(s, n):
        filas = []
        def recoge(x):
            for h in (x.hijos if not isinstance(x, str) else []):
                if isinstance(h, str): continue
                if h.tag == 'tr': filas.append([(texto(c), c.tag) for c in h.hijos if not isinstance(c, str) and c.tag in ('td', 'th')])
                else: recoge(h)
        recoge(n); filas = [f for f in filas if f]
        if not filas: return
        enc = filas[0] if all(t == 'th' for _, t in filas[0]) else None
        cols = [x for x, _ in enc] if enc else [''] * len(filas[0]); cuerpo = filas[1:] if enc else filas
        s.bloques.append({'t': 'tabla', 'cols': cols, 'filas': [[x for x, _ in f] for f in cuerpo]})

def html_a_bloques(html, carpeta):
    a = Arbol(); a.feed(html); im = Importador(carpeta)
    for h in a.raiz.hijos: im.conv(h)
    return im.bloques, im.avisos, im.imgs

def resumen(bloques, titulo):
    for b in bloques:
        x = b.get('x') or (' '.join(b['items']) if b.get('items') else '')
        if b['t'] in ('p', 'destacado', 'ul', 'ol') and x:
            x = re.sub(r'\*\*', '', x).replace('\n', ' '); frases = re.split(r'(?<=[.!?:])\s+', x); out = ''
            for f in frases:
                if len((out + ' ' + f).split()) > 40: break
                out = (out + ' ' + f).strip()
            return out or ' '.join(x.split()[:35])
    return titulo

# ───────────────────────── datos antiguos → datos nuevos ─────────────────────────
def buscar(consts, claves, pred):
    for k in claves:
        if k in consts and pred(consts[k]): return consts[k]
    for k, v in consts.items():
        if isinstance(v, list) and v and pred(v): return v
    return None
es_lista_de = lambda *ks: (lambda v: isinstance(v, list) and v and isinstance(v[0], dict) and all(k in v[0] for k in ks))

def convertir_pregunta(p, dba, i, total):
    ops = p.get('opciones', []); retro = limpia(p.get('retro', '')) or 'Revisa el ejemplo de la clase.'
    nivel = 'recordar' if i < max(1, total // 3) else ('comprender' if i < max(2, 2 * total // 3) else 'aplicar')
    enun = limpia(((p.get('contexto', '') + ' ') if p.get('contexto') else '') + p.get('pregunta', ''))
    return {'id': p['id'], 'dba': dba, 'nivel': nivel, 'enunciado': enun, 'calc': None, 'retroalimentacion': retro, 'errorComun': 'Ojo: ' + retro,
            'opciones': [dict({'id': o['id'], 'texto': str(o['texto']), 'correcta': bool(o.get('correcta'))}, **({} if o.get('correcta') else {'porQue': 'No es esa. ' + retro})) for o in ops]}

def convertir(d, ruta_clase):
    """d = salida de extraer_clase_antigua.js. Devuelve (datos nuevos, informe)."""
    C, H = d['consts'], d['html']; carpeta = os.path.dirname(ruta_clase); stem = os.path.splitext(os.path.basename(ruta_clase))[0]
    info = {'convertidas': {}, 'omitidas': [], 'avisos': [], 'imagenes': 0}
    SL = C['SL']; m = re.search(r'Semana (\d+) · (.*?) · (\w+) (\d)° · Período (\d)', d['titulo'])
    semana = int(m.group(1)) if m else int(re.search(r'semana(\d+)', stem).group(1)); grado = int(m.group(4)) if m else int(re.search(r'[a-z]+(\d)_p', stem).group(1))
    materia = 'Aritmética' if ('mat' in stem or (m and 'Aritm' in m.group(3))) else 'Tecnología e Informática'
    intro = next(s for s in SL if s['type'] == 'intro'); titulo = sin_emoji(intro['title'])
    meta_a = C.get('CLASE_META', {}); html_vieja = open(ruta_clase, encoding='utf8', errors='replace').read()
    dba_m = re.search(r'DBA[^<"\n`\']{10,200}', html_vieja)
    dba = limpia(dba_m.group(0)) if dba_m else 'DBA: ' + (meta_a.get('tema') or titulo)
    if not dba_m: info['avisos'].append('el DBA no existía en la clase antigua: se derivó del tema (revisar)')
    av = re.search(r'aula-config\.js\?v=(\d+)', html_vieja)
    meta = {'claseId': stem, 'semana': semana, 'grado': grado, 'materia': materia, 'titulo': titulo, 'dba': dba, 'origen': 'importada'}   # «importada»: el auditor respeta el orden original de la lección
    if av: meta['aula'] = True; meta['aulaVersion'] = av.group(1)
    tema_corto = limpia(meta_a.get('tema') or titulo)[:60]
    pal = lambda v: v if isinstance(v, list) else []
    DRAG = buscar(C, ['DRAG_FRACCIONES', 'DRAG_ITEMS'], es_lista_de('texto', 'tipo')); FILL = buscar(C, ['FILL_EJS'], es_lista_de('antes', 'blank'))
    MATCH = buscar(C, ['MATCH_PARES'], lambda v: es_lista_de('izq', 'der')(v) or es_lista_de('a', 'b', 'der')(v)); WS = buscar(C, ['WS_PALABRAS'], lambda v: isinstance(v, list) and v and isinstance(v[0], str))
    SLOT = buscar(C, ['SLOT_PREGUNTAS'], es_lista_de('pregunta', 'opciones')); EXP = buscar(C, ['EXP_ITEMS'], es_lista_de('nombre', 'desc')); CONC = buscar(C, ['conceptos'], lambda v: es_lista_de('titulo', 'definicion')(v) or es_lista_de('titulo', 'def')(v))
    GLO = {unicodedata.normalize('NFD', g['termino']).encode('ascii', 'ignore').decode().upper().replace(' ', ''): g['definicion'] for g in pal(C.get('GLOSARIO')) if isinstance(g, dict) and 'termino' in g}
    tipos_presentes = {s['type'] for s in SL}; slides = []
    cuenta = lambda t: info['convertidas'].__setitem__(t, info['convertidas'].get(t, 0) + 1)
    for s in SL:
        t, sid, tit = s['type'], s['id'], s.get('title', '')
        if t == 'intro':
            haras = [n for k, n in (('interactive', 'explorar'), ('drag', 'clasificar'), ('fill', 'completar'), ('match', 'conectar'), ('wordsearch', 'resolver una sopa de letras'), ('slot', 'jugar una carrera de preguntas')) if k in tipos_presentes]
            slides.append({'id': sid, 'type': 'intro', 'titulo': titulo, 'mision': ['🎯 Aprenderás: ' + limpia(s.get('obj', tema_corto)), '👆 Harás: ' + (', '.join(haras[:-1]) + ' y ' + haras[-1] if len(haras) > 1 else (haras[0] if haras else 'leer, practicar y responder')) + '.', '🏆 Ganarás: estrellas y medallas.']}); cuenta('intro')
        elif t in ('info', 'repaso', 'repaso2', 'practica'):
            if t == 'practica':
                b = [{'t': 'tag', 'x': 'PRACTIQUEMOS JUNTOS'}]
                for i, e in enumerate(s.get('ejercicios', []), 1):
                    b += [{'t': 'h', 'x': f'Ejercicio {i}'}, {'t': 'p', 'x': limpia(e.get('enunciado', ''))}, {'t': 'ol', 'items': [limpia(x) for x in e.get('pasos', [])]}, {'t': 'destacado', 'x': '**Resultado:** ' + limpia(e.get('resultado', ''))}]
                    b = [x for x in b if not (x['t'] == 'ol' and not x['items'])]
                av = []
            else:
                b, av, n = html_a_bloques(H.get(sid, ''), carpeta); info['imagenes'] += n
            if not b: info['omitidas'].append(f'{sid} ({t}): sin contenido legible'); continue
            slides.append({'id': sid, 'type': 'info', 'titulo': tit, 'texto': resumen(b, tit), 'bloques': b}); info['avisos'] += [f'{sid}: {x}' for x in av]; cuenta('info' if t == 'info' else t)
        elif t == 'interactive':
            if not EXP: info['omitidas'].append(f'{sid}: explorador sin datos'); continue
            b = [{'t': 'tag', 'x': 'EXPLORADOR'}, {'t': 'p', 'x': 'Toca cada elemento para descubrir su contenido.'}]
            for it in EXP:
                bb, _, _ = html_a_bloques('<div>' + it.get('desc', '') + '</div>', carpeta); x = '\n'.join((b2.get('x') or ' '.join(b2.get('items', []))) for b2 in bb if b2['t'] in ('p', 'destacado', 'ul', 'ol'))
                b.append({'t': 'detalle', 'titulo': f"{it.get('emoji', '')} {it['nombre']}".strip(), 'x': x or limpia(it.get('desc', ''))})
            slides.append({'id': sid, 'type': 'info', 'titulo': tit, 'texto': 'Explora cada elemento: toca para ver su descripción.', 'bloques': b}); cuenta('interactive→info')
        elif t in ('quiz', 'evalFinal'):
            ps = s.get('preguntas') or []
            if not ps: info['omitidas'].append(f'{sid} ({t}): sin preguntas'); continue
            slides.append({'id': sid, 'type': t, 'titulo': tit, 'preguntas': [convertir_pregunta(p, tema_corto, i, len(ps)) for i, p in enumerate(ps)]}); cuenta(t)
        elif t == 'fill' and FILL:
            slides.append({'id': sid, 'type': 'fill', 'titulo': tit, 'items': [{'antes': i['antes'], 'ans': [str(i['blank'])], 'despues': i.get('despues', ''), 'porQue': (limpia(i['hint']) + '. ' if i.get('hint') else '') + f"La respuesta es {i['blank']}."} for i in FILL]}); cuenta('fill')
        elif t == 'drag' and DRAG:
            zs = []; [zs.append(i['tipo']) for i in DRAG if i['tipo'] not in zs]; zid = {z: f'z{k + 1}' for k, z in enumerate(zs)}
            slides.append({'id': sid, 'type': 'drag', 'titulo': tit, 'zonas': [{'id': zid[z], 'nombre': str(z).capitalize()} for z in zs], 'chips': [{'t': str(i['texto']), 'z': zid[i['tipo']], 'porQue': f"«{i['texto']}» va en «{str(i['tipo']).capitalize()}»."} for i in DRAG]}); cuenta('drag')
        elif t == 'match' and MATCH and 'izq' not in MATCH[0]:   # variante «compara con <, > o =»: es completar el símbolo
            slides.append({'id': sid, 'type': 'fill', 'titulo': tit, 'items': [{'antes': str(p['a']), 'ans': [str(p['der'])], 'despues': str(p['b']), 'porQue': f"{p['a']} {p['der']} {p['b']}."} for p in MATCH]}); cuenta('match(símbolo)→fill')
        elif t == 'match' and MATCH:
            slides.append({'id': sid, 'type': 'enlazar', 'titulo': tit, 'intro': 'Une cada elemento con su pareja.', 'ejemplo': f"{MATCH[0]['izq']} se une con {MATCH[0]['der']}.", 'pares': [{'izq': str(p['izq']), 'der': str(p['der']), 'porQue': f"«{p['izq']}» se une con «{p['der']}»."} for p in MATCH]}); cuenta('match→enlazar')
        elif t == 'wordsearch' and WS:
            pals = [{'palabra': w.upper(), 'pista': limpia(GLO.get(unicodedata.normalize('NFD', w).encode('ascii', 'ignore').decode().upper().replace(' ', ''), 'Palabra clave de esta semana'))[:90]} for w in WS]
            slides.append({'id': sid, 'type': 'sopa', 'titulo': tit, 'intro': 'Lee la pista y encuentra la palabra escondida.', 'tam': max(10, max(len(p['palabra']) for p in pals) + 1), 'palabras': pals}); cuenta('wordsearch→sopa')
        elif t == 'slot' and SLOT:
            rondas = []
            for q in SLOT:
                ops = [str(o['t']) for o in q['opciones']]; ok = next((k for k, o in enumerate(q['opciones']) if o.get('c')), 0); rondas.append({'q': limpia(q['pregunta']), 'ops': ops, 'ok': ok, 'porQue': limpia(q.get('retro', '')) or 'Revisa el ejemplo de la clase.'})
            slides.append({'id': sid, 'type': 'minijuego', 'juego': 'carrera', 'titulo': tit, 'rondas': rondas}); cuenta('slot→minijuego')
        elif t == 'final':
            apr = []
            for c in (CONC or [])[:4]:
                x = limpia(c.get('definicion') or c.get('def') or ''); pal = x.split()
                while len(re.findall(r'\w+', ' '.join(pal))) > 17: pal.pop()   # el auditor cuenta palabras con \w+ (3,5 cuenta como 2)
                apr.append(' '.join(pal).rstrip('.,;:') + '.')
            if not apr: apr = [limpia(meta_a.get('objetivo', 'Completaste la misión de esta semana.'))[:140]]
            slides.append({'id': sid, 'type': 'final', 'titulo': sin_emoji(tit) or '¡Misión cumplida!', 'aprendiste': apr[:4]}); cuenta('final')
        else: info['omitidas'].append(f'{sid} ({t}): tipo sin equivalente'); 
    datos = {'meta': meta, 'slides': slides}; migraciones.mejora_tema(datos); info['avisos'] += ['meta.tema automático: ' + datos['meta']['tema']]
    return datos, info

def extraer(ruta):
    r = subprocess.run(['node', os.path.join(RAIZ, 'tools', 'extraer_clase_antigua.js'), ruta], capture_output=True, text=True, timeout=120)
    if r.returncode: raise RuntimeError('extractor: ' + (r.stderr.strip().splitlines() or ['falló'])[-1])
    return json.loads(r.stdout)

def importar(ruta, escribir=False, salida=None):
    """Devuelve (estado, detalle, informe). estado: convertida | rechazada."""
    src = os.path.join(RAIZ, 'plantilla', 'clase_referencia.src.html'); vigente = ac.motor_de(open(src, encoding='utf8').read())
    try: d = extraer(ruta); datos, inf = convertir(d, ruta)
    except Exception as e: return 'rechazada', 'no se pudo leer: ' + str(e)[:140], {}
    vieja = open(ruta, encoding='utf8', errors='replace').read()
    tmp = os.path.join(os.path.dirname(ruta), '.importando_' + os.path.basename(ruta))
    try:
        ok, det = ac.reconstruir(src, ruta, datos, tmp)
        if not ok: return 'rechazada', 'no se pudo construir: ' + det[0][:160], inf
        nuevo, conservadas = ac.injertar(vieja, open(tmp, encoding='utf8').read()); open(tmp, 'w', encoding='utf8').write(nuevo)
        n = ac.datos_de(nuevo)
        if {c for _, c, _ in ac.externos(vieja)} - {c for _, c, _ in ac.externos(nuevo)}: return 'rechazada', 'se perdería una pieza del sitio', inf
        bien, motivo = ac.verificar(tmp, ruta, vigente)
        if not bien: return 'rechazada', motivo, inf
        inf['conservadas'] = conservadas; inf['slides'] = f"{len(SLn(vieja))}→{len(n['slides'])}" if False else f"{len(d['consts']['SL'])}→{len(n['slides'])}"
        if escribir or salida: open(salida or ruta, 'wb').write(open(tmp, 'rb').read())
        return 'convertida', '', inf
    finally:
        if os.path.exists(tmp): os.remove(tmp)

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; flag = lambda n: n in sys.argv; val = lambda n: sys.argv[sys.argv.index(n) + 1] if flag(n) else None
    for n in ('--salida', '--informe', '--datos'):
        if val(n) in args: args.remove(val(n))
    if not args: print(__doc__); return 2
    base = os.path.abspath(args[0]); archivos = [base] if os.path.isfile(base) else sorted(glob.glob(os.path.join(base, '**', 'semana*.html'), recursive=True))
    archivos = [f for f in archivos if ac.datos_de(open(f, encoding='utf8', errors='replace').read()) is None and re.match(r'semana\d+_', os.path.basename(f))]
    for resto in glob.glob(os.path.join(base if os.path.isdir(base) else os.path.dirname(base), '**', '.importando_*.html'), recursive=True): os.remove(resto)
    filas, hay = [], False
    for f in archivos:
        if flag('--datos'): d = extraer(f); datos, inf = convertir(d, f); json.dump(datos, open(val('--datos'), 'w', encoding='utf8'), ensure_ascii=False, indent=1); print('datos →', val('--datos')); return 0
        est, det, inf = importar(f, escribir=flag('--escribir'), salida=val('--salida')); hay |= est == 'rechazada'
        filas.append((os.path.relpath(f, base if os.path.isdir(base) else os.path.dirname(base)), est, det, inf))
        c = inf.get('convertidas', {}); print(('✔ ' if est == 'convertida' else '✗ ') + filas[-1][0] + (f" — slides {inf.get('slides')}, " + ', '.join(f'{k}×{v}' for k, v in c.items()) if est == 'convertida' else ' — ' + det))
        for k in ('omitidas', 'avisos'):
            for x in inf.get(k, []): print(f'    {"⚠" if k == "avisos" else "∅"} {x}')
    if not archivos: print('No hay clases del formato antiguo en ' + base)
    if val('--informe'):
        L = ['# Importación de clases antiguas', '', '| Clase | Resultado | Detalle |', '|---|---|---|']
        for rel, est, det, inf in filas: L.append(f"| `{rel}` | {'✔ convertida' if est == 'convertida' else '✗ rechazada'} | {det or ('slides ' + str(inf.get('slides')) + '; ' + ', '.join(f'{k}×{v}' for k, v in inf.get('convertidas', {}).items()))} |")
        open(val('--informe'), 'w', encoding='utf8').write('\n'.join(L) + '\n')
    return 1 if hay else 0

if __name__ == '__main__': sys.exit(main())
