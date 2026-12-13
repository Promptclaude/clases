// Perfil Aula (meta.perfil = "aula-p4"): las capas del repo de clases (diseño a pantalla completa, previa y pasos, autoguardado + menú, nota gigante + reintento)
// funcionan sobre el motor del creador. Se construye una clase de prueba y se ejercita en jsdom.
const fs = require('fs'), path = require('path'), os = require('os'), { execFileSync, spawnSync } = require('child_process'); const { JSDOM } = require('jsdom');
const R = path.join(__dirname, '..'); let pasos = 0, fallos = 0; const ok = (c, m) => { pasos++; if (!c) { fallos++; console.log('  ✗ ' + m); } else console.log('  ✅ ' + m); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const T = fs.mkdtempSync(path.join(os.tmpdir(), 'perfil-')); const datos = JSON.parse(fs.readFileSync(path.join(R, 'plantilla/ejemplos/mat4_decimales.datos.json'), 'utf8'));
  datos.meta.perfil = 'aula-p4'; datos.meta.claseId = 'semana9_mat4_p1'; datos.meta.aulaVersion = '1';
  const iInfo = datos.slides.findIndex(s => s.type === 'info'); const info = datos.slides[iInfo];
  info.previa = { q: '¿Qué crees que pasa con el 0 a la derecha de una coma?', ops: ['Nada', 'Cambia el valor', 'No sé'], ok: 0, porQue: 'Un cero al final del decimal no cambia su valor.' };
  info.pasos = [{ t: 'Mira', d: 'Observa el número.', ej: '3,50' }, { t: 'Compara', d: 'Quita el cero final.', ej: '3,5' }]; info.ejemplo = '3,50 = 3,5';
  const iBl = iInfo + 1; datos.slides.splice(iBl, 0, { id: 'sBloques', type: 'info', titulo: 'Tabla de apoyo', texto: 'Resumen en una tabla.', bloques: [{ t: 'tabla', cols: ['A'], filas: [['1']] }] });
  fs.writeFileSync(path.join(T, 'd.json'), JSON.stringify(datos)); fs.writeFileSync(path.join(T, 'clave.txt'), '987654\n');
  const salida = path.join(T, 'semana9_mat4_p1.html');
  const b = spawnSync('python3', [path.join(R, 'tools/construir_clase.py'), path.join(R, 'plantilla/clase_referencia.src.html'), '-o', salida, '--datos', path.join(T, 'd.json'), '--estampar', '--clave-docente', path.join(T, 'clave.txt')], { encoding: 'utf8' });
  ok(b.status === 0, 'la clase con perfil Aula se construye con el motor del creador');
  const sinClave = spawnSync('python3', [path.join(R, 'tools/construir_clase.py'), path.join(R, 'plantilla/clase_referencia.src.html'), '-o', path.join(T, 'x.html'), '--datos', path.join(T, 'd.json'), '--estampar'], { encoding: 'utf8' });
  ok(sinClave.status === 4 && /clave-docente/.test(sinClave.stdout), 'sin --clave-docente el constructor se niega (la clave no vive en el repo)');
  const html = fs.readFileSync(salida, 'utf8');
  ok(html.includes('987654') && !/987654/.test(fs.readFileSync(path.join(R, 'plantilla/motor/perfil_aula/aula_guardado_snippets.js'), 'utf8')) && fs.readFileSync(path.join(R, 'plantilla/motor/perfil_aula/aula_guardado_snippets.js'), 'utf8').includes('__CLAVE_DOC__'), 'la clave se inyecta al construir; el repo solo guarda el marcador __CLAVE_DOC__');
  ok(html.indexOf('aula-sync.js') < html.indexOf('aula-juego-v38.css') && html.includes('aula-jefe.js') && html.includes('aula-cuadernos.js') && html.includes('aula-minijuego.js') && html.includes('aula-visual.js'), 'trae el Aula (sync primero), el estilo del juego y los scripts compartidos (minijuego, cuadernos, jefe, visual)');
  const dom = new JSDOM(html, { runScripts: 'dangerously', pretendToBeVisual: true, url: 'http://localhost/periodo-1/aritmetica-4/semana9_mat4_p1.html?est=ana&grupo=501', beforeParse(w) { w.__TEST__ = { factor: 0.02, rescateS: 0.4, sinIntro: true, antiDobleMs: 60 }; } });
  await sleep(600); const w = dom.window, d = w.document, A = w.CLASE_API, q = s => d.querySelector(s), qa = s => [...d.querySelectorAll(s)];
  const clic = e => e.dispatchEvent(new w.MouseEvent('click', { bubbles: true, cancelable: true }));
  ok(!!A && A.ERRORES.length === 0, 'arranca sin errores de JavaScript');
  ok(!!q('#mapa-v38') && qa('#mapa-v38 li').length === A.SL.length && !!q('#aria-v38'), `diseño a pantalla completa: mapa de la misión con ${A.SL.length} pasos y ARIA lateral`);
  A.irA(iInfo); ok(!!q('[data-test=previa]') && qa('[data-test=previa-op]').length === 3 && !q('.v38-lead') && !q('[data-test=pasos]'), 'la previa aparece primero y la explicación se oculta hasta pensar');
  ok(/Responde la pregunta/.test(A.razonBloqueo()), 'no se puede avanzar sin responder la previa (' + A.razonBloqueo().slice(0, 40) + '…)');
  clic(qa('[data-test=previa-op]')[0]); ok(qa('[data-test=pasos] li').length === 2 && !!q('[data-test=ejemplo]') && !!q('.v38-lead') && !!q('.fbk.ok'), 'al responder se muestra la retroalimentación, los 2 pasos y el ejemplo resuelto');
  ok(A.razonBloqueo() === null || !/Responde la pregunta/.test(String(A.razonBloqueo())), 'ya se puede avanzar');
  A.irA(iBl); ok(!!q('table.v44-t') && !q('[data-test=pasos]'), 'una diapositiva con bloques (motor 44) se sigue pintando con bloques dentro del perfil');
  ok(!!q('#v39-btn') && !!q('#v39-secret'), 'menú del estudiante (☰) y acceso secreto al panel docente');
  ok(Object.keys(w.localStorage).some(k => /semana9_mat4_p1/.test(k)), 'se guarda automáticamente en cada pantalla (clave de la clase en localStorage)');
  const evalIdx = A.SL.map(s => s.type).lastIndexOf('final'); A.irA(evalIdx);
  const nota = q('[data-test=nota-gigante]'); ok(!!nota && /^\d\.\d$/.test(nota.textContent.trim()), 'la diapositiva final abre con la nota gigante (' + (nota ? nota.textContent.trim() : '?') + ')');
  ok(qa('#mapa-v38 li.cuenta').length === A.SL.filter(s => ['quiz', 'evalFinal', 'candado'].includes(s.type) || /quiz|eval/i.test(s.type)).length || qa('#mapa-v38 li.cuenta').length > 0, 'el mapa marca con ⭐ lo que cuenta para la nota (' + qa('#mapa-v38 li.cuenta').length + ' pasos)');
  const re = q('[data-test=reintentar-grande]'); ok(!!re, 'aparece «Volver a hacerla» (quedan oportunidades)');
  if (re) { clic(re); const conf = q('[data-test=confirmar-reintento]'); ok(!!conf && /solo pasas por lo que cuenta/i.test(d.getElementById('modal-cuerpo').textContent), 'explica que solo se repite lo que cuenta para la nota'); if (conf) { clic(conf); await sleep(100); ok(A.estado().reintentoActivo === true, 'el modo reintento se activa'); A.irA(1); ok(d.body.classList.contains('v40-retry-on') && !!q('[data-test=aviso-reintento]'), 'en reintento se avisa y el mapa marca lo opcional'); } }
  ok(A.ERRORES.length === 0, 'cero errores de JavaScript en todo el recorrido');
  console.log(`\n${pasos - fallos}/${pasos} comprobaciones OK`); process.exit(fallos ? 1 : 0);
})();
