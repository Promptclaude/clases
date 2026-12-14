import json
def op(t, ok=False, why=None):
    d = {"id": "", "texto": t, "correcta": ok}
    if not ok: d["porQue"] = why
    return d
def q(id, nivel, dba, enun, ops, retro, err):
    for i, o in enumerate(ops): o["id"] = "abcd"[i]
    return {"id": id, "dba": dba, "nivel": nivel, "enunciado": enun, "calc": None, "retroalimentacion": retro, "errorComun": err, "opciones": ops}

D1 = "Normas de la sala"; D2 = "Cuidado del equipo"; D3 = "Apagado correcto"; D4 = "Postura y salud"
S = []
S.append({"id":"m01","type":"intro","titulo":"¡Misión: Guardianes de la sala!","mision":[
 "🎯 Aprenderás: las normas de la sala de informática y cómo cuidar los computadores.",
 "👆 Harás: clasificar, unir, ordenar pasos, jugar contra reloj, buscar palabras y abrir un candado secreto.",
 "🏆 Ganarás: estrellas, gemas y el título de Guardián de la sala."]})
S.append({"id":"m02","type":"info","etapa":"aprende","titulo":"¿Para qué sirven las normas?","texto":"Las normas son acuerdos que nos ayudan a convivir y a cuidar las cosas de todos. En la sala de informática hay 40 computadores que usamos entre muchos niños: si cada uno cuida su equipo, todos podemos trabajar.","aria":"asset://aria-asi-se-hace","ejemplo":"Si un compañero deja basura en el teclado, el siguiente turno se encuentra con teclas pegajosas. Una norma evita ese problema."})
S.append({"id":"m03","type":"relampago","etapa":"calienta","titulo":"Relámpago: ¿buena o mala idea?","intro":"Decide rápido si la acción cuida la sala o la daña. ¡Cuida tus vidas!","segundos":8,"vidas":3,"opciones":["Cuida la sala","Daña la sala"],"items":[
 {"texto":"Entrar con las manos limpias","correcta":0,"porQue":"Las manos limpias no ensucian el teclado ni el mouse."},
 {"texto":"Comer galletas frente al teclado","correcta":1,"porQue":"Las migas se meten entre las teclas y dañan el teclado."},
 {"texto":"Pedir el turno levantando la mano","correcta":0,"porQue":"Así se respeta a los demás y se mantiene el orden."},
 {"texto":"Halar el cable para desconectar","correcta":1,"porQue":"Halar el cable puede romper el conector."},
 {"texto":"Guardar la silla al terminar","correcta":0,"porQue":"Deja la sala ordenada para el siguiente grupo."},
 {"texto":"Golpear el mouse si se traba","correcta":1,"porQue":"Los golpes dañan las piezas internas."},
 {"texto":"Hablar en voz baja","correcta":0,"porQue":"Así todos pueden escuchar las instrucciones."},
 {"texto":"Dejar un vaso con agua junto al computador","correcta":1,"porQue":"Si el agua se riega, puede dañar el equipo y causar un corto."}]})
S.append({"id":"m04","type":"info","etapa":"aprende","titulo":"Tres reglas de oro para cuidar el equipo","texto":"1) Manos limpias y secas. 2) Nada de comida ni bebidas en la sala. 3) Tocar con suavidad: las teclas se presionan, no se golpean, y los cables no se halan.","aria":"asset://aria-asi-se-hace","ejemplo":"Si el mouse no responde, no lo golpees: levanta la mano y avisa a tu docente."})
S.append({"id":"m05","type":"drag","etapa":"juego","titulo":"¿Cuida o daña el equipo?","zonas":[{"id":"c","nombre":"Cuida el equipo"},{"id":"d","nombre":"Daña el equipo"}],"chips":[
 {"t":"Limpiarme las manos antes de entrar","z":"c","porQue":"Evita ensuciar teclas y mouse."},
 {"t":"Comer en el puesto","z":"d","porQue":"Las migas y los líquidos dañan el teclado."},
 {"t":"Presionar las teclas con suavidad","z":"c","porQue":"Las teclas están hechas para presionarse, no para golpearse."},
 {"t":"Rayar la pantalla con un lápiz","z":"d","porQue":"La pantalla se raya y ya no se ve bien."},
 {"t":"Avisar al docente si algo falla","z":"c","porQue":"El docente sabe cómo arreglarlo sin dañar nada."},
 {"t":"Halar los cables","z":"d","porQue":"Se pueden soltar o romper."}]})
S.append({"id":"m06","type":"quiz","etapa":"comprueba","titulo":"Quiz 1: cuidado del equipo","preguntas":[
 q("q1","recordar",D2,"¿Cuál es una regla de oro para cuidar el equipo?",
   [op("No llevar comida ni bebidas a la sala",True),op("Golpear el mouse si se traba",False,"Los golpes dañan el mouse."),op("Halar el cable para apagar",False,"Se puede romper el conector."),op("Escribir muy fuerte",False,"Las teclas se presionan con suavidad.")],
   "La comida y las bebidas dañan los equipos.","Pensar que un poquito de comida no hace daño: las migas se acumulan."),
 q("q2","comprender",D2,"¿Por qué debemos entrar con las manos limpias?",
   [op("Para no ensuciar el teclado ni el mouse",True),op("Porque el computador se pone triste",False,"Los computadores no sienten; la suciedad sí los daña."),op("Para que las teclas suenen más",False,"El sonido no cambia; lo que cambia es la limpieza."),op("Para ir más rápido",False,"La limpieza no hace más veloz el equipo.")],
   "Las manos sucias dejan grasa y polvo en los equipos.","Creer que la limpieza es solo por buena presentación."),
 q("q3","aplicar",D2,"El mouse de tu computador no responde. ¿Qué haces?",
   [op("Levanto la mano y aviso a mi docente",True),op("Lo golpeo contra la mesa",False,"Los golpes lo dañan más."),op("Halo el cable con fuerza",False,"Puedes soltar o romper el conector."),op("Me levanto y cambio el mouse de otro compañero",False,"Sin avisar, desordenas la sala y puedes dañar otros equipos.")],
   "Avisar al docente es lo más seguro.","Querer arreglarlo solo con fuerza.")]})
S.append({"id":"m07","type":"info","etapa":"aprende","titulo":"Normas de convivencia en la sala","texto":"Además de cuidar los equipos, cuidamos a las personas. Esperamos el turno y hablamos en voz baja. Ayudamos al compañero que lo necesita y no tocamos el computador de otro sin permiso.","aria":"asset://aria-asi-se-hace","ejemplo":"Si Ana termina primero, puede ayudar a Pedro explicándole con palabras, sin tocar su teclado."})
S.append({"id":"m08","type":"enlazar","etapa":"juntos","titulo":"Une la situación con la norma","intro":"Cada situación tiene una norma que la resuelve.","ejemplo":"«Quiero hablar» se une con «Levanto la mano» porque así se respeta el turno.","pares":[
 {"izq":"Quiero hacer una pregunta","der":"Levanto la mano","porQue":"Así se respeta el turno de los demás."},
 {"izq":"Mi compañero no entiende","der":"Le explico con palabras","porQue":"Se ayuda sin tocar su equipo."},
 {"izq":"Termina la clase","der":"Guardo la silla y dejo limpio","porQue":"La sala queda lista para el siguiente grupo."},
 {"izq":"Hay mucho ruido","der":"Hablo en voz baja","porQue":"Todos pueden escuchar y concentrarse."},
 {"izq":"Veo un cable suelto","der":"Aviso al docente","porQue":"Un cable suelto puede ser peligroso."}]})
S.append({"id":"m09","type":"tf","etapa":"comprueba","titulo":"Caza-errores: ¿quién se equivocó?","items":[
 {"t":"Sara dice: «Si se me cae agua en el teclado, lo seco y sigo trabajando». Su idea es correcta.","v":False,"porQue":"Primero se avisa al docente y se apaga el equipo; la humedad puede causar daños."},
 {"t":"Tomás dice: «Si necesito ayuda, levanto la mano». Su idea es correcta.","v":True,"porQue":"Levantar la mano mantiene el orden y el respeto."},
 {"t":"Laura dice: «Puedo comer en la sala si no me ven». Su idea es correcta.","v":False,"porQue":"La norma es para todos, siempre, y las migas dañan los equipos aunque nadie las vea."},
 {"t":"Iván dice: «Al terminar, dejo mi puesto limpio». Su idea es correcta.","v":True,"porQue":"Cuidar el puesto es cuidar a quien llega después."}]})
S.append({"id":"m10","type":"memoria","etapa":"juego","titulo":"Memoria: la sala ordenada","intro":"Encuentra cada objeto con su cuidado.","pares":[
 {"a":"Teclado","b":"Sin comida cerca","porQue":"Las migas dañan las teclas."},
 {"a":"Mouse","b":"Se mueve con suavidad","porQue":"Los golpes lo estropean."},
 {"a":"Pantalla","b":"No se toca ni se raya","porQue":"Se ensucia y se raya."},
 {"a":"Cables","b":"No se halan","porQue":"Podrían romperse."}]})
S.append({"id":"m11","type":"info","etapa":"aprende","titulo":"Cómo apagar bien el computador","texto":"Apagar de golpe, desconectando el cable, puede dañar el equipo y hacer que pierdas tu trabajo. Lo correcto es guardar, cerrar los programas y usar el menú Inicio para apagar.","aria":"asset://aria-asi-se-hace","ejemplo":"Primero guardas tu dibujo, luego cierras Paint, después Inicio → Apagar y esperas a que la pantalla se apague."})
S.append({"id":"m12","type":"ordenar","etapa":"juego","titulo":"Apaga bien el computador","instruccion":"Pon los pasos en el orden correcto.","items":["Guarda tu trabajo","Cierra los programas","Haz clic en Inicio","Elige Apagar","Espera a que se apague la pantalla"],"porQue":"Así no pierdes tu trabajo ni dañas el equipo."})
S.append({"id":"m13","type":"minijuego","etapa":"juego","juego":"carrera","titulo":"Carrera del buen guardián","rondas":[
 {"q":"¿Qué haces antes de apagar el computador?","ops":["Guardar el trabajo","Halar el cable","Golpear el teclado"],"ok":0,"porQue":"Guardar evita perder lo que hiciste."},
 {"q":"¿Cómo se apaga el computador?","ops":["Desconectándolo","Con Inicio y Apagar","Cerrando la pantalla de golpe"],"ok":1,"porQue":"El menú Inicio apaga el equipo de forma segura."},
 {"q":"¿Qué haces si ves humo o chispas?","ops":["Sigo trabajando","Aviso de inmediato al docente","Lo apago halando el cable"],"ok":1,"porQue":"Es un peligro: se avisa al docente al instante."},
 {"q":"¿Qué no se lleva a la sala?","ops":["Cuaderno","Bebidas","Lápiz"],"ok":1,"porQue":"Los líquidos pueden dañar los equipos."},
 {"q":"Al terminar, la silla...","ops":["Se deja tirada","Se guarda en su lugar","Se lleva al patio"],"ok":1,"porQue":"La sala queda ordenada para el siguiente grupo."}]})
S.append({"id":"m14","type":"quiz","etapa":"comprueba","titulo":"Quiz 2: convivencia y apagado","preguntas":[
 q("q1","recordar",D1,"¿Qué haces para pedir la palabra en la sala?",
   [op("Levanto la mano",True),op("Grito el nombre del docente",False,"Gritar interrumpe a los demás."),op("Me paro en la silla",False,"Es peligroso y no respeta el turno."),op("Golpeo la mesa",False,"El ruido molesta y no es respetuoso.")],
   "Levantar la mano mantiene el orden.","Pensar que gritar es más rápido."),
 q("q2","comprender",D3,"¿Por qué NO se apaga el computador halando el cable?",
   [op("Porque puedes dañar el equipo y perder tu trabajo",True),op("Porque el cable se cansa",False,"Los cables no se cansan; se rompen o sueltan."),op("Porque se apaga muy despacio",False,"No es cuestión de velocidad, sino de seguridad."),op("Porque a la pantalla no le gusta",False,"Lo importante es el daño al equipo y al archivo.")],
   "Apagar mal puede dañar los archivos y el equipo.","Creer que apagar es lo mismo que desconectar."),
 q("q3","aplicar",D3,"Terminaste de dibujar en Paint. ¿Cuál es el primer paso para apagar?",
   [op("Guardar el dibujo",True),op("Halar el cable",False,"Antes hay que guardar y cerrar."),op("Cerrar la tapa de golpe",False,"Eso no apaga el equipo correctamente."),op("Apagar el monitor y listo",False,"Apagar solo el monitor deja el equipo encendido.")],
   "Primero se guarda el trabajo.","Apagar sin guardar y perder el dibujo.")]})
S.append({"id":"m15","type":"info","etapa":"aprende","titulo":"Cuida tu cuerpo frente a la pantalla","texto":"Siéntate con la espalda recta, los pies en el piso y la pantalla a la altura de los ojos, a un brazo de distancia. Cada 20 minutos mira a lo lejos unos segundos y estira tus manos y cuello.","aria":"asset://aria-asi-se-hace","ejemplo":"Si tu cuello se inclina hacia abajo para ver la pantalla, pide al docente ajustarla o acomoda tu silla."})
S.append({"id":"m16","type":"drag","etapa":"juego","titulo":"Postura sana o postura mala","zonas":[{"id":"s","nombre":"Postura sana"},{"id":"m","nombre":"Postura mala"}],"chips":[
 {"t":"Espalda recta","z":"s","porQue":"Cuida tu columna."},
 {"t":"Pies apoyados en el piso","z":"s","porQue":"Da estabilidad y evita cansancio."},
 {"t":"Pantalla a la altura de los ojos","z":"s","porQue":"Evita inclinar el cuello."},
 {"t":"Cara pegada a la pantalla","z":"m","porQue":"Cansa los ojos."},
 {"t":"Cuerpo encorvado","z":"m","porQue":"Duele la espalda."},
 {"t":"Jugar horas sin descansar","z":"m","porQue":"Cansa los ojos y el cuerpo."}]})
S.append({"id":"m17","type":"fill","etapa":"repaso","titulo":"Completa la norma","items":[
 {"antes":"Para pedir la palabra, levanto la","ans":["mano"],"despues":".","porQue":"Así se respeta el turno."},
 {"antes":"En la sala no se come ni se toman","ans":["bebidas","líquidos","liquidos"],"despues":".","porQue":"Los líquidos dañan los equipos."},
 {"antes":"Antes de apagar, hay que","ans":["guardar"],"despues":"el trabajo.","porQue":"Así no se pierde lo que hiciste."},
 {"antes":"Cada 20 minutos miro a lo","ans":["lejos"],"despues":".","porQue":"Descansa los ojos."}]})
S.append({"id":"m18","type":"sopa","etapa":"juego","titulo":"Sopa del guardián","intro":"Lee la pista y encuentra la palabra escondida.","tam":10,"palabras":[
 {"palabra":"TECLADO","pista":"Tiene letras y números"},
 {"palabra":"MOUSE","pista":"Mueve la flecha en la pantalla"},
 {"palabra":"CABLE","pista":"No se debe halar"},
 {"palabra":"APAGAR","pista":"Se hace con Inicio, no con el cable"},
 {"palabra":"TURNO","pista":"Se espera para usar el equipo"}]})
S.append({"id":"m19","type":"abierta","etapa":"explica","titulo":"Explícaselo a un compañero nuevo","intro":"Imagina que llega un compañero nuevo a la sala. Cuéntale con tus palabras. Tu docente lo leerá.","minPalabras":6,"ejemplo":"«En la sala no se come, se levanta la mano y se apaga con Inicio».","prompts":["Explica con tus palabras tres normas que debe cumplir un compañero nuevo en la sala de informática."]})
S.append({"id":"m20","type":"info","etapa":"aprende","titulo":"Cuida tu sesión y tus archivos","texto":"Cada niño trabaja en su propio puesto. No cambies ni borres los archivos de otros, y cuando termines cierra tu sesión para que nadie use tu trabajo.","aria":"asset://aria-asi-se-hace","ejemplo":"Si encuentras un dibujo de otro niño, no lo borres ni lo cambies: avisa a tu docente.","imagen":"asset://nino-que-pulsa-cerrar-sesion-en-una-comput-030c","alt":"Niño que pulsa cerrar sesión en un computador"})
S.append({"id":"m21","type":"relampago","etapa":"repaso","titulo":"Relámpago 2: ¿verdadero o falso?","intro":"Responde rápido sobre las normas de la sala.","segundos":8,"vidas":3,"opciones":["Verdadero","Falso"],"items":[
 {"texto":"Se puede llevar una bebida a la sala","correcta":1,"porQue":"Los líquidos dañan los equipos."},
 {"texto":"Se levanta la mano para pedir la palabra","correcta":0,"porQue":"Así se respeta el turno."},
 {"texto":"Se debe guardar el trabajo antes de apagar","correcta":0,"porQue":"Para no perder lo que hiciste."},
 {"texto":"Es válido halar el cable para apagar","correcta":1,"porQue":"Puede dañar el equipo."},
 {"texto":"La espalda debe ir recta frente a la pantalla","correcta":0,"porQue":"Cuida tu espalda."},
 {"texto":"Puedo borrar los archivos de otro niño","correcta":1,"porQue":"Cada quien cuida su trabajo."},
 {"texto":"Se cierra la sesión al terminar","correcta":0,"porQue":"Protege tu trabajo."},
 {"texto":"Se puede gritar en la sala","correcta":1,"porQue":"El ruido distrae a todos."}]})
S.append({"id":"m22","type":"quiz","etapa":"comprueba","titulo":"Quiz 3: postura y archivos","preguntas":[
 q("q1","recordar",D4,"¿Cada cuánto debemos descansar la vista de la pantalla?",
   [op("Cada 20 minutos",True),op("Solo al final del día",False,"Es demasiado tiempo; los ojos se cansan."),op("Nunca",False,"Los ojos necesitan descansar."),op("Cada 5 horas",False,"Es demasiado tiempo sin descanso.")],
   "Cada 20 minutos miramos a lo lejos.","Creer que el cansancio solo importa si hay dolor."),
 q("q2","comprender",D4,"¿Por qué debemos tener la espalda recta?",
   [op("Para cuidar la columna y no cansarnos",True),op("Para que el teclado funcione",False,"El teclado funciona igual; es nuestro cuerpo el que se cuida."),op("Para ver más pequeño",False,"La postura no cambia el tamaño de la pantalla."),op("Para que la silla dure más",False,"La postura cuida el cuerpo, no la silla.")],
   "Una buena postura evita dolores de espalda.","Pensar que la postura es solo de apariencia."),
 q("q3","aplicar",D2,"Encuentras en el computador un dibujo de otro niño. ¿Qué haces?",
   [op("No lo toco y aviso al docente",True),op("Lo borro para hacer espacio",False,"No se borra el trabajo de otros."),op("Le cambio el nombre",False,"Eso confunde y no es tuyo."),op("Lo copio y lo entrego como mío",False,"Presentar el trabajo de otro como tuyo es deshonesto.")],
   "Respetamos el trabajo de otros.","Creer que se puede usar lo de otros sin permiso.")]})
S.append({"id":"m23","type":"cuaderno","etapa":"tu","titulo":"Trabajo escrito en tu cuaderno","encabezado":"Misión Guardianes de la sala · Tecnología 4.° · tu nombre y la fecha","partes":[
 {"titulo":"PARTE 1 · Mis normas","instrucciones":"Escribe en tu cuaderno, con mínimo 3 renglones cada punto.","puntos":["Escribe tres normas de la sala de informática y por qué es importante cada una.","Dibuja a un niño cuidando el computador y escribe una frase que lo explique."]},
 {"titulo":"PARTE 2 · Mi compromiso","instrucciones":"Piensa y responde con tus palabras.","puntos":["Escribe los pasos para apagar bien el computador.","Escribe qué harías si ves a un compañero comiendo en la sala."]}]})
S.append({"id":"m24","type":"candado","etapa":"reto","titulo":"El candado secreto","intro":"Resuelve los acertijos, junta los 3 dígitos y abre el candado.","tesoro":"¡Eres un Guardián de la sala! Te ganaste un tesoro de XP.","acertijos":[
 {"q":"¿Qué haces antes de apagar el computador?","ops":["Guardar el trabajo","Halar el cable","Golpear el teclado"],"ok":0,"digito":4,"porQue":"Guardar evita perder lo que hiciste."},
 {"q":"¿Qué NO se lleva a la sala?","ops":["Cuaderno","Bebidas","Lápiz"],"ok":1,"digito":7,"porQue":"Los líquidos dañan los equipos."},
 {"q":"¿Cómo se pide la palabra?","ops":["Gritando","Levantando la mano","Golpeando la mesa"],"ok":1,"digito":2,"porQue":"Levantar la mano mantiene el orden."}]})
S.append({"id":"m25","type":"evalFinal","etapa":"reto","titulo":"Reto final","preguntas":[
 q("e1","recordar",D2,"¿Cuál de estas acciones cuida el equipo?",
   [op("Presionar las teclas con suavidad",True),op("Halar los cables",False,"Se pueden soltar o romper."),op("Comer en el puesto",False,"Las migas dañan el teclado."),op("Rayar la pantalla",False,"La pantalla se daña.")],
   "Las teclas se presionan suavemente.","Pensar que apretar fuerte las hace funcionar mejor."),
 q("e2","recordar",D3,"¿Cuál es el primer paso para apagar bien el computador?",
   [op("Guardar tu trabajo",True),op("Halar el cable",False,"Antes hay que guardar y cerrar."),op("Apagar la pantalla",False,"El equipo sigue encendido."),op("Cerrar de golpe",False,"No es una forma segura.")],
   "Primero se guarda el trabajo.","Apagar sin guardar."),
 q("e3","comprender",D1,"¿Por qué existen las normas en la sala?",
   [op("Para convivir y cuidar los equipos de todos",True),op("Para castigar a los niños",False,"Las normas ayudan, no castigan."),op("Para que el docente se divierta",False,"Las normas son para todos."),op("Para que el computador dure menos",False,"Las normas ayudan a que dure más.")],
   "Las normas ayudan a convivir y cuidar.","Creer que las normas solo son prohibiciones."),
 q("e4","comprender",D4,"¿Qué puede pasar si trabajas encorvado mucho tiempo?",
   [op("Te puede doler la espalda",True),op("El computador se apaga",False,"El computador no depende de tu postura."),op("Tus archivos se borran",False,"La postura no afecta los archivos."),op("La pantalla cambia de color",False,"La postura no cambia la pantalla.")],
   "Una mala postura causa dolores.","Pensar que la postura no tiene consecuencias."),
 q("e5","aplicar",D2,"Un compañero derrama agua junto a su computador. ¿Qué es lo mejor?",
   [op("Avisar al docente de inmediato",True),op("Secarlo y seguir",False,"El agua puede dañar el equipo por dentro."),op("Esconderlo",False,"Esconderlo empeora el daño."),op("Pedir que lo encienda más rápido",False,"Encender con humedad es peligroso.")],
   "Avisar al docente evita daños mayores.","Creer que secar por fuera basta."),
 q("e6","analizar",D1,"Dos compañeros gritan en la sala mientras otros trabajan. ¿Qué norma no cumplen?",
   [op("Hablar en voz baja y respetar a los demás",True),op("Guardar la silla",False,"No se trata de las sillas."),op("Apagar con Inicio",False,"No se trata de apagar."),op("Manos limpias",False,"No se trata de la limpieza.")],
   "Gritar molesta y no respeta a los demás.","Creer que hablar fuerte no afecta a nadie.")]})
S.append({"id":"m26","type":"final","titulo":"¡Misión cumplida, Guardián!","aprendiste":["Conoces las normas de convivencia de la sala de informática.","Cuidas el equipo: manos limpias, sin comida ni bebidas y con suavidad.","Sabes apagar bien el computador, paso a paso, y cuidar tu postura."],"siguiente":"En la semana 2 descubriremos qué es la tecnología y qué artefactos nos ayudan cada día."})

meta = {"claseId":"semana1_tec4_p1","semana":1,"grado":4,"materia":"Tecnología e Informática","titulo":"Guardianes de la sala: normas y cuidado del equipo","dba":"DBA: Reconoce y practica normas de uso y cuidado de la sala de informática y de los equipos","promptVersion":"45.0","tema":"espacio",
 "cofres":[{"icono":"🧼","nombre":"Manos limpias"},{"icono":"🔌","nombre":"Cable seguro"},{"icono":"🛡️","nombre":"Escudo del guardián"},{"icono":"⭐","nombre":"Estrella de la sala"},{"icono":"🏆","nombre":"Trofeo del guardián"}],
 "historia":["¡Alerta en la sala! El Rey del Caos dejó migas, cables sueltos y ruido por todos lados.","El Rey del Caos presume: «¡Nadie cuida los computadores, ja, ja!»","Necesito guardianes que conozcan las normas y apaguen bien los equipos. ¿Aceptas?"]}
json.dump({"meta":meta,"slides":S},open("semana1_tec4_p1.datos.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
print(len(S),"slides")
