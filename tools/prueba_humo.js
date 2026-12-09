#!/usr/bin/env node
/* prueba_humo.js — prueba de humo RÁPIDA de una clase (jsdom, ~5 s): abre la clase, recorre TODAS las diapositivas y comprueba que cada una se pinta
   sin errores de JavaScript, que la cantidad de slides y el claseId coinciden con los datos, y que el motor es el esperado.
   La usa actualizar_clases.py antes de reemplazar una clase publicada. (La batería completa sigue siendo tools/prueba_clase_e2e.js.)
   Uso:  node tools/prueba_humo.js clase.html [--motor 43.0] [--externos] [--json]
     --externos  carga también los scripts del sitio (../../recursos/js/aula-*.js, minijuegos…) desde el disco, junto a la clase, y cuenta sus errores
     --json      imprime {"ok":…,"mensaje":"…","errores":[…]} en vez de texto
   Salida: 0 = bien · 1 = falla (explica por qué) */
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url'); const { JSDOM, ResourceLoader, VirtualConsole } = require('jsdom');
const A_ = process.argv.slice(2); const mi = A_.indexOf('--motor'), motor = mi >= 0 ? A_[mi + 1] : null; const archivo = A_.find((x, i) => !x.startsWith('--') && i !== mi + 1 || (mi < 0 && !x.startsWith('--')));
const externos = A_.includes('--externos'), json = A_.includes('--json');
if (!archivo) { console.log('Uso: node tools/prueba_humo.js clase.html [--motor 43.0] [--externos] [--json]'); process.exit(2); }
const HTML = fs.readFileSync(archivo, 'utf8'); const errs = [];
const salir = (ok, mensaje) => { console.log(json ? JSON.stringify({ ok, mensaje, errores: [...new Set(errs)].slice(0, 12) }) : (ok ? '✔ ' : '✗ ') + mensaje); process.exit(ok ? 0 : 1); };
const vc = new VirtualConsole(); vc.on('jsdomError', e => errs.push(String(e.message || e).split('\n')[0].slice(0, 200)));
const dom = new JSDOM(HTML, { runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc,
  url: externos ? pathToFileURL(path.resolve(archivo)).href + '?est=humo&grupo=501' : 'http://localhost/clase.html?est=humo&grupo=501',
  resources: externos ? new ResourceLoader() : undefined,
  beforeParse(w) { w.__TEST__ = { factor: 0.02, rescateS: 0.4, sinIntro: true, antiDobleMs: 60 }; w.addEventListener('error', e => errs.push(String(e.message).slice(0, 200))); } });
const w = dom.window;
setTimeout(() => {
  try {
    const A = w.CLASE_API; if (!A) salir(false, 'la clase no arrancó: no existe CLASE_API (error de JavaScript al cargar)');
    const datos = JSON.parse(w.document.getElementById('datos-clase').textContent);
    if (A.SL.length !== datos.slides.length) salir(false, `la clase tiene ${A.SL.length} slides pero los datos ${datos.slides.length}`);
    if (A.claseId !== datos.meta.claseId) salir(false, 'el claseId cambió: se perdería el avance guardado de los estudiantes');
    if (motor && A.MOTOR_VERSION !== motor) salir(false, `el motor es ${A.MOTOR_VERSION}, se esperaba ${motor}`);
    for (let i = 0; i < A.SL.length; i++) {
      A.irA(i); const st = w.document.getElementById('stage');
      if (!st || !st.innerHTML.trim()) salir(false, `la slide ${i + 1} (${A.SL[i].type}) se pintó vacía`);
      if (A.ERRORES.length) salir(false, `error de JavaScript en la slide ${i + 1} (${A.SL[i].type}): ${A.ERRORES[0]}`);
    }
    salir(true, `humo OK: ${A.SL.length} slides se pintan sin errores · motor ${A.MOTOR_VERSION}` + (externos ? ` · scripts del sitio cargados (${errs.length} avisos)` : ''));
  } catch (e) { salir(false, 'excepción: ' + e.message); }
}, externos ? 1500 : 400);
