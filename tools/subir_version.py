#!/usr/bin/env python3
"""
subir_version.py — sube la versión del motor y del prompt de una sola vez (para que nada quede desfasado).

Uso:  python3 tools/subir_version.py 44.0

Cambia, en un solo paso:
  · MOTOR_VERSION en plantilla/clase_referencia.src.html   (la ÚNICA fuente de verdad de la versión)
  · meta.promptVersion de los ejemplos plantilla/ejemplos/*.datos.json
  · version de package.json y package-lock.json (a.b.0) y la versión nombrada en README.md y GUIA_DOCENTE.md
  · módulo 44 y prompt_armado.md (se regeneran; el prompt sale con la versión nueva en la primera línea y en LECTURA)
Después: reconstruye las clases con  python3 tools/actualizar_clases.py  y corre  npm test.
"""
import glob, json, os, re, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def ruta(*p): return os.path.join(RAIZ, *p)

def main():
    if len(sys.argv) != 2 or not re.fullmatch(r'\d+\.\d+', sys.argv[1]): print(__doc__); return 2
    nueva = sys.argv[1]
    src = ruta('plantilla', 'clase_referencia.src.html'); t = open(src, encoding='utf8').read()
    vieja = re.search(r"MOTOR_VERSION = '([0-9.]+)'", t).group(1)
    if [int(x) for x in nueva.split('.')] <= [int(x) for x in vieja.split('.')]:
        print(f'✗ La versión nueva ({nueva}) debe ser mayor que la actual ({vieja}).'); return 1
    open(src, 'w', encoding='utf8').write(t.replace(f"MOTOR_VERSION = '{vieja}'", f"MOTOR_VERSION = '{nueva}'", 1))
    n = 0
    for f in sorted(glob.glob(ruta('plantilla', 'ejemplos', '*.datos.json'))):
        d = json.load(open(f, encoding='utf8')); d['meta']['promptVersion'] = nueva
        open(f, 'w', encoding='utf8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n'); n += 1
    for p in ('package.json', 'package-lock.json'):
        f = ruta(p)
        if os.path.exists(f):
            d = json.load(open(f, encoding='utf8')); d['version'] = nueva + '.0'
            if '' in d.get('packages', {}): d['packages']['']['version'] = nueva + '.0'
            open(f, 'w', encoding='utf8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    for doc in ('README.md', 'GUIA_DOCENTE.md'):   # los textos de ayuda nombran la versión vigente (el CHANGELOG conserva la historia)
        f = ruta(doc)
        if os.path.exists(f):   # leer ANTES de abrir para escribir (abrir con 'w' vacía el archivo)
            texto = open(f, encoding='utf8').read().replace(vieja, nueva)
            open(f, 'w', encoding='utf8').write(texto)
    for s in ('generar_referencia_datos.py', 'armar_prompt.py'):
        r = subprocess.run([sys.executable, ruta('tools', s)], capture_output=True, text=True)
        if r.returncode: print(r.stdout + r.stderr); return 1
    print(f'✔ Versión {vieja} → {nueva}: motor, {n} ejemplos, package.json y prompt_armado.md.')
    print('  Falta: python3 tools/actualizar_clases.py   (reconstruir las clases)  y  npm test.')
    return 0

if __name__ == '__main__': sys.exit(main())
