# El actualizador de clases: pone al día sin tocar la lección, conserva el título publicado y deja intacta cualquier clase que no pase las verificaciones.
import json, os, re, shutil, subprocess, sys, tempfile
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); fallos = 0
def ok(c, m):
    global fallos; print(('  ✅ ' if c else '  ✗ ') + m); fallos += 0 if c else 1
BASE = open(os.path.join(R, 'plantilla', 'ejemplos', 'mat4_decimales.html'), encoding='utf8').read()
RX = r'(<script type="application/json" id="datos-clase">\s*)(\{.*?\})(\s*</script>)'
def datos(h): return json.loads(re.search(RX, h, re.S).group(2).replace('<\\/', '</'))
def con_datos(h, d): js = json.dumps(d, ensure_ascii=False, indent=1).replace('</', '<\\/'); return re.sub(RX, lambda m: m.group(1) + js + m.group(3), h, count=1, flags=re.S)
def viejo(h, quitar=()):
    d = datos(h); d['meta'].pop('promptVersion', None)
    for k in quitar: d['meta'].pop(k, None)
    return con_datos(h, d).replace("MOTOR_VERSION = '43.0'", "MOTOR_VERSION = '41.0'")
def correr(carpeta, *extra): r = subprocess.run([sys.executable, os.path.join(R, 'tools', 'actualizar_clases.py'), carpeta, *extra], capture_output=True, text=True, timeout=280); return r.returncode, r.stdout
def esc(p, t): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(t)
mv = re.search(r"MOTOR_VERSION = '([0-9.]+)'", open(os.path.join(R, 'plantilla', 'clase_referencia.src.html'), encoding='utf8').read()).group(1)
BASE = BASE.replace("MOTOR_VERSION = '" + mv + "'", "MOTOR_VERSION = '43.0'") if mv != '43.0' else BASE
d0 = datos(BASE); sem = d0['meta']['semana']

with tempfile.TemporaryDirectory() as T:
    # A) clase vieja con título publicado a mano  B) clase al día  C) clase que no pasa el auditor  D) formato antiguo  E) índice
    titulo = f"Semana {sem} · Decimales · {d0['meta']['materia']} {d0['meta']['grado']}° · Período 1"
    A = re.sub(r'<title>.*?</title>', '<title>' + titulo + '</title>', viejo(BASE), count=1, flags=re.S)
    esc(f'{T}/p1/a.html', A); esc(f'{T}/p1/b.html', BASE.replace("MOTOR_VERSION = '43.0'", "MOTOR_VERSION = '" + mv + "'") if mv != '43.0' else BASE)
    C = viejo(BASE); dc = datos(C); dc['meta'].pop('dba', None); esc(f'{T}/p1/c.html', con_datos(C, dc))
    esc(f'{T}/p1/semana3_antigua.html', '<html><script>const x = "id=\\"datos-clase\\"";</script>clase hecha con un prompt viejo</html>'); esc(f'{T}/p1/index_x.html', '<html>portada</html>')
    antes = {n: open(f'{T}/p1/{n}.html', encoding='utf8').read() for n in ('b', 'c', 'semana3_antigua', 'index_x')}
    code, out = correr(T, '--revisar'); ok(code == 1 and 'desactualizada' in out and 'a.html' in out, '--revisar informa las clases viejas y sale con 1 sin cambiar nada')
    ok(open(f'{T}/p1/a.html', encoding='utf8').read() == A, '--revisar no toca ningún archivo')
    code, out = correr(T, '--informe', f'{T}/ESTADO.md')
    a = open(f'{T}/p1/a.html', encoding='utf8').read()
    ok("MOTOR_VERSION = '43.0'" in a and datos(a)['meta']['promptVersion'] == '43.0', 'la clase vieja queda con el motor vigente y el sello')
    ok(datos(a)['slides'] == d0['slides'] and datos(a)['meta']['claseId'] == d0['meta']['claseId'], 'la lección (slides) y el claseId quedan IDÉNTICOS: no se pierde el avance de los estudiantes')
    ok(('<title>' + titulo + '</title>') in a, 'el título de pestaña publicado a mano se conserva')
    ok(open(f'{T}/p1/c.html', encoding='utf8').read() == antes['c'] and 'rechazada' in out and 'dba' in out.lower(), 'la clase que no pasa el auditor se RECHAZA y queda intacta (motivo: ' + ([l for l in out.splitlines() if 'c.html' in l] or ['?'])[0].split('—')[-1].strip()[:60] + ')')
    ok(code == 1, 'con una rechazada la salida es 1 (CI en rojo para avisar)')
    ok(open(f'{T}/p1/b.html', encoding='utf8').read() == antes['b'] and open(f'{T}/p1/semana3_antigua.html', encoding='utf8').read() == antes['semana3_antigua'] and open(f'{T}/p1/index_x.html', encoding='utf8').read() == antes['index_x'], 'la clase al día, la de formato antiguo y el índice no se tocan')
    ok('formato antiguo' in out and 'semana3_antigua' in out and 'index_x' not in out, 'una clase sin datos se marca «formato antiguo» (hay que recrearla) y los índices se ignoran')
    est = open(f'{T}/ESTADO.md', encoding='utf8').read(); ok('| `p1/a.html` |' in est and 'actualizada' in est and 'rechazada' in est and 'formato antiguo' in est, '--informe escribe la tabla de estado de todas las clases')
    # E2) piezas del sitio (Aula, minijuegos, estilo): la reconstrucción no las puede perder
    shutil.rmtree(f'{T}/p1'); os.makedirs(f'{T}/recursos/js', exist_ok=True)
    for n in ('aula-sync', 'aula-config', 'aula-minijuego'): esc(f'{T}/recursos/js/{n}.js', 'window.__' + n.replace('-', '_') + ' = 1;')
    H = viejo(BASE).replace('<head>', '<head>\n<script src="../recursos/js/aula-sync.js"></script>\n<script src="../recursos/js/aula-config.js?v=1"></script>', 1)
    H = H.replace('</body>', '<script src="../recursos/js/aula-minijuego.js?v=2"></script>\n<link rel="stylesheet" href="../recursos/css/x.css">\n</body>', 1); esc(f'{T}/p1/h.html', H)
    code, out = correr(T); h = open(f'{T}/p1/h.html', encoding='utf8').read()
    ok(code == 0 and 'actualizada' in out and 'conserva: aula-sync.js, aula-config.js, aula-minijuego.js, x.css' in out, 'la reconstrucción conserva las piezas del sitio (Aula, minijuegos, estilo): ' + ([l for l in out.splitlines() if 'h.html' in l] or ['?'])[0].split('—')[-1].strip()[:80])
    ok(h.index('aula-sync.js') < h.index('aula-config.js?v=1') < h.index('id="datos-clase"') < h.index('aula-minijuego.js?v=2'), 'quedan en su sitio y orden: Aula en la cabeza (sync primero), minijuegos después del motor, con su ?v= original')
    ok(datos(h)['slides'] == d0['slides'] and "MOTOR_VERSION = '43.0'" in h, 'y aun así la lección no cambia y el motor es el vigente')
    esc(f'{T}/recursos/js/aula-minijuego.js', 'if (window.CLASE_API && window.CLASE_API.MOTOR_VERSION === "43.0") throw new Error("el minijuego no es compatible con el motor 43");'); esc(f'{T}/p1/k.html', H.replace('?v=2', '?v=3'))
    code, out = correr(T); ok(open(f'{T}/p1/k.html', encoding='utf8').read() == H.replace('?v=2', '?v=3') and 'rechazada' in out and 'minijuego no es compatible' in out, 'si un script del sitio falla con el motor nuevo, la clase se RECHAZA y queda intacta (motivo: ' + ([l for l in out.splitlines() if 'k.html' in l] or ['?'])[0].split('—')[-1].strip()[:70] + ')')
    # F) mejora automática: tema que falta
    shutil.rmtree(f'{T}/p1'); esc(f'{T}/q/f.html', viejo(BASE, quitar=('tema',)))
    code, out = correr(T, '--mejoras'); f = open(f'{T}/q/f.html', encoding='utf8').read()
    ok(code == 0 and datos(f)['meta'].get('tema') in ('espacio', 'oceano', 'bosque', 'volcan', 'dulce', 'desierto', 'hielo', 'tormenta', 'noche') and datos(f)['slides'] == d0['slides'], '--mejoras añade el tema visual que faltaba sin tocar la lección')
    esc(f'{T}/q/g.html', viejo(BASE, quitar=('tema',))); code, out = correr(T)
    ok(datos(open(f'{T}/q/g.html', encoding='utf8').read())['meta'].get('tema') is None, 'sin --mejoras no se agrega nada opcional')
print('\nTODO EN ORDEN' if not fallos else '\nHAY FALLAS'); sys.exit(1 if fallos else 0)
