#!/usr/bin/env python3
"""
actualizar_clases.py — pone las clases ya hechas al día con el motor/prompt vigente, SIN cambiar la lección de la semana.

Uso:
  python3 tools/actualizar_clases.py                       → ejemplos del repo (plantilla/ejemplos y clase_referencia.html)
  python3 tools/actualizar_clases.py CARPETA               → todas las clases *.html de CARPETA (recursivo)
  opciones:  --revisar          solo informa; no cambia nada (salida 1 si hay desactualizadas)
             --mejoras          además aplica las mejoras automáticas opcionales (tools/migraciones.py: p. ej. tema visual si falta)
             --informe ARCHIVO  escribe una tabla Markdown con el estado de cada clase (para el repo de clases)
             --sin-verificar    NO corre auditor + prueba de humo antes de reemplazar (no recomendado)
             --clave-docente F  clave del panel docente (clases con perfil Aula); por defecto CARPETA/herramientas/clave_docente.txt
             --recursos-dir D   carpeta recursos/ del sitio (versiona por contenido los scripts compartidos); por defecto CARPETA/recursos

Cómo protege cada clase (si algo falla, la clase original queda INTACTA y se informa el motivo):
  1. Reconstruye con el motor vigente a un archivo temporal usando los MISMOS datos (--datos); el <title> publicado se conserva.
  2. Comprueba que `slides` y `claseId` sean idénticos (la lección y el avance guardado de los estudiantes no cambian);
     en `meta` solo pueden cambiar el sello promptVersion y lo que declaren las migraciones/mejoras.
  3. Conserva las piezas del sitio que la clase ya tenía (scripts del Aula, minijuegos, estilos): se reinyectan donde estaban.
  4. Corre el auditor (0 errores) y la prueba de humo con esas piezas cargadas (todas las slides se pintan, sin errores nuevos).
  5. Recién entonces reemplaza el archivo.
Estados: al día · actualizada · rechazada (con motivo) · formato antiguo (clase `semanaN_…` sin bloque de datos: hay que recrearla con el prompt vigente) · ajena (índices, portadas…).
Salida: 0 si todo bien · 1 si hay clases rechazadas (o desactualizadas con --revisar).
"""
import copy, glob, json, os, re, shutil, subprocess, sys, tempfile
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import migraciones

def motor_de(html): m = re.search(r"MOTOR_VERSION = '([0-9.]+)'", html); return m.group(1) if m else None
def datos_de(html):
    m = re.search(r'<script type="application/json" id="datos-clase">\s*(\{.*?\})\s*</script>', html, re.S)   # exige un objeto JSON: las clases antiguas solo nombran la etiqueta dentro de su código
    if not m: return None
    try: return json.loads(m.group(1).replace('<\\/', '</'))
    except ValueError: return None
RX_EXT = re.compile(r'<script\b[^>]*\bsrc="([^"]+)"[^>]*>\s*</script>|<link\b[^>]*\brel="stylesheet"[^>]*\bhref="([^"]+)"[^>]*>', re.I)
def clave(u): return u.split('?')[0].split('/')[-1]            # el archivo sin ruta ni ?v=… (la versión de caché la decide el repo de clases)
def externos(html):
    """Etiquetas externas (scripts y estilos del sitio: Aula, minijuegos…) con su zona: 'cabeza' (antes de los datos) o 'cola' (después del motor)."""
    corte = html.find('</head>'); corte = corte if corte >= 0 else html.find('id="datos-clase"'); return [(m.group(0), clave(m.group(1) or m.group(2)), 'cabeza' if m.start() < corte else 'cola') for m in RX_EXT.finditer(html)]
def injertar(viejo, nuevo):
    """Devuelve (html nuevo con las piezas del sitio que la reconstrucción habría perdido, lista de piezas conservadas)."""
    ya = {c for _, c, _ in externos(nuevo)}; falta = [(tag, c, z) for tag, c, z in externos(viejo) if c not in ya]
    cabeza = ''.join(tag + '\n' for tag, _, z in falta if z == 'cabeza'); cola = ''.join(tag + '\n' for tag, _, z in falta if z == 'cola')
    if cabeza:   # después de lo que el constructor ya puso en la cabeza (aula-sync.js debe seguir siendo lo primero); si no hay nada, al principio
        fin = nuevo.find('</head>'); previos = [m.end() for m in RX_EXT.finditer(nuevo) if fin < 0 or m.start() < fin]
        if previos: nuevo = nuevo[:previos[-1]] + '\n' + cabeza.rstrip('\n') + nuevo[previos[-1]:]
        else: nuevo = nuevo.replace('<head>', '<head>\n' + cabeza, 1)
    if cola: nuevo = nuevo.replace('</body>', cola + '</body>', 1) if '</body>' in nuevo else nuevo + cola
    return nuevo, [c for _, c, _ in falta]

def perfil_de(html, d):
    """Clases hechas con el constructor del repo de clases (mapa lateral, previa y pasos, jefe, cuadernos): se reconstruyen con el PERFIL AULA del motor único.
    Se reconocen por el estilo del Aula y el mapa lateral; el h1/sub/título de pestaña publicados se conservan. Devuelve la lista de cambios (vacía si no aplica)."""
    if 'aula-juego-v38.css' not in html or '#mapa-v38' not in html: return []
    m = d.setdefault('meta', {}); c = []
    if m.get('perfil') != 'aula-p4': m['perfil'] = 'aula-p4'; c.append('perfil Aula (aula-p4) detectado')
    m['aula'] = True
    av = re.search(r'aula-config\.js\?v=([\w]+)', html)
    if av and not m.get('aulaVersion'): m['aulaVersion'] = av.group(1)
    from html import unescape
    h = re.search(r'<div id="fx-intro"[^>]*>.*?<h1>(.*?)</h1><p>(.*?)</p>', html, re.S); t = re.search(r'<title>(.*?)</title>', html, re.S)
    if h and not m.get('h1'): m['h1'] = unescape(h.group(1)); m['sub'] = unescape(h.group(2))
    if t and not m.get('tituloPagina'): m['tituloPagina'] = unescape(t.group(1))
    return c

def tupla(v): return tuple(int(x) for x in v.split('.')) if v else None

def reconstruir(src, f, datos, salida, extra=()):
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf8') as t: json.dump(datos, t, ensure_ascii=False); pd = t.name
    try:
        r = subprocess.run([sys.executable, os.path.join(RAIZ, 'tools', 'construir_clase.py'), src, '-o', salida, '--datos', pd, '--estampar', '--titulo-de', f, *extra], capture_output=True, text=True, timeout=240)
        return r.returncode == 0 and os.path.exists(salida), (r.stdout + r.stderr).strip().splitlines()[-1:] or ['sin detalle']
    finally: os.remove(pd)

def humo(archivo, vigente=None):
    cmd = ['node', os.path.join(RAIZ, 'tools', 'prueba_humo.js'), archivo, '--externos', '--json'] + (['--motor', vigente] if vigente else [])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    try: return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError): return {'ok': False, 'mensaje': 'la prueba de humo no respondió', 'errores': []}

def verificar(salida, original, vigente):
    a = subprocess.run([sys.executable, os.path.join(RAIZ, 'tools', 'auditar_clase.py'), salida], capture_output=True, text=True, timeout=120)
    m = re.search(r'(\d+) errores', a.stdout)
    if not m or int(m.group(1)) > 0:
        malos = [l.strip() for l in a.stdout.splitlines() if re.match(r'\s*(✗|❌|ERROR)', l)] or [(a.stderr or a.stdout).strip().splitlines()[-1:] or ['sin salida']][0]
        return False, 'auditor: ' + str(malos[0])[:140]
    h = humo(salida, vigente)    # con los scripts del sitio (Aula, minijuegos) cargados desde el disco, junto a la clase
    if not h['ok']: return False, 'prueba de humo: ' + h['mensaje'][:140]
    if h['errores']:             # avisos de los scripts del sitio: solo cuentan los NUEVOS respecto a la clase original
        extra = set(h['errores']) - set(humo(original)['errores'])
        if extra: return False, 'los scripts del sitio fallan con el motor nuevo: ' + sorted(extra)[0][:120]
    return True, ''

def main():
    args = [x for x in sys.argv[1:] if not x.startswith('--')]; flag = lambda n: n in sys.argv
    informe = sys.argv[sys.argv.index('--informe') + 1] if flag('--informe') else None
    if informe and informe in args: args.remove(informe)
    for n in ('--clave-docente', '--recursos-dir'):
        if flag(n) and sys.argv[sys.argv.index(n) + 1] in args: args.remove(sys.argv[sys.argv.index(n) + 1])
    src = os.path.join(RAIZ, 'plantilla', 'clase_referencia.src.html'); vigente = motor_de(open(src, encoding='utf8').read())
    base = os.path.abspath(args[0]) if args else RAIZ
    clave = sys.argv[sys.argv.index('--clave-docente') + 1] if flag('--clave-docente') else os.path.join(base, 'herramientas', 'clave_docente.txt')   # la clave vive en el repo de clases, nunca en el creador
    recursos = sys.argv[sys.argv.index('--recursos-dir') + 1] if flag('--recursos-dir') else os.path.join(base, 'recursos')
    extra = (['--clave-docente', clave] if os.path.exists(clave) else []) + (['--recursos-dir', recursos] if os.path.isdir(recursos) else [])
    if args: archivos = sorted(glob.glob(os.path.join(base, '**', '*.html'), recursive=True))
    else: archivos = sorted(glob.glob(os.path.join(RAIZ, 'plantilla', 'ejemplos', '*.html'))) + [os.path.join(RAIZ, 'plantilla', 'clase_referencia.html')]
    for resto in glob.glob(os.path.join(base, '**', '.actualizando_*.html'), recursive=True): os.remove(resto)   # restos de una ejecución interrumpida
    filas, hay_rechazo, hay_viejas = [], False, False
    for f in archivos:
        rel = os.path.relpath(f, base if args else RAIZ); html = open(f, encoding='utf8', errors='replace').read(); d0 = datos_de(html)
        if d0 is None:
            if re.match(r'semana\d+_', os.path.basename(f)): filas.append((rel, 'anterior', '—', 'formato antiguo', 'sin bloque de datos: recrearla con el prompt vigente (no se puede actualizar sola)'))
            continue   # índices, portadas y demás páginas: no son clases del sistema
        v = motor_de(html); d1 = copy.deepcopy(d0); d1['meta']['promptVersion'] = vigente
        cambios = perfil_de(html, d1) + migraciones.aplicar(d1, tupla(v), flag('--mejoras'))
        al_dia = v == vigente and d0.get('meta', {}).get('promptVersion') == vigente and not cambios
        if al_dia: filas.append((rel, v, vigente, 'al día', '')); continue
        hay_viejas = True
        if flag('--revisar'): filas.append((rel, v or 'anterior', vigente, 'desactualizada', '; '.join(cambios))); continue
        salida = os.path.join(os.path.dirname(f), '.actualizando_' + os.path.basename(f))   # junto a la clase: así sus rutas relativas (../../recursos/…) funcionan en la verificación
        try:
            ok, det = reconstruir(src, f, d1, salida, extra)
            if not ok: filas.append((rel, v or 'anterior', v or '—', 'rechazada', 'no se pudo construir: ' + det[0][:140])); hay_rechazo = True; continue
            nuevo, conservadas = injertar(html, open(salida, encoding='utf8').read()); open(salida, 'w', encoding='utf8').write(nuevo)
            n = datos_de(nuevo)
            if n['slides'] != d0['slides'] or n['meta'].get('claseId') != d0['meta'].get('claseId'):
                filas.append((rel, v or 'anterior', v or '—', 'rechazada', 'la lección o el claseId habrían cambiado: no se toca')); hay_rechazo = True; continue
            if {c for _, c, _ in externos(html)} - {c for _, c, _ in externos(nuevo)}:
                filas.append((rel, v or 'anterior', v or '—', 'rechazada', 'se perdería una pieza del sitio (Aula, minijuegos…): no se toca')); hay_rechazo = True; continue
            if not flag('--sin-verificar'):
                bien, motivo = verificar(salida, f, vigente)
                if not bien: filas.append((rel, v or 'anterior', v or '—', 'rechazada', motivo)); hay_rechazo = True; continue
            shutil.copyfile(salida, f)
            filas.append((rel, v or 'anterior', vigente, 'actualizada', '; '.join(cambios + (['conserva: ' + ', '.join(conservadas)] if conservadas else []))))
        finally:
            if os.path.exists(salida): os.remove(salida)
    cnt = lambda e: sum(1 for x in filas if x[3] == e)
    print(f'Motor vigente: {vigente} · al día: {cnt("al día")} · actualizadas: {cnt("actualizada")} · desactualizadas: {cnt("desactualizada")} · rechazadas: {cnt("rechazada")} · formato antiguo: {cnt("formato antiguo")}')
    icono = {'al día': '✅', 'actualizada': '↻', 'desactualizada': '⚠', 'rechazada': '✗', 'formato antiguo': '📜'}
    for rel, a, b, e, nota in filas:
        if e != 'al día': print(f'  {icono[e]} {e}: {rel}  (motor {a} → {b})' + (f' — {nota}' if nota else ''))
    if informe:
        L = [f'# Estado de las clases', '', f'Motor/prompt vigente: **{vigente}**. Generado por `tools/actualizar_clases.py`.', '',
             f'**{cnt("al día") + cnt("actualizada")}** al día · **{cnt("formato antiguo")}** en formato antiguo (hay que recrearlas) · **{cnt("rechazada")}** rechazadas', '', '| Clase | Motor | Estado | Nota |', '|---|---|---|---|']
        for rel, a, b, e, nota in filas: L.append(f'| `{rel}` | {a if a == b or b == "—" else a + " → " + b} | {icono[e]} {e} | {nota} |')
        open(informe, 'w', encoding='utf8').write('\n'.join(L) + '\n')
    return 1 if hay_rechazo or (flag('--revisar') and hay_viejas) else 0

if __name__ == '__main__': sys.exit(main())
