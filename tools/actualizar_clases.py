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

Cómo protege cada clase (si algo falla, la clase original queda INTACTA y se informa el motivo):
  1. Reconstruye con el motor vigente a un archivo temporal usando los MISMOS datos (--datos); el <title> publicado se conserva.
  2. Comprueba que `slides` y `claseId` sean idénticos (la lección y el avance guardado de los estudiantes no cambian);
     en `meta` solo pueden cambiar el sello promptVersion y lo que declaren las migraciones/mejoras.
  3. Corre el auditor (0 errores) y la prueba de humo (todas las slides se pintan sin errores de JavaScript).
  4. Recién entonces reemplaza el archivo.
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
def tupla(v): return tuple(int(x) for x in v.split('.')) if v else None

def reconstruir(src, f, datos, salida):
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf8') as t: json.dump(datos, t, ensure_ascii=False); pd = t.name
    try:
        r = subprocess.run([sys.executable, os.path.join(RAIZ, 'tools', 'construir_clase.py'), src, '-o', salida, '--datos', pd, '--estampar', '--titulo-de', f], capture_output=True, text=True, timeout=240)
        return r.returncode == 0 and os.path.exists(salida), (r.stdout + r.stderr).strip().splitlines()[-1:] or ['sin detalle']
    finally: os.remove(pd)

def verificar(salida, vigente):
    a = subprocess.run([sys.executable, os.path.join(RAIZ, 'tools', 'auditar_clase.py'), salida], capture_output=True, text=True, timeout=120)
    m = re.search(r'(\d+) errores', a.stdout)
    if not m or int(m.group(1)) > 0:
        malos = [l.strip() for l in a.stdout.splitlines() if re.match(r'\s*(✗|❌|ERROR)', l)] or [a.stdout.strip().splitlines()[-1] if a.stdout.strip() else 'sin salida']
        return False, 'auditor: ' + malos[0][:140]
    h = subprocess.run(['node', os.path.join(RAIZ, 'tools', 'prueba_humo.js'), salida, '--motor', vigente], capture_output=True, text=True, timeout=120)
    if h.returncode: return False, 'prueba de humo: ' + (h.stdout.strip().splitlines() or ['falló'])[-1][:140]
    return True, ''

def main():
    args = [x for x in sys.argv[1:] if not x.startswith('--')]; flag = lambda n: n in sys.argv
    informe = sys.argv[sys.argv.index('--informe') + 1] if flag('--informe') else None
    if informe and informe in args: args.remove(informe)
    src = os.path.join(RAIZ, 'plantilla', 'clase_referencia.src.html'); vigente = motor_de(open(src, encoding='utf8').read())
    base = os.path.abspath(args[0]) if args else RAIZ
    if args: archivos = sorted(glob.glob(os.path.join(base, '**', '*.html'), recursive=True))
    else: archivos = sorted(glob.glob(os.path.join(RAIZ, 'plantilla', 'ejemplos', '*.html'))) + [os.path.join(RAIZ, 'plantilla', 'clase_referencia.html')]
    filas, hay_rechazo, hay_viejas = [], False, False
    for f in archivos:
        rel = os.path.relpath(f, base if args else RAIZ); html = open(f, encoding='utf8', errors='replace').read(); d0 = datos_de(html)
        if d0 is None:
            if re.match(r'semana\d+_', os.path.basename(f)): filas.append((rel, 'anterior', '—', 'formato antiguo', 'sin bloque de datos: recrearla con el prompt vigente (no se puede actualizar sola)'))
            continue   # índices, portadas y demás páginas: no son clases del sistema
        v = motor_de(html); d1 = copy.deepcopy(d0); d1['meta']['promptVersion'] = vigente
        cambios = migraciones.aplicar(d1, tupla(v), flag('--mejoras'))
        al_dia = v == vigente and d0.get('meta', {}).get('promptVersion') == vigente and not cambios
        if al_dia: filas.append((rel, v, vigente, 'al día', '')); continue
        hay_viejas = True
        if flag('--revisar'): filas.append((rel, v or 'anterior', vigente, 'desactualizada', '; '.join(cambios))); continue
        with tempfile.TemporaryDirectory() as tmp:
            salida = os.path.join(tmp, 'clase.html'); ok, det = reconstruir(src, f, d1, salida)
            if not ok: filas.append((rel, v or 'anterior', v or '—', 'rechazada', 'no se pudo construir: ' + det[0][:140])); hay_rechazo = True; continue
            n = datos_de(open(salida, encoding='utf8').read())
            if n['slides'] != d0['slides'] or n['meta'].get('claseId') != d0['meta'].get('claseId'):
                filas.append((rel, v or 'anterior', v or '—', 'rechazada', 'la lección o el claseId habrían cambiado: no se toca')); hay_rechazo = True; continue
            if not flag('--sin-verificar'):
                bien, motivo = verificar(salida, vigente)
                if not bien: filas.append((rel, v or 'anterior', v or '—', 'rechazada', motivo)); hay_rechazo = True; continue
            shutil.copyfile(salida, f); filas.append((rel, v or 'anterior', vigente, 'actualizada', '; '.join(cambios)))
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
