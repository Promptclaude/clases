// ═══ v42 · GEMAS DEL MUNDO 7 EN EL MAPA DE LA MISIÓN (arte del juego «Ninja Multiplicación») ═══
//   assets/nivel7/gemas/*  → v42Gemas(): cada paso completado del mapa (v29) se vuelve una gema distinta (8 gemas que se repiten): «vas coleccionando»
//   La gema recién ganada da un salto de alegría (solo si el movimiento está permitido).
//   Temas nuevos (v42): hielo, tormenta y noche usan los fondos por bioma del juego (environment/backgrounds/themes) — ver construir_clase.py
// REGLAS (iguales a v36–v41): SOLO presentación. No escribe en `st`, no cambia nota, avance ni XP. Todo en try/catch.

const V42_GEMAS = 'asset://gemas-mundo7', V42_N = 8;
let v42Ultimo = -1;

(function () {
  const c = document.createElement('style');
  c.textContent =
    '#v29-ruta .n.ok{background:rgba(255,255,255,.1);border-color:rgba(255,255,255,.35)}' +
    '#v29-ruta .n .v42-g{display:block;width:20px;height:20px;background:url(' + V42_GEMAS + ') 0 0/160px 20px no-repeat;filter:drop-shadow(0 0 3px #fff8)}' +
    '#v29-ruta .n.nueva .v42-g{animation:v42Salto .6s cubic-bezier(.2,1.6,.4,1)}' +
    '@keyframes v42Salto{0%{transform:scale(.3) rotate(-40deg)}60%{transform:scale(1.5) rotate(10deg)}100%{transform:scale(1) rotate(0)}}' +
    'html.fx-low #v29-ruta .n.nueva .v42-g{animation:none!important}@media (prefers-reduced-motion:reduce){#v29-ruta .n.nueva .v42-g{animation:none!important}}';
  document.head.appendChild(c);
})();

function v42Gemas() {
  const r = document.getElementById('v29-ruta'); if (!r) return;
  r.querySelectorAll('.n.ok').forEach(n => {
    if (n.querySelector('.v42-g')) return;
    const i = parseInt(n.getAttribute('data-i'), 10); if (isNaN(i)) return;
    n.innerHTML = '<i class="v42-g" style="background-position:-' + (i % V42_N) * 20 + 'px 0"></i>';
    if (i === st.slide - 1 && i > v42Ultimo && !v37SinMovimiento()) n.classList.add('nueva');
  });
  v42Ultimo = Math.max(v42Ultimo, st.slide - 1);
}

// ── enganche: el mapa (v29) se repinta DESPUÉS de render(), así que las gemas se ponen justo después de cada repintado ──
(function () { const _render = render; render = function () { const out = _render.apply(this, arguments); try { v42Gemas(); } catch (e) { /* decoración */ } return out; }; })();
try { v42Gemas(); } catch (e) { /* mapa inicial */ }
function v42Escena(s) { /* las gemas se ponen en el envoltorio de render() de arriba; este enganche existe por orden y no hace nada */ }
