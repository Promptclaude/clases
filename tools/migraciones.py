"""
migraciones.py — cambios AUTOMÁTICOS a los datos de una clase ya hecha, cuando el prompt/motor evoluciona.

Regla de oro: **nunca tocan el contenido pedagógico** (slides, preguntas, textos, orden, claseId). Solo añaden o ajustan
campos de `meta` que el motor nuevo sabe aprovechar. actualizar_clases.py comprueba que `slides` quede idéntico.

  MIGRACIONES: obligatorias. Se aplican siempre a clases hechas con un motor anterior a la versión indicada.
               Se agregan aquí cuando un cambio del prompt necesita un campo nuevo en `meta` para que las clases viejas sigan funcionando.
  MEJORAS:     opcionales (actualizar_clases.py --mejoras). Hacen la clase más vistosa sin cambiar la lección.

Cómo agregar una: escribe una función  f(datos) -> lista de textos describiendo lo que cambió (vacía si no hizo nada)  y regístrala abajo.
Cada función debe ser idempotente (aplicarla dos veces no cambia nada la segunda).
"""
import re, unicodedata, zlib

TEMAS = ('espacio', 'oceano', 'bosque', 'volcan', 'dulce', 'desierto', 'hielo', 'tormenta', 'noche', 'selva')
PALABRAS = [   # el orden importa: gana el primero que encuentre una coincidencia en título + historia + DBA
    ('oceano', r'\b(mar|oceano|pez|peces|barco|marino|agua)\b'), ('selva', r'\b(selva|jungla|amazonas|tropical|loro|mono|monos|jaguar)\b'), ('bosque', r'\b(bosque|arbol|arboles|huerta|granja|animal|animales|planta|plantas)\b'),
    ('dulce', r'\b(dulce|dulces|pizza|pizzeria|fruta|frutas|helado|torta|cocina|feria|fracciones?)\b'), ('desierto', r'\b(desierto|camello|arena|tienda|precio|precios|mercado)\b'),
    ('volcan', r'\b(volcan|lava|fuego|millones|millon)\b'), ('hielo', r'\b(hielo|polo|invierno|frio|pinguino)\b'),
    ('tormenta', r'\b(tormenta|rayo|trueno|energia|electricidad)\b'), ('noche', r'\b(noche|luna|misterio|detective|detectives|sombra)\b'),
    ('espacio', r'\b(espacio|planeta|planetas|estrella|cohete|computador|digital|internet|robot|datos|portal)\b')]

def _plano(s): return re.sub(r'[^a-z0-9 ]+', ' ', unicodedata.normalize('NFD', str(s).lower()).encode('ascii', 'ignore').decode())

def mejora_tema(d):
    m = d.setdefault('meta', {})
    if m.get('tema') in TEMAS: return []
    texto = _plano(' '.join([m.get('titulo', ''), m.get('dba', '')] + [str(x) for x in m.get('historia', [])]))
    tema = next((t for t, rx in PALABRAS if re.search(rx, texto)), TEMAS[zlib.crc32(str(m.get('claseId', '')).encode()) % len(TEMAS)])
    m['tema'] = tema; return [f'meta.tema = «{tema}» (automático; cámbialo en meta.tema si prefieres otro)']

MIGRACIONES = []   # [(motor_menor_que, 'id', funcion)] — vacío: hasta ahora todo campo nuevo del prompt ha sido opcional
MEJORAS = [('tema', mejora_tema)]

def aplicar(datos, motor_anterior, con_mejoras=False):
    """Devuelve la lista de cambios hechos a `datos` (se modifica en el sitio). `motor_anterior`: tupla de enteros o None."""
    cambios = []
    for menor, _id, f in MIGRACIONES:
        if motor_anterior is None or motor_anterior < menor: cambios += f(datos)
    if con_mejoras:
        for _id, f in MEJORAS: cambios += f(datos)
    return cambios
