# Historial de cambios (versión vigente: v26 + módulo 33)

> Las versiones anteriores del prompt (v24, v25) ya no están en el repositorio. Se pueden recuperar con `git checkout archivo-v24-v25`.

## v45 — Botín y desvanecimiento (objetos del Mundo 7 + tema selva)
- **Qué trae** (`plantilla/motor/v45_botin_desvanece_snippets.js`, `MOTOR_VERSION = '45.0'`):
  - **Desvanecimiento al acertar:** junto al estallido mágico (v39) se disuelve un anillo de gemas, un destello en cruz o una espiral (rotan para que no se repita el mismo). Un solo efecto a la vez; con «reducir movimiento» o modo ahorro no sale.
  - **Botín en la pantalla final**, bajo el banner «NIVEL SUPERADO»: **reloj de arena** (superar el nivel, 3,0 o más), **poción verde** (4,0 o más) y **escudo de cristal** (terminar sin gastar ninguna oportunidad). Lo ganado brilla y flota; lo que falta sale en silueta con la pista de cómo conseguirlo, para dar ganas de volver a intentarlo. Cada objeto se gana por una condición real de la nota o de las oportunidades: el botín es honesto.
  - **Tema nuevo `selva`** (`meta.tema`: ahora 10 opciones) con el fondo de montañas de la selva del juego, paleta propia y luciérnagas verdes. La migración automática de tema lo elige para historias con selva, jungla o animales tropicales (antes «selva» caía en `bosque`).
- **Banco:** +7 imágenes en `juego/` (`fondo-selva`, `tesoro-escudo-cristal`, `tesoro-reloj-arena`, `tesoro-pocion-verde`, `fx-desvanece-anillo`, `fx-desvanece-cruz`, `fx-desvanece-espiral`; 15–65 KB).
- **Pruebas:** T45 en el e2e (botín por condición real, honesto si se responde todo mal, sin duplicar, sin movimiento) y `prueba_temas.py` ahora cubre `selva`. Solo presentación: no toca nota, avance ni lo guardado.
- **Pendiente (siguientes ideas del juego):** personajes del Mundo 12 (Oni, farolillos que se apagan) como jefe de la evaluación final, estela del kunai al enviar una respuesta y más objetos del Mundo 7 (kunai, pergamino dorado, mapa del tesoro) como botín por logros de racha.

## Motor único: perfil Aula (`meta.perfil = "aula-p4"`)
- **Las capas del repo de clases pasan al motor del creador** (`plantilla/motor/perfil_aula/`): diseño de juego a pantalla completa con mapa de la misión lateral y ARIA (`herramientas/v38.js`), **previa y pasos** en las lecturas, autoguardado garantizado + menú del estudiante + panel docente (`v39.js`), y nota gigante + reintento solo por lo que cuenta (`v40.js`). El `info` con `bloques` (v44) sigue funcionando dentro del perfil.
- **Constructor:** `meta.perfil` activa las capas, el estilo `aula-juego-v38.css` y los scripts compartidos del Aula (minijuego, cuadernos, jefe, visual) con `?v=` = huella del archivo (`--recursos-dir`, así el navegador recarga solo lo que cambió). La **clave docente no vive en este repo**: se pasa con `--clave-docente ARCHIVO` (sin ella el constructor se niega). `meta.h1`, `meta.sub` y `meta.tituloPagina` permiten conservar la bienvenida y el título de pestaña publicados.
- **Actualizador:** reconoce las clases hechas con el constructor del repo de clases (estilo del Aula + mapa lateral), les pone el perfil y las reconstruye con el motor vigente conservando bienvenida, título, clave y piezas del sitio. Nuevas opciones `--clave-docente` y `--recursos-dir` (por defecto `CARPETA/herramientas/clave_docente.txt` y `CARPETA/recursos`).
- **`tools/paridad_clases.js`:** compara una clase publicada con su reconstrucción (mismos elementos, ids y globales del Aula en cada diapositiva y errores nuevos). Resultado con las semanas 1 y 2 de Aritmética 4° del repo de clases: paridad completa (31 diapositivas, 0 errores nuevos).
- **Auditor:** acepta `meta.h1` como título de la bienvenida. **Prompt:** el módulo 44 describe `meta.perfil`, `previa` y `pasos`; el tope de la prueba de tamaño sube a 27.500 tokens (el presupuesto real sigue siendo 34.000).
- **Pruebas:** `pruebas/prueba_perfil_aula.js` (20 comprobaciones: previa que bloquea, pasos, mapa, menú, autoguardado, nota gigante, reintento, clave) y `pruebas/prueba_actualizador_perfil.py` (7).
- **Para el repo de clases (siguiente paso, no se hizo aquí):** cuando se quiera, `herramientas/construir_clase.py` puede llamar a este constructor con `--clave-docente` y `--recursos-dir`, y se puede retirar `proteger_clases.py` del flujo diario: las semanas con perfil Aula se actualizan solas sin perder su diseño.

## v44 — Info enriquecida + importador de clases antiguas
- **Motor 44.0** (`plantilla/motor/v44_info_rica_snippets.js`): un `info` puede traer `bloques` (`tag`, `h`, `p` con **negrita**, `ul`/`ol`, `destacado`, `detalle` desplegable, `tabla`, `img`). Todo texto se escapa; la imagen solo se acepta si es `data:image/` o una ruta `../recursos/imagenes/…` del propio sitio.
- **`tools/importar_clase_antigua.py`** (+ `tools/extraer_clase_antigua.js`, usa `acorn` y `jsdom`): convierte las clases del formato antiguo al formato de datos conservando el contenido. Se probó con las 25 clases del período 4 del repo de clases: las 25 se convierten y pasan auditor + prueba de humo con los scripts del Aula/minijuegos cargados.
- **`meta.origen: "importada"`:** el auditor avisa (no bloquea) por más de 2 `info` seguidas y por marcas de terceros, porque respeta el contenido ya publicado. Se sugiere revisar las 4 clases que mencionan «Free Fire».
- **Actualizador:** `injertar` deja `aula-sync.js` primero en la cabeza; la zona de cada pieza del sitio se decide por `</head>`. **`subir_version.py`** también actualiza README y la guía; **`prueba_clase_e2e.js`** toma la versión esperada del motor (ya no hay que editarla).
- **Pruebas:** `pruebas/prueba_importador.py` (14 comprobaciones); la prueba del actualizador se dividió en `prueba_actualizador.py` y `prueba_actualizador_mejoras.py`.
- **Límites conocidos de lo importado:** el DBA se deriva del tema cuando la clase antigua no lo tenía; el «por qué» de las respuestas incorrectas es genérico («No es esa» + la retroalimentación original); el nivel de cada pregunta se asigna por posición; el tema visual es automático; se pierde el color del texto (la negrita se conserva).

## Clases que se actualizan solas (sin cambiar la lección)
- **`tools/actualizar_clases.py` v2:** reconstruye con los mismos datos, conserva el `<title>` publicado, exige `slides` y `claseId` idénticos, pasa auditor + prueba de humo y solo entonces reemplaza; si algo falla, la clase queda intacta y se informa el motivo. Opciones `--revisar`, `--mejoras`, `--informe ESTADO.md`. Distingue «formato antiguo» (clases `semanaN_…` sin datos) de índices y portadas.
- **`tools/migraciones.py`:** migraciones obligatorias y mejoras opcionales a `meta` (hoy: tema visual automático si falta). Nunca tocan la lección.
- **`tools/prueba_humo.js`:** recorre todas las slides de una clase en ~5 s sin errores de JavaScript. **`construir_clase.py`** gana `--estampar` y `--titulo-de`. `prueba_humo.js --externos` carga también los scripts del sitio.
- **`ci-clases/actualizar-clases.yml`:** flujo diario para el repo de clases alojadas (toma la última versión de este repo, actualiza, guarda `ESTADO_CLASES.md` y hace el commit).
- **Conserva las piezas del sitio** que ya tenía cada clase (scripts del Aula `aula-sync/config/contexto`, minijuegos `aula-minijuego*.js`, estilo del Aula): las reinyecta donde estaban, con su `?v=` original, y verifica con ellas cargadas que no fallen con el motor nuevo. Se descubrió al probar con las clases reales del repo de clases: sin esto la reconstrucción las habría desconectado del Aula.
- **El flujo diario** encadena, después de actualizar, `herramientas/optimizar_imagenes.py` y `herramientas/crear_manifiesto.py` del repo de clases (las clases quedan en ~0,25 MB y la lista de «Sin internet» al día).
- **Auditor:** el título de pestaña acepta la convención «Semana N · Tema · Materia G° · Período P» además del título completo; ya no se cae con clases sin imágenes incrustadas.
- **Pruebas:** `pruebas/prueba_actualizador.py` (16 comprobaciones: lección idéntica, título conservado, rechazo seguro, formato antiguo, mejoras, piezas del Aula/minijuegos conservadas).

## Blindaje de versiones (el prompt viejo ya no puede producir una clase «aceptada»)
- **Sello obligatorio `meta.promptVersion`:** `construir_clase.py` rechaza (código 3) un `datos.json` sin el sello o con otra versión, y el auditor lo exige. Con `--datos-de` (migrar una clase vieja) la herramienta estampa la versión vigente.
- **`tools/subir_version.py`:** sube motor, sellos de los ejemplos, `package.json` y regenera el prompt en un solo paso. **`tools/actualizar_clases.py`:** reconstruye las clases desactualizadas (`--revisar` solo informa).
- **Cada clase** lleva `<meta name="generator" content="Prompt Maestro de Clases X.Y">`.
- **Pruebas:** `pruebas/prueba_version.py` (versión única, sello, rechazo de prompt viejo) y el flujo de CI de la rama `ci-pruebas` ya fusionado (`.github/workflows/pruebas.yml`, `requirements.txt`) con comprobaciones de prompt, módulo 44 y clases al día.
- **Módulos 30–32** renombrados por tema (sin `v24`/`v25`/`v26` en el nombre). Ramas `limpieza-contradicciones` y `mejoras-v38` archivadas como etiquetas `archivo-…` (recuperables con `git checkout archivo-NOMBRE`).

## Limpieza de versiones (para que nadie cree clases con un prompt viejo)
- **Una sola versión visible:** el prompt lleva estampada la versión del motor (hoy **43.0**) en su primera línea y en el bloque `LECTURA:` que Claude debe mostrar al empezar; si muestra otro número, es una copia vieja.
- **Eliminados** `Prompt_Maestro_Clases_v26_COMPLETO.md` (644 KB, el prompt viejo que el README llamaba «vigente») y `MIGRACION_v26_a_v27.md` (la migración ya está hecha). Siguen en el historial de git.
- **El núcleo del prompt** pasó de `Prompt_Maestro_Clases_v27_NUCLEO.md` a `prompt-modulos/00_nucleo.md` (ya no es una «propuesta»).
- **README y guía docente** corregidos: dicen cuál es el único prompt vigente, dan el enlace directo al archivo y explican qué hacer si el asistente lee una copia guardada. `package.json` alineado con el motor (43.0.0).
- Ramas ya fusionadas en `main` eliminadas del remoto.

## v43 — Tesoros y fiesta (sprites del Mundo 7)
- **Qué trae** (`plantilla/motor/v43_tesoros_fiesta_snippets.js`, `MOTOR_VERSION = '43.0'`):
  - **Cofres de práctica abiertos** con el cofre dorado con rubí del juego (el texto sigue disponible para lectores de pantalla).
  - **Anillo dorado que late** alrededor del paso actual del mapa de la misión.
  - **Fiesta en el banner «NIVEL SUPERADO»:** 7 pétalos que caen al superar el nivel y **fuegos artificiales** con nota 4,5 o más. Sin superar el nivel no hay fiesta (el banner es honesto).
  - Con «reducir movimiento» o modo ahorro: fuegos quietos, sin pétalos, anillo sin latido.
- **Banco:** +4 imágenes (`fx-fuegos-artificiales`, `fx-petalos`, `hud-seleccion-anillo`, `tesoro-cofre-rubi`; 3–24 KB). Clases entre 1,23 y 1,43 MB (tope 3 MB).
- **Pruebas:** T43 en el e2e. Solo presentación: no toca nota, avance ni lo guardado.
- **Pendiente:** objetos del Mundo 7 (escudo de cristal, reloj de arena, poción) como recompensas, efectos de desaparición y bioma `selva`.

## v42 — Temas por bioma, gemas del Mundo 7 y nuevo tope de peso
- **Qué trae** (`plantilla/motor/v42_gemas_snippets.js`, `MOTOR_VERSION = '42.0'`):
  - **3 temas nuevos** con los fondos por bioma del juego: `hielo` (copos), `tormenta` (gotas) y `noche` (luciérnagas), con paleta propia. Ya los aceptan el constructor, el auditor y el prompt (`meta.tema`: 9 opciones).
  - **Gemas del Mundo 7 en el mapa de la misión:** cada paso completado es una gema distinta (8 que se repiten); la recién ganada da un salto (no con «reducir movimiento»).
  - **Banco:** +4 imágenes (`fondo-hielo`, `fondo-tormenta`, `fondo-noche`, `gemas-mundo7`).
- **Nuevo tope de peso: 3 MB por clase** (antes 1,5 MB): el auditor acepta hasta 3 MB y el presupuesto de lo incrustado sube a 2,5 MB. Decisión de Luis: una clase gamificada con buenos gráficos vale ese peso. Textos del prompt y de los módulos 30–32 actualizados.
- **Pruebas:** `pruebas/prueba_temas.py` (temas nuevos) y T42 en el e2e. Prompt armado ≈26.997 tokens.
- **Pendiente:** sprites sueltos del Mundo 7 (objetos, efectos de desaparición) y más biomas (`selva`).

## v41 — Sin conexión de verdad + HUD animado
- **Qué trae** (`sw.js` en la raíz, `plantilla/motor/v41_sin_conexion_hud_snippets.js`, `MOTOR_VERSION = '41.0'`):
  - **Service worker** (`sw.js`): publicada en un sitio web, cada clase se guarda sola para abrirse sin internet (HTML «red primero», imágenes «caché primero», máx. 30 archivos). La ruta se deduce para clases dentro de `/plantilla/` o se indica con `<meta name="clase-sw">`. Abierta como archivo (`file://`) no hace nada.
  - **Marca animada en la barra de progreso:** el shuriken con fuego del juego (8 cuadros reales de `shuriken_espiritual_8`) marca dónde va el estudiante.
  - **Última oportunidad que late** (5 latidos y se queda quieta).
- **Los «GIF» del HUD del juego** (`esquinas_rojas_peligro.gif`, `barra_progreso_shuriken.gif`) son hojas de piezas (cada cuadro es una esquina o un trozo distinto), no animaciones; sus equivalentes ya estaban en v40. La animación real viene de `shuriken_espiritual_8`.
- **Banco:** +1 imagen (`fx-shuriken-espiritual`, 29 KB). Clases entre 1,15 y 1,35 MB.
- **Pruebas:** `pruebas/prueba_sw.js` (12 comprobaciones del service worker con entorno simulado) y T41 en el e2e (service worker simulado). Prompt armado ≈26.998 tokens.
- **Pendiente:** fondos por bioma (`environment/backgrounds`) y sprites del Mundo 7.

## v40 — Mundo vivo (parallax, ARIA reactiva, peligro, ayuda como poder, música, aviso sin internet)
- **Qué trae** (`plantilla/motor/v40_mundo_vivo_snippets.js`, `MOTOR_VERSION = '40.0'`):
  - **Parallax:** dos capas de nubes del juego derivan solas y se desplazan con el avance de la misión; las montañas del tema también se mueven.
  - **Esquinas de peligro** (4 esquinas rojas del juego) cuando queda 1 oportunidad en una actividad evaluable: laten 4 veces y se quedan quietas.
  - **Barra de progreso con marco del juego** (shuriken en los extremos, centro estirable con `border-image`).
  - **ARIA reactiva** (a la izquierda, con globo): celebra rachas, anima con calma ante un fallo, felicita al subir de nivel y avisa «te queda 1 oportunidad». Nunca regaña.
  - **Ayuda como poder:** el botón «🆘 No me sale» lleva el icono `poder-gravedad` con aura (el texto no cambia).
  - **Música de ambiente** generada con WebAudio (sin archivos), apagada por defecto, botón 🎶 en los ajustes; se corta con el sonido, al ocultar la pestaña y con «reducir movimiento».
  - **Aviso «Sin internet»:** la clase ya es un solo archivo y funciona sin conexión; el aviso tranquiliza al estudiante y confirma que el avance queda guardado en el equipo.
- **Banco:** +7 imágenes (`fx-nubes-franja`, `hud-peligro-esquina`, `hud-progreso-marco`, 4 `aria-mini-*` ligeras de 11–15 KB en vez de las de 110–140 KB). Todas las clases siguen bajo 1,5 MB (máx. 1,37 MB).
- **Solo presentación:** no toca nota, avance ni lo guardado. Pruebas T40 en el e2e; prompt armado ≈26.998 tokens (tope 27.000).
- **Pendiente:** service worker / PWA a nivel de portal (una clase suelta en `file://` no puede registrarlo), fondos por bioma del juego (`environment/backgrounds`), sprites del Mundo 7.

## v39 — Poderes y explosiones (arte del juego «Ninja Multiplicación»)
- **Qué trae** (`plantilla/motor/v39_poderes_snippets.js`, `MOTOR_VERSION = '39.0'`, módulo 47 del prompt):
  - **Estallido mágico** (de `assets/effects/explosion_magia_a`) en el punto exacto donde se acierta; uno a la vez; se apaga con «reducir movimiento» o modo ahorro.
  - **Banner «¡NIVEL SUPERADO!»** al abrir la pantalla final (corona, chispas y estallido); con nota menor a 3.0 dice «¡MISIÓN TERMINADA!» y anima a repasar.
  - **Logros con insignias de poderes** (de `assets/ui/poderes`) y aura dorada en los conseguidos.
  - **Banco:** +10 imágenes (`fx-magia-explosion`, `fx-magia-brasas`, 8 `poder-*`), ≈+150 KB por clase (todas siguen bajo 1,5 MB).
- **Solo presentación:** no toca nota, avance ni lo guardado. Pruebas T39 en el e2e; prompt armado en ≈26.990 tokens (tope 27.000).
- **Pendiente:** escena con capas y parallax, mascota ARIA reactiva, ayudas como poderes, sonido ambiente, modo sin conexión, GIF del HUD.

## v38 — Aventura (historia, villano, jefe con cara y misión de repaso)
- **Por qué:** al comparar una clase real en celular (390 px) con el juego de las tablas, las clases seguían siendo una tarjeta blanca sin historia; el juego abre con cinemática y villano. Se trasladó lo que sirve sin tocar nota, avance ni lo guardado.
- **Qué trae** (`plantilla/motor/v38_aventura_snippets.js`, `MOTOR_VERSION = '38.0'`, módulo 46 del prompt):
  - **Cinemática de misión** de 3 paneles al pulsar «Empezar»: ARIA avisa → el **Rey del Caos** (villano recurrente, de `assets/characters/villain` del juego) → «¿Aceptas?». Se escribe sola, se puede saltar, sale una vez por estudiante (`clase_cine_v1:…` vía `almacen()`). Texto opcional en `meta.historia` (hasta 3 textos de ≤180 caracteres; el auditor lo valida). `?cine=1` la fuerza; `__TEST__.sinCine` la apaga.
  - **Jefe final con cara** (de `jefe-cinematica.js`/`villain-boss.js`): busto del Rey del Caos, golpe «-1 💥» con cada acierto y caída al derrotarlo.
  - **Misión de repaso** en la pantalla final (de `repaso-errores.js`): hasta 5 quizzes con preguntas falladas o actividades hechas con ayuda, con «Volver a verla». Solo lee `st`; no cambia la nota.
  - **Diseño en celular:** el aviso «por qué no puedo avanzar» ya no se pisa con el contenido (pie con degradado) y el encabezado baja de ≈102 a ≈69 px.
  - **Banco:** `villano-rey-caos` (75 KB) y `villano-rey-caos-busto` (22 KB), +≈97 KB por clase.
- **Pruebas:** T38 en el e2e; ejemplos reconstruidos con el motor 38.0; prompt armado en ≈26.900 tokens (tope 27.000).
- **Pendiente (siguientes ideas del juego):** escena con capas y parallax (`escena-2026`), piel de «panel de cristal», pantalla final «Nivel superado», mascota ARIA reactiva, ayudas como poderes con aura, modo sin conexión (`sw-registro`).

## v37 — Modo juego (portado del juego de las tablas «Ninja Multiplicación»)
- **Por qué:** al revisar una clase real en celular (390 px), cada pantalla seguía siendo una tarjeta blanca sobre fondo oscuro sin ambiente, sin sensación de avance de «partida» y sin un clímax en el reto final. El repositorio del juego ya resolvía esto; se trasladó lo que sirve **sin imágenes nuevas (0 KB) y sin tocar nota, avance ni lo guardado**.
- **Qué trae** (módulo `plantilla/motor/v37_modo_juego_snippets.js`, `MOTOR_VERSION = '37.0'`):
  - **Modo ahorro automático** (de `rendimiento-2026.js`): pista de hardware + medición real de fotogramas; recuerda el resultado; `?fx=low|high|auto`. Pensado para los PC del laboratorio.
  - **Clima por tema** (de `fx-engine.js`): partículas CSS detrás de la tarjeta según `meta.tema` (estrellas, burbujas, luciérnagas, brasas, confeti, arena).
  - **Chispas al tocar** (de `interaccion-2026.js`) y **portal de color** al cambiar de pantalla (de `transicion-2026.js`).
  - **Racha 🔥** (de `racha.js`): «Racha ×N» con 2+ aciertos seguidos, tarjeta iluminada con 3+; un «casi» reinicia sin castigo.
  - **Jefe final** (de `jefe-cinematica.js`): el `evalFinal` muestra «👑 JEFE FINAL» con barra de vida que baja con cada acierto y entrada dramática la primera vez.
  - **Fondo ilustrado por tema**: montañas del juego (6 WebP de 45–66 KB en `banco-imagenes/juego/fondo-*.webp`, ids `fondo-desierto`, `fondo-espacio`, `fondo-bosque`, `fondo-oceano`, `fondo-volcan`, `fondo-dulce`) en el borde inferior y en la bienvenida. `construir_clase.py` incrusta solo el de ESTA clase (+≈80 KB); sin `meta.tema` no hay fondo. La imagen es quieta, así que se mantiene también en modo ahorro.
  - **Logros coleccionables en la pantalla final** (de `achievements.js`): 6 insignias (Sin perder vidas, Imparable, Todos los juegos, Coleccionista, Rompe-jefes, Nota de oro) con íconos que YA estaban en el banco (`escudo`, `llama`, `cohete`, `cofre`, `gema`, `estrella`: 0 imágenes nuevas). Las bloqueadas salen en gris con su meta, para dar un motivo claro de volver a intentar. Se calculan con lo ya guardado (+ la racha de la sesión); no suman nota, XP ni monedas.
  - **Ajustes del estudiante (🔊 / ✨)** en la esquina de la tarjeta: silenciar el sonido y apagar los efectos. Antes la clase no tenía forma de silenciarse (`sonidoActivo` siempre en `true`) y con 40 equipos en el laboratorio el ruido molesta. Los dos ajustes se recuerdan en el navegador (vía `almacen()`); apagar efectos activa el modo ahorro. Los corazones de las oportunidades disponibles laten suave (se apaga en modo ahorro y con «reducir movimiento»).
  - **Compañero (avatar)**: en la bienvenida el estudiante elige entre 10 compañeros (miniaturas `avatar-mini-01…10`, recortes de los avatares del banco, ≈5 KB cada una, +≈90 KB por clase) y el elegido se asoma en la esquina de la tarjeta en todas las pantallas. Se recuerda por estudiante y grupo en este navegador (`clase_avatar_v1:…` vía `almacen()`, sin tocar las claves `aula:`). Es decorativo: no cambia nota, XP ni progreso. Accesible: grupo de opciones con nombre y texto alternativo.
  - **Pulido visual**: las opciones de los quiz, del reto final y de los minijuegos pasan de cajas planas a «teclas de respuesta» con letra A/B/C/D (solo visual: el texto de la opción no cambia), relieve, respuesta al toque y animación al acertar (pulso) o fallar (sacudida suave). El botón del cuadro de respuesta (`.mbtn`) **no tenía estilo y salía gris de fábrica**; ahora es verde como el resto y el cuadro aparece con una entrada suave. Todo se apaga con «reducir movimiento» o modo ahorro.
  - **Tarjeta con franja del color de la etapa**, textura suave y **«Siguiente» que late 3 veces** al habilitarse.
- **Diseño seguro:** todo es `pointer-events:none`, cada pieza va en `try/catch`, con «reducir movimiento» o modo ahorro se apaga lo decorativo y la racha/jefe siguen siendo texto. Usa `almacen()` (nunca `localStorage` directo).
- **Pruebas:** T37 en el e2e (hasta 18 comprobaciones; con tema y sin tema); las 7 clases de ejemplo se reconstruyeron con el motor 37.0 y pasan la puerta. Módulo 45 del prompt (`prompt-modulos/45_modo_juego.md`).
- **En la prueba de hardware:** en las pruebas automáticas la pista de hardware no cuenta, para que el resultado no dependa de la máquina.
- **Pendiente (fase 2, ver propuestas):** avatar y colección entre semanas, fondos ilustrados por tema con el arte del juego, sonido ambiente, PWA sin conexión.

## v36 — Mejoras visuales (celular primero)
- **Revisión visual:** se capturaron las 27 slides de una clase en un celular (390 px). Problemas: el encabezado ocupaba ~25 % de la pantalla, la caja «Misión / Cómo / Para seguir / Progreso» otro ~25 % en cada actividad (la actividad quedaba en menos de la mitad), todas las pantallas eran la misma tarjeta blanca sobre fondo morado, la introducción era solo texto y las frases de «completar» se partían porque el cuadro ocupaba toda la línea.
- **Cintas de etapa** de color sobre cada slide (🧠 Aprende · 🤝 Lo hacemos juntos · 💪 Ahora tú · 🎮 ¡A jugar! · 🧪 Comprueba · ✍️ Explica · 🏆 Reto), automáticas por tipo y cambiables con `etapa`.
- **Tema de color por clase** (`meta.tema`: espacio, oceano, bosque, volcan, dulce, desierto), seis paletas con contraste revisado. Reemplaza la limitación «los colores no se cambian desde datos.json».
- **Ayuda plegable:** la caja «Cómo se juega» se abre sola la primera vez de cada tipo y después queda en una línea con el progreso (ahorra ~110 px por actividad).
- **Encabezado compacto:** el XP pasa a la fila de las monedas (~70 px menos).
- **Mascota ARIA** en la introducción y **cuadros de respuesta en línea** con la frase.
- **Solo presentación:** no toca nota, avance ni lo guardado; si falla, la clase sigue igual. Módulo `v36_visual_snippets.js`; `MOTOR_VERSION = '36.0'`.
- **Pruebas:** T36 en el e2e (11 comprobaciones) y 3 casos nuevos en el auditor (`meta.tema`, `etapa`, módulo presente).

## v35 — Monedas 🪙 y cofres: incentivo para la práctica sin nota
- **Motivo:** los estudiantes no contestaban lo que «no tiene nota». El motor ya sumaba XP, pero solo se veía como una línea de texto, sin meta ni recompensa.
- **Qué hace:** cada actividad sin nota da monedas al terminarse (acierta = 10, intenta = 5, pide ayuda = 2). Una **barra dorada** en el encabezado se llena y abre **5 cofres** coleccionables; un aviso fijo en pantalla (con confeti) muestra cada ganancia y cada cofre aunque la barra quede fuera de la vista. El último cofre abre el **premio del docente** (`meta.premio`). Los cofres pueden llevar el tema de la clase (`meta.cofres`, exactamente 5).
- **Diseño seguro:** las monedas se **calculan desde `st.acts`** (lo ya guardado), así que no hay estado nuevo, una semana nueva parte de cero y recargar la página no repite avisos. No tocan la nota, no bloquean y los quizzes no dan monedas.
- **Dónde:** módulo `plantilla/motor/v35_incentivos_snippets.js`; enganches mínimos en `marcarActividadHecha`, `pintarHud`, la pantalla final (v29) y `CLASE_API.estado()` (`monedas`, `monedasPosibles`, `cofres`).
- **Calibración:** los cofres piden 20, 40, 60, 80 y 95 % de las monedas posibles (10 × nº de actividades). En la clase de 27 slides: contestar todo mal abre 2 de 5 cofres; contestar bien abre los 5.
- **Pruebas:** T35 en el e2e (14 comprobaciones) y 4 casos nuevos en el auditor (`meta.cofres`, `meta.premio`, módulo presente). Todas las clases de ejemplo se reconstruyeron con el motor 35.0 (`MOTOR_VERSION = '35.0'`).
- **Pendiente (fase 2):** una **colección entre semanas** (avatar, mascota que evoluciona) necesita guardar el perfil del estudiante en el Aula; hoy cada clase parte de cero por la regla «semana nueva = cero». Las monedas todavía no se envían al Aula.

## v26 + banco de imágenes (módulo 33) + actividades v27 (módulo 34) + juegos v28 (módulo 35) + mapa y celebración v29 (módulo 36) + imágenes y fracciones v30 (módulo 37) + detective v31 (módulo 38) + herramientas de imágenes (módulo 39) + tabla v32 (módulo 40) + editor v33 (módulo 41) + aula v34 (módulo 42) + respuestas abiertas (módulo 43)
- **Respuestas abiertas para el docente:** la clase deja el paquete `abiertas:…` al guardar (solo lo guardado, no borradores) y el nuevo `servidor-propuesta/Abiertas.gs` lo convierte en la hoja «Respuestas abiertas» (Revisión ✅🟡🔴 y comentario del docente que nunca se sobrescriben, «🔄 Cambió» si el estudiante edita, cuaderno entregado, textos como texto literal, límites y privacidad). Parche de 6 líneas a `Code.gs` (aplicar_parche.py), guía `INSTALACION.md`, diseño y fase 2 propuesta. Pruebas: simulador de Apps Script (30) + prueba cruzada con la clase real + e2e T31. Auditor: máx. 12 respuestas abiertas por clase y aviso si una pregunta pide datos personales.
- **Motor 34:** conexión opcional con el servidor del Aula (`meta.aula:true` agrega aula-sync/config/contexto al `<head>`), `window.AULA_RESUMEN()` con el contrato de «Notas y avance», identidad tomada de la sesión del aula (respaldo `?est=&grupo=`). Prueba de integración real con los scripts auténticos del aula y e2e T30. **Banco +88 imágenes** del repositorio de clases (ARIA v2, Bolí, avatares, íconos de juego, login, portada, períodos, grados, íconos de área) y escudo del colegio en 520 px.
- **Motor 33:** juego `editor` (mini procesador de texto: tocar palabra + botón N/K/S/A para cumplir instrucciones; 2 revisiones, formato de más cuenta como error, solución limpia). El auditor comprueba índices, formatos y que cada instrucción nombre la palabra correcta. Clase real `tec4_documento_formato_tablas` (usa las imágenes de `documentos-word`). Prueba e2e T29.
- **Motor 32:** actividad `tabla` (completar celdas de proporcionalidad/conversiones con 2 revisiones, celdas correctas bloqueadas, pista y regla; acepta coma, punto, fracción y %). El auditor verifica que una tabla marcada `proporcional` realmente lo sea. Clase real `mat5_tienda_razones` (13 slides, 9 tipos de juego) con las imágenes importadas. Corrección: el mensaje de «qué falta» de comparar mostraba `&lt;` literal. Prueba e2e T28.
- **Banco +165 imágenes** importadas de los 4 documentos «Proceso de subir de grado» (Aritmética y Tecnología 4.° y 5.°), cada una con descripción, `alt`, tags, materia, grado, texto OCR y slide de origen. Nuevos temas: medidas, razones, documentos-word, verificar-informacion, historia-internet, trabajo-escrito; carpeta `institucional/`. `buscar_banco.py` busca por contenido; `CATALOGO.md` visual; regla `texto_es_contenido` en el módulo 33.
- **Banco:** `quitar_fondo.py` (color o IA U²-Net, recorte al contenido, `--lamina` separa varias figuras), `agregar_al_banco.py` (flujo completo con calidad, OCR, cortes y duplicados), `reparar_recortes.py` (39 imágenes limpiadas de restos de figuras vecinas; originales en `_originales/`; etiqueta git `antes-limpieza-fragmentos`), kit SVG de matemáticas (64 imágenes originales) y guía para generar nuevas imágenes.
- **Motor 31:** juego `detective` (marcar señales sospechosas en un correo, mensaje o sitio; 2 revisiones, falsas alarmas sin revelar, pistas explicadas al final). Banco: `medir_recortes.py` marca las imágenes que tocan el borde (`recorte`), el empaquetador avisa y el buscador acepta `--sin-recorte`. Clase real `tec5_detectives_internet`. Prueba e2e T27.
- **Motor 30:** imágenes del banco en lecturas y preguntas de quiz (`imagen` + `alt` obligatorio), juego `fraccion` (pizza o barra pintables, con teclado), `comparar` con fracciones y porcentajes, `ordenar` con verificación matemática del orden en el auditor, y «ejemplo resuelto» después del concepto en las lecturas. Surgieron al crear una clase real de fracciones (`mat5_pizzeria_fracciones`). Flujo obligatorio de creación e informe de imágenes faltantes en el prompt. Prueba e2e T26.
- **Motor 29.0:** mapa de misión (un nodo con ícono por slide) y pantalla final de celebración (medalla, ⭐, juegos completados, «lo que lograste hoy», próxima misión e insignia imprimible con el nombre). **Corrección de un error:** la bienvenida y el título de la pestaña mostraban siempre «Reino de los decimales · Aritmética 5°» en cualquier clase nueva; ahora salen de `meta` y el auditor lo vigila. Prueba e2e T25.
- **Motor 28.0:** 6 juegos táctiles nuevos: `enlazar` (líneas de colores, tocar o arrastrar), `ordenar` («x de n en su lugar»), `memoria` (cartas, ⭐ por jugadas), `relampago` (vidas, racha, reloj con interruptor «sin reloj»), `sopa` (palabras por pista, cuadrícula estable al guardar/continuar) y `candado` (escape room con dígitos y tesoro). Auditor: valida datos de cada juego y avisa si la clase tiene menos de 4 tipos de juego (variedad). Prueba e2e T24 y clase de ejemplo `tec4_juegos_hardware`.
- **Motor 27.0:** 6 tipos de actividad nuevos inspirados en «Proceso de subir de grado»: `cuadricula`, `recta`, `comparar`, `podio` (2 intentos por punto, 💡 Pista, 1/0,5/0 puntos para el docente), `abierta` (redactar, revisa el docente) y `cuaderno` (hoja a mano, imprimible); campo `ejemplo` («Ejemplo resuelto → Ahora tú») en cualquier actividad. Auditor con validación de datos (marcas exactas en la recta, signo correcto, puestos 1..n). Prueba e2e T23 y clase de ejemplo `mat4_decimales`.
- Se retira `assets-reutilizables/` (sus 46 imágenes y ids viven ahora en `banco-imagenes/`); el prompt, `limpiar_recortes.py --registrar` y el empaquetador apuntan al banco.
- Revisión completa del banco: 181 imágenes aprobadas por tema (decimales, dinero, detectives, fábrica, internet, seguridad digital…), 250 específicas, 62 descartadas (propiedad intelectual, baja resolución o recorte cortado), 14 poses de ARIA cortadas por el borde (no recuperables, a regenerar) y 3 limpiadas con `limpiar_recortes.py`.
- Banco central `banco-imagenes/` (505 recursos, `banco.json`), `empaquetar_assets.py` y `construir_clase.py` lo leen por defecto; las imágenes `descartada` se bloquean.

## v25 → v26 — Sistema de calidad: motor de referencia + puerta de entrega

**Idea central:** el 100 % sin errores no se logra con más texto en el prompt, sino **(1)** escribiendo el motor de la clase **una sola vez**, probándolo a fondo y reutilizándolo, y **(2)** impidiendo que se entregue cualquier clase que no pase una puerta de calidad automática.

## Nuevo
| Qué | Dónde |
|---|---|
| **Motor de referencia** (clase completa y funcional: slides, nota en vivo, quiz con retroalimentación, reintento con 2 oportunidades, rescate «No me sale», guardado con sello, index v2, efectos, accesibilidad) | `plantilla/clase_referencia.src.html` (+ `plantilla/motor/`) |
| Ejemplo de otra materia construido **solo cambiando datos** (Tecnología 4°) | `plantilla/ejemplos/tec4_partes_pc.datos.json` |
| **Puerta de calidad** (un comando → informe VERDE/ROJO) | `tools/puerta_de_calidad.py` |
| Auditoría estática (22 comprobaciones) y verificador de matemática exacta | `tools/auditar_clase.py`, `tools/verificar_matematica.py` |
| **56 pruebas con clics reales** (T10–T22), genéricas: sirven para cualquier clase | `tools/prueba_clase_e2e.js` |
| **Pruebas de mutaciones**: rompe la clase a propósito de 12 maneras y exige que se detecten | `tools/prueba_de_mutaciones.py` |
| Constructor y actualizador de clases (`--datos`, `--datos-de`) | `tools/construir_clase.py` |
| Módulo 32 del prompt (prioridades 58–64) | `Prompt_Maestro_Clases_v26_COMPLETO.md`, `prompt-modulos/32_*` |

## Errores reales que las pruebas encontraron mientras se construía esto
- Un **doble toque rápido contestaba dos preguntas** (el 2.º toque caía sobre el botón de la pregunta siguiente). Corregido con un intervalo mínimo entre respuestas.
- Imágenes armadas con `'asset://' + nombre` quedaban **rotas** tras empaquetar. El empaquetador ahora lo rechaza y el motor usa tokens literales.
- Las propias pruebas usaban posiciones fijas de la clase de ejemplo: se rehicieron **genéricas** y se comprobaron con una clase de otro tema.
- Una «avería» de prueba (M9) resultó equivalente y no detectable: se reemplazó por una avería real.

## Cómo se usa
```
npm install                                  # una sola vez
python3 tools/construir_clase.py plantilla/clase_referencia.src.html --datos datos.json -o clase.html
python3 tools/puerta_de_calidad.py clase.html --mutaciones     # VERDE = se puede entregar
npm test                                     # todas las pruebas del repositorio (~2,5 min)
```

## Qué NO está verificado (honesto)
- **Apariencia real en un navegador** y rendimiento en los equipos del laboratorio: las pruebas usan un DOM simulado (jsdom), sin pantalla.
- **Tipos de slide sin implementar en el motor:** `match`, `orden`, `wordsearch`, `interactive`, `historia`, `repaso`, `practica` (su regla existe en el prompt, pero la plantilla aún no los trae; no usarlos hasta agregarlos con su prueba, Prioridad 64).
- **Metacognición y repaso espaciado**: son normas de diseño; el motor aún no tiene un tipo propio para ellos.
- Calidad pedagógica real (que el tema se entienda): requiere tu revisión.

## v24 → v25 — Experiencia visual de videojuego + pack de imágenes reutilizable

**Prompt:** `Prompt_Maestro_Clases_v25_COMPLETO.md` (módulo nuevo 31, prioridades 50–57; las v22–v24 se conservan intactas).
**Nuevo en el repositorio:** `assets-reutilizables/` (46 imágenes + manifiesto), `tools/` (3 herramientas), `prompt-modulos/` (módulos 29, 30, 31 sueltos), `pruebas/` (motor de efectos y su prueba).

## Qué trae el módulo 31
| Prioridad | Norma |
|---|---|
| 50 | Dirección de arte unificada y **solo personajes/imágenes propios** (ARIA + originales; nada de marcas de terceros) |
| 51 | Intro en 3 tiempos (≤ 4 s, «Presiona para empezar»), portada con misión y recompensas, zonas y transiciones |
| 52 | **Motor central `Juego`**: todo efecto sale de un solo lugar; fallo suave (sin rojo ni sacudida), reduce-motion, sin sonido, máx. 3 efectos simultáneos, sonidos sintetizados (0 KB) |
| 53 | XP de esfuerzo, niveles, monedas, cofres, tienda cosmética, racha con día de gracia, jefe final **solo de presentación** |
| 54 | Portal «Aula Gamificada», liga por **XP de esfuerzo** con apodos (nunca por nota, sin lista de últimos), carrera de grupos |
| 55 | ARIA expresiva: mapa momento → imagen, 1 reacción cada 8 s |
| 56 | Pipeline del pack: limpiar recortes, detectar cortados, empaquetar solo lo usado (≤ 1,5 MB) |
| 57 | Medidor visual (0–20) y cómo adaptar clases existentes |

## Hallazgos sobre las imágenes de las clases actuales
- Cada clase incrusta ~69 imágenes en base64 (3 MB+); los archivos pesan 4–9 MB y las imágenes se repiten entre clases.
- Casi todos los recortes traían **fragmentos de la imagen vecina y halo blanco**; 18 de 31 expresiones de ARIA y los botones con texto fijo están **cortados por el borde** de la lámina (no recuperables sin el original).
- Hay personajes y logos de videojuegos de terceros en las infografías y en varios recortes: **no se extrajeron** (repositorio público, derechos ajenos).

## Verificado y no verificado
✅ Lógica del motor de efectos (14 comprobaciones), herramientas de limpieza/empaquetado/extracción probadas con archivos reales, inspección visual del pack.
⚠️ Sin verificar: apariencia y rendimiento de una clase v25 completa en navegador y en los equipos del laboratorio (hay que generar y recorrer la primera).

## v22–v24 (auditoría y cambios)
### Auditoría del Prompt Maestro v22 → v23

**Alcance:** `Prompt_Maestro_Clases_v22_COMPLETO.md` (7 698 líneas), `CHANGELOG_v21_a_v22.md` y `AUDITORIA_clase_semana5_mat4_p4.md`.
**Método:** lectura completa de las prioridades que tocan bloqueo, quiz, nota, vidas, guardado e index; búsqueda de contradicciones entre módulos; corrección con parches verificados uno a uno (52 reemplazos, cada uno comprobado como único); prueba de la lógica nueva en Node (56 comprobaciones, todas ✅).
**Lo que NO pude auditar:** `motor/nucleo.js`, `aria/aria_widget.html`, `tools/*` y `tests/*` **no venían en el ZIP**. Ver «Pendiente» al final.

---

## 1. Errores encontrados (y su causa real)

### A. «Algunas actividades no dejan pasar si no contestas bien»
| # | Hallazgo | Dónde | Efecto |
|---|---|---|---|
| A1 | **Tres reglas contradictorias para lo mismo.** Prioridad 0-C: complementarias *bloquean*. Prioridad 3: «drag/match/fill/ordenar… **se pueden saltar**». Prioridad 4: sopa de letras «**sin opción de saltar**». Checklist 90: «se pueden saltar libremente». | 0-C, 3, 4, 90 | Cada vez que se genera una clase, la IA aplica la versión que lee primero. |
| A2 | **Condiciones de desbloqueo que exigían un resultado:** «al rellenar **TODOS** los blancos», «al hacer mínimo **60 %** de conexiones», «al soltar **todos** los chips», «encontrar ≥ 1 palabra **sin salida**». Quien no sabía la respuesta quedaba atrapado (justo en aritmética difícil). | 0-C, 0-D, 4 | Bloqueo real. |
| A3 | **`puedeAvanzar()` no tenía los tipos `historia` ni `minijuego`** (caían en `default: true`), y `historia` no estaba en `TIPOS_LECTURA`; el texto de 34-C.3 hablaba de un conjunto `LECT` que no existe. | 8-O, 34-C, 35 | Las reglas de 34-C/35 («completar beats», «completar una partida») **no estaban implementadas** en el motor. |
| A4 | **Los minijuegos solo describían su mecánica de acierto** (abrir candados con su mini-reto, armar el puente en orden, tocar el paso equivocado…) y **no definían qué pasa al fallar ni cuándo terminan**, ni mostraban en pantalla qué hacer para continuar. La única salida era «Saltar este reto» a los 25 s. | 35.2/35.3 | Confusión («no se entiende la dinámica») y riesgo de bloqueo. |
| A5 | **«Siguiente» gris sin explicación.** | 0-C/8-O | El estudiante no sabía qué faltaba. |
| A6 | **Los quizzes sí avanzan al responder mal** (el índice sube en el mismo clic): ahí **no** había bloqueo. Pero la retroalimentación solo traía el texto de `retroalimentacion` (por qué la correcta es correcta): **no decía qué había marcado, cuál era la correcta ni en qué se equivocó.** | 8-P `htmlRetroQuiz`, 5 | Retroalimentación pobre. |

### B. «La nota se queda en 1.5 aunque conteste bien»
| # | Hallazgo | Efecto |
|---|---|---|
| B1 | **Causa principal.** `updScore()` pintaba `notaOficial()` = `max(intento actual, mejorNota)`. Al **gastar una vida** el intento vuelve a 0 pero `mejorNota` conserva la anterior (ej. 1.5): **mientras el nuevo intento no superara 1.5 el número en pantalla no se movía.** La suma interna era correcta; lo visible no. Coincide exactamente con lo que viste («contestó bien una pregunta, se quedó en 1.5…»). | Visor «congelado». |
| B2 | **El HUD nunca se define en el prompt.** `updScore()` escribe en `#nota-hud` / `#nota-intento-hud`, pero ningún bloque HTML los crea («adaptar al HUD real»). En una clase clonada el id puede no existir o apuntar a otra cosa. | Visor inexistente o desfasado. |
| B3 | `updScore()` solo se llamaba **al responder**, y **después** del modal. No se repintaba en `render()`, al recargar ni al volver a la pestaña. | Nota vieja en pantalla. |
| B4 | La retroalimentación no mostraba la nota, así que no había un segundo sitio donde verla cambiar. | — |

### C. Guardado, primera apertura en cero e index
| # | Hallazgo | Efecto |
|---|---|---|
| C1 | **`sesionGuardadaEsValida()` seguía aceptando datos sin sello** (`d.semana !== undefined && …`). El propio `AUDITORIA_clase_semana5` la identifica como causa probable de la nota heredada, y el CHANGELOG v22 dice que está corregida, **pero el texto de 8-V (que sigue en el prompt) conservaba la versión laxa.** La corrección vivía solo en `Nucleo` (que no pude ver). | Una clase nueva podía abrir con la nota/avance de otra. |
| C2 | `esEstudianteNuevo()` leía `localStorage` directo (ignora el modo «sin guardar»). | Falsos positivos en acceso directo. |
| C3 | **Desajuste con el index:** la tarjeta del index (Prioridad 8) lee `slideActual`, `totalSlides` y `completada`, pero `construirEntradaEstudiante()` (8-F) **no escribía ninguno** (solo `porcentajeAvance` y `ultimoAcceso`). El index no podía mostrar «Slide 12 de 23» ni «Completada». | El avance no se veía bien en el index. |
| C4 | **`save()` fallaba en silencio** (`console.warn`). Con el almacenamiento bloqueado o lleno, el estudiante seguía creyendo que se guardaba. | Pérdida de avance sin aviso. |

### D. Hallazgos menores corregidos
- `rSemaforoConfianza(sId)` se llamaba sin el 2.º parámetro y se serializaba como `'undefined'` dentro del `onclick` (viola el espíritu de 8-R). Quitado el parámetro.
- Handlers `onDragComplete/onMatchComplete/onFillComplete/onTFComplete` desbloqueaban sin pasar por `aplicarEstadoAvance()` ni registrar el modo; ahora pasan por `marcarActividadHecha()`.

---

## 2. Qué cambió (v22 → v23)

**Módulo nuevo `29_v23_sin_bloqueos_nota_en_vivo.md`** (se inserta antes del módulo 90; también va suelto en el ZIP para tu carpeta `prompt/`):

| Prioridad | Qué hace |
|---|---|
| **39** 🔴 | *Intentar ≠ acertar.* Tabla única de qué desbloquea cada tipo (todas por **intento**). **«🆘 No me sale: ver la respuesta y seguir» a los 25 s** en toda actividad sin nota (no existe en quiz/evalFinal; no da gemas; no toca la nota; queda registrado como «con ayuda» para el docente). `puedeAvanzar()` ahora cubre `historia` y `minijuego`. «Siguiente» apagado muestra **por qué** (`#razon-bloqueo`). |
| **39-B** 🔴 | *Claridad para 4.º–5.º.* **Tarjeta de 4 líneas** en cada minijuego/historia/actividad (🎯 Misión · 👆 Cómo · ✅ Para seguir · 📊 Progreso, ≤ 12 palabras), «¿Cómo se juega?», ronda de práctica, reglas de claridad y **contrato de fallo y de fin por tipo de minijuego** (ninguno espera un acierto para terminar). |
| **40** 🔴 | *Retroalimentación que educa.* Cada opción incorrecta lleva `porQue`; al fallar se muestra **tu respuesta · la correcta · en qué te equivocaste · cómo se resuelve · nota del intento**. Mismo formato en actividades sin nota y en el resumen del quiz. |
| **41** 🔴 | *Nota en vivo.* El HUD muestra el **intento en curso** (sube con cada acierto, con pulso, «+0.17» y contador «9/30 ✅»); la **mejor nota va aparte** («🏅 Mejor nota: X (es la que cuenta)»). La nota **oficial** (8-U: la mejor) sigue siendo la del index y la pantalla final. HTML/CSS del HUD definidos; `pintarNota()` se llama antes del modal, en cada `render()` y en el vigilante. |
| **42** 🔴 | *Guardado y primera apertura.* **Sello estricto** (sin sello completo = inválido); `esEstudianteNuevo()` con `almacen()`; **aviso visible si `save()` falla**; **entrada del index v2** con `slideActual`, `totalSlides`, `completada`, `mejorNota`, `notaIntentoActual`, `preguntasRespondidas/totalPreguntas`, `actividadesConAyuda`; `normalizarEntradaIndex()` para que el index lea v1 y v2. |
| **43** 🔴 | Pruebas **T10–T14** y ampliación de `CLASE_API`. |

**Parches en módulos existentes** (lista completa en `parches_aplicados.txt`): 0-C (principio, tabla, handlers), 3 y 4 (tablas/sopa), 5 (formato de pregunta + resumen), 8 (index), 8-F, 8-O, 8-P, 8-S, 8-U, 8-V, 8-B, 34-C.3, 35.3, 38-D, 25, 90 (checklists), tabla de precedencia (sección 4), lista de prioridades (sección 5: 96 → 102).

**Garantías que ahora están escritas y probadas (a nivel de lógica):**
1. Responder todo mal en toda actividad sin nota **siempre** permite seguir (T10).
2. A los 25 s siempre hay salida en actividades sin nota; en quizzes responder mal ya avanza (T11, T12).
3. Tras gastar una vida, **cada acierto mueve el número** del HUD: 0.5 → 1.0 → 1.5 mientras la oficial sigue en 2.0 (T13).
4. Una sesión de otra semana, sin sello o de otro grupo **no** se carga; la primera apertura es 0.0 / slide 1 (T14).
5. El index recibe nota, «Slide N de 23», porcentaje y «Completada».

---

## 3. Decisiones que conviene revisar
1. **El HUD ya no muestra la nota oficial, sino la del intento.** Es lo que pediste (verla subir). El estudiante verá, en reintento, 0.0 arriba y «Mejor nota: 2.0 (es la que cuenta)» debajo. Si prefieres otra presentación, solo cambia `notaPrincipalHud()`.
2. **Al mostrar la respuesta correcta,** un reintento con vida puede repetir preguntas ya vistas. Es el efecto que pediste (aprender de la corrección). Si quieres evitarlo: variantes por pregunta (`PREGUNTAS_RESERVA`) para los reintentos; lo dejé descrito, no implementado.
3. **Sello estricto = sesiones antiguas sin sello se ignoran** (cuarentena, no se borran). Un estudiante con progreso guardado por una versión muy vieja empezará de cero. Es el precio de cortar la herencia de notas; si hay casos, el Panel Docente permite importar el progreso (38-E).
4. **«No me sale» a los 25 s** es configurable (`T_RESCATE_S`). Con 25 s un niño puede pedir la respuesta sin intentar; la protección es que queda registrado («con ayuda») y no da gemas. Si ves abuso, súbelo a 40 s.
5. **Mejora sugerida (no incluida):** Panel Docente con la lista de actividades donde cada estudiante usó «No me sale» (ya existe el dato `ayuda_<id>`): te dice qué temas no se entienden.

---

## 4. Pendiente / no verificado (honesto)
- **Ninguna clase v23 completa se ha generado ni probado en navegador.** Lo verificado: la lógica nueva (`prueba_v23_snippets.js`, 56/56 ✅), la sintaxis de los bloques de código modificados, y que cada función clave existe una sola vez en el prompt. **T10–T14 con clics reales en navegador siguen pendientes** hasta que exista la primera clase v23.
- **`motor/nucleo.js` (no incluido en el ZIP) debe alinearse** con este cambio — es el punto de mayor riesgo:
  1. `Nucleo.cargar` debe exigir sello completo `{schema, claseId, semana, est, grupo}` (el CHANGELOG v22 dice que ya lo hace; verifícalo con la prueba de «sesión sin sello»).
  2. `Nucleo.guardar` debe escribir en la entrada del index los campos nuevos (`slideActual`, `totalSlides`, `completada`, `mejorNota`, `preguntasRespondidas`, `totalPreguntas`, `version: 2`).
  3. **Dos fuentes de estado:** los motores de 8-O/8-P/8-U usan `st`, pero `CLASE_API` (38-D) y `Nucleo` usan `estado`. Si ambos guardan la nota, **pueden divergir**. Conviene que `Nucleo.notaOficial(estado)` y `notaOficial()` lean los mismos datos (o eliminar uno).
- **`tools/auditar_clase.py`** debería: fallar si no existe `#nota-hud`; fallar si algún `puedeAvanzar` no cubre `historia`/`minijuego`; fallar si encuentra `d.semana !== undefined` en validaciones; avisar si una opción incorrecta no tiene `porQue`.
- **`tests/prueba_clase.js`**: agregar T10–T14 con clics reales (descritos en la Prioridad 43).
- Tamaño: el prompt pasó de 7 698 a ~8 160 líneas (+~460). Sigue el costo de tokens señalado en el CHANGELOG v22; el módulo 29 es compacto y el código está en un solo bloque reutilizable.

---

## Anexo v24 — mejoras añadidas (módulo 30, prioridades 44–49)

Respuesta a: «¿qué más puedes corregir para que las clases se sientan como un juego digital, motiven y enseñen mejor, y que quede como norma?»

| Prioridad | Norma que queda escrita |
|---|---|
| **44** Bucle de juego y motivación sana | Reacción < 0,3 s a cada toque; se premia esfuerzo, corrección y mejora propia; lenguaje de crecimiento (prohibido «incorrecto/mal/fallaste»); hitos tipo aventura; **sin ranking de notas**; vidas = «oportunidades de práctica». |
| **45** Ayuda adaptativa sin tocar la nota | Pista 1 → pista 2 → solución; ejemplo resuelto antes de practicar; «mini-reto de revancha» no calificado con los temas fallados. |
| **46** Ritmo y variedad | 25–35 min, ≤ 60 palabras por pantalla, nunca > 2 slides seguidas del mismo tipo, calentamiento de repaso, «¿Cuánto sabes?» inicial/final, cierre «3 cosas que aprendí». |
| **47** Calidad del contenido | Toda respuesta numérica recalculada, una sola respuesta correcta, distractores = errores comunes, lectura de 4.º–5.º, escalera de dificultad. Evita notas injustas por preguntas mal planteadas. |
| **48** Equipos del laboratorio | 360 px, < 1,5 MB, sonido opcional, no solo color, voz alta, sin internet. |
| **49** Ciclo de mejora, adaptar clases, rúbrica | Panel docente con preguntas más falladas y «No me sale»; **protocolo para adaptar tus clases ya hechas sin regenerar contenido**; **Medidor 0–20** que se imprime en cada entrega (no se entrega con < 16 ni con un 0 en los criterios 1–4). |

Código nuevo probado (T15, 61/61 en total): `mensajeMejora()`, `preguntasFalladasIds()` y el campo `preguntasFalladas` en la entrada del index. Las normas de 44–48 son reglas de redacción y diseño: **no están probadas en una clase real**.
