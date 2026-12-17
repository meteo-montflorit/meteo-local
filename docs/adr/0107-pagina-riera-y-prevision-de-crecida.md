# 107. Página «Riera» y previsión de crecida con los modelos

Fecha: 2026-10-19 · Estado: aceptado

## Contexto

Juanjo preguntó si se puede prever la crecida de la riera con horas de
antelación a partir de las previsiones («sería algo muy provisional pero
podría alertar de una situación de posible peligro»). El aviso de la riera
(ADR 0027) sale de la lluvia medida en Sant Cugat y del radar de la hora
siguiente: avisa cuando ya llueve fuerte, con una hora de margen como mucho.
Con las previsiones pasadas de los modelos (Open-Meteo las archiva;
`calibracio/dades`, 2024-2026) se midió qué habrían dicho: el modelo que más
da, con 20 mm o más en 3 horas, señala 21 días en 2,75 años, 4 con 35 mm
reales; de los tres desbordamientos vio venir dos y no el del 29-09-2026
(13 mm previstos, 66 caídos). Juanjo decidió: «estos avisos previos de
momento no saldrían como alerta ya que no podemos dar falsos positivos que
provoquen alarma. Quedaría únicamente en su pestaña (con punto cuando
aparezca) indicando que hay una situación de riesgo pero dejando muy claro
que es una previsión y que la situación puede cambiar en cualquier momento.
Hay que indicar la diferencia con las alertas de la riera que sí se basan en
datos reales del momento». Aprobó la propuesta con el punto ámbar y las tres
partes («hazlo así»).

## Decisión

- **Una pestaña «Riera»** (`web/riera.html`, `riera.js`), tras «Perill», con
  lo que necesita el vecino y nada más (Juanjo, tras la primera versión:
  «demasiada información para el vecino del barrio… si quieres pon aparte
  todos estos datos de ahora»; «demasiados desplegables, deja solo uno
  donde esté todo»): bajo la entrada, la misma invitación que en «Perill» a
  activar las notificaciones, con el enlace a «Notificacions» (desde la
  3.169.0; Juanjo, 20-10-2026: «en la riera añade un enlace para activar las
  notificaciones, como en la sección de avisos»); encima de todo, la línea
  «Actualitzat a les…», justo debajo de las pestañas como en las demás
  páginas (desde la 3.169.1; antes iba tras la entrada); **Avís**, si hay uno activo (la misma franja que en
  «Perill», con el enlace), **Ara** (una línea con el nivel y la lluvia
  medida: «Sense risc de crescuda ara…», en verde), **Properes hores** (la
  previsión, con el recuadro «És una previsió en fase de proves…» que dice
  qué es el aviso de la riera y de dónde sale; desde la 3.161.1, solo con
  «Risc de crescuda possible»: en verde no hay nada que matizar, Juanjo,
  19-10-2026) y un solo desplegable «Més
  informació» con el detalle (radar, índice, Fabra, cada modelo, las 24
  horas), los episodios con aviso, los desbordamientos conocidos, el enlace
  al mapa de la riera (montflorit.github.io/riera/) y cómo se deciden el
  aviso y la previsión.
- **La previsión** (`riera.previsio`, `riera.previsio_models`): cada pasada,
  la lluvia por horas de AROME HD, AROME, ICON-EU y ECMWF en
  `config.CONCA_RIERA`, 24 horas; para cada modelo su máximo de 3 horas y
  manda el que más da (ADR 0103: el máximo no rebaja la lluvia fuerte), con
  su ventana y la media de los modelos en ella; lo mismo a 6 horas; la
  lluvia de las últimas 24 horas en Sant Cugat (el suelo mojado, 12.3). La
  página solo dice que el suelo mojado hace subir antes la riera desde 1 mm;
  con menos, da la cifra sola, y con 0, «no ha plogut» (3.209.1, a raíz del
  revisor: con 0,0 mm hablaba de suelo mojado). La frase dice que la cifra
  es de Meteocat («A Sant Cugat (Meteocat)…», 3.210.1): cuando el bloque
  «Ara» toma la mediana de las estaciones particulares, sus 6 horas podían
  superar las 24 horas de Meteocat y parecía una contradicción (revisor,
  03-11-2026: 6,1 mm en 6 horas y 5,8 en 24). El «Índex» del detalle dice
  que es el peor momento de aquí a una hora (ADR 0057). La frase del radar
  da los milímetros desde 0,1 (3.212.2): hasta entonces, por debajo de 1 mm
  decía «El radar no hi veu pluja per a l'hora següent» mientras el índice
  los sumaba (revisor, 04 y 05-11-2026: índice de 0,4 y 0,5 mm con 0,0
  medidos).
  «Risc de crescuda possible» desde `RIERA_PREVISIO_MM = 20`. Va en
  `casa.json` (`riera_previsio`) y en `avisos.json`, para la pestaña.
- **No es un aviso**: no sale por Telegram, ni en el navegador, ni en «Avisos
  actius», ni en «Perill», ni en «Si surts». Solo en su página, con un texto
  fijo que dice que es una previsión que puede cambiar, que fallan a menudo
  (uno de tres desbordamientos visto) y que los avisos de la riera salen de
  lo medido.
- **El punto de la pestaña «Riera»** (`comu.senyalaRiera`, `.punt-riera`):
  **rojo** si hay un aviso de la riera activo no visto (el criterio del
  punto de «Perill», solo con la riera; Juanjo: «en esta página deberá
  aparecer también con punto rojo las alertas de la riera»); **ámbar**
  mientras la previsión diga «possible» y haya aparecido después de la
  última visita (`inici`, que se conserva en `estat/riera-previsio.json`
  mientras dura). Ámbar y no rojo: el rojo es el de una situación de
  peligro con datos reales.
- **Se mide**: `registre/riera-previsio.csv` apunta cada pasada;
  `riera.py previsio-resum` compara por días con lo que midió Sant Cugat.
  En primavera de 2027, con la temporada de otoño registrada, se decide con
  datos si el umbral cambia o si entra el conjunto de previsiones (una
  probabilidad en vez de una cifra).
- La barra de pestañas pasa a cinco en el móvil (`grid-template-columns:
  repeat(5, 1fr)`); «Riera» cabe en 320 px.

## Alternativas descartadas

- **Avisar por Telegram o en el navegador**: de 4 a 8 falsas alarmas al
  año por cada acierto, y el episodio más grave invisible.
- **El máximo por hora entre modelos** (sumar en cada hora el modelo más
  alto): da cifras que ningún modelo prevé (31,9 mm el 19-10-2026 cuando el
  modelo que más daba preveía 23,5) y con el archivo, 27 días de señal por
  21. Se usa el máximo por modelo.
- **Meter la previsión en «Perill»**: mezclaría una previsión con las
  situaciones con datos reales, justo lo que Juanjo quiere separar.
- **Solo la previsión en la pestaña**: alguien podría mirarla en plena
  crecida y ver «possible» mientras el aviso real está en «Perill»; la
  pestaña lleva primero lo medido.

## Validación

- `tests/test_riera.py` (`Previsio`: el modelo que más da, la ventana, la
  media, el nivel, 25 horas; con red simulada, el `inici` que se conserva
  entre pasadas, el registro y el resumen), `tests/test_montflorit.py` (la
  página en las dos lenguas) y la prueba de traducciones (`i18n/claus.js`
  recorre `riera.js`).
- La medida del archivo: `riera_prev.py` en la carpeta de trabajo de la
  sesión del 19-10-2026 (las cifras están en `docs/estadistica.md`, 12.6).
- La página en Chromium y Firefox, móvil y escritorio, claro y oscuro, con
  los datos del 19-10-2026 (AROME HD preveía 23,5 mm de 16 a 19 h:
  «possible»), y axe-core.

**Tres correcciones del revisor** (26-10-2026, 3.205.1; ADR 0101, la primera
revisión con todas las páginas). Juanjo: «arregla los fallos».

- **La ventana empieza en la hora en curso.** La lluvia de 3 horas más alta se
  buscaba en las ventanas que acaban en cada hora del horizonte, y la que
  acaba en la primera empezaba dos horas antes. Con 0 mm en todos los modelos
  era la que quedaba: a las 19:24 la página decía «entre les 17 i les 20 h».
  Ahora solo cuentan las ventanas que empiezan en la hora en curso o después
  (`previsio_models`), y con 0 mm la página no da horas: «Els models no hi
  preveuen pluja». Validación: `tests/test_riera.py`
  (`test_la_finestra_no_comenca_abans_d_ara`).
- **Los desbordamientos que vio venir.** La página decía que la señal de 20 mm
  solo vio venir el del 4-10-2026; según la medida (`docs/estadistica.md`,
  12.6), vio dos: abril de 2024 (30 mm previstos) y 4-10-2026 (88). Se corrige
  en catalán y castellano.
- **27 días en `config.py`.** El comentario de `RIERA_PREVISIO_MM` daba la
  cifra del máximo por hora, descartado (ver «Alternativas descartadas»); la
  del método que se usa es 21, la de la página.

## Cambio del 14-11-2026 (3.219.0): los modelos no contradicen a «Ara»

- **Contexto**: con el aviso de atención abierto y «Ara» en atención (5,4 mm
  medidos y unos 32 previstos por el radar en la hora siguiente), «Properes
  hores» decía en verde «Cap senyal de crescuda en les properes 24 hores. Com
  a molt, 0,2 mm en 3 hores segons els models». Las dos cosas salían de
  fuentes distintas (radar para la hora siguiente, modelos para 24 horas) y
  ninguna lo decía; la cifra del radar, además, estaba plegada en el detalle.
  Juanjo: «el aviso y las properes hores dicen cosas contradictorias».
- **Decisión**: si «Ara» tiene nivel (registro, atención o peligro), la línea
  de los modelos va en gris (`avis-item neutre`) y dice «Els models no hi
  veuen pluja forta: com a molt … Per a la propera hora mana el radar (a
  «Ara»).»; sin nivel en «Ara», como antes. La línea de «Ara» lleva lo que
  prevé el radar («…, i el radar en preveu uns 32 més fins d'aquí a una
  hora.») cuando es 1 mm o más; por debajo, sigue en el detalle.
- **Validación**: `probar-web` en Firefox móvil y Chromium de escritorio en
  oscuro con los datos de las 17:09, y axe-core sin infracciones en «Riera»,
  «Perill» y la portada.

## Cambio del 17-12-2026 (3.247.0): «Ara» dice qué significan los datos

- **Contexto**: con 20,1 mm en 3 horas y unos 5 más previstos por el radar,
  «Ara» decía «Plou a la conca» y las cifras, sin decir si eran mucho o poco
  para la riera. Juanjo: «faltaría una conclusión… para no dejarlo a la
  interpretación del usuario».
- **Decisión**: en el nivel de registro (amarillo, por debajo del aviso), la
  línea acaba con «**Ara no hi ha risc de desbordament:** l'avís d'atenció
  comença a 35 mm en 3 hores.». Si el radar suma algo al índice (`index`
  mayor que lo medido en 3 horas), lo dice: «amb el radar s'arriba a uns 27
  mm, i l'avís d'atenció comença a 35.». La cifra es el mismo índice que
  decide el aviso, redondeado hacia abajo para que 34,6 no se lea «uns 35»
  junto a «comença a 35». El índice no es lo medido más lo del radar: es el
  peor momento de la hora siguiente, y la lluvia que sale de la ventana de 3
  horas se resta; por eso, con 20,1 mm y 3 del radar a las 17:19, el índice
  era 20,1 y la frase no da cifra. En preaviso, atención y peligro el título
  ya es la conclusión y no cambia nada.
- **Validación**: `probar-web` en Chromium, Firefox y WebKit móvil, claro y
  oscuro, en catalán y castellano, con los datos publicados a las 17:27 y con
  una copia con índice 27,4.
