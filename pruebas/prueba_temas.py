# Los 4 temas por bioma (hielo, tormenta, noche, selva): el constructor incrusta su fondo, el auditor los acepta y los demás temas siguen igual.
import json, os, re, subprocess, sys, tempfile
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); fallos = 0
def ok(c, m):
    global fallos; print(('  ✅ ' if c else '  ✗ ') + m); fallos += 0 if c else 1
base = open(os.path.join(R, 'plantilla/ejemplos/mat4_decimales.html'), encoding='utf8').read()
m = re.search(r'<script type="application/json" id="datos-clase">(.*?)</script>', base, re.S); datos = json.loads(m.group(1))
for tema in ['hielo', 'tormenta', 'noche', 'selva', 'volcan']:
    d = json.loads(json.dumps(datos)); d['meta']['tema'] = tema
    with tempfile.TemporaryDirectory() as t:
        pd, ph = os.path.join(t, 'd.json'), os.path.join(t, 'c.html'); json.dump(d, open(pd, 'w', encoding='utf8'), ensure_ascii=False)
        r = subprocess.run([sys.executable, os.path.join(R, 'tools/construir_clase.py'), os.path.join(R, 'plantilla/clase_referencia.src.html'), '-o', ph, '--datos', pd], capture_output=True, text=True)
        h = open(ph, encoding='utf8').read() if os.path.exists(ph) else ''
        ok(r.returncode == 0 and "const V37_FONDO = 'data:image/" in h, 'tema «%s»: la clase se construye con su fondo del juego incrustado (%.2f MB)' % (tema, len(h) / 1e6))
        a = subprocess.run([sys.executable, os.path.join(R, 'tools/auditar_clase.py'), ph], capture_output=True, text=True)
        ok('meta.tema debe ser' not in a.stdout and 'ERROR' not in a.stdout.upper().replace('0 ERRORES', ''), 'tema «%s»: el auditor lo acepta' % tema)
        ok(tema in h and re.search(tema + r":\s*\{ fondo: '#", h) is not None, 'tema «%s»: tiene paleta de color y partículas de ambiente' % tema)
d = json.loads(json.dumps(datos)); d['meta']['tema'] = 'plutonio'
with tempfile.TemporaryDirectory() as t:
    pd, ph = os.path.join(t, 'd.json'), os.path.join(t, 'c.html'); json.dump(d, open(pd, 'w', encoding='utf8'), ensure_ascii=False)
    subprocess.run([sys.executable, os.path.join(R, 'tools/construir_clase.py'), os.path.join(R, 'plantilla/clase_referencia.src.html'), '-o', ph, '--datos', pd], capture_output=True, text=True)
    a = subprocess.run([sys.executable, os.path.join(R, 'tools/auditar_clase.py'), ph], capture_output=True, text=True)
    ok('meta.tema debe ser' in a.stdout, 'un tema inventado («plutonio») lo rechaza el auditor')
print('\nTODO EN ORDEN' if not fallos else '\nHAY FALLAS'); sys.exit(1 if fallos else 0)
