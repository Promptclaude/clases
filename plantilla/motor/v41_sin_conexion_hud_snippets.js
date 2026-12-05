// ═══ v41 · SIN CONEXIÓN DE VERDAD + HUD ANIMADO (arte del juego «Ninja Multiplicación») ═══
//   sw.js (raíz del repo)                       → v41SwRegistro(): si la clase se abre desde un sitio web (http/https), se registra el service worker
//                                                  y la clase se guarda sola para abrirse sin internet. Abierta como archivo (file://) no aplica y no estorba.
//   nivel1/animados/shuriken_espiritual_8       → marca animada (8 cuadros con fuego) en la punta de la barra de progreso: «aquí vas»
//   (nuevo) corazón de la última oportunidad    → la última oportunidad late más rápido (con calma: 3 veces y se queda quieta)
// Ruta del service worker: <meta name="clase-sw" content="/clases/sw.js"> en la clase, o meta.sw en datos.json; si no, se deduce
// para clases publicadas dentro de /plantilla/ (…/clases/plantilla/ejemplos/x.html → …/clases/sw.js). Sin ruta no se registra nada.
// REGLAS (iguales a v36–v40): SOLO presentación. No escribe en `st`, no cambia nota, avance ni XP. Todo en try/catch.

const V41_SHURIKEN = 'asset://fx-shuriken-espiritual';
let v41SwHecho = false, v41AvisoSw = false;

(function () {
  const c = document.createElement('style');
  c.textContent =
    '#progreso{position:relative;overflow:visible}#progreso i{overflow:hidden}' +
    '#progreso .v41-marca{position:absolute;top:50%;width:34px;height:36px;margin:-18px 0 0 -17px;pointer-events:none;background:url(' + V41_SHURIKEN + ') 0 0/272px 36px no-repeat;transition:left .4s;animation:v41Gira .8s steps(8) infinite}' +
    '@keyframes v41Gira{to{background-position:-272px 0}}' +
    '#vidas-hud.v41-ultima img[alt="oportunidad disponible"]{animation:v41Late .7s ease-in-out 5}@keyframes v41Late{0%,100%{transform:scale(1)}50%{transform:scale(1.25)}}' +
    'html.fx-low #progreso .v41-marca,html.fx-low #vidas-hud.v41-ultima img{animation:none!important}' +
    '@media (prefers-reduced-motion:reduce){#progreso .v41-marca,#vidas-hud.v41-ultima img{animation:none!important}}';
  document.head.appendChild(c);
})();

// ── 1) Service worker: la clase se guarda sola para abrirse sin internet (solo desde un sitio web) ──
function v41RutaSw() {
  const m = document.querySelector('meta[name="clase-sw"]'); if (m && m.content) return m.content;
  if (CONFIG_CLASE.sw) return String(CONFIG_CLASE.sw);
  const i = location.pathname.indexOf('/plantilla/'); return i >= 0 ? location.pathname.slice(0, i) + '/sw.js' : '';
}
function v41SwMensaje(d) {
  if (d && d.tipo === 'guardado' && !v41AvisoSw) { v41AvisoSw = true; showToast('✅ Esta clase quedó guardada: la puedes abrir sin internet'); }
}
function v41SwRegistro() {
  if (v41SwHecho) return false; v41SwHecho = true;
  try {
    if (!('serviceWorker' in navigator) || !/^https?:$/.test(location.protocol)) return false;
    const ruta = v41RutaSw(); if (!ruta) return false;
    const sw = navigator.serviceWorker;
    sw.addEventListener('message', e => { try { v41SwMensaje(e.data); } catch (x) { /* el aviso es opcional */ } });
    sw.register(ruta).then(() => sw.ready).then(reg => {
      const w = (reg && reg.active) || sw.controller; if (w) w.postMessage({ tipo: 'guardar', url: location.href.split('#')[0] });
    }).catch(() => { /* sin service worker la clase funciona igual */ });
    return true;
  } catch (e) { return false; }
}

// ── 2) Marca animada en la barra de progreso + corazón de la última oportunidad ──
function v41Hud(s) {
  const prog = document.getElementById('progreso'); if (!prog) return;
  let m = prog.querySelector('.v41-marca'); if (!m) { m = document.createElement('b'); m.className = 'v41-marca'; m.setAttribute('aria-hidden', 'true'); m.setAttribute('data-test', 'marca-progreso'); prog.appendChild(m); }
  m.style.left = Math.round(((st.slide + 1) / TOT) * 100) + '%';
  const v = document.getElementById('vidas-hud'); if (v) v.classList.toggle('v41-ultima', MAX_VIDAS - st.vidasUsadas === 1 && TIPOS_EVALUABLES.indexOf(s.type) >= 0);
}

// ── enganche único desde render() ──
function v41Escena(s) {
  try { v41Hud(s); } catch (e) { /* decoración */ }
  try { v41SwRegistro(); } catch (e) { /* idem */ }
}
