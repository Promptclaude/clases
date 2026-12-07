// ═══ v43 · TESOROS Y FIESTA (sprites del Mundo 7 del juego «Ninja Multiplicación») ═══
//   nivel7/objetos/obj_c_cofre_dorado_rubi → los cofres de práctica ABIERTOS (v35) se ven como un cofre dorado con rubí (el texto sigue ahí para lectores de pantalla)
//   nivel7/feedback/seleccion_anillo        → marco dorado que late alrededor del paso actual del mapa de la misión (v29)
//   nivel7/feedback/fuegos_artificiales     → fuegos en el banner «NIVEL SUPERADO» cuando la nota es 4,5 o más
//   nivel7/feedback/petalos                 → pétalos que caen en el banner cuando se supera el nivel
// REGLAS (iguales a v36–v42): SOLO presentación. No escribe en `st`, no cambia nota, avance ni XP. Todo en try/catch.
// Con «reducir movimiento» o modo ahorro (html.fx-low): los fuegos salen quietos y no hay pétalos; el anillo no late.

const V43_FUEGOS = 'asset://fx-fuegos-artificiales', V43_PETALOS = 'asset://fx-petalos', V43_ANILLO = 'asset://hud-seleccion-anillo', V43_COFRE = 'asset://tesoro-cofre-rubi';

(function () {
  const c = document.createElement('style');
  c.textContent =
    /* cofres abiertos: sprite en vez de emoji (font-size:0 conserva el texto accesible) */
    '#v35-cofre .c.ab{font-size:0;width:32px;height:30px;border:0;border-radius:0;background:url(' + V43_COFRE + ') center/contain no-repeat;box-shadow:none;filter:drop-shadow(0 0 6px #fbbf24)}' +
    /* anillo del paso actual */
    '#v29-ruta .n.ya{position:relative}#v29-ruta .n.ya::before{content:"";position:absolute;inset:-6px;background:url(' + V43_ANILLO + ') center/contain no-repeat;pointer-events:none;animation:v43Anillo 1.6s ease-in-out infinite}' +
    '@keyframes v43Anillo{0%,100%{transform:scale(.92);opacity:.75}50%{transform:scale(1.08);opacity:1}}' +
    /* fiesta del banner */
    '.v39-nivel .v43-fiesta{position:absolute;inset:0;pointer-events:none;overflow:hidden}' +
    '.v43-fiesta .fu{position:absolute;top:2px;width:84px;height:82px;background:url(' + V43_FUEGOS + ') center/contain no-repeat;opacity:.9;animation:v43Fuego 2.6s ease-out 3}.v43-fiesta .fu.a{left:4px}.v43-fiesta .fu.b{right:4px;animation-delay:.9s}' +
    '@keyframes v43Fuego{0%{transform:scale(.2);opacity:0}25%{opacity:1}60%{transform:scale(1);opacity:.95}100%{transform:scale(1.15);opacity:.25}}' +
    '.v43-fiesta .pe{position:absolute;top:-24px;width:22px;height:21px;background:url(' + V43_PETALOS + ') center/contain no-repeat;opacity:.9;animation:v43Cae 6s linear infinite}' +
    '@keyframes v43Cae{0%{transform:translate(0,0) rotate(0)}50%{transform:translate(22px,90px) rotate(160deg)}100%{transform:translate(-8px,190px) rotate(320deg);opacity:.2}}' +
    'html.fx-low #v29-ruta .n.ya::before,html.fx-low .v43-fiesta .fu{animation:none!important}html.fx-low .v43-fiesta .pe{display:none}' +
    '@media (prefers-reduced-motion:reduce){#v29-ruta .n.ya::before,.v43-fiesta .fu{animation:none!important}.v43-fiesta .pe{display:none}}';
  document.head.appendChild(c);
})();

// ── Fiesta dentro del banner «NIVEL SUPERADO»: pétalos siempre que se supera; fuegos solo con nota ≥ 4,5 ──
function v43Fiesta() {
  const nota = notaOficial(); let h = '<div class="v43-fiesta" data-test="fiesta" aria-hidden="true">';
  if (nota >= 4.5) h += '<i class="fu a" data-test="fuegos"></i><i class="fu b"></i>';
  if (!v37SinMovimiento()) for (let i = 0; i < 7; i++) h += '<i class="pe" style="left:' + (8 + i * 13) + '%;animation-delay:-' + (i * 0.85).toFixed(2) + 's"></i>';
  return h + '</div>';
}
const v43Final0 = RENDER.final;
RENDER.final = function (s) {
  const base = v43Final0(s);
  try { return /data-logrado="1"/.test(base) ? base.replace('<img class="v39-corona"', v43Fiesta() + '<img class="v39-corona"') : base; } catch (e) { return base; }   // si la fiesta falla, la final sale igual
};
