# Mejoras automáticas opcionales del actualizador (--mejoras): añaden el tema visual que falta sin tocar la lección. (Aparte de prueba_actualizador.py para que cada una quepa en un minuto razonable.)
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
    return con_datos(h, d).replace("MOTOR_VERSION = '" + mv + "'", "MOTOR_VERSION = '41.0'")
def correr(carpeta, *extra): r = subprocess.run([sys.executable, os.path.join(R, 'tools', 'actualizar_clases.py'), carpeta, *extra], capture_output=True, text=True, timeout=280); return r.returncode, r.stdout
def esc(p, t): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(t)
mv = re.search(r"MOTOR_VERSION = '([0-9.]+)'", open(os.path.join(R, 'plantilla', 'clase_referencia.src.html'), encoding='utf8').read()).group(1)
d0 = datos(BASE); sem = d0['meta']['semana']

with tempfile.TemporaryDirectory() as T:
    # F) mejora automática: tema que falta
    esc(f'{T}/q/f.html', viejo(BASE, quitar=('tema',)))
    code, out = correr(T, '--mejoras'); f = open(f'{T}/q/f.html', encoding='utf8').read()
    ok(code == 0 and datos(f)['meta'].get('tema') in ('espacio', 'oceano', 'bosque', 'volcan', 'dulce', 'desierto', 'hielo', 'tormenta', 'noche', 'selva') and datos(f)['slides'] == d0['slides'], '--mejoras añade el tema visual que faltaba sin tocar la lección')
    esc(f'{T}/q/g.html', viejo(BASE, quitar=('tema',))); code, out = correr(T)
    ok(datos(open(f'{T}/q/g.html', encoding='utf8').read())['meta'].get('tema') is None, 'sin --mejoras no se agrega nada opcional')
print('\nTODO EN ORDEN' if not fallos else '\nHAY FALLAS'); sys.exit(1 if fallos else 0)
