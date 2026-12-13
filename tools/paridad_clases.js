#!/usr/bin/env node
/* paridad_clases.js — compara DOS versiones de la misma clase (p. ej. la publicada y la reconstruida con el motor nuevo): carga ambas en jsdom con los scripts
   compartidos del sitio (recursos/js/aula-*.js, desde el disco), recorre todas las diapositivas y lista qué funciones/elementos tiene una y le faltan a la otra.
   Uso:  node tools/paridad_clases.js ANTERIOR.html NUEVA.html --sitio RAIZ_DEL_SITIO     Salida: 0 = la nueva tiene todo lo de la anterior · 1 = le falta algo */
const fs = require('fs'), path = require('path'); const { JSDOM, ResourceLoader, VirtualConsole } = require('jsdom');
const args = process.argv.slice(2); const si = args.indexOf('--sitio'); const sitio = si >= 0 ? path.resolve(args[si + 1]) : null; const [A, B] = args.filter((x, i) => !x.startsWith('--') && i !== si + 1);
if (!A || !B || !sitio) { console.log('Uso: node tools/paridad_clases.js ANTERIOR.html NUEVA.html --sitio RAIZ_DEL_SITIO'); process.exit(2); }
class Cargador extends ResourceLoader { fetch(url) { try { const p = decodeURIComponent(new URL(url).pathname); return Promise.resolve(fs.readFileSync(path.join(sitio, p))); } catch (e) { return Promise.resolve(Buffer.from('')); } } }
function abrir(archivo) {
  const rel = path.relative(sitio, path.resolve(archivo)).split(path.sep).join('/'), errs = []; const vc = new VirtualConsole(); vc.on('jsdomError', e => errs.push(String(e.message).split('\n')[0].slice(0, 140)));
  const dom = new JSDOM(fs.readFileSync(archivo, 'utf8'), { runScripts: 'dangerously', resources: new Cargador(), pretendToBeVisual: true, virtualConsole: vc, url: 'http://localhost/' + rel + '?est=paridad&grupo=501',
    beforeParse(w) { w.__TEST__ = { factor: 0.02, rescateS: 0.4, sinIntro: true, antiDobleMs: 60 }; w.addEventListener('error', e => errs.push(String(e.message).slice(0, 140))); w.fetch = () => Promise.reject(new Error('sin red')); } });
  return { dom, errs };
}
const huella = w => { const d = w.document, s = new Set(); d.querySelectorAll('[data-test],[data-accion],[id]').forEach(e => { if (e.closest('#stage') || e.closest('#app') || e.parentNode === d.body) { ['data-test', 'data-accion', 'id'].forEach(k => { const v = e.getAttribute(k); if (v && !/^(fx-|toast)/.test(v) && !/^\d/.test(v)) s.add(k + '=' + v.replace(/\d+/g, '#')); }); } }); return s; };
const A_ = abrir(A), B_ = abrir(B);
setTimeout(() => {
  const res = { A: [], B: [] }, glob = {};
  for (const [k, o] of [['A', A_], ['B', B_]]) {
    const w = o.dom.window, api = w.CLASE_API; if (!api) { console.log('✗ ' + k + ': no arrancó (CLASE_API ausente). Errores: ' + o.errs.slice(0, 3).join(' | ')); process.exit(1); }
    glob[k] = new Set(Object.keys(w).filter(x => /^(Aula|Juego|CLASE_API)/.test(x)).map(x => 'global:' + x + ':' + Object.keys(w[x] || {}).sort().join(',')));
    for (let i = 0; i < api.SL.length; i++) { api.irA(i); res[k].push(huella(w)); }
  }
  const nA = A_.dom.window.CLASE_API.SL.length, nB = B_.dom.window.CLASE_API.SL.length; let faltan = 0;
  if (nA !== nB) { console.log(`✗ cantidad de diapositivas: ${nA} vs ${nB}`); faltan++; }
  for (let i = 0; i < Math.min(nA, nB); i++) { const f = [...res.A[i]].filter(x => !res.B[i].has(x)), t = A_.dom.window.CLASE_API.SL[i].type; if (f.length) { faltan += f.length; console.log(`✗ diap ${i + 1} (${t}): le faltan ${f.length}: ${f.slice(0, 8).join(', ')}`); } }
  const gf = [...glob.A].filter(x => !glob.B.has(x)); if (gf.length) { faltan += gf.length; console.log('✗ globales que faltan: ' + gf.map(x => x.slice(0, 120)).join(' || ')); }
  const eA = new Set(A_.errs), eN = [...new Set(B_.errs)].filter(x => !eA.has(x)); if (eN.length) { faltan += eN.length; console.log('✗ errores nuevos de JavaScript: ' + eN.slice(0, 4).join(' | ')); }
  console.log(faltan ? `\n${faltan} diferencias: a la versión nueva le falta algo.` : `✔ paridad: la versión nueva tiene todo lo de la anterior (${nB} diapositivas, errores nuevos: 0).`); process.exit(faltan ? 1 : 0);
}, 2500);
