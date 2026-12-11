// ═══ v44 · INFO ENRIQUECIDA (bloques de contenido seguros) ═══
// Motivo: las clases antiguas (período 4) explican con tarjetas, listas, tablas, imágenes y desplegables; el `info` clásico solo admite un párrafo.
// Un `info` puede traer, además de `texto`, una lista `bloques`; si la trae, se pinta con ellos (el `texto` queda como resumen y para lectores de pantalla).
//   {"t":"tag","x":"MISIÓN DE LA SEMANA"}                      etiqueta corta
//   {"t":"h","x":"Subtítulo"}                                  subtítulo
//   {"t":"p","x":"Texto con **negrita** y saltos de línea"}    párrafo
//   {"t":"ul"|"ol","items":["…","…"]}                          lista
//   {"t":"destacado","x":"…"}                                  recuadro resaltado
//   {"t":"detalle","titulo":"…","x":"…"}                       desplegable (toca para ver)
//   {"t":"tabla","cols":["…"],"filas":[["…"]]}                 tabla (se desplaza sola si es ancha)
//   {"t":"img","src":"data:image/…","alt":"…"}                 imagen incrustada, o una ruta ../../recursos/imagenes/… del propio sitio (nunca una URL de internet)
// SEGURIDAD: todo texto pasa por esc(); solo **negrita** se interpreta; la imagen solo se acepta si es data:image/ o una ruta ../recursos/imagenes/… del sitio.
// REGLAS (iguales a v36–v43): solo presentación; no toca `st`, nota, avance ni XP.

(function () {
  const c = document.createElement('style');
  c.textContent =
    '.v44-tag{display:inline-block;background:var(--v44-tag,#6d28d9);color:#fff;font-weight:800;font-size:.72rem;letter-spacing:.05em;padding:3px 10px;border-radius:99px;margin:6px 0}' +
    '.v44-h{margin:10px 0 4px;font-size:1.02rem}.v44-p{line-height:1.55;margin:6px 0}' +
    '.v44-l{margin:6px 0 6px 1.2em;padding:0;line-height:1.5}.v44-l li{margin:3px 0}' +
    '.v44-dest{background:#fffbe6;color:#1f2937;border:2px solid #fbbf24;border-radius:12px;padding:8px 12px;margin:8px 0;line-height:1.5}' +
    '.v44-det{border:2px solid rgba(255,255,255,.28);border-radius:12px;padding:6px 10px;margin:8px 0}.v44-det summary{cursor:pointer;font-weight:800;min-height:32px}' +
    '.v44-tw{overflow-x:auto;margin:8px 0}.v44-t{border-collapse:collapse;width:100%;font-size:.9rem}.v44-t th,.v44-t td{border:1px solid rgba(255,255,255,.3);padding:6px 8px;text-align:left}.v44-t th{background:rgba(255,255,255,.14)}' +
    '.v44-img{display:block;max-width:100%;height:auto;margin:8px auto;border-radius:12px}';
  document.head.appendChild(c);
})();

const V44_IMG = /^(?:data:image\/[a-z+]+;base64,[A-Za-z0-9+\/=]+|(?:\.\.\/)+recursos\/imagenes\/[A-Za-z0-9_\/.-]+\.(?:webp|png|jpe?g|gif|svg))$/;   // incrustada, o un archivo compartido del propio sitio (nunca una URL de internet)
function v44Inline(t) { return esc(t).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/\n/g, '<br>'); }
function v44Bloque(b) {
  if (!b || typeof b !== 'object') return '';
  const items = a => (Array.isArray(a) ? a : []).map(x => '<li>' + v44Inline(x) + '</li>').join('');
  switch (b.t) {
    case 'tag': return '<div class="v44-tag">' + esc(b.x) + '</div>';
    case 'h': return '<h3 class="v44-h">' + esc(b.x) + '</h3>';
    case 'p': return '<p class="v44-p">' + v44Inline(b.x) + '</p>';
    case 'ul': return '<ul class="v44-l">' + items(b.items) + '</ul>';
    case 'ol': return '<ol class="v44-l">' + items(b.items) + '</ol>';
    case 'destacado': return '<div class="v44-dest">' + v44Inline(b.x) + '</div>';
    case 'detalle': return '<details class="v44-det"><summary>' + esc(b.titulo) + '</summary><p class="v44-p">' + v44Inline(b.x) + '</p></details>';
    case 'tabla': return '<div class="v44-tw" role="region" tabindex="0" aria-label="Tabla"><table class="v44-t"><thead><tr>' + (b.cols || []).map(x => '<th scope="col">' + esc(x) + '</th>').join('') + '</tr></thead><tbody>' +
      (b.filas || []).map(f => '<tr>' + (Array.isArray(f) ? f : []).map(x => '<td>' + v44Inline(x) + '</td>').join('') + '</tr>').join('') + '</tbody></table></div>';
    case 'img': return V44_IMG.test(String(b.src)) ? '<img class="v44-img" src="' + esc(b.src) + '" alt="' + esc(b.alt || '') + '">' : '';
    default: return '';
  }
}
const v44Info0 = RENDER.info;
RENDER.info = function (s) {
  if (!Array.isArray(s.bloques) || !s.bloques.length) return v44Info0(s);
  try { return '<h2>' + esc(s.titulo) + '</h2>' + s.bloques.map(v44Bloque).join('') + (s.aria ? '<img src="' + esc(s.aria) + '" alt="ARIA explica" width="190">' : ''); }
  catch (e) { return v44Info0(s); }   // si un bloque raro falla, se muestra el texto simple
};
