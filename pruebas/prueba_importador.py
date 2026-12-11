# El importador de clases antiguas: HTML → bloques seguros, datos nuevos fieles al contenido, y una clase construida que pasa auditor y humo.
import json, os, re, subprocess, sys, tempfile
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, os.path.join(R, 'tools'))
import importar_clase_antigua as imp, actualizar_clases as ac
fallos = 0
def ok(c, m):
    global fallos; print(('  ✅ ' if c else '  ✗ ') + m); fallos += 0 if c else 1

# 1) HTML antiguo → bloques
H = '''<div class="slide-title">🧭 Título que no se repite</div><div class="ttag bl">🧭 MAPA</div>
<div class="mc"><p>Texto con <strong style="color:red">negrita</strong><br>y salto.</p><ul><li>uno</li><li>dos <strong>2</strong></li></ul></div>
<table><thead><tr><th>A</th><th>B</th></tr></thead><tbody><tr><td>1</td><td>2</td></tr></tbody></table>
<details><summary>¿Ver más?</summary><p>Secreto</p></details>
<button onclick="x()">no debe aparecer</button><script>alert(1)</script><img src="https://malo.example/x.png"><p>Fin</p>'''
b, av, n = imp.html_a_bloques(H, '/tmp')
tipos = [x['t'] for x in b]
ok(tipos == ['tag', 'p', 'ul', 'tabla', 'detalle', 'p'], f'convierte tarjetas, listas, tablas y desplegables en bloques ({tipos})')
ok(b[1]['x'] == 'Texto con **negrita**\ny salto.' and b[2]['items'] == ['uno', 'dos **2**'], 'conserva la negrita y los saltos de línea; el título de la diapositiva no se repite')
ok(b[3] == {'t': 'tabla', 'cols': ['A', 'B'], 'filas': [['1', '2']]} and b[4] == {'t': 'detalle', 'titulo': '¿Ver más?', 'x': 'Secreto'}, 'la tabla y el desplegable quedan completos')
ok(not any('alert' in json.dumps(x) or 'no debe aparecer' in json.dumps(x) or 'malo.example' in json.dumps(x) for x in b), 'descarta botones, scripts e imágenes de internet (nada interactivo ni externo pasa)')

# 2) datos antiguos → datos nuevos
ext = {'titulo': 'Semana 3 · Prueba · Aritmética 4° · Período 4', 'html': {'s1': H},
 'consts': {'SL': [{'id': 's0', 'type': 'intro', 'title': '🕵️ Semana 3 — Prueba', 'obj': 'sumar decimales'}, {'id': 's1', 'type': 'info', 'title': 'Leer'},
   {'id': 's2', 'type': 'quiz', 'title': 'Quiz', 'preguntas': [{'id': 'q1', 'contexto': 'Ana tiene 2,5.', 'pregunta': '¿Cuánto es 2,5+1?', 'opciones': [{'id': 'a', 'texto': '3,5', 'correcta': True}, {'id': 'b', 'texto': '3,6'}, {'id': 'c', 'texto': '2,6'}], 'retro': 'Se suman las décimas.'}]},
   {'id': 's3', 'type': 'fill', 'title': 'Completa'}, {'id': 's4', 'type': 'match', 'title': 'Compara'}, {'id': 's5', 'type': 'wordsearch', 'title': 'Sopa'}, {'id': 's6', 'type': 'final', 'title': '🏆 ¡Listo!'}],
  'CLASE_META': {'tema': 'Sumar decimales'}, 'FILL_EJS': [{'antes': '1,5 + 1 =', 'blank': '2,5', 'despues': '', 'hint': 'Suma'}],
  'MATCH_PARES': [{'a': '3,45', 'b': '3,54', 'der': '<'}], 'WS_PALABRAS': ['DECIMAL', 'ENTERO'], 'conceptos': [{'titulo': 'Decimal', 'definicion': 'Número con coma que muestra partes de la unidad.'}]}}
with tempfile.TemporaryDirectory() as T:
    ruta = os.path.join(T, 'semana3_mat4_p4.html'); open(ruta, 'w', encoding='utf8').write('<html><head><script src="x/aula-config.js?v=77"></script></head><body>DBA: Interpreta y suma números decimales en situaciones</body></html>')
    d, inf = imp.convertir(ext, ruta); m = d['meta']
    ok(m['claseId'] == 'semana3_mat4_p4' and m['semana'] == 3 and m['grado'] == 4 and m['materia'] == 'Aritmética' and m['titulo'] == 'Semana 3 — Prueba' and m['origen'] == 'importada', f'metadatos correctos: {m["claseId"]}, semana {m["semana"]}, grado {m["grado"]}')
    ok(m['dba'].startswith('DBA: Interpreta') and m['aula'] is True and m['aulaVersion'] == '77', 'conserva el DBA de la clase y la conexión con el Aula (versión 77)')
    S = {s['id']: s for s in d['slides']}
    ok([s['type'] for s in d['slides']] == ['intro', 'info', 'quiz', 'fill', 'fill', 'sopa', 'final'], 'el orden y los tipos se respetan (match de símbolos → fill)')
    q = S['s2']['preguntas'][0]; ok(q['enunciado'] == 'Ana tiene 2,5. ¿Cuánto es 2,5+1?' and sum(o['correcta'] for o in q['opciones']) == 1 and all(o.get('porQue') for o in q['opciones'] if not o['correcta']) and q['errorComun'], 'el quiz conserva enunciado y opciones y completa lo que el formato nuevo exige')
    ok(S['s4']['items'][0] == {'antes': '3,45', 'ans': ['<'], 'despues': '3,54', 'porQue': '3,45 < 3,54.'}, 'comparar con <, > o = pasa a «completar el símbolo»')
    ok(S['s1']['bloques'] == b and S['s1']['texto'] and len(S['s1']['texto'].split()) <= 40, 'el texto de lectura queda como bloques y con un resumen corto')
    # 3) construir con el motor vigente y verificar
    src = os.path.join(R, 'plantilla', 'clase_referencia.src.html'); salida = os.path.join(T, 'clase.html')
    bien, det = ac.reconstruir(src, ruta, d, salida); ok(bien, 'se construye con el motor vigente (' + ' '.join(det)[:60] + ')')
    if bien:
        h = open(salida, encoding='utf8').read(); ok('"bloques"' in h and 'v44Bloque' in h, 'la clase trae el motor con info enriquecida')
        hm = subprocess.run(['node', os.path.join(R, 'tools', 'prueba_humo.js'), salida, '--json'], capture_output=True, text=True); r = json.loads(hm.stdout.strip().splitlines()[-1]); ok(r['ok'], 'pasa la prueba de humo: ' + r['mensaje'][:70])
        pagina = subprocess.run(['node', '-e', '''const {JSDOM}=require("jsdom");const fs=require("fs");const d=new JSDOM(fs.readFileSync(process.argv[1],"utf8"),{runScripts:"dangerously",url:"http://localhost/c.html?est=a&grupo=1",beforeParse(w){w.__TEST__={factor:0.02,sinIntro:true}}});setTimeout(()=>{const A=d.window.CLASE_API;A.irA(1);const s=d.window.document.getElementById("stage");console.log(JSON.stringify({tabla:!!s.querySelector("table.v44-t"),det:!!s.querySelector("details.v44-det"),neg:!!s.querySelector("strong"),scripts:s.querySelectorAll("script,button[onclick]").length,ext:s.innerHTML.includes("malo.example")}));process.exit(0)},500)''', salida], capture_output=True, text=True, cwd=R)
        v = json.loads(pagina.stdout.strip().splitlines()[-1]); ok(v['tabla'] and v['det'] and v['neg'] and v['scripts'] == 0 and not v['ext'], 'la diapositiva se pinta con tabla, desplegable y negrita, sin scripts ni imágenes externas')
print('\nTODO EN ORDEN' if not fallos else '\nHAY FALLAS'); sys.exit(1 if fallos else 0)
