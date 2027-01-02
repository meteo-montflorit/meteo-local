# 101. Coherencia de lo que dice la web: un solo estado de la lluvia, reglas fijas y un revisor con IA

Fecha: 2026-10-18 · Estado: aceptado

## Contexto

En unos días Juanjo encontró varias contradicciones que nadie había visto y
que ninguna prueba detectaba:

- la ficha de Meteocat en «Perill» seguía diciendo el domingo «Observat ara…
  dissabte 17 de 19 a 22 h» (ADR 0092);
- el radar decía «Pluja a sobre» mientras ninguna estación medía lluvia («lo
  decía el radar: lluvia encima, pero no había»);
- una cuenta atrás de lluvia convivía con una hora «sense pluja».

Juanjo: «no debería comprobar la coherencia de todo lo que se anuncia en la
web? … puede haber incoherencias de otro tipo que no te he dicho o que
todavía no hemos detectado. la ia debe estar atenta a ellas, también cuando
se mandan las previsiones, alertas, etc. hazlo todo».

Un inventario del código (todo lo que la web y el bot afirman, de dónde sale
cada cosa y qué pares pueden contradecirse) dio 25 pares y dos fallos claros.
La causa común: cada bloque decide con sus propios datos y sus propios
umbrales.

## Decisión

### 1. Un solo estado de la lluvia (`casa.estat_pluja`)

`pluja_ara` se calcula una vez en el NAS: `plou` (alguna estación del barrio
que cuenta ha medido lluvia en los últimos 15 minutos), `radar_sobre` (el
radar la pone encima, llegada en 5 minutos o menos o ya pasada, y ninguna
estación la mide), `arriba` y `possible` (el radar la ve venir, 50 % y 20 %)
o `no`. Manda lo medido, luego el radar, luego el modelo. De él salen el
recuadro del radar de la portada y del bot, que con `radar_sobre` dice «Pluja
a sobre segons el radar · cap estació del barri no en mesura», y la línea
«Ara mateix» del resumen (bot y «Consultes», `bot.text_ara`), que dice «pluja
a sobre segons el radar» en lugar de «no plou» (desde la 3.216.4, tras
contradecirse con la portada el 09-11-2026). Las tres
primeras horas de la tabla se ajustan a él (`ajusta_hores`): si el radar la
pone encima o la ve llegar dentro de una hora, esa hora no puede decir «sense
pluja». Esto vale también con la previsión anterior, que no llevaba el
radar.

### 2. Lo que se arregla del inventario

- **Fallos**: los riesgos propios no se cerraban nunca (`avisos_bot` miraba
  `ara`, que no existe; los que llevaban días abiertos se cierran sin avisar);
  la web y el bot decían «llindars de l'AEMET» y los umbrales son de Meteocat
  desde el 16-10-2026.
- **Radar**: si llueve encima, no sale «la més propera»; la lluvia de la
  tabla que solo viene de la que acaba de caer (persistencia) no se presenta
  como «pluja que el radar encara no veu»; «Plou» no va con «0 mm avui»; la
  nota «els models no veuen aquesta pluja» usa la lluvia del barrio
  (mediana), la misma que «Ara».
- **Fechas**: los avisos de AEMET dicen el día («Des del dilluns 19…»), no
  «demà», porque la ficha se relee otros días. Una ficha de un aviso que aún
  no ha empezado dice «Previst · Comença …», no «Actiu ara» (`comenca`).
- **Umbrales y palabras, una sola regla**: la intensidad del aviso de lluvia
  usa las franjas del radar, las de Meteocat desde la 3.211.0 (6, 40 y 80
  mm/h, ADR 0043; antes, las de AEMET, y antes aún, «forta» desde 4); las etiquetas del tramo «ratxes» y «calor», los umbrales del
  riesgo propio (más de 72 km/h y de 36,8 °C; una prueba lo comprueba); la
  nieve, con un decimal y redondeada (no «0 cm»); el riesgo «Pluja intensa
  prevista» y las etiquetas «pluja forta / torrencial» solo cuentan las horas
  en que puede llover (20 % o más) y, si ninguna llega al 50 %, dicen la
  probabilidad.
- **Si surts**: el temps violent de Meteocat cuenta como las tormentas; «ni el
  radar… hi veuen pluja» solo si el radar de verdad no ve nada; por debajo del
  20 %, donde la tabla dice «sense pluja», «poca probabilitat de pluja» en vez
  de «pot ploure» (el umbral aprendido no cambia, ADR 0069); «Sense pluja ni
  vent fort a l'anada ni a la tornada» en los vehículos, que solo miran esas
  horas; y, como con los planes de Protecció Civil, se dice que el consejo no
  tiene en cuenta el peligro de la riera ni un incendio cercano.
- **Resumen del día**: la lluvia de 0 a 6 h de la tarjeta de hoy es «De
  matinada» («Aquesta nit» del resumen de mañana va de 18 a 6 h); la
  temperatura «d'aquí a mitjanit» incluye la medida ahora.
- **El bot**: «no plou» ya no va con un icono de lluvia.

Se dejan, con su motivo: la hora en que pararía la lluvia (radar, en
entrenamiento, ADR 0049) frente a la persistencia de la tabla, que es
estadística y está validada; los ecos débiles que ponían el modo vigilancia
(desde la 3.166.2 ya no lo ponen, ADR 0010; seguimiento cerrado el
07-11-2026 sin más cambios, ADR 0019); los
umbrales aprendidos de «Si surts» (ADR 0069), y el plan de Protecció Civil
oculto por no tener motivo meteorológico (ADR 0062).

### 3. Reglas fijas y revisor con IA (`revisor.py`)

En el NAS, tras cada publicación y aparte del reloj:

- **Reglas fijas** (`regles`), sin IA, en cada pasada: ninguna ficha abierta
  (sin `fi` y sin `fins` ya pasado, como la cuenta «Perill») habla de horas
  pasadas, «Observat ara» solo con la observación vigente, la
  hora en curso dice «Plou ara» si llueve, y las páginas no dicen «No plou» y
  «Pluja a sobre» sin aclarar que es el radar.
- **El revisor** (Claude, `C.REVISOR_MODEL` = `claude-sonnet-5-6`, con el
  Claude Code y el token del contenedor; una sola respuesta, sin
  herramientas) se despierta solo cuando: ha salido un aviso a los vecinos;
  es la hora de los resúmenes (05:50, antes de los de 6, 7 y 8, y 20:50, antes
  del de mañana); falla una regla nueva, o cambia lo que concluye la web
  (llueve o no, el modo, los avisos y sus niveles, las fichas abiertas), como
  mucho cada 30 minutos (`C.REVISOR_MIN_MIN`). Lee las páginas ya dibujadas
  (con Chromium sin pantalla y los datos que se acaban de publicar; cuáles,
  en «Todas las páginas», más abajo), el resumen del bot, los últimos avisos y los datos
  medidos y oficiales, y dice qué es falso, caducado o contradictorio. Se le
  pasa lo que ya ha contado los dos últimos días, para que no lo repita.
- **Qué hace con lo que encuentra** (Juanjo, 18-10-2026: «me parece bien»):
  - corrige solo lo que únicamente quita líneas de una ficha o de un aviso
    enviado (`treu_linies`); lo comprueba el código, no la IA. La corrección
    vive en `correccions.json`, `avisos_bot` la aplica en cada pasada mientras
    el texto siga siendo el corregido, y el bot edita los mensajes de Telegram
    de las últimas 48 horas (`bot.corregeix`). Los avisos al navegador ya
    llegados no se pueden corregir. El reloj publica en el minuto siguiente;
  - lo demás (cambiar un texto, cerrar una ficha) se lo pregunta a Juanjo con
    botones (Aplicar / Dejar); nunca inventa un aviso ni envía nada a los
    vecinos;
  - avisa siempre a Juanjo por el bot de los agentes: un mensaje por cada
    corrección, con «Deshacer»; uno por revisión con lo grave y lo medio que
    hay que arreglar en el código (desde el 03-12-2026, por `avisar-juanjo`:
    pasa antes por el agente del NAS; ver al final); lo leve, al registro
    (`registre/revisor.jsonl`, `revisor.py estat`).

## Alternativas descartadas

- **Que la IA escriba los avisos**: los avisos de peligro tienen que salir en
  el momento y siempre igual; los errores encontrados no eran de entender el
  texto oficial, que llega con datos estructurados, sino del manejo propio.
- **Que la IA corrija sin límites**: una corrección equivocada que quite un
  aviso vigente hace más daño que una línea caducada.
- **Una revisión en cada pasada**: con la lluvia, decenas al día; con los
  desencadenantes, unas pocas, y en épocas secas, casi solo las de los
  resúmenes.

## Consecuencias

- Coste: una revisión tarda de 50 a 75 segundos y gasta lo equivalente a unos
  0,35-0,40 USD de la API (va con la suscripción del token). Con dos al día y
  las de los avisos y cambios, de 2 a 10 al día según el tiempo.
- `nas/reloj.sh` cambia: hay que copiarlo al NAS y reconstruir el contenedor.
  `publica.sh` deja `avisos.json` junto al estado para el revisor.
- El bot guarda el número de cada mensaje de aviso que envía (sin más datos,
  y lo borra a los 3 días con el aviso) para poder corregirlo.

## Evidencia

- 18-10-2026 a las 6:40: Meteocat aún daba las franjas del sábado en el aviso
  vigente; la ficha decía «Observat ara».
- Inventario del código del 18-10-2026: 25 pares que pueden contradecirse y
  los dos fallos, comprobados en el código (`avisos_bot.py`, `casa.py` no
  escribe `ara`; `config.py`, umbrales de Meteocat).
- Revisión de prueba con los datos de las 7:14 (antes de los arreglos):
  encontró, entre otras cosas, las fichas cerradas de AEMET con «demà»; la de
  las 7:40, «Actiu ara» en avisos que empiezan el lunes. Las dos, corregidas.
  También dio dos falsas alarmas (la barra vertical de la tabla y la franja
  del resumen), explicadas ahora en sus instrucciones.

## Riesgos y limitaciones

- La IA puede equivocarse: por eso solo quita líneas sola, y todo se le dice
  a Juanjo con el texto de antes y de después.
- Lo que se corrige en la web es una corrección de los datos, no del
  programa: el fallo vuelve hasta que se arregle el código.
- Si Chromium no está, el revisor trabaja sin las páginas dibujadas.

## Validación

`tests/test_revisor.py` (reglas, correcciones solo de líneas, que la
corrección caduca si el texto cambia, que va al bot, cuándo se despierta, un
mensaje por revisión), `tests/test_bot.py` (edición de los mensajes enviados,
una vez y no pasadas las 48 horas; cierre de los riesgos propios),
`tests/test_web.py` (el radar con el estado único, las etiquetas con los
umbrales de config, «Si surts»), `tests/test_riscos.py`, `tests/test_smp.py`
y `tests/test_pluja_arriba.py`. Dos revisiones reales con Sonnet 5.5 y los
datos del momento. La web, vista en Chromium y Firefox, en escritorio y
móvil.

## Cambio del 18-10-2026 (3.136.1): lo que vio la primera revisión en el NAS

La primera revisión real (07:46, 34 s, 0,17 USD) encontró tres cosas, y se
arreglan en el código:

- La ficha de AEMET de tormentas, abierta con la versión anterior, no llevaba
  cuándo empieza y decía «Actiu ara»: las fichas abiertas de AEMET lo toman
  de su clave (`aemet:tipus:inici`).
- «Avisos actius (3)» en «Si surts» tenía 4 líneas al desplegarlo: Meteocat
  da un aviso por meteoro. Las líneas de Meteocat se agrupan por fenómeno
  (`smp.textos` da el fenómeno), como en el bloque plegado.
- Una ficha creada el día 16 decía «demà» de su día: la nota del revisor
  cubre ahora las fichas creadas antes del 18-10-2026, no solo las cerradas.

## Cambio del 18-10-2026 (3.136.2): el texto de antes y el de después

El mensaje de una corrección automática lleva el texto de antes y el de
después, sin el HTML de Telegram, y el de una propuesta, el texto actual y el
propuesto (Juanjo: «sí, añádelo»). Hasta ahora solo decía dónde estaba el
error y por qué.

## Cambio del 18-10-2026 (3.138.1): el asterisco de la persistencia

El revisor encontró «*» («Hi compta la pluja que cau ara al barri») y «Pluja
feble» en la tabla con «No plou» arriba. La persistencia sube las primeras
horas por la lluvia de la última hora (`consens_pluja(...)["pluja_1h"]`),
aunque ya haya parado: el cálculo es el validado, el rótulo era inexacto.
Ahora dice «Hi compta la pluja de l'última hora al barri, encara que ja hagi
parat», y «Com funciona», «Si ha plogut a l'última hora…» en vez de «Si ja
plou». La parte alta redondeada («1 °C més» con 0,5) era la regla de Juanjo
del 13-10-2026 y se le explica al revisor.

## Cambio del 18-10-2026 (3.138.2): la ficha alargada por AEMET

El revisor encontró en el historial de «Perill» la ficha de tormentas del
17-10 con «fins a mitjanit» en el texto y final a las 03:59 del 18. La hora
era la buena: AEMET juntó en ese aviso el del día siguiente de 0 a 4 h y lo
alargó (`tanca_aemet`); el texto es el que publicó al principio. No era un
desfase de zona horaria, como suponía el revisor. Juanjo aprobó que la ficha
lo diga en vez de enseñar al revisor a callarlo: al alargarse, la ficha guarda
el final con que se publicó (`allargat_de`) y, debajo de la línea de cuándo
dura, dice «L'AEMET l'ha allargat fins a dg. 18/10, 03:59», también en el
texto que se comparte. La ficha del 17-10 se completó a mano en el estado del
NAS. Los mensajes de Telegram y del navegador no cambian: se enviaron con el
final que tenían.

## Falsa alarma del 18-10-2026: asterisco con hueco

El revisor avisó cuatro veces (filas 9–10, 11–12, 12–13 y, a las 12:58,
14–15 y 15–16) de que el «*» salía en horas futuras y no en una intermedia,
y lo tomaba por un fallo que debía limitarse a la hora en curso. No lo es: la
persistencia cubre las cuatro primeras filas (ADR 0007) y cada fila lleva la
cifra mayor, la del modelo o la de la persistencia. A las 12:58, con 0,5 mm en
la última hora, la persistencia daba 47,5 %, 40 % y 34 % para las tres horas
siguientes, y el modelo, 54 %, 39 % y 14 %: la fila 13–14 era del modelo y
las otras dos, de la persistencia. Se explica en `revisor-instruccions.md`;
el cálculo no cambia.

## Cambio del 18-10-2026 (3.138.5): la leyenda del asterisco explica el hueco

Para que quien lee la tabla entienda lo mismo que ahora sabe el revisor, la
leyenda del «*» dice «Xifra que ve de la pluja de l'última hora al barri,
encara que ja hagi parat: els models en donaven menys» (antes, «Hi compta la
pluja de l'última hora al barri, encara que ja hagi parat»), en catalán y
castellano (Juanjo: «sí, aplica la leyenda»). Y la R4 «per carretera» por un
autobús entre Terrassa Nord y Manresa se corrige en el código (ADR 0029).

## Cambio del 18-10-2026 (3.138.6): tres hallazgos leves del revisor

- **«Si surts» daba por acabado un riesgo que volvía**: «Cap a les 15 h
  s'acaba el risc de pluja» con lluvia posible de 16 a 0 h. Si el riesgo
  vuelve dentro de la salida, dice «De 15 a 16 h, sense risc de pluja» (o
  «sense avís oficial per pluja»); «s'acaba» solo si no vuelve.
- **La lluvia de 15 minutos era solo la de casa** y la de la última hora, la
  mediana del barrio: 0,3 mm en 15 minutos y 0 en la hora. Ahora también va
  por consenso (ADR 0085); con las mismas estaciones, las medianas no se
  cruzan. El revisor sabe que «Plou» basta con una estación.
- **El radar marcaba «†» con un 5 %**: la regla de los milímetros no pedía
  probabilidad, y el recuadro, que dice «Pot arribar pluja» desde el 20 %,
  decía que no venía lluvia. Ahora el radar solo sube una hora si su
  probabilidad llega a `PROB_ATENCION` (ADR 0019). En el registro de octubre,
  de 36 horas marcadas por el radar, esta era la única por debajo.

## Cambio del 19-10-2026 (3.148.0): «Si surts» dice que llueve si llueve

A las 06:40, lloviendo (`pluja_ara.estat` «plou», según las estaciones),
«Si surts» decía en bici, moto y coche «Pluja probable a l'anada (6 h)», y a
pie «Pot ploure mentre ets fora». Juanjo: «si llueve, debe decir que llueve
sea por radar, estaciones o ambas». Ahora, si la hora de salida lleva
`plou_ara` (la misma verdad de la lluvia de la portada y la tabla), el motivo
dice «Ara plou al barri, segons les estacions / el radar / les estacions i
el radar» (de `segons_estacio` y `segons_radar` de la hora), y la vuelta
aparte si también ve lluvia («…, i pluja probable a la tornada (9 h)»); a
pie, «Ara plou al barri, segons …: porta paraigua». El nivell no cambia.
Prueba: `tests/test_web.py` (`test_si_ara_plou_ho_diu_i_qui_ho_veu`).

Corrección en la 3.149.0 (el mismo día): a las 07:0x, con los datos de las
06:57, «Si surts» volvía a decir «Pluja probable a l'anada (7 h)» lloviendo:
pasada la hora en punto, la hora en curso de esos datos (de 6 a 7, la que
llevaba `plou_ara`) ya no cuenta y «Ara» es la de 7 a 8. Ahora sale del
estado único de la lluvia de ahora (`pluja_ara`: «plou», con «les estacions»
o, si el radar también la pone encima, «les estacions i el radar»;
«radar_sobre», «el radar»), y solo con «Surto: Ara» (Juanjo: «esto solo hay
que tenerlo en cuenta cuando surto está en ara»); con una hora posterior, la
previsión como siempre.


## Cambio del 19-10-2026 (3.151.0): hallazgos leves del revisor

Comprobados en el código los leves de la noche del 18 al 19:

- **Redondeo distinto en el bot y en la web.** El resumen decía «entre 13 °C
  i 18 °C» y la tabla, 19 °C a las 17 h: el valor era 18,5, que `round()` de
  Python lleva a 18 (al par) y `Math.round` a 19. `bot.graus` y los
  porcentajes del resumen redondean ahora como la web (`floor(x + 0,5)`).
- **La comparación con el día de antes restaba sin redondear.** «Demà tarda
  14–19 °C · 2° més que avui» con «Tarda 15–18 °C»: restaba 19,4 − 17,6 = 1,8
  y redondeaba el resultado. Ahora `comparaTemp` y `bot.compara_temp` restan
  las cifras ya redondeadas, las que se leen en las cabeceras (19 − 18 = 1,
  «semblant»). Con el día de ayer medido, que no se muestra, la diferencia
  puede variar en un grado respecto a la de antes; se prefiere que cuadre con
  lo que se lee.
- **Falsa alarma del revisor: la fila 6–7 sin aviso.** Una barra de aviso de
  una sola fila no tiene sitio para el texto y queda vacía (`ajustaFranges`);
  el texto completo está en el `aria-label` del botón, que el revisor no leía.
  `revisor.Text` lo lee ahora. Las franjas de Meteocat estaban bien.
- **«R4 · Amb incidències» con una incidencia ya resuelta.** Ver ADR 0079: un
  aviso que solo dice que la incidencia se ha resuelto y los trenes recuperan
  los horarios pone la línea «amb retard».
- **Viento «2 (30)»**: no es un fallo de cálculo; el viento de AROME es el
  instantáneo al final de la hora y la racha, el máximo de la hora. Queda por
  decidir con Juanjo.

Pruebas: `tests/test_bot.py` (18,5 → 19; 17,6 frente a 19,4 → 1) y
`tests/test_trens.py` (`test_incidencia_resolta_que_es_recupera_va_amb_retard`).

## Cambio del 19-10-2026 (3.155.0): el viento de cada hora, la media de la hora

El revisor vio en la tabla por horas «3 (37)» en la fila de 17 a 18 (y antes
otro parecido de madrugada): el viento era el de un instante, el de AROME a la
hora en punto (`wind_speed_10m`), y la racha, la máxima de toda la hora; en
una hora de tormenta, con el viento a ráfagas, el instante podía caer en una
calma. La leyenda decía «la mitjana». Juanjo, tras preguntar si había riesgo
de pasarse del límite de Open-Meteo (no: unas 2.900 peticiones al día en el
peor caso, de 10.000; esta añade unas 240): «sí, hazlo y publica». Ahora
`casa.vent_hora` da la media de la hora con el viento cada 15 minutos de
AROME (`minutely_15`, una petición más por pasada), por trapecios; sin esos
datos, la media del principio y el final de la hora, como la temperatura. La
racha no cambia. Con los datos del 19-10-2026, la fila de 17 a 18 pasó de «3
(37)» a «9 (37)». La leyenda dice ahora «La mitjana de l'hora en km/h i,
entre parèntesis, la ratxa més forta de l'hora». Prueba:
`tests/test_casa_fonts.py` (`VentHora`).


## Cambio del 19-10-2026 (3.158.0): los hallazgos del revisor de 11:34 a 14:18

Juanjo: «sí, arregla los del revisor». Cada uno comprobado en el código:

- **Redondeo** (14:18): la racha de 92,5 km/h salía «92» en el aviso
  (Python redondea las mitades a par), «93» en la tabla y «92,5» en la
  portada. `riscos.num` redondea las mitades hacia arriba, como la web, y la
  línea corta de la portada usa `numRisc`, la misma regla que el texto.
- **«Tempesta: aEMET…»** (11:34): `origenTram` pasaba a minúscula la primera
  letra aunque fuera una sigla, y repetía el aviso que el perill del tramo ya
  decía. Ahora no repite la fuente que ya nombra el perill con tormentas y no
  toca las siglas.
- **Hora de «actualitzat» de un plan** (13:10): era la del PDF de Protecció
  Civil (12:08) con el mensaje enviado a las 12:15. El comunicado nuevo pone
  ahora `darrer` con la hora del mensaje, la misma que en el móvil (ADR 0094);
  el texto de la ficha sigue sin cambiar.
- **«A peu»** (11:34): decía «Pot ploure mentre ets fora» con un 60 % y los
  vehículos «Pluja probable a la tornada». A pie hay ahora «Pluja probable
  mentre ets fora: porta paraigua» con el mismo umbral (`plouRodes`).
- **«uns 31 mm» en la cabecera de un tramo** (14:18): es la cantidad esperada
  (ADR 0103), no la suma de la columna, y la página no lo decía. La leyenda
  «Com es llegeix la previsió» lo explica («Pluja del tram») cuando algún
  tramo la muestra.
- **El aviso de la web, activo en «Perill» y ausente de la portada** (13:44):
  cuando la previsión deja de ver el riesgo, la ficha espera 3 horas a
  cerrarse (`RISC_FI_H`, para que el vaivén de los modelos no repita
  mensajes). Durante esa espera ahora lleva `en_pausa`: dice «Ja no es
  preveu» y desde cuándo, y no cuenta como activa ni como «Nou»
  (`perillsNous`), igual que la portada, que ya no la lista. Si el riesgo
  vuelve, deja de estar en pausa.
- La de las 13:44 sobre «77 km/h» frente a «20 (66)» ya la resolvió la
  3.157.0 (la racha, la del modelo que da más; ADR 0018).

Validación: `tests/test_riscos.py`, `tests/test_web.py`,
`tests/test_historial.py`; «Perill» con la ficha en pausa y la leyenda, en
Chromium y Firefox, móvil, claro y oscuro; axe-core sin fallos en las dos
páginas.


## Cambio del 19-10-2026 (3.159.2): los hallazgos del revisor de 15:28 y 16:22

- **Ficha de AEMET alargada** (15:28): decía «Dimarts 20, de les 6 h a les
  7 h» y debajo «L'AEMET l'ha allargat fins a dt. 20/10, 08:59», con la
  portada de 6 a 9. Ahora, cuando AEMET alarga un aviso, `avisos_bot.refa_franja`
  rehace la línea de cuándo dura con el final nuevo («de les 6 h a les
  9 h»), en catalán y castellano, y guarda en `franja_fins` el final que dice;
  la web, con la línea ya al día, solo añade «L'AEMET l'ha allargat.». Si la
  línea no está (la quitó el revisor, o es un texto anterior con «demà»), se
  queda como antes, con la hora debajo. Las fichas ya alargadas se corrigen
  en la pasada siguiente.
- **Bloque del radar** (16:22): decía «La previsió per hores sí que dona
  pluja a partir de les 17 h (56 %)» con la hora en curso, de 16 a 17, al
  78 %. Ahora se mira primero la hora en curso («per a aquesta hora») y solo
  si no da lluvia, la primera hora siguiente.

Validación: `tests/test_smp.py` (`test_la_fitxa_de_l_aemet_allargada_diu_el_final_nou`);
el bloque del radar, con las horas de las 16:22, en Node; «Perill» y la
portada con los datos del NAS, en Chromium y Firefox, móvil y escritorio.


## Cambio del 20-10-2026 (3.162.0): los hallazgos del revisor del 19-10 (18:22) al 20-10 (03:10)

- **Fin del aviso propio** (18:22): decía «ja no hi ha cap situació de
  perill al barri» con INUNCAT, Meteocat y AEMET abiertos, y «Fa 3 hores»
  sin decir desde cuándo (las tres horas eran correctas: se cuentan desde
  que la previsión dejó de ver la racha, a las 15:21, no desde el final de la
  franja de la ficha). Ahora nombra lo que acaba («s'acaba l'avís per vent
  fort al barri»), dice desde qué hora no se mide ni se prevé y, si hay
  avisos oficiales abiertos, «Continuen els avisos oficials de…»
  (`avisos_bot.text_perill_fi`, `oficials_actius`).
- **Cifra de la ficha propia** (03:10): el aviso de las 13:09 decía 77 km/h y
  la ficha, que lo enlaza, 89, porque se pone al día en cada pasada. Sigue
  poniéndose al día (sin mensaje nuevo: solo una subida de nivel lo merece,
  ADR 0092), pero añade «Ha pujat des de l'avís de les 13:09, que deia
  77 km/h» si la cifra redondeada ya no es la enviada (`linia_canvi`).
- **AEMET sustituido por uno que empieza más tarde** (19:28): el de
  tormentas de 16 h a 8:59 cambiado por uno de 19 h a 8:59 se cerraba como
  «L'AEMET l'ha retirat abans d'hora». `aemet_que_inclou` busca ahora el que
  cubre lo que queda del viejo (desde ahora, si ya había empezado), con
  fechas y no con texto.
- **Dos avisos de AEMET con la misma clave** (19:58): lluvia de 40 mm en 1 h
  (cubierta por Meteocat) y de 80 mm en 12 h empezaban a la vez; ganaba el
  último de la lista, cuyo orden cambia, y la ficha del de 80 mm se cerró
  como «Substituït per l'avís de Meteocat». `aemet_per_clau` deja uno por
  clave: el que Meteocat no cubre, luego el de más nivel y luego el que acaba
  más tarde. `smp.marca_coberts` era correcto.
- **Mañana «sense pluja» con avisos** (19:58): el resumen del día decía «Sense
  pluja prevista» con avisos oficiales de lluvia de 0 a 9 h, y en la portada
  esas líneas se quitan porque van en «Avisos actius». Ahora, si la previsión
  no da lluvia pero hay aviso oficial, «La previsió no dona pluja, però hi ha
  avís oficial per pluja de 0 a 9 h» (`bot.text_pluja`).
- **«Si surts» negaba el radar** (01:28): con aviso a la ida y a la vuelta y
  nada más, bici, moto y coche decían «ni el radar, ni les estacions, ni els
  models hi veuen pluja», mientras el radar veía llegar lluvia hacia las
  02:10, entre medias. Ahora la frase vale para toda la salida: si el radar
  ve lluvia que llega antes de la vuelta, o una hora intermedia tiene datos
  de lluvia, lo dice (`sortir.plujaEntremig`).
- **Comparación con ayer del resumen** (19:04): «Temperatura d'aquí a
  mitjanit» decía «2 graus més que ahir» con Tarda y Nit «semblant», porque
  comparaba la máxima de 19 a 24 h y los 17 °C caían pasadas las 21 h, en el
  tramo de noche, que compara la mínima. `bot.compara_resum` usa el criterio
  de las cabeceras: si quedan horas de día (7 a 21 h), la máxima de esas
  horas; si no, la mínima de la noche hasta las 7.
- **Rocío por encima de la temperatura** (23:10): 16 °C con 15,2 °C. El rocío
  es la mediana de casa y de las vecinas, que lo dan en grados enteros, y
  casa está en la zona fría; `casa.consens` lo limita a la temperatura (en
  octubre pasaba en 17 de 334 horas). No entra en ningún cálculo.
- **Queda por decidir** (01:28): «Demà matí 9–18 °C · semblant a avui» con una
  mañana unos 2 °C más fría de media sigue la regla del ADR 0061 (solo la
  máxima de día, 18 frente a 19). Cambiarla es una decisión de criterio.

Validación: `tests/test_bot.py` (`FitxesDelRevisor`,
`test_sense_pluja_pero_amb_avis_oficial`, la comparación del resumen),
`tests/test_web.py` (lluvia entre medias en «Si surts»),
`tests/test_estacio_casa.py` (`test_rosada_no_supera_la_temperatura`); las
609 pruebas pasan.


## Cambio del 20-10-2026 (3.162.1): los hallazgos del revisor de las 05:40

- **Meteocat retirado, ficha «Actiu ara»**: Meteocat retiró el aviso de 5 a
  6 h y la ficha seguía activa la media hora de relevo (`SMP_FI_MIN`, para no
  avisar dos veces entre emisiones), cuando la portada ya no lo listaba.
  Ahora, si Meteocat no muestra ningún fenómeno del episodio, el estado guarda
  desde cuándo (`oficials.smp.pausa`) y la ficha queda en pausa: «Ja no
  consta» y «Meteocat ja no el mostra des de les 05:45. Si no torna en mitja
  hora, es dona per acabat.», como la ficha propia («Ja no es preveu»).
- **AEMET «Previst · Comença a les 6 h» con Meteocat retirado**: la ficha
  empezaba a las 6 porque hasta entonces lo cubría Meteocat. `aemet_vigents`
  guarda ahora cuándo empieza la parte que no cubre Meteocat, y la ficha
  abierta adelanta su comienzo si esa hora se adelanta.
- **AEMET de 80 mm sin ficha**: era la del cambio 3.162.0 (dos avisos con la
  misma clave); la ficha, cerrada por error, se reabrió a mano en el NAS y en
  el `avisos.json` publicado, y la de tormentas del 19-10 se rotuló «inclòs
  en un altre avís».

Validación: `tests/test_historial.py` (`test_la_fitxa_de_meteocat_retirat_espera_en_pausa`,
`test_l_aemet_avanca_l_inici_si_meteocat_ja_no_el_cobreix`), `tests/test_bot.py`
(`test_meteocat_retirat_queda_en_pausa`); 612 pruebas; «Perill» en Chromium y
Firefox, móvil y escritorio.


## Cambio del 20-10-2026 (3.163.0): «Perill» agrupa los avisos de AEMET que coinciden

La portada decía «Avisos actius (2)» y «Perill» enseñaba cinco fichas: tres
eran avisos amarillos de AEMET (tormentas de 19 a 9 h y lluvia de 20 mm en
una hora y de 80 mm en 12 horas, de 6 a 9 h) que la portada resume en una
línea, «AEMET: avís groc per pluja i tempestes, avui fins a les 09:00», y la
quinta, la de Meteocat retirada y en la media hora de relevo. Juanjo aprobó
agrupar también en «Perill» (20-10-2026: «sí, hazlo así»): los avisos activos
de AEMET van agrupados como las líneas de la portada, con la misma función
(`comu.frasesAvisos`, que ahora devuelve también sus franjas): mismo nivel y,
para juntar fenómenos distintos, las mismas horas desde ahora. Así no se
separan nunca: una primera versión juntaba los que solo se tocaban
(tormentas de 19 a 9 h con lluvia de 6 a 9 h a las 5:50, que la portada da en
dos líneas). Cada grupo es una sola tarjeta (`perill.grupsAemet`), con el
título de la línea, «Actiu ara» o «Previst» y el
número de avisos; dentro, cada aviso con su estado, sus horas, su texto y su
botón de compartir, con el mismo identificador de antes, de modo que los
enlaces de los mensajes enviados siguen llevando a su aviso. «És un avís
oficial…» y «Més informació», una sola vez al pie. Es solo cómo se pinta la
página: los mensajes y el historial no cambian, y las acabadas siguen una a
una.

Validación: `tests/test_web.py`
(`test_perill_agrupa_els_de_l_aemet_que_coincideixen`); «Perill» con los
datos de las 06:00 en Chromium y Firefox, móvil y escritorio, claro y oscuro,
en catalán y castellano; axe-core sin fallos.

## Cambio del 20-10-2026 (3.170.4): «avui» y «demà» en las fichas de otro día

El revisor (20-10-2026, 17:31) vio en el historial de «Avisos» la ficha
acabada del viento del lunes, que el martes seguía diciendo «ratxes de fins a
89 km/h, avui de 17 a 18 h». El texto de la ficha es el del aviso enviado, que
dice «avui» o «demà» respecto al momento en que se escribió. Juanjo aprobó el
mismo día que pasen a ser el día: «dilluns 19 de 17 a 18 h».

- Cada ficha guarda cuándo se escribió su texto (`escrit`, en
  `avisos_bot.historial`: al abrirse, con un aviso nuevo y cuando se rehace
  el texto de Meteocat o del aviso propio). Las de antes de la 3.170.4 usan el
  último aviso o el comienzo.
- La página, al pintar la ficha (`textFitxa` en `perill.js`), cambia «avui»,
  «demà», «hoy» y «mañana» seguidos de «de 17…» o «a les 12 h» por el día de
  la semana y del mes, como `nom_dia` (con «Des del…», «Desde el…»), solo si
  se lee otro día. El mismo día, el texto queda como se envió. Los mensajes de
  Telegram y del móvil no cambian.
- Se quita de `revisor-instruccions.md` la excepción de las fichas anteriores
  al 18-10-2026: ya salen con el día.

Validación: `tests/test_web.py` (`test_perill_avui_i_dema_d_un_altre_dia`:
catalán, castellano y gallego, el mismo día y otro, con y sin `escrit`) y
`tests/test_historial.py` (`escrit` al rehacer el texto propio).

**Fichas antiguas de AEMET y fichas acabadas por su hora** (21-10-2026,
3.171.1). El revisor vio el 20-10 a las 21:01 dos fichas de AEMET del 17 que
seguían diciendo «Demà, de les 0 h a les 4 h.»: la regla de la 3.170.4 no
reconocía la forma de las franjas de AEMET de antes del 18-10 (con coma y
«de les»). Ahora sí («Diumenge 18, de les 0 h a les 4 h.»). Y el 21-10 a las
5:53 creyó abiertas cuatro fichas de AEMET con la hora final pasada: un aviso
de AEMET acaba a su hora sin mensaje de final, y «Perill» ya lo da por
acabado. El revisor recibe ahora las fichas abiertas con la misma regla que
«Perill», y sus instrucciones lo explican. Validación: `tests/test_web.py` y
`tests/test_revisor.py`.

**Todas las páginas** (26-10-2026, 3.205.0). Juanjo, al ver que el revisor
solo leía la portada, «Si surts» y «Perill»: «no debería repasarlas todas?».
No todas en cada revisión: las que no cambian con el tiempo no pueden
contradecir los datos de ahora, y leerlas siempre sería gastar para nada.

- **En cada revisión** (`PAGINES`), las que hablan del tiempo de ahora: la
  portada (que sale de `web/casa.html`, «Temps a casa»), «Si surts», «Perill»,
  «Riera» y «Consultes».
- **Con el resumen de las 20:50** (`PAGINES_DIA`), también «Fiabilitat», que
  mira hacia atrás. Necesita el historial: el revisor lo genera en su copia
  con `historial.fes(…, 1, refa=False)`, el índice y el día de hoy, sin rehacer
  los días de un formato anterior ni tocar su marca, que son trabajo de
  `publica.sh`. Si falla, la página se deja fuera y queda en el registro del
  reloj.
- **En esa misma revisión, si ha salido una versión nueva** (`C.VERSION`
  distinta de la de la última vez, en `revisor.json`), las fijas
  (`PAGINES_FIXES`: «Com funciona», «Fonts», «Avisos», «Telegram» y
  «Privacitat») junto con `config.py`. Pueden dejar de ser verdad cuando
  cambia lo que hace el programa (un horario, un umbral, una fuente), y
  `config.py` reúne esos valores con su explicación. Una vez al día como
  mucho, aunque salgan varias versiones: en la semana del 19 al 26-10 salieron
  43, y los textos de esas páginas cambiaron casi a diario.
- Cada página entra hasta 16.000 caracteres (antes 12.000: «Com funciona»
  tiene unos 13.600). Las instrucciones explican qué buscar en cada grupo.
- Límite: las páginas fijas no se comparan con los datos, solo con
  `config.py` y las otras páginas; lo que dicen del bot o del servidor de
  avisos (IONOS) no se puede comprobar desde aquí.

Coste, medido con `revisor.py prova` en el NAS el 26-10-2026 a las 19:24 (todas
las páginas y `config.py`): 0,34 $ y 70 s, frente a unos 0,15 $ y 20 s de las
revisiones de antes. Esa prueba encontró tres incoherencias leves, todas en
páginas nuevas: dos cifras distintas del mismo histórico de la riera (página
y comentario de `config.py`), un texto de «Fiabilitat» que dice que Meteocat y
AEMET aún no tienen error de lluvia junto a una tabla que sí lo da, y una
franja de «Riera» que empezaba antes de la hora actual.

Validación: `tests/test_revisor.py` (`test_pagines_de_cada_revisio`: qué
páginas pide cada revisión y que las fijas no se repiten con la misma
versión) y `tests/test_historial_grafica.py`
(`test_el_revisor_no_avanca_la_feina_de_publica`); las páginas nuevas,
dibujadas en el NAS con los datos reales (Riera 3.444 caracteres, Consultes
1.282, Fiabilitat con su historial).


## Cambio del 11-11-2026 (3.216.6): la ficha de AEMET con horas que cubre Meteocat

El revisor (00:19) encontró la ficha del groc de viento de AEMET del 12-11
con «Dijous 12, de les 0 h a les 15 h» y «L'AEMET l'ha allargat», mientras la
portada, la tabla por horas y el aviso enviado decían de 0 a 7 h. AEMET no lo
había alargado: su aviso iba de 0 a 15 h desde el principio y Meteocat avisaba
de 7 a 19 h, así que se mostraba de 0 a 7 (`smp.marca_coberts`). El aviso y la
ficha se escribieron con esa parte, pero `aemet_vigents` guardaba el final del
aviso entero, y `tanca_aemet` lo tomaba por un alargamiento.

Ahora `aemet_vigents` guarda también el final de lo que se muestra
(`fin_visible`), y la ficha sigue ese. «Alargado» quiere decir que AEMET ha
movido el final de su aviso: la ficha guarda el de AEMET (`fins_aemet`) y solo
lo dice si ese crece. Si lo que se muestra cambia porque Meteocat deja de
cubrir unas horas, o pasa a cubrirlas, la línea de cuándo dura se rehace con
el final nuevo, sin la nota. Si la ficha vuelve a quedar dentro del final con
que se publicó, deja de constar como alargada. La ficha estropeada se corrige
sola en la pasada siguiente.

Validación: `tests/test_smp.py`
(`test_la_fitxa_de_l_aemet_diu_la_part_que_no_cobreix_meteocat`: el caso del
11-11, la ficha ya estropeada, Meteocat que retira el suyo y AEMET que alarga
de verdad).


## Cambio del 11-11-2026 (3.216.10): AEMET cambia las horas de un aviso

El revisor (11:47) encontró la ficha cerrada del mismo groc de viento con
«L'AEMET l'ha retirat abans d'hora», mientras AEMET seguía con aviso amarillo
de viento para el jueves 12. AEMET no lo había retirado: a las 11:45 su aviso
de 0 a 15 h pasó a ser de 7 a 15 h, horas que cubre el de Meteocat (de 7 a
19 h). Como la clave de un aviso lleva su comienzo, el de 7 h es otro para el
programa, y `aemet_que_inclou` solo busca el que abarca lo que queda del
viejo: uno que empieza más tarde caía en «retirado».

Ahora `tanca_aemet` distingue ese caso (`aemet_mogut`): si AEMET publica otro
aviso del mismo fenómeno que empieza más tarde, pero antes de que acabara el
viejo entero (`fins_aemet`), la ficha se cierra con «L'AEMET n'ha canviat les
hores: ara és un altre avís seu», enlazada a la ficha del nuevo; si las horas
nuevas las cubre Meteocat, con «L'AEMET n'ha canviat les hores i, per a les
noves, Meteocat té avís al Vallès Occidental: ara es mostra el seu», enlazada
a la de Meteocat. Uno que empieza cuando el viejo ya habría acabado es otro
aviso, y el viejo sigue constando como retirado. La web no cambia: ya
enseñaba «Substituït per…» con el enlace.

Una ficha cerrada como retirada se vuelve a mirar mientras no llegue el final
que tenía su aviso: si AEMET publica uno que la incluye o con las horas
cambiadas, el motivo se rectifica y la hora del cierre se queda. Así se
corrige sola la del 11-11 y la de una pasada en que AEMET quite un aviso
antes de publicar el que lo sustituye.

Validación: `tests/test_smp.py`
(`test_la_fitxa_de_l_aemet_no_diu_retirat_si_l_aemet_n_ha_canviat_les_hores`:
el caso del 11-11, la ficha ya cerrada, las horas nuevas sin Meteocat, el
retirado de verdad, sin lectura de AEMET y pasado el final) y
`tests/test_bot.py` (`test_l_aemet_substituit_per_un_que_comenca_mes_tard`,
que daba por retirado el que empieza más tarde). Con el historial y los
avisos publicados el 11-11 a las 17:30, solo cambia esa ficha; vista en
«Perill» con Chromium y Firefox, en escritorio y móvil.

En el resumen de mañana, si la noche tiene su línea de lluvia, la del día
dice que habla del día («De dia, la previsió no dona pluja, però hi ha avís
oficial…»): sin eso contradecía «Aquesta nit: pluja de 20 a 6 h» de arriba
(revisor, 11-11-2026; 3.216.11).

## Cambio del 14-11-2026 (3.221.1): los hallazgos del revisor de las 15:16 y las 17:22

- **«Si surts», el coche se dejaba el aviso de la ida** (17:22): con un aviso
  de AEMET por lluvia y tormentas hasta las 20 h, la ida a las 18 h con un 5 %
  y la vuelta a las 21 h con un 15 % sin aviso, bici y moto decían «Pot ploure
  a l'anada i a la tornada» y el coche, «Poca probabilitat de pluja a la
  tornada (21 h)»: su texto solo contaba las horas con datos (probabilidad o
  estaciones) en cuanto alguna los tenía, y el aviso de la otra hora se
  perdía. Ahora cuenta las mismas horas que bici y moto (`mulla`), y dice lo
  mismo. El nivel no cambia: ya era «compte» por el aviso, como dice «Com es
  decideix». Prueba: `test_pluja_nomes_per_l_avis_de_l_aemet`.
- **Dos avisos de la CV1 que parecían contradecirse** (17:22): «Desviament
  provisional a Cerdanyola sense afectació a parades…» y «…afectant
  parades…», los dos por las Festes de la Tardor. En la fuente del AMB eran
  dos avisos reales y distintos (28523, un desvío de la CV1 y la CV2 sin
  paradas anuladas, y 28520, otro de la CV1 que anulaba tres paradas del
  centro, con parada alternativa). No se filtra ninguno: cada aviso dice
  ahora «Parades afectades: …» con las paradas que el AMB indica, si son de
  las líneas del barrio, en la web y en /busos (ADR 0120).
- **Falsa alarma** (15:16): el aviso de lluvia decía «Serà moderada» (el
  radar, 18 mm/h en un momento de la media hora tras la llegada) y la tabla,
  «Pluja feble» para esa hora (5,1 mm en toda la hora, de la previsión), con
  «La més propera… (feble)» (el punto de lluvia más cercano). Mismas franjas,
  medidas distintas: no se cambia, y `revisor-instruccions.md` lo explica.
  Lo medido después fue débil (como mucho 0,6 mm en una hora en una estación).

## Cambio del 16-11-2026 (3.224.4): los hallazgos del revisor del 14-11 a las 18:59 y del 15-11 a las 20:02

- **La parte alta, más fría que la riera en el resumen** (15-11, 20:02):
  «Temperatura d'aquí a mitjanit: entre 12 °C i 14 °C (fins a 13 °C a la
  part alta)». El 14 contaba la temperatura medida (13,5 °C) y el 13 salía
  solo de las horas previstas (12,4 + 0,4). Ahora las dos cifras cuentan lo
  de ahora: la de arriba suma a la medida lo que miden de más las estaciones
  de arriba (`ara_casa.dif_alta`, 1,5 °C ese día: «fins a 15 °C»), y nunca
  se dice si queda por debajo de la máxima de la frase (`bot.text_alta`, ADR
  0087). Prueba: `test_graus_mes_o_menys_que_el_dia_abans`.
- **Falsa alarma** (14-11, 18:59): en «Riera», «Índex: 6,0 mm en 3 hores i
  6,0 en 6» con «han caigut 6,0 mm en 3 hores… i el radar en preveu uns 4
  més». El índice es el peor de tres momentos (ahora, dentro de media hora y
  de una), y de los 6,0 mm, 5,4 habían caído hacía casi tres horas (registro
  de la estación de Meteocat): dentro de media hora ya no entraban en las 3
  horas, y lo medido que quedaba más el radar sumaba menos que lo medido
  ahora. A las 19:11 lo medido en 3 horas era 0,7 mm. No se cambia, y
  `revisor-instruccions.md` lo explica.
- **«Perill» sin el plan de Protecció Civil de la portada** (14-11, 18:59):
  ya corregido en la 3.222.0 (ADR 0062).

## Cambio del 17-11-2026 (3.224.5): el hallazgo del revisor del 16-11 a las 20:01

- **RainViewer, «de reserva» en los créditos** (16-11, 20:01): «Fonts i
  crèdits» decía «composició de la XRAD i advecció del Servei Meteorològic
  de Catalunya i, de reserva, RainViewer», mientras «Fiabilitat» dice que se
  usa el radar de RainViewer desde el 7 de octubre y «Com funciona», que
  cada día se elige el que más ha acertado el último mes. La frase era de
  cuando RainViewer solo entraba si fallaba Meteocat. Ahora nombra los dos
  sin decir cuál es el de reserva, que cambia con la comparación (también
  en castellano y en el README); cuál se usa lo dicen «Fiabilitat», con el
  dato del día, y «Com funciona».

## Cambio del 19-11-2026 (3.225.6): una ficha acabada por su hora final

La regla de las franjas pasadas daba por abierta toda ficha sin `fi`. A las
13:04 avisó como «mitjana» de la de Meteocat de viento «dijous 19 de 12 a
13 h», que llevaba `fins` a las 13:00 y que «Perill» ya daba por acabada:
falsa alarma. La regla y el contexto del revisor usan ahora el mismo criterio
que la página (`revisor.acabada`: `fi`, o `fins` ya pasado), con su prueba.
Además, las instrucciones del revisor explican la ficha en pausa («Ja no es
preveu»), que sigue en «Ara» con horas ya pasadas y no cuenta en la portada:
lo dio por error dos veces el mismo día.

## Cambio del 19-11-2026 (3.226.0): los leves del 16 al 19-11

De once hallazgos leves, cuatro eran fallos y se arreglan en su sitio: los
avisos de AEMET sin lectura nueva y la ficha que no decía por qué acababa
antes (ADR 0093), el radar de la riera (ADR 0027) y el umbral de las rachas
(ADR 0018). El resto eran falsas alarmas, y las instrucciones del revisor lo
explican: la máxima de «Avui» y «Demà» en los 7 días es de las 24 horas (el
19-11 caía de madrugada, 18,5 °C a las 3 h, y el revisor solo miraba mañana y
tarde); con `font` «veines», la lectura de ahora es de las estaciones vecinas
y no de la de casa (el corte de red de esa noche); y la ficha en pausa. La
radiación y el UV de la estación de casa ya no se le pasan: el sensor está a
la sombra (ADR 0126) y la web no los usa, y con 25 W/m² a mediodía dio dos
veces por errónea la portada «Serè» de una mañana sin una nube (satélite 0 %,
CAVOK en Sabadell). Prueba: `tests/test_revisor.py`
(`test_sense_la_radiacio_de_l_estacio`).

**21-11-2026 (3.231.0), siete hallazgos del revisor.** Reales: (1) sin
lectura de Meteocat o de Protecció Civil, la portada, la tabla por horas y
«Consultes» perdían sus avisos mientras «Perill» mantenía las fichas
(«Avisos actius (1)» frente a tres fichas; el viento de Meteocat salía como de
AEMET): como con AEMET (3.226.0), `casa.smp_de_abans` y la lectura anterior de
los planes los mantienen mientras no hayan acabado, con `smp_anteriors` y
`plans_anteriors` para que el bot los trate como lectura fallida (ni avisa ni
cierra, y Juanjo sigue recibiendo el aviso de que Meteocat no se lee); el
revisor recibe `meteocat_llegit` y `proteccio_civil_llegit`. (2) Los busos de
«Si surts» filtraban además por «ya ha empezado» y listaban una o ninguna de
las incidencias que «Consultes» daba (una activa y otra «a partir de las
19:30»): ahora el mismo filtro, las que no han acabado. (3) El aviso propio de
viento cortaba el tramo a la ventana de 24 h (`riscos.HORES_RISC`): «demà de 9
a 10 h» con 79 km/h también de 10 a 11 h; los tramos de viento y temperatura
se miden enteros si empiezan dentro de la ventana
(`riscos.pitjor_tram(finestra)`). (4) La ficha propia de un riesgo de mañana
decía «Actiu ara»: ahora lleva `comenca` (`perill_comenca`, el comienzo de la
previsión) y dice «Previst · Comença…». Falsa alarma: el «no han arribat els
avisos de l'AEMET» con `aemet` a `[]` ya estaba explicado (`aemet_llegit`,
3.226.2; el hallazgo es de antes de ese cambio). Pruebas:
`tests/test_previsio_anterior.py`, `test_riscos.py` y `test_bot.py`.

**22-11-2026 (3.232.1), un hallazgo del revisor.** Real, y consecuencia del
punto (4) de la víspera: el aviso propio de viento salió a las 2:15 para las
9 h (rachas de 77 km/h, AROME); desde las 3:57 la previsión ya no pasaba el
umbral (67 km/h en la fila de 9 a 10 h de la portada) y la ficha estaba en
pausa (`en_pausa`), pero `web/perill.js` miraba antes si el riesgo aún no
había empezado y la cabecera seguía diciendo «Previst · Comença avui a les
9 h», con la línea «La previsió ja no ho veu…» debajo. Ahora la pausa pasa
delante (`estatObert`): «Ja no es preveu», también en las fichas de Meteocat
retiradas antes de empezar. Las cifras de la ficha en pausa siguen siendo las
del aviso enviado (ADR 0101, 19-10-2026): que no coincidan con la tabla por
horas se explica al revisor en sus instrucciones. Prueba: `tests/test_web.py`
(`test_perill_la_pausa_passa_davant_de_previst`).

**22-11-2026 (3.235.1), un hallazgo del revisor.** Real: la portada decía
«Ara cada 6 minuts perquè hi ha un avís de l'AEMET» cuando el aviso de AEMET
ya no se mostraba (Meteocat cubría las horas de ahora: `fin` 17:59 bruto,
`fin_visible` 06:59). `prevision.motivos_modo_aviso` y
`avisos_bot.oficials_actius` miraban el `fin` bruto; ahora usan `SMP.visible`
y descartan los `cobert`, como la web y el bot. La frecuencia no pierde nada:
las horas cubiertas ya dan el motivo «avís del Meteocat». Prueba:
`tests/test_horario.py` (`test_aviso_de_aemet_con_horas_cubiertas_no_es_el_motivo`).

**25-11-2026 (3.239.5), dos hallazgos leves del revisor.** (1) Real: el
24-11 a las 21:52, la línea bajo la frase de la portada decía «Els models no
hi veuen pluja, però hi ha avís» con un 60 % y 6,8 mm en la fila de la hora en
curso, que el recuadro del radar sí daba («per a aquesta hora»).
`primeraPluja` solo mira las horas que empiezan; ahora `plujaEnCurs` mira
antes la hora en curso en la portada («Possible pluja en aquesta hora
(60 %)»), en el recuadro del radar, en la gota del widget de Android y en /ara
del bot (`text_pluja_prevista`). (2) Falsa alarma: «1 mm» en la fila «Avui»
de la previsión de 7 días, frente a 1,7 mm sumando la tabla por horas; los
litros del día solo suman las horas del 20 % o más (1,4 mm), y la de 0,3 mm
tenía un 8 %. Explicado al revisor en sus instrucciones. Pruebas:
`tests/test_web.py` (`test_la_franja_del_radar_nomes_si_diu_alguna_cosa`) y
`tests/test_bot.py` (`PlujaPrevista`).

**25-11-2026 (3.240.2), hallazgo leve del revisor, real.** La ficha abierta de
«Perill» de AEMET citaba «Viento del noroeste» cuando AEMET, con la misma
clave y las mismas horas, había pasado a «Viento del oeste»: `tanca_aemet`
actualizaba el final y la franja, pero no la cita. `aemet_vigents` guarda ahora
`descripcio` y `refa_descripcio` sustituye la línea entre «…» de las fichas
abiertas (las cerradas y el aviso ya enviado conservan lo que decían). Prueba:
`tests/test_smp.py`
(`test_la_fitxa_de_l_aemet_posa_al_dia_la_cita_si_l_aemet_en_canvia_el_text`).

**25-11-2026 (3.240.3), hallazgo leve del revisor, real.** A las 18:16, la
fila de 20 a 21 de la tabla por horas decía «Pluja feble» con un 97 % y «–»
en los milímetros. El 97 % era del radar (†), que a esa hora solo llegaba a
los primeros 15 minutos de la fila (su horizonte es de dos horas): su
probabilidad cuenta aunque cubra parte de la hora, pero sus milímetros solo
desde media hora (ADR 0019), y los modelos daban 0,0. La regla del radar se
mantiene; lo que cambia es cómo se escribe la cifra: en una hora que la
página da de lluvia (50 % o más) con menos de 0,1 mm, la tabla y el detalle
de la gráfica dicen «<0,1» en lugar de «–» o «0» (`plujaSenseXifra`, en
`web/grafica.js`). Las horas de «Possible pluja» siguen con «–». Prueba:
`tests/test_web.py`
(`test_hora_de_pluja_sense_mil_limetres_diu_menys_d_una_decima`).

## Cambio del 03-12-2026 (3.243.2): los fallos de código pasan por el Mochuelo

El mensaje que resume las incoherencias graves y medias que hay que arreglar
en el código ya no sale por la API del bot, sino por `avisar-juanjo`
(`avis_privat.envia`, con el tipo «fallo», firmado «Claude» y con el asunto
«meteo-local, revisor»). En el NAS, `avisar-juanjo` lo retiene como parte de
la vecindad de Vilamussol (su ADR 0005): pasados unos minutos se lo da al
agente del NAS, que intenta arreglarlo en el código, y a Juanjo le llega
después un solo mensaje con lo que haya hecho. Juanjo, 03-12-2026, al ver que
el de la R4 le había llegado directo: «que pase por ti que eres el mochuelo».
El asunto propio evita que el parte se junte con otro fallo de la estación o
se cierre cuando aquel se resuelva. Si `avisar-juanjo` no lo entrega, queda en
la cola de reintentos (doce horas). Las correcciones y las propuestas, con sus
botones, siguen saliendo por el bot: son para que Juanjo las vea o decida.
Prueba: `tests/test_revisor.py` (`test_greu_sense_correccio_en_un_sol_missatge`).

## Cambio del 19-12-2026 (3.247.1): la mínima del resumen de mañana, con la madrugada

**Hallazgo leve del revisor del 18-12-2026, real.** El resumen de mañana del
bot decía «Temperatura: entre 6 °C i 16 °C» y la fila del mismo día en
«Previsió de 7 dies», «mín. 5°». La mínima, 5,3 °C, era a las 0 h, y el resumen
solo miraba desde las 6 h. Ahora la temperatura cuenta todas las horas previstas
de mañana, la madrugada incluida, como la fila de los 7 días. La lluvia, la
ropa y la comparación con hoy siguen con las horas de día. Prueba:
`tests/test_bot.py` (`test_resum_de_dema_compta_la_matinada_en_la_temperatura`).

El otro hallazgo leve del mismo día, una hora de «Possible pluja» con un 28 %
y «–» en los milímetros, es una falsa alarma (3.240.3); se ha aclarado en
`revisor-instruccions.md`.

## Cambio del 20-12-2026 (3.247.2): hasta cuándo dura un aviso que sigue al día siguiente

**Hallazgo leve del revisor del 19-12-2026, real.** El resumen de hoy decía
«avís de perill moderat per vent … fins a les 00:00», y el aviso seguía hasta
las 13 h del día siguiente, como decían la portada y «Perill». El resumen
cortaba la franja al acabar el día. Ahora, si el aviso llega a medianoche y
continúa desde las 0 h, dice cuándo acaba de verdad: «fins demà a les 13:00», o
«de 12:00 a 06:00 de l'endemà» en el resumen de mañana. Prueba:
`tests/test_bot.py` (`test_l_avis_que_segueix_l_endema_diu_quan_acaba`).

## Cambio del 31-12-2026 (3.250.1): desde cuándo vale un aviso de AEMET

**Hallazgo leve del revisor de las 05:02 UTC, real.** La ficha de «Perill» del
aviso de viento del día 31, de 6 a 18 h, decía «Actiu ara · Des de dc. 30/12,
19:00»: la hora en que se envió a los vecinos. Ahora la cabecera de las fichas
de AEMET, también las acabadas, cuenta desde que empieza el aviso (`comenca`).
Si se retiró antes de empezar, queda la hora del envío. En las demás fichas no
cambia: ahí `comenca` se recalcula con cada previsión y no sirve como comienzo
fijo. Prueba: `tests/test_web.py`
(`test_perill_l_avis_de_l_aemet_val_des_que_comenca`).

## Cambio del 31-12-2026 (3.250.2): un aviso incluido en otro no dice que el otro sigue

**Hallazgo leve del revisor de las 20:01 UTC, real.** La ficha del aviso de
viento de AEMET de 6 a 11:03 decía «L'AEMET l'ha inclòs en un altre avís seu,
que continua actiu», y ese otro aviso había acabado a las 17:59. La frase se
guarda al cerrar la ficha y no se vuelve a escribir, así que ya no afirma nada
del otro aviso: «L'AEMET l'ha inclòs en un altre avís seu.» Las fichas que la
tenían guardada se corrigen al preparar el historial. Prueba:
`tests/test_bot.py` (`test_l_avis_inclos_en_un_altre_no_diu_que_continua`).

## Cambio del 1-1-2027 (3.250.3): las primeras horas que cubre Meteocat

**Hallazgo leve del revisor de las 09:46 UTC, real.** La ficha de «Perill» del
aviso de viento de AEMET decía «de les 12 h a les 18 h» y la portada, de 13 a
18 h: Meteocat había pasado a cubrir la primera hora después de publicarse la
ficha. Ya se explicaba cuando cubría las últimas horas (`fins_aemet`), pero no
las primeras. Ahora la ficha guarda hasta cuándo (`cobert_fins`) y lo dice:
«Fins a ds. 2/1, 13:00, les hores les cobreix l'avís de Meteocat.» Si Meteocat
retira el suyo antes de que empiece, la frase se quita; una vez empezado, se
queda. Prueba: `tests/test_smp.py`
(`test_la_fitxa_de_l_aemet_diu_fins_quan_la_cobreix_meteocat`).

## Cambio del 2-1-2027 (3.251.2): de madrugada, la noche en curso es «aquesta matinada»

**Hallazgo leve del revisor de las 03:10 UTC, real.** El resumen de «Consultes»
empezaba con «Aquesta nit, fred i cobert» y acababa con «aquesta nit, amb molt
de fred i poc ennuvolat»: la noche en curso y la siguiente, con el mismo
nombre. Pasada la medianoche, lo que queda de la noche en curso es ahora
«aquesta matinada» («esta madrugada»), y «aquesta nit», solo la que viene. La
frase de la portada, que solo llega hasta la mañana y no se contradecía, usa la
misma palabra para que las dos digan lo mismo. Las horas de los tramos no
cambian. Pruebas: `tests/test_bot.py`
(`test_de_matinada_la_nit_en_curs_no_es_diu_com_la_que_ve`) y
`tests/test_web.py` (`test_la_frase_del_bot_es_la_de_la_targeta`).

**El de las 03:46 UTC, falsa alarma.** Decía que «De 6 a 8 h, risc de pluja» no
cuadraba con un 8 % a las 7 h. A las 04:46, la franja de 7 a 8 acaba a más de
3 horas, y para esas el umbral aprendido es el 5 %, no el 10 %. Las
instrucciones del revisor lo explican.

## Cambio del 2-1-2027 (3.252.1): las horas de AEMET que Meteocat deja libres, y el mismo aviso dos veces

**Hallazgo leve del revisor de las 10:04 UTC, real, con otra causa.** La ficha
del aviso de viento de AEMET decía «Actiu ara · Des de ds. 2/1, 00:00» y «de
les 13 h a les 18 h», y la tabla lo marcaba a las 11 y a las 12. No es que se
usara `inicio` en lugar de `inicio_visible`: ese campo había desaparecido.
Meteocat cubría de 0 a 13 h y su emisión de las 10:21 pasó a cubrir de 7 a 13;
quedaron libres las horas de 0 a 7, ya pasadas, y como se muestra «de la
primera a la última hora que no cubre» (ADR 0093), el aviso volvía a empezar a
las 0. El registro de la tabla lo confirma: a las 10:03 UTC, Meteocat y AEMET
en las dos horas; en las demás pasadas, solo Meteocat.

- `smp.marca_coberts` recibe la hora: el aviso empieza en el tramo libre que
  está en curso o viene, no en uno ya pasado. Si quedan dos tramos libres por
  delante, sigue siendo de la primera a la última hora.
- El comienzo de una ficha ya empezada no se mueve. Si se adelanta antes de
  empezar porque Meteocat retira el suyo, también cambia la línea de las horas.
- Mientras Meteocat cubre las primeras horas, o las del medio, la ficha dice
  «Previst · Comença…» con la hora en que deja de cubrirlas (`cobert_fins`), y
  no «Actiu ara».

**Hallazgo leve de las 10:52 UTC, real.** AEMET movió el inicio de su aviso
dentro de las horas que cubría Meteocat y el vecino recibió otra vez «de les
13 h a les 18 h», con el mismo nivel. Había pasado también el día 1 a las
11:45 y a las 18:39: cuatro mensajes para un solo aviso. La clave de un aviso
de AEMET es su inicio, y una clave nueva se avisaba siempre. Ahora la ficha
guarda lo que se envió (`avisat`: hora, franja y nivel) y, si AEMET sustituye
el aviso por otro del mismo fenómeno sin más nivel ni horas que no se hubieran
dicho, se abre la ficha nueva sin mensaje y con la hora del envío de verdad
(`avisos_bot.aemet_ja_avisat`), así que no sale como «Nou». Es el criterio de
Meteocat (ADR 0092): ni una emisión igual ni una bajada se avisan. Se sigue
avisando si hay más nivel, horas nuevas, dos avisos vigentes a la vez, o uno
retirado que vuelve más tarde.

Pruebas: `tests/test_smp.py`
(`test_l_aemet_no_torna_a_les_hores_passades_que_meteocat_deixa_lliures`,
`test_la_fitxa_de_l_aemet_amb_el_mig_cobert_per_meteocat`,
`test_si_meteocat_retira_el_seu_la_linia_de_l_aemet_diu_l_inici_nou`,
`test_l_aemet_que_canvia_l_inici_sense_hores_noves_no_es_torna_a_enviar`,
`test_l_aemet_amb_hores_noves_o_un_altre_avis_si_que_s_envia`) y
`tests/test_web.py`
(`test_perill_l_avis_de_l_aemet_comenca_quan_meteocat_deixa_de_cobrir_lo`).
