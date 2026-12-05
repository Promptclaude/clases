// ═══ v39 · PODERES Y EXPLOSIONES (arte del juego «Ninja Multiplicación» llevado a las clases) ═══
// Origen de cada pieza (repositorio del juego → clase):
//   assets/effects/explosion_magia_a.png  → v39Estallido(): destello mágico (hoja de 6 cuadros) en el punto exacto donde el estudiante acierta
//   assets/effects/fx_brasas_magia.png    → banner «Nivel superado»: lluvia de chispas y cristales (hoja de 6 cuadros)
//   assets/ui/poderes/*.png (insignias)   → logros de la pantalla final con aura (antes eran íconos genéricos del banco)
//   (nuevo) banner «¡NIVEL SUPERADO!» al abrir la pantalla final, como la pantalla de victoria de cada mundo del juego
// REGLAS (iguales a v36–v38): es SOLO presentación. No escribe en `st`, no cambia nota, avance ni XP. Todo va en try/catch.
// Con «reducir movimiento» o modo ahorro (html.fx-low) no hay estallidos ni animaciones: el banner sale quieto y los logros sin aura.

const V39_ESTALLIDO = 'asset://fx-magia-explosion', V39_CHISPAS = 'asset://fx-magia-brasas', V39_CORONA = 'asset://poder-corona';
let v39X = -1, v39Y = -1, v39Ult = 0, v39FinalVisto = {};

(function () {
  const c = document.createElement('style');
  c.textContent =
    '.v39-fx{position:fixed;pointer-events:none;z-index:72;background-repeat:no-repeat}' +
    '.v39-estallido{width:200px;height:171px;margin:-86px 0 0 -100px;background-size:600px 342px;animation:v39Hoja3 .66s steps(1) forwards}' +
    '@keyframes v39Hoja3{0%{background-position:0 0}16.6%{background-position:-200px 0}33.3%{background-position:-400px 0}50%{background-position:0 -171px}66.6%{background-position:-200px -171px}83.3%{background-position:-400px -171px;opacity:.85}100%{background-position:-400px -171px;opacity:0}}' +
    /* banner de nivel superado */
    '.v39-nivel{position:relative;overflow:hidden;text-align:center;margin:0 0 12px;padding:16px 10px 12px;border-radius:18px;color:#fff;background:radial-gradient(ellipse at 50% 20%,#7c3aed 0,#3b1585 55%,#1a0b45 100%);border:3px solid #FFB800;box-shadow:0 0 22px #a855f799,inset 0 0 30px #0006}' +
    '.v39-nivel h2{margin:.15em 0 .1em;font-size:1.55rem;letter-spacing:.04em;text-shadow:0 3px 0 #0008,0 0 14px #FFB800}.v39-nivel p{margin:0;font-weight:700;opacity:.92}' +
    '.v39-nivel .v39-corona{width:84px;height:84px;display:block;margin:0 auto;filter:drop-shadow(0 0 14px #FFB800);animation:v39Late 1.6s ease-in-out infinite}' +
    '.v39-nivel .v39-chispas{position:absolute;inset:0;pointer-events:none;opacity:.9;background-image:var(--v39-chispas);background-repeat:no-repeat;background-size:450px 296px;background-position:0 0;animation:v39Chispas 1.8s steps(1) 2}' +
    '@keyframes v39Chispas{0%{background-position:0 0}16.6%{background-position:-150px 0}33.3%{background-position:-300px 0}50%{background-position:0 -148px}66.6%{background-position:-150px -148px}83.3%{background-position:-300px -148px}100%{background-position:0 0;opacity:0}}' +
    '.v39-nivel .v39-chispas.b{left:auto;right:0;width:50%;animation-delay:.3s}.v39-nivel .v39-chispas.a{width:50%}' +
    '.v39-nivel.pendiente{background:linear-gradient(160deg,#2b1d63,#1a0b45);border-color:#b9aef0}.v39-nivel.pendiente .v39-corona{filter:grayscale(.6) opacity(.8);animation:none}' +
    '@keyframes v39Late{0%,100%{transform:scale(1)}50%{transform:scale(1.08)}}' +
    /* aura de los logros conseguidos (insignias de poderes) */
    '.v37-logros li img{border-radius:50%}.v37-logros li.ok img{filter:drop-shadow(0 0 7px #FFB800);animation:v39Aura 2.2s ease-in-out infinite}' +
    '@keyframes v39Aura{0%,100%{filter:drop-shadow(0 0 4px #FFB800)}50%{filter:drop-shadow(0 0 11px #ffe27a)}}' +
    'html.fx-low .v39-nivel .v39-chispas,html.fx-low .v39-nivel .v39-corona,html.fx-low .v37-logros li.ok img{animation:none!important}' +
    '@media (prefers-reduced-motion:reduce){.v39-nivel .v39-chispas,.v39-nivel .v39-corona,.v37-logros li.ok img{animation:none!important}}';
  document.head.appendChild(c);
  // se recuerda dónde tocó el estudiante, para que el estallido salga justo ahí (con teclado cae en el centro de la tarjeta)
  document.addEventListener('pointerdown', e => { v39X = e.clientX; v39Y = e.clientY; }, true);
  document.addEventListener('keydown', () => { v39X = -1; v39Y = -1; }, true);
})();

// ── 1) Estallido mágico donde se acierta (se engancha UNA vez al motor Juego, igual que la racha) ──
function v39Estallido(x, y) {
  if (v37SinMovimiento()) return;
  const t = Date.now(); if (t - v39Ult < 350) return; v39Ult = t;   // nunca se apilan: un destello a la vez
  document.querySelectorAll('.v39-estallido').forEach(n => n.remove());
  const stage = document.getElementById('stage'), r = stage ? stage.getBoundingClientRect() : { left: 0, top: 0, width: innerWidth, height: innerHeight };
  const px = x >= 0 ? x : r.left + r.width / 2, py = y >= 0 ? y : r.top + Math.min(r.height, innerHeight) / 3;
  const e = document.createElement('div'); e.className = 'v39-fx v39-estallido'; e.setAttribute('aria-hidden', 'true');
  e.style.cssText = 'left:' + Math.round(px) + 'px;top:' + Math.round(py) + 'px;background-image:url(' + V39_ESTALLIDO + ')';
  document.body.appendChild(e); setTimeout(() => e.remove(), 720);
}
(function () {
  if (typeof Juego === 'undefined' || Juego._v39) return;
  const original = Juego.evento; Juego._v39 = true;
  Juego.evento = function (nombre, datos) { const r = original.call(Juego, nombre, datos); try { if (nombre === 'acierto') v39Estallido(v39X, v39Y); } catch (e) { /* el destello nunca rompe la clase */ } return r; };
})();

// ── 2) Banner «¡Nivel superado!» al inicio de la pantalla final ──
function v39Banner() {
  const nota = notaOficial(), logrado = nota >= 3, nombre = (typeof NOMBRE === 'string' && NOMBRE) ? NOMBRE : 'Explorador';
  const titulo = logrado ? '¡NIVEL SUPERADO!' : '¡MISIÓN TERMINADA!';
  const sub = logrado ? esc(nombre) + ', desbloqueaste la siguiente misión' : esc(nombre) + ', repasa y vuelve a intentarlo: ¡tú puedes!';
  return '<div class="v39-nivel' + (logrado ? '' : ' pendiente') + '" data-test="nivel-superado" data-logrado="' + (logrado ? 1 : 0) + '"><div class="v39-chispas a" style="--v39-chispas:url(' + V39_CHISPAS + ')" aria-hidden="true"></div><div class="v39-chispas b" style="--v39-chispas:url(' + V39_CHISPAS + ')" aria-hidden="true"></div>' +
    '<img class="v39-corona" src="' + V39_CORONA + '" alt=""><h2>' + titulo + '</h2><p>' + sub + '</p></div>';
}
const v39Final0 = RENDER.final;
RENDER.final = function (s) {
  const base = v39Final0(s);
  try { return v39Banner() + base; } catch (e) { return base; }   // si el banner falla, la pantalla final sale igual
};

// ── enganche único desde render(): al abrir la final por primera vez, un estallido de celebración sobre el banner ──
function v39Escena(s) {
  if (s.type !== 'final' || v39FinalVisto[s.id]) return;
  v39FinalVisto[s.id] = true;
  const b = document.querySelector('#stage .v39-nivel[data-logrado="1"]'); if (!b || v37SinMovimiento()) return;
  const r = b.getBoundingClientRect(); v39Ult = 0; v39Estallido(r.left + r.width / 2, r.top + r.height / 2);
}
