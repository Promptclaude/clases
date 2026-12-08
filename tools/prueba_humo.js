#!/usr/bin/env node
/* prueba_humo.js — prueba de humo RÁPIDA de una clase (jsdom, ~5 s): abre la clase, recorre TODAS las diapositivas y comprueba que cada una se pinta
   sin errores de JavaScript, que la cantidad de slides y el claseId coinciden con los datos, y que el motor es el esperado.
   La usa actualizar_clases.py antes de reemplazar una clase publicada. (La batería completa sigue siendo tools/prueba_clase_e2e.js.)
   Uso:  node tools/prueba_humo.js clase.html [--motor 43.0]     Salida: 0 = bien · 1 = falla (explica por qué) */
const fs = require('fs'); const { JSDOM } = require('jsdom');
const archivo = process.argv[2]; const mi = process.argv.indexOf('--motor'); const motor = mi > 0 ? process.argv[mi + 1] : null;
if (!archivo) { console.log('Uso: node tools/prueba_humo.js clase.html [--motor 43.0]'); process.exit(2); }
const HTML = fs.readFileSync(archivo, 'utf8'); const falla = m => { console.log('✗ ' + m); process.exit(1); };
const dom = new JSDOM(HTML, { runScripts: 'dangerously', pretendToBeVisual: true, url: 'http://localhost/clase.html?est=humo&grupo=501',
  beforeParse(w) { w.__TEST__ = { factor: 0.02, rescateS: 0.4, sinIntro: true, antiDobleMs: 60 }; } });
const w = dom.window, A = w.CLASE_API;
setTimeout(() => {
  try {
    if (!A) falla('la clase no arrancó: no existe CLASE_API (error de JavaScript al cargar)');
    const datos = JSON.parse(w.document.getElementById('datos-clase').textContent);
    if (A.SL.length !== datos.slides.length) falla(`la clase tiene ${A.SL.length} slides pero los datos ${datos.slides.length}`);
    if (A.claseId !== datos.meta.claseId) falla('el claseId cambió: se perdería el avance guardado de los estudiantes');
    if (motor && A.MOTOR_VERSION !== motor) falla(`el motor es ${A.MOTOR_VERSION}, se esperaba ${motor}`);
    for (let i = 0; i < A.SL.length; i++) {
      A.irA(i); const st = w.document.getElementById('stage');
      if (!st || !st.innerHTML.trim()) falla(`la slide ${i + 1} (${A.SL[i].type}) se pintó vacía`);
      if (A.ERRORES.length) falla(`error de JavaScript en la slide ${i + 1} (${A.SL[i].type}): ${A.ERRORES[0]}`);
    }
    console.log(`✔ humo OK: ${A.SL.length} slides se pintan sin errores · motor ${A.MOTOR_VERSION}`); process.exit(0);
  } catch (e) { falla('excepción: ' + e.message); }
}, 400);
