#!/usr/bin/env python3
"""
actualizar_clases.py — pasa las clases hechas con un motor anterior al motor vigente (y les estampa la versión).

Uso:
  python3 tools/actualizar_clases.py                    → revisa y reconstruye plantilla/ejemplos y plantilla/clase_referencia.html
  python3 tools/actualizar_clases.py CARPETA            → revisa y reconstruye todas las clases *.html de CARPETA (recursivo)
  python3 tools/actualizar_clases.py CARPETA --revisar  → solo informa cuáles están viejas; no cambia nada (código de salida 1 si hay viejas)

Una clase se reconoce por su bloque de datos; se reconstruye con tools/construir_clase.py --datos-de (sus datos no cambian).
Antes de reconstruir comprueba que la clase siga cabiendo en el límite de peso; si algo falla deja la clase original intacta.
"""
import glob, os, re, shutil, subprocess, sys, tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def version_motor(html): m = re.search(r"MOTOR_VERSION = '([0-9.]+)'", html); return m.group(1) if m else None

def main():
    args = [x for x in sys.argv[1:] if not x.startswith('--')]; solo_revisar = '--revisar' in sys.argv
    src = os.path.join(RAIZ, 'plantilla', 'clase_referencia.src.html'); vigente = version_motor(open(src, encoding='utf8').read())
    if args: archivos = sorted(glob.glob(os.path.join(args[0], '**', '*.html'), recursive=True))
    else: archivos = sorted(glob.glob(os.path.join(RAIZ, 'plantilla', 'ejemplos', '*.html'))) + [os.path.join(RAIZ, 'plantilla', 'clase_referencia.html')]
    viejas, hechas, falladas, ajenas = [], [], [], 0
    for f in archivos:
        h = open(f, encoding='utf8', errors='replace').read()
        if 'id="datos-clase"' not in h: ajenas += 1; continue      # no es una clase de este sistema
        v = version_motor(h)
        if v == vigente and re.search(r'"promptVersion":\s*"%s"' % re.escape(vigente), h): continue
        viejas.append((f, v or 'anterior a v23'))
        if solo_revisar: continue
        with tempfile.TemporaryDirectory() as tmp:
            salida = os.path.join(tmp, 'clase.html')
            r = subprocess.run([sys.executable, os.path.join(RAIZ, 'tools', 'construir_clase.py'), src, '-o', salida, '--datos-de', f], capture_output=True, text=True, timeout=240)
            if r.returncode == 0 and os.path.exists(salida): shutil.copyfile(salida, f); hechas.append(f)
            else: falladas.append((f, (r.stdout + r.stderr).strip().splitlines()[-1:] or ['sin detalle']))
    print(f'Motor vigente: {vigente} · clases revisadas: {len(archivos) - ajenas} · desactualizadas: {len(viejas)}' + (f' · ajenas ignoradas: {ajenas}' if ajenas else ''))
    for f, v in viejas: print(('  ⚠ ' if solo_revisar else '  ↻ ') + os.path.relpath(f, RAIZ) + f'  (motor {v})')
    for f in hechas: print('  ✔ actualizada: ' + os.path.relpath(f, RAIZ))
    for f, e in falladas: print('  ✗ NO se pudo: ' + os.path.relpath(f, RAIZ) + ' → ' + e[0])
    if solo_revisar: return 1 if viejas else 0
    if hechas: print('Ahora pasa la puerta de calidad a las clases que vayas a publicar: python3 tools/puerta_de_calidad.py clase.html')
    return 1 if falladas else 0

if __name__ == '__main__': sys.exit(main())
