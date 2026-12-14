#!/usr/bin/env python3
"""
construir_clase.py — arma una clase a partir de la plantilla de referencia (motor probado) y sus datos.
  1) inyecta el motor v23/v25 (fuente única de las funciones críticas) en la plantilla
  2) (opcional) reemplaza el bloque <script id="datos-clase"> por el JSON de la clase nueva  (--datos datos.json)
  3) empaqueta los asset:// (mismo comportamiento que empaquetar_assets.py)
Uso:  python3 tools/construir_clase.py plantilla/clase_referencia.src.html -o clase.html [--datos datos.json | --datos-de clase_vieja.html] [--motor-dir plantilla/motor]
"""
import argparse, json, os, re, subprocess, sys
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('plantilla'); ap.add_argument('-o', '--salida', required=True)
    ap.add_argument('--datos'); ap.add_argument('--clave-docente', help='archivo con la clave del panel docente (clases con meta.perfil = aula-p4); NO se guarda en este repo'); ap.add_argument('--recursos-dir', help='carpeta recursos/ del repo de clases (para versionar por contenido los scripts compartidos del Aula)'); ap.add_argument('--estampar', action='store_true', help='estampa meta.promptVersion con la versión vigente (lo usa actualizar_clases.py al migrar clases ya hechas)'); ap.add_argument('--titulo-de', help='conserva el <title> de esta clase ya publicada (por defecto, la de --datos-de)'); ap.add_argument('--datos-de', help='clase ya construida de la que se toman los datos (para pasarla al motor nuevo)'); ap.add_argument('--motor-dir', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'plantilla', 'motor'))
    ap.add_argument('--assets', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'banco-imagenes')); ap.add_argument('--presupuesto-mb', default='2.5')
    a = ap.parse_args()
    t = open(a.plantilla, encoding='utf8').read()
    for marca, f in (('/*@@V23@@*/', 'v23_snippets.js'), ('/*@@FX@@*/', 'juego_fx_snippets.js'), ('/*@@V27@@*/', 'v27_actividades_snippets.js'), ('/*@@V28@@*/', 'v28_juegos_snippets.js'), ('/*@@V29@@*/', 'v29_mapa_y_celebracion_snippets.js'), ('/*@@V31@@*/', 'v31_detective_snippets.js'), ('/*@@V32@@*/', 'v32_tabla_snippets.js'), ('/*@@V33@@*/', 'v33_editor_snippets.js'), ('/*@@V34@@*/', 'v34_aula_snippets.js'), ('/*@@V35@@*/', 'v35_incentivos_snippets.js'), ('/*@@V36@@*/', 'v36_visual_snippets.js'), ('/*@@V37@@*/', 'v37_modo_juego_snippets.js'), ('/*@@V38@@*/', 'v38_aventura_snippets.js'), ('/*@@V39@@*/', 'v39_poderes_snippets.js'), ('/*@@V40@@*/', 'v40_mundo_vivo_snippets.js'), ('/*@@V41@@*/', 'v41_sin_conexion_hud_snippets.js'), ('/*@@V42@@*/', 'v42_gemas_snippets.js'), ('/*@@V43@@*/', 'v43_tesoros_fiesta_snippets.js'), ('/*@@V44@@*/', 'v44_info_rica_snippets.js'), ('/*@@V45@@*/', 'v45_botin_desvanece_snippets.js')):
        assert marca in t, 'falta la marca ' + marca
        t = t.replace(marca, open(os.path.join(a.motor_dir, f), encoding='utf8').read())
    if a.datos_de:
        m = re.search(r'<script type="application/json" id="datos-clase">(.*?)</script>', open(a.datos_de, encoding='utf8').read(), re.S); assert m, 'esa clase no tiene bloque datos-clase'
        a.datos = a.salida + '.datos.tmp.json'; open(a.datos, 'w', encoding='utf8').write(m.group(1).replace('<\\/', '</'))
    mv = re.search(r"MOTOR_VERSION = '([0-9.]+)'", t).group(1)   # versión del motor = versión del prompt
    if a.datos:
        d = json.load(open(a.datos, encoding='utf8'))
        if a.datos_de or a.estampar:   # migración: la hace esta herramienta con el motor nuevo, así que ella estampa la versión actual
            d.setdefault('meta', {})['promptVersion'] = mv
        elif d.get('meta', {}).get('promptVersion') != mv:
            vista = d.get('meta', {}).get('promptVersion', 'falta')
            print(f"✗ SELLO DE VERSIÓN: meta.promptVersion = «{vista}», pero el motor y el prompt vigentes son {mv}.\n"
                  f"  Esta clase se creó con un prompt anterior (o sin leerlo completo). No se construye.\n"
                  f"  Usa prompt_armado.md versión {mv}: https://raw.githubusercontent.com/Promptclaude/clases/main/prompt_armado.md\n"
                  f"  (Si solo quieres pasar una clase vieja al motor nuevo, usa --datos-de clase_vieja.html)"); sys.exit(3)
        js = json.dumps(d, ensure_ascii=False, indent=1).replace('</', '<\\/')
        t, n = re.subn(r'(<script type="application/json" id="datos-clase">).*?(</script>)', lambda m: m.group(1) + '\n' + js + '\n' + m.group(2), t, count=1, flags=re.S); assert n == 1
    # La bienvenida y el título de la pestaña SIEMPRE salen de meta (antes quedaba fijo el de la clase de referencia)
    from html import escape
    mm = re.search(r'<script type="application/json" id="datos-clase">(.*?)</script>', t, re.S); meta = json.loads(mm.group(1).replace('<\\/', '</'))['meta']
    sub = f"{meta['materia']} {meta['grado']}° · Semana {meta['semana']}"
    t = re.sub(r'<title>.*?</title>', lambda _: f"<title>{escape(meta['titulo'])} · {escape(sub)}</title>\n<meta name=\"generator\" content=\"Prompt Maestro de Clases {mv}\">", t, count=1, flags=re.S)
    t = re.sub(r'(<div id="fx-intro"[^>]*>.*?)<h1>.*?</h1><p>.*?</p>', lambda m: m.group(1) + f"<h1>{escape(meta['titulo'])}</h1><p>{escape(sub)}</p>", t, count=1, flags=re.S)
    # PERFIL AULA (meta.perfil = «aula-p4»): diseño de juego a pantalla completa, previa y pasos, autoguardado + menú + panel docente, nota gigante y reintento (portados del repo de clases)
    perfil = meta.get('perfil') == 'aula-p4'
    if perfil:
        if not a.clave_docente or not os.path.exists(a.clave_docente): print('✗ PERFIL AULA: falta --clave-docente ARCHIVO (la clave del panel docente no vive en este repo).'); sys.exit(4)
        meta['aula'] = True; pd = os.path.join(a.motor_dir, 'perfil_aula'); clave = open(a.clave_docente, encoding='utf8').read().strip()
        t = t.replace('/*@@PERFIL@@*/', '\n'.join(open(os.path.join(pd, f), encoding='utf8').read() for f in ('aula_diseno_snippets.js', 'aula_guardado_snippets.js', 'aula_nota_snippets.js')).replace('__CLAVE_DOC__', clave.replace("'", '')), 1)
    else: t = t.replace('/*@@PERFIL@@*/', '', 1)
    if meta.get('h1'): t = re.sub(r'(<div id="fx-intro"[^>]*>.*?)<h1>.*?</h1>', lambda m: m.group(1) + '<h1>' + escape(meta['h1']) + '</h1>', t, count=1, flags=re.S)
    if meta.get('sub'): t = re.sub(r'(<div id="fx-intro"[^>]*>.*?</h1>)<p>.*?</p>', lambda m: m.group(1) + '<p>' + escape(meta['sub']) + '</p>', t, count=1, flags=re.S)
    if meta.get('tituloPagina'): t = re.sub(r'<title>.*?</title>', lambda _: '<title>' + escape(meta['tituloPagina']) + '</title>', t, count=1, flags=re.S)
    tf = a.titulo_de or a.datos_de   # el <title> que alguien ajustó a mano en una clase ya publicada se conserva al actualizarla
    if tf:
        mt = re.search(r'<title>(.*?)</title>', open(tf, encoding='utf8').read(), re.S)
        if mt: t = re.sub(r'<title>.*?</title>', lambda _: '<title>' + mt.group(1) + '</title>', t, count=1, flags=re.S)
    # Conexión con el Aula: con meta.aula=true se cargan los scripts del servidor como PRIMERAS etiquetas del <head> (aula-sync.js debe ir primero)
    if meta.get('aula'):
        base = meta.get('aulaRecursos', '../../recursos/js/'); v = ('?v=' + str(meta['aulaVersion'])) if meta.get('aulaVersion') else ''
        tags = f'<script src="{base}aula-sync.js"></script>\n<script src="{base}aula-config.js{v}"></script>\n<script src="{base}aula-contexto.js{v}"></script>\n'
        if perfil: tags += f'<link rel="stylesheet" href="{base.replace("/js/", "/css/")}aula-juego-v38.css">\n'
        t = t.replace('<head>', '<head>\n' + tags, 1)
    if perfil:   # scripts compartidos del Aula al final del cuerpo; ?v= = huella del archivo (se actualiza solo cuando el archivo cambia)
        import hashlib
        base = meta.get('aulaRecursos', '../../recursos/js/'); cola = ''
        for n in meta.get('perfilCola', ['aula-minijuego-datos', 'aula-minijuego', 'aula-cuadernos-datos', 'aula-cuadernos', 'aula-jefe', 'aula-visual']):
            f = os.path.join(a.recursos_dir, 'js', n + '.js') if a.recursos_dir else ''
            v = ('?v=' + hashlib.sha1(open(f, 'rb').read()).hexdigest()[:8]) if f and os.path.exists(f) else ''
            cola += f'<script src="{base}{n}.js{v}"></script>\n'
        t = t.replace('</body>', cola + '</body>', 1)
    # Fondo ilustrado del tema (motor 37): solo se incrusta el de ESTA clase; sin meta.tema no hay fondo
    TEMAS_FONDO = ('espacio', 'oceano', 'bosque', 'volcan', 'dulce', 'desierto', 'hielo', 'tormenta', 'noche', 'selva')
    t = t.replace("'asset://fondo-tema'", ("'asset://fondo-" + meta['tema'] + "'") if meta.get('tema') in TEMAS_FONDO else "''")
    tmp = a.salida + '.tmp.html'; open(tmp, 'w', encoding='utf8').write(t)
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'empaquetar_assets.py'), tmp, '-o', a.salida, '--assets', a.assets, '--presupuesto-mb', a.presupuesto_mb], capture_output=True, text=True)
    os.remove(tmp)
    if a.datos_de and os.path.exists(a.datos): os.remove(a.datos)
    print(r.stdout.strip()); 
    if r.returncode: print(r.stderr.strip()); sys.exit(r.returncode)
if __name__ == '__main__': main()
