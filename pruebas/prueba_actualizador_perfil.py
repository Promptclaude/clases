# El actualizador reconoce las clases hechas con el constructor del repo de clases (perfil Aula) y las pasa al motor único conservando bienvenida y título de pestaña.
import json, os, re, subprocess, sys, tempfile
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); fallos = 0
def ok(c, m):
    global fallos; print(('  ✅ ' if c else '  ✗ ') + m); fallos += 0 if c else 1
RX = r'(<script type="application/json" id="datos-clase">\s*)(\{.*?\})(\s*</script>)'
datos = lambda h: json.loads(re.search(RX, h, re.S).group(2).replace('<\\/', '</'))
def con(h, d): js = json.dumps(d, ensure_ascii=False, indent=1).replace('</', '<\\/'); return re.sub(RX, lambda m: m.group(1) + js + m.group(3), h, count=1, flags=re.S)
mv = re.search(r"MOTOR_VERSION = '([0-9.]+)'", open(os.path.join(R, 'plantilla', 'clase_referencia.src.html'), encoding='utf8').read()).group(1)
with tempfile.TemporaryDirectory() as T:
    d = json.load(open(os.path.join(R, 'plantilla', 'ejemplos', 'mat4_decimales.datos.json'), encoding='utf8')); d['meta'].update(perfil='aula-p4', semana=9, claseId='semana9_mat4_p1', aulaVersion='5', h1='Misión: decimales de la feria', sub='Aritmética 4° · Semana 9', tituloPagina='Semana 9 · Decimales · Aritmética 4° · Período 1')
    os.makedirs(f'{T}/herramientas'); os.makedirs(f'{T}/periodo-1/aritmetica-4'); open(f'{T}/herramientas/clave_docente.txt', 'w').write('424242\n'); json.dump(d, open(f'{T}/d.json', 'w', encoding='utf8'), ensure_ascii=False)
    b = subprocess.run([sys.executable, os.path.join(R, 'tools', 'construir_clase.py'), os.path.join(R, 'plantilla', 'clase_referencia.src.html'), '-o', f'{T}/p.html', '--datos', f'{T}/d.json', '--estampar', '--clave-docente', f'{T}/herramientas/clave_docente.txt'], capture_output=True, text=True)
    h = open(f'{T}/p.html', encoding='utf8').read(); dd = datos(h)
    for k in ('perfil', 'h1', 'sub', 'tituloPagina', 'promptVersion'): dd['meta'].pop(k, None)   # como las deja el constructor del repo de clases: sin marcar
    viejo = con(h, dd).replace("MOTOR_VERSION = '" + mv + "'", "MOTOR_VERSION = '41.0'"); ruta = f'{T}/periodo-1/aritmetica-4/semana9_mat4_p1.html'; open(ruta, 'w', encoding='utf8').write(viejo)
    ok(b.returncode == 0 and 'aula-juego-v38.css' in viejo and '#mapa-v38' in viejo, 'preparación: clase del constructor del repo de clases (con mapa lateral y estilo del Aula)')
    r = subprocess.run([sys.executable, os.path.join(R, 'tools', 'actualizar_clases.py'), T, '--revisar'], capture_output=True, text=True); ok(r.returncode == 1 and 'perfil Aula' in r.stdout, '--revisar la marca como desactualizada y dice que es del perfil Aula')
    os.rename(f'{T}/herramientas/clave_docente.txt', f'{T}/clave.bak'); r = subprocess.run([sys.executable, os.path.join(R, 'tools', 'actualizar_clases.py'), T], capture_output=True, text=True)
    ok(r.returncode == 1 and 'rechazada' in r.stdout and open(ruta, encoding='utf8').read() == viejo, 'sin la clave del panel docente se RECHAZA y la clase queda intacta')
    os.rename(f'{T}/clave.bak', f'{T}/herramientas/clave_docente.txt'); r = subprocess.run([sys.executable, os.path.join(R, 'tools', 'actualizar_clases.py'), T], capture_output=True, text=True, timeout=250)
    n = open(ruta, encoding='utf8').read(); dn = datos(n)
    ok(r.returncode == 0 and 'actualizada' in r.stdout and ("MOTOR_VERSION = '" + mv + "'") in n, 'con la clave se actualiza al motor vigente: ' + (r.stdout.strip().splitlines() or ['?'])[-1][-260:])
    ok(dn['meta'].get('perfil') == 'aula-p4' and dn['slides'] == dd['slides'] and dn['meta']['claseId'] == 'semana9_mat4_p1', 'queda marcada como perfil Aula y la lección y el claseId no cambian')
    ok('<h1>Misión: decimales de la feria</h1>' in n and '<title>Semana 9 · Decimales · Aritmética 4° · Período 1</title>' in n, 'se conservan la bienvenida y el título de pestaña publicados')
    ok('424242' in n and '#mapa-v38' in n and n.index('aula-sync.js') < n.index('aula-juego-v38.css'), 'conserva el panel docente (clave), el mapa lateral y el Aula con sync primero')
print('\nTODO EN ORDEN' if not fallos else '\nHAY FALLAS'); sys.exit(1 if fallos else 0)
