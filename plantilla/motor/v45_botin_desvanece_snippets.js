// ═══ v45 · BOTÍN Y DESVANECIMIENTO (sprites del Mundo 7 del juego «Ninja Multiplicación») ═══
//   nivel7/efectos_desaparicion/vanish_b_*   → al acertar, junto al estallido mágico (v39) se disuelve un anillo de gemas, un destello en cruz o una espiral (rotan: nunca se repite el mismo seguido)
//   nivel7/objetos/obj_b_pocion_verde        → botín «Poción del saber»: nota oficial de 4,0 o más
//   nivel7/objetos/obj_b_escudo_cristal      → botín «Escudo de cristal»: terminar sin gastar ninguna oportunidad
//   nivel7/objetos/obj_b_reloj_arena         → botín «Reloj de arena»: superar el nivel (nota de 3,0 o más)
//   fondo-selva (tema nuevo `selva`)         → ver construir_clase.py / v36 / v37
// El botín es una fila bajo el banner «NIVEL SUPERADO»: lo ganado brilla; lo que falta sale en silueta con la pista de cómo conseguirlo (para querer volver a intentarlo).
// REGLAS (iguales a v36–v43): SOLO presentación. No escribe en `st`, no cambia nota, avance ni XP. Todo en try/catch.
// Con «reducir movimiento» o modo ahorro (html.fx-low): no hay desvanecimiento y los objetos ganados salen quietos.

const V45_VAN = ['asset://fx-desvanece-anillo', 'asset://fx-desvanece-cruz', 'asset://fx-desvanece-espiral'];
const V45_BOTIN = [
  { id: 'reloj', img: 'asset://tesoro-reloj-arena', nom: 'Reloj de arena', pista: 'Supera el nivel (3,0 o más)', ok: () => notaOficial() >= 3 },
  { id: 'pocion', img: 'asset://tesoro-pocion-verde', nom: 'Poción del saber', pista: 'Saca 4,0 o más', ok: () => notaOficial() >= 4 },
  { id: 'escudo', img: 'asset://tesoro-escudo-cristal', nom: 'Escudo de cristal', pista: 'Termina sin gastar oportunidades', ok: () => st.vidasUsadas === 0 }
];
let v45Ult = 0, v45N = 0;

(function () {
  const c = document.createElement('style');
  c.textContent =
    '.v45-van{position:fixed;pointer-events:none;z-index:71;width:130px;height:150px;margin:-75px 0 0 -65px;background:center/contain no-repeat;animation:v45Van .9s ease-out forwards}' +
    '@keyframes v45Van{0%{transform:scale(.3) rotate(-12deg);opacity:0}25%{opacity:1}100%{transform:scale(1.35) rotate(10deg);opacity:0}}' +
    '.v45-botin{margin:0 0 12px;padding:10px 8px 8px;border-radius:16px;text-align:center;color:#fff;background:linear-gradient(180deg,#1e1b4b,#0f0a2e);border:2px solid #FFB80099}' +
    '.v45-botin h3{margin:0 0 6px;font-size:1rem;letter-spacing:.05em;color:#FFB800}' +
    '.v45-botin .fila{display:flex;justify-content:center;gap:10px;flex-wrap:wrap}' +
    '.v45-botin .ob{flex:1 1 90px;max-width:130px;min-width:84px;padding:6px 4px;border-radius:12px;background:#ffffff12;font-size:.78rem;line-height:1.2}' +
    '.v45-botin .ob img{width:56px;height:56px;object-fit:contain;display:block;margin:0 auto 3px}' +
    '.v45-botin .ob b{display:block;font-size:.82rem}' +
    '.v45-botin .ob.si{background:#fbbf2426;box-shadow:0 0 12px #fbbf2488}.v45-botin .ob.si img{filter:drop-shadow(0 0 7px #fbbf24);animation:v45Flota 2.4s ease-in-out infinite}' +
    '.v45-botin .ob.no img{filter:grayscale(1) brightness(.35);opacity:.7}.v45-botin .ob.no{opacity:.85}' +
    '@keyframes v45Flota{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}' +
    'html.fx-low .v45-botin .ob.si img{animation:none}@media (prefers-reduced-motion:reduce){.v45-botin .ob.si img{animation:none}}';
  document.head.appendChild(c);
})();

// ── 1) Desvanecimiento al acertar (se engancha UNA vez al motor Juego, igual que v39) ──
function v45Desvanece(x, y) {
  if (v37SinMovimiento()) return;
  const t = Date.now(); if (t - v45Ult < 500) return; v45Ult = t;
  document.querySelectorAll('.v45-van').forEach(n => n.remove());
  const stage = document.getElementById('stage'), r = stage ? stage.getBoundingClientRect() : { left: 0, top: 0, width: innerWidth, height: innerHeight };
  const px = x >= 0 ? x : r.left + r.width / 2, py = y >= 0 ? y : r.top + Math.min(r.height, innerHeight) / 3;
  const e = document.createElement('div'); e.className = 'v45-van'; e.setAttribute('aria-hidden', 'true');
  e.style.cssText = 'left:' + Math.round(px) + 'px;top:' + Math.round(py) + 'px;background-image:url(' + V45_VAN[v45N++ % V45_VAN.length] + ')';
  document.body.appendChild(e); setTimeout(() => e.remove(), 950);
}
(function () {
  if (typeof Juego === 'undefined' || Juego._v45) return;
  const original = Juego.evento; Juego._v45 = true;
  Juego.evento = function (nombre, datos) { const r = original.call(Juego, nombre, datos); try { if (nombre === 'acierto') v45Desvanece(v39X, v39Y); } catch (e) { /* el efecto nunca rompe la clase */ } return r; };
})();

// ── 2) Botín bajo el banner «NIVEL SUPERADO» de la pantalla final ──
function v45Botin() {
  let h = '<div class="v45-botin" data-test="botin"><h3>🎒 TU BOTÍN</h3><div class="fila" role="list">';
  V45_BOTIN.forEach(o => {
    const si = !!o.ok();
    h += '<div class="ob ' + (si ? 'si' : 'no') + '" role="listitem" data-test="botin-' + o.id + '" data-ganado="' + (si ? 1 : 0) + '"><img src="' + o.img + '" alt="">' +
      '<b>' + esc(o.nom) + '</b>' + (si ? '¡Conseguido!' : 'Falta: ' + esc(o.pista)) + '</div>';
  });
  return h + '</div></div>';
}
const v45Final0 = RENDER.final;
RENDER.final = function (s) {
  const base = v45Final0(s);
  try {
    const i = base.indexOf('data-test="nivel-superado"'); if (i < 0) return base;
    const j = base.indexOf('</p></div>', i); if (j < 0) return base;
    return base.slice(0, j + 10) + v45Botin() + base.slice(j + 10);
  } catch (e) { return base; }   // si el botín falla, la pantalla final sale igual
};
