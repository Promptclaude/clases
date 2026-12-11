#!/usr/bin/env node
/* extraer_clase_antigua.js — saca el CONTENIDO de una clase del formato antiguo (archivo único con `const SL = [...]` y constantes de datos).
   1) Con acorn analiza su JavaScript (sin ejecutarlo) y recoge todas las constantes de datos (SL, quizzes, FILL_EJS, MATCH_PARES…).
   2) La abre en jsdom y le pide a SU propio código que dibuje cada diapositiva de lectura (rInfo, rRepaso, rRepaso2, rPractica): así se obtiene el HTML real.
   Uso: node tools/extraer_clase_antigua.js clase.html   → imprime JSON {titulo, consts:{…}, html:{idSlide: "<div…>"}, errores:[…]} */
const fs = require('fs'), vm = require('vm'); const acorn = require('acorn'); const { JSDOM, VirtualConsole } = require('jsdom');
const f = process.argv[2]; if (!f) { console.error('Uso: node tools/extraer_clase_antigua.js clase.html'); process.exit(2); }
const HTML = fs.readFileSync(f, 'utf8'); const consts = {}, errores = [];
const bloques = [...HTML.matchAll(/<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)<\/script>/g)].filter(m => !/application\/json/.test(m[1])).map(m => m[2]).filter(s => s.length > 2000);
const ctx = vm.createContext({});
const recorrer = (n, fn) => { if (!n || typeof n.type !== 'string') return; fn(n); for (const k of Object.keys(n)) { const v = n[k]; if (Array.isArray(v)) v.forEach(x => recorrer(x, fn)); else if (v && typeof v.type === 'string') recorrer(v, fn); } };
for (const src of bloques) {
  let ast; try { ast = acorn.parse(src, { ecmaVersion: 2022, sourceType: 'script', allowReturnOutsideFunction: true }); } catch (e) { errores.push('no se pudo analizar un script: ' + String(e.message).slice(0, 100)); continue; }
  recorrer(ast, n => { if (n.type === 'VariableDeclarator' && n.id.type === 'Identifier' && n.init && ['ArrayExpression', 'ObjectExpression', 'TemplateLiteral', 'Literal'].includes(n.init.type)) {
    const code = src.slice(n.init.start, n.init.end); try { const v = vm.runInContext('(' + code + ')', ctx, { timeout: 500 }); vm.runInContext('var ' + n.id.name + ' = (' + code + ')', ctx); if (typeof v !== 'function') consts[n.id.name] = JSON.parse(JSON.stringify(v)); } catch (e) { /* constantes con expresiones: se ignoran */ } } });
}
const vc = new VirtualConsole(); vc.on('jsdomError', e => errores.push(String(e.message).split('\n')[0].slice(0, 140)));
const dom = new JSDOM(HTML, { runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc, url: 'http://localhost/clase.html?est=x&grupo=1' });
setTimeout(() => {
  const w = dom.window, html = {}; const FN = { info: 'rInfo', repaso: 'rRepaso', repaso2: 'rRepaso2', practica: 'rPractica' };
  try { const n = w.eval('SL.length'); for (let i = 0; i < n; i++) { const t = w.eval('SL[' + i + '].type'), id = w.eval('SL[' + i + '].id'); if (FN[t]) { try { html[id] = String(w.eval(FN[t] + '(SL[' + i + '])')); } catch (e) { errores.push('render ' + id + ': ' + e.message.slice(0, 80)); } } } }
  catch (e) { errores.push('no se pudo recorrer SL: ' + e.message.slice(0, 80)); }
  process.stdout.write(JSON.stringify({ titulo: w.document.title, consts, html, errores }) + '\n', () => process.exit(0));   // esperar a que se vacíe la tubería (si no, se corta a los 64 KB);
}, 900);
