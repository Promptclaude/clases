// ═══ v40 · MUNDO VIVO (arte y lógica del juego «Ninja Multiplicación» llevados a las clases) ═══
//   assets/environment/sky/clouds/*   → v40Capas(): nubes en 2 capas que derivan solas y se desplazan con el avance (parallax); las montañas del tema (v37) también
//   assets/ui/hud/pantalla/esquina_roja_*  → v40Peligro(): 4 esquinas rojas cuando queda 1 oportunidad en una actividad evaluable
//   assets/ui/hud/progreso/progreso_marco  → barra de progreso con shuriken en los extremos (borde en 3 partes, ancho libre)
//   ARIA (poses v2 en versión ligera)      → v40Aria(): mascota reactiva con globo (racha, error, subida de nivel, vida baja)
//   poderes (iconos del juego)             → el botón «🆘 No me sale» se vuelve un poder de ayuda con aura (el texto no cambia)
//   (nuevo) música de ambiente suave generada con WebAudio (sin archivos), apagada por defecto, con botón 🎵 en los ajustes
//   (nuevo) aviso «Sin internet»: la clase ya es un solo archivo y funciona sin conexión; el aviso tranquiliza al estudiante
// REGLAS (iguales a v36–v39): SOLO presentación. No escribe en `st`, no cambia nota, avance ni XP. Todo en try/catch.
// Con «reducir movimiento» o modo ahorro (html.fx-low): sin nubes, sin latido, sin música animada; las esquinas de peligro salen quietas.

const V40_NUBES = 'asset://fx-nubes-franja', V40_PELIGRO = 'asset://hud-peligro-esquina', V40_MARCO = 'asset://hud-progreso-marco', V40_PODER_AYUDA = 'asset://poder-gravedad';
const V40_ARIA = { celebra: 'asset://aria-mini-celebra', piensa: 'asset://aria-mini-piensa', pulgar: 'asset://aria-mini-pulgar', senala: 'asset://aria-mini-senala' };
let v40Racha = 0, v40AriaUlt = 0, v40Fallos = 0, v40AvisoVida = -1, v40Mus = null;

(function () {
  const c = document.createElement('style');
  c.textContent =
    /* capas de nubes (parallax): .cap se mueve con el avance, .n deriva sola */
    '#v40-capas{position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden}#v40-capas .cap{position:absolute;left:0;right:0;transition:transform .9s ease-out}' +
    '#v40-capas .n{height:100%;background-image:url(' + V40_NUBES + ');background-repeat:repeat-x;background-size:auto 100%;animation:v40Deriva var(--t) linear infinite}' +
    '#v40-capas .c1{top:5vh;height:80px;opacity:.28;transform:translateX(calc(var(--p,0) * -4vw))}#v40-capas .c1 .n{--t:150s;--w:850px}' +
    '#v40-capas .c2{top:20vh;height:120px;opacity:.42;transform:translateX(calc(var(--p,0) * -10vw))}#v40-capas .c2 .n{--t:95s;--w:1270px}' +
    '@keyframes v40Deriva{to{background-position-x:calc(var(--w) * -1)}}#v37-fondo{transition:background-position .9s ease-out}' +
    /* esquinas de peligro */
    '#v40-peligro{position:fixed;inset:0;z-index:40;pointer-events:none}#v40-peligro i{position:absolute;width:min(26vmin,190px);height:min(26vmin,190px);background:url(' + V40_PELIGRO + ') center/contain no-repeat;opacity:.4}' +
    '#v40-peligro i:nth-child(1){left:0;top:0}#v40-peligro i:nth-child(2){right:0;top:0;transform:scaleX(-1)}#v40-peligro i:nth-child(3){left:0;bottom:0;transform:scaleY(-1)}#v40-peligro i:nth-child(4){right:0;bottom:0;transform:scale(-1,-1)}' +
    '#v40-peligro.late i{animation:v40Peligro 1.1s ease-in-out 4}@keyframes v40Peligro{0%,100%{opacity:.25}50%{opacity:.85}}' +
    /* barra de progreso con marco del juego: extremos con shuriken, centro estirable */
    '#progreso{height:22px;margin:6px 2px;padding:0;border:solid transparent;border-width:0 22px;border-image:url(' + V40_MARCO + ') 0 53 0 53 fill / 0 22px / 0 stretch;background:none;border-radius:0;overflow:hidden}#progreso i{height:calc(100% - 8px);margin:4px 0;border-radius:99px}' +
    /* ayuda como poder */
    '.btn-rescate{display:inline-flex;align-items:center;justify-content:center;gap:8px;animation:v40Pop .5s cubic-bezier(.2,1.6,.4,1) both}.btn-rescate::before{content:"";flex:none;width:30px;height:30px;background:url(' + V40_PODER_AYUDA + ') center/contain no-repeat;border-radius:50%;filter:drop-shadow(0 0 6px #FFB800);animation:v40Aura 1.8s ease-in-out infinite}' +
    '@keyframes v40Pop{from{transform:scale(.6);opacity:0}to{transform:scale(1);opacity:1}}@keyframes v40Aura{0%,100%{filter:drop-shadow(0 0 3px #FFB800)}50%{filter:drop-shadow(0 0 10px #ffe27a)}}' +
    /* mascota reactiva (a la izquierda: la ARIA de esquina del motor sigue a la derecha) */
    '.v40-aria{position:fixed;left:8px;bottom:84px;z-index:44;pointer-events:none;display:flex;align-items:flex-end;gap:6px;max-width:min(78vw,290px);animation:v40Entra .35s both}.v40-aria img{width:84px;height:auto;flex:none;filter:drop-shadow(0 3px 5px #0008)}' +
    '.v40-aria span{background:#fff;color:#1b1b3a;font-weight:800;font-size:.86rem;line-height:1.25;padding:8px 10px;border-radius:14px 14px 14px 2px;border:2px solid #3b1585;box-shadow:0 3px 0 #3b158566;margin-bottom:18px}' +
    '@keyframes v40Entra{from{transform:translateY(24px);opacity:0}to{transform:none;opacity:1}}' +
    /* aviso sin internet */
    '#v40-red{position:fixed;top:6px;left:50%;transform:translateX(-50%);z-index:80;max-width:92vw;background:#1b1b3a;color:#fff;border:2px solid #FFB800;border-radius:12px;padding:6px 12px;font-weight:700;font-size:.82rem;text-align:center;box-shadow:0 4px 12px #0007}' +
    '#v40-red[hidden]{display:none}#v37-ajustes button[data-test=ajuste-musica]{font-size:inherit}' +
    'html.fx-low #v40-peligro.late i,html.fx-low .btn-rescate,html.fx-low .btn-rescate::before,html.fx-low .v40-aria{animation:none!important}' +
    '@media (prefers-reduced-motion:reduce){#v40-peligro.late i,.btn-rescate,.btn-rescate::before,.v40-aria{animation:none!important}#v40-capas .n{animation:none!important}}';
  document.head.appendChild(c);
})();

// ── 1) Escena con capas (parallax): nubes + montañas del tema se mueven con el avance de la misión ──
function v40Capas() {
  if (v37SinMovimiento()) { const o = document.getElementById('v40-capas'); if (o) o.remove(); return; }
  let cap = document.getElementById('v40-capas');
  if (!cap) {
    cap = document.createElement('div'); cap.id = 'v40-capas'; cap.setAttribute('aria-hidden', 'true');
    cap.innerHTML = '<div class="cap c1"><div class="n"></div></div><div class="cap c2"><div class="n"></div></div>';
    document.body.insertBefore(cap, document.body.firstChild);
  }
  const p = SL.length > 1 ? Math.min(1, Math.max(0, st.slide / (SL.length - 1))) : 0;
  cap.style.setProperty('--p', p.toFixed(3));
  const f = document.getElementById('v37-fondo'); if (f) f.style.backgroundPosition = 'calc(50% - ' + Math.round(p * 70) + 'px) bottom';
}

// ── 2) Esquinas de peligro: 1 oportunidad restante en una actividad evaluable (suave: late 4 veces y se queda quieta) ──
function v40Peligro(s) {
  const quedan = MAX_VIDAS - st.vidasUsadas, debe = quedan <= 1 && TIPOS_EVALUABLES.indexOf(s.type) >= 0 && notaOficial() < 5;
  let el = document.getElementById('v40-peligro');
  if (!debe) { if (el) el.remove(); return; }
  if (el) return;
  el = document.createElement('div'); el.id = 'v40-peligro'; el.setAttribute('aria-hidden', 'true'); el.setAttribute('data-test', 'peligro');
  el.className = v37SinMovimiento() ? '' : 'late'; el.innerHTML = '<i></i><i></i><i></i><i></i>'; document.body.appendChild(el);
}

// ── 3) ARIA reactiva: globo con ánimo según lo que pasa (nunca regaña; nunca tapa los botones: no recibe toques) ──
const V40_ANIMO = ['Casi… respira y léelo otra vez.', 'Los errores también enseñan: ¡inténtalo con calma!', '¡Tú puedes! Fíjate bien en la pista.'];
function v40Aria(pose, texto, forzar) {
  const t = Date.now(); if (!forzar && t - v40AriaUlt < 4500) return; v40AriaUlt = t;
  document.querySelectorAll('.v40-aria').forEach(n => n.remove());
  const d = document.createElement('div'); d.className = 'v40-aria'; d.setAttribute('role', 'status'); d.setAttribute('data-test', 'aria-reactiva'); d.setAttribute('data-pose', pose);
  d.innerHTML = '<img src="' + V40_ARIA[pose] + '" alt=""><span>' + esc(texto) + '</span>'; document.body.appendChild(d);
  setTimeout(() => d.remove(), 4200);
}
(function () {
  if (typeof Juego === 'undefined' || Juego._v40) return;
  const original = Juego.evento; Juego._v40 = true;
  Juego.evento = function (nombre, datos) {
    const r = original.call(Juego, nombre, datos);
    try {
      if (nombre === 'acierto') { v40Racha++; v40Fallos = 0; if (v40Racha === 3 || v40Racha % 5 === 0) v40Aria('celebra', '¡' + v40Racha + ' seguidas! ¡Imparable!'); else if (v40Racha === 8) v40Aria('pulgar', '¡Así se hace!'); }
      else if (nombre === 'casi') { v40Racha = 0; v40Aria('piensa', V40_ANIMO[v40Fallos++ % V40_ANIMO.length]); }
      else if (nombre === 'nivel') v40Aria('pulgar', '¡Subiste de nivel!', true);
    } catch (e) { /* la mascota nunca rompe la clase */ }
    return r;
  };
})();

// ── 4) Música de ambiente (WebAudio, sin archivos): acorde suave + notas pentatónicas lentas. Apagada por defecto; solo si el sonido está activo ──
function v40MusicaParar() {
  if (!v40Mus) return; const m = v40Mus; v40Mus = null;
  try { clearInterval(m.iv); const t = m.ctx.currentTime; m.g.gain.cancelScheduledValues(t); m.g.gain.setValueAtTime(m.g.gain.value, t); m.g.gain.linearRampToValueAtTime(0, t + .8); setTimeout(() => { m.os.forEach(o => { try { o.stop(); } catch (e) { /* ya parado */ } }); }, 900); } catch (e) { /* idem */ }
}
function v40MusicaIniciar() {
  if (v40Mus || !sonidoActivo) return false;
  const ctx = crearAudio(); if (!ctx) return false;
  try {
    if (ctx.state === 'suspended' && ctx.resume) ctx.resume();
    const g = ctx.createGain(), f = ctx.createBiquadFilter(), lfo = ctx.createOscillator(), lg = ctx.createGain(), os = [lfo];
    f.type = 'lowpass'; f.frequency.value = 800; lfo.frequency.value = .07; lg.gain.value = 260; lfo.connect(lg); lg.connect(f.frequency);
    g.gain.value = 0; g.gain.linearRampToValueAtTime(.05, ctx.currentTime + 3); f.connect(g); g.connect(ctx.destination);
    [110, 164.81, 261.63, 392].forEach((hz, i) => { const o = ctx.createOscillator(); o.type = i % 2 ? 'sine' : 'triangle'; o.frequency.value = hz; o.detune.value = (i - 1.5) * 4; o.connect(f); o.start(); os.push(o); });
    lfo.start();
    const nota = [440, 523.25, 587.33, 659.25, 783.99, 659.25, 523.25, 587.33]; let k = 0;
    const iv = setInterval(() => { try { const o = ctx.createOscillator(), n = ctx.createGain(), t = ctx.currentTime; o.type = 'sine'; o.frequency.value = nota[k++ % nota.length]; n.gain.setValueAtTime(0, t); n.gain.linearRampToValueAtTime(.025, t + .05); n.gain.exponentialRampToValueAtTime(.0001, t + 2.4); o.connect(n); n.connect(g); o.start(t); o.stop(t + 2.5); } catch (e) { /* una nota perdida no importa */ } }, 5200);
    v40Mus = { ctx, g, os, iv }; return true;
  } catch (e) { v40Mus = null; return false; }
}
function v40BotonMusica() {
  const box = document.getElementById('v37-ajustes'); if (!box || box.querySelector('[data-test=ajuste-musica]')) return;
  const b = document.createElement('button'); b.type = 'button'; b.setAttribute('data-test', 'ajuste-musica'); b.title = 'Música de ambiente';
  const pintar = () => { const on = !!v40Mus; b.textContent = on ? '🎵' : '🎶'; b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', 'Música de ambiente: ' + (on ? 'activada' : 'apagada')); };
  b.addEventListener('click', () => { if (v40Mus) v40MusicaParar(); else v40MusicaIniciar(); pintar(); });
  document.addEventListener('click', e => { const s = e.target.closest && e.target.closest('[data-test=ajuste-sonido]'); if (s) setTimeout(() => { if (!sonidoActivo) v40MusicaParar(); pintar(); }, 0); }, true);
  document.addEventListener('visibilitychange', () => { if (document.hidden) { v40MusicaParar(); pintar(); } });
  box.appendChild(b); pintar();
}

// ── 5) Aviso «Sin internet» (la clase es un solo archivo: sigue funcionando y el avance queda en este equipo) ──
function v40Red() {
  let el = document.getElementById('v40-red');
  if (!el) {
    el = document.createElement('div'); el.id = 'v40-red'; el.setAttribute('role', 'status'); el.setAttribute('data-test', 'sin-internet'); el.hidden = true;
    el.textContent = '📴 Sin internet: la clase sigue funcionando y tu avance se guarda en este equipo.'; document.body.appendChild(el);
    window.addEventListener('offline', () => { el.hidden = false; }); window.addEventListener('online', () => { el.hidden = true; });
  }
  el.hidden = navigator.onLine !== false;
}

// ── enganche único desde render() ──
function v40Escena(s) {
  try { v40Capas(); } catch (e) { /* las capas son decoración */ }
  try { v40Peligro(s); } catch (e) { /* idem */ }
  try { v40BotonMusica(); } catch (e) { /* idem */ }
  try { v40Red(); } catch (e) { /* idem */ }
  try { const quedan = MAX_VIDAS - st.vidasUsadas; if (quedan === 1 && TIPOS_EVALUABLES.indexOf(s.type) >= 0 && v40AvisoVida !== st.vidasUsadas) { v40AvisoVida = st.vidasUsadas; v40Aria('senala', 'Te queda 1 oportunidad: ¡con calma!', true); } } catch (e) { /* idem */ }
}
