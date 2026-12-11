# Una sola versión en todo el repo: motor = prompt armado = ejemplos = package.json; y el constructor rechaza clases hechas con un prompt viejo.
import glob, json, os, re, subprocess, sys, tempfile
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); fallos = 0
def ok(c, m):
    global fallos; print(('  ✅ ' if c else '  ✗ ') + m); fallos += 0 if c else 1
def leer(*p): return open(os.path.join(R, *p), encoding='utf8').read()
mv = re.search(r"MOTOR_VERSION = '([0-9.]+)'", leer('plantilla', 'clase_referencia.src.html')).group(1)
arm = leer('prompt_armado.md')
ok(arm.startswith('# PROMPT MAESTRO DE CLASES · versión ' + mv), f'prompt_armado.md abre con «versión {mv}» (igual que el motor)')
ok(f'LECTURA: versión {mv}' in arm and f'`meta.promptVersion` = `{mv}`' in arm, 'el prompt pide el bloque LECTURA con la versión y el sello meta.promptVersion exacto')
ok(json.load(open(os.path.join(R, 'package.json')))['version'] == mv + '.0', f'package.json está en {mv}.0')
ok(f'versión **{mv}**' in leer('README.md') and f'«versión {mv}»' in leer('GUIA_DOCENTE.md'), f'README y la guía docente nombran la versión {mv}')
malos = [os.path.basename(f) for f in glob.glob(os.path.join(R, 'plantilla', 'ejemplos', '*.datos.json')) if json.load(open(f, encoding='utf8'))['meta'].get('promptVersion') != mv]
ok(not malos, 'los ejemplos de datos llevan el sello de la versión vigente' + (f' (desfasados: {malos})' if malos else ''))
ok(not [f for f in os.listdir(R) if re.match(r'(Prompt_Maestro|MIGRACION)', f)], 'no quedan prompts ni migraciones viejas en la raíz')
d = json.load(open(os.path.join(R, 'plantilla', 'ejemplos', 'mat4_decimales.datos.json'), encoding='utf8'))
def construir(meta_extra):
    x = json.loads(json.dumps(d)); x['meta'].pop('promptVersion', None); x['meta'].update(meta_extra)
    with tempfile.TemporaryDirectory() as t:
        pd, ph = os.path.join(t, 'd.json'), os.path.join(t, 'c.html'); json.dump(x, open(pd, 'w', encoding='utf8'), ensure_ascii=False)
        r = subprocess.run([sys.executable, os.path.join(R, 'tools', 'construir_clase.py'), os.path.join(R, 'plantilla', 'clase_referencia.src.html'), '-o', ph, '--datos', pd], capture_output=True, text=True)
        return r, (open(ph, encoding='utf8').read() if os.path.exists(ph) else '')
r, _ = construir({}); ok(r.returncode == 3 and 'SELLO DE VERSIÓN' in r.stdout and 'falta' in r.stdout, 'sin meta.promptVersion el constructor se niega (prompt viejo) y explica qué hacer')
r, _ = construir({'promptVersion': '21.0'}); ok(r.returncode == 3 and '«21.0»' in r.stdout, 'con una versión vieja (21.0) el constructor se niega')
r, h = construir({'promptVersion': mv}); ok(r.returncode == 0 and f'content="Prompt Maestro de Clases {mv}"' in h, f'con el sello {mv} construye y marca la clase (<meta generator>)')
print('\nTODO EN ORDEN' if not fallos else '\nHAY FALLAS'); sys.exit(1 if fallos else 0)
