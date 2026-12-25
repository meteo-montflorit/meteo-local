# 122. La previsión de 7 días

Fecha: 2026-10-23 · Estado: aceptado

## Contexto

Juanjo pidió «la previsión de los próximos 6 días, o sea una semana completa
empezando por hoy… del cielo, temperatura y lluvia», debajo de la gráfica, y
la quiso como la de la app del tiempo de su móvil, «algo parecido a esto pero
sin la gráfica»: una columna por día con el cielo, la máxima y la mínima.
Preguntó si mejoraría con el tiempo; se le propuso medir el error, corregir
lo que se repite y apuntar lo publicado para aprender, y respondió «hazlo
todo».

La página solo pedía datos hasta mañana a las 21 h, y sus modelos finos no
llegan a una semana. Comprobado en Open-Meteo el 23-10-2026: AROME llega al
25-10 a las 8 h, ARPEGE al 27-10, ICON-EU al 28-10 de madrugada; ECMWF, GFS y
el ensemble de ECMWF (51 miembros) cubren los siete días.

## Decisión

- **Hoy y mañana, con la previsión de la página** (`casa.js`,
  `diaDeLaPagina`), para que la semana diga lo mismo que la gráfica y los
  tramos (ADR 0101): la máxima y la mínima del día (hoy, con lo ya medido en
  `temperatura_mesurada`, por horas como el historial desde la 3.244.1
  (ADR 0061), y, desde la 3.191.3, la lectura de «Ara», para que
  un máximo entre dos horas en punto no se quede fuera; mañana, hasta las 21 h, donde acaban los datos), la
  nubosidad media de 7 a 21 h, la probabilidad más alta de sus horas y la
  lluvia esperada (ADR 0103).
- **Los demás días, de ECMWF a 9 km** (`setmana.py`, `config.MODEL_ECMWF`, el
  que ya usa la página para la lluvia):
  - **Temperatura**: la máxima y la mínima de las 24 horas, corregidas con la
    estación de casa. Para cada día vista, el error medio (medido − previsto)
    de ECMWF a ese mismo día vista en los 30 días anteriores, la máxima y la
    mínima por separado (sesgo móvil). ECMWF da allí las máximas más bajas y
    las mínimas más altas que lo que mide la estación vora la riera. Los
    errores pasados salen de la API de ejecuciones anteriores de Open-Meteo
    (`temperature_2m_previous_dayN`) y lo medido, del registro del NAS. Con
    menos de 15 días medidos, o sin registro (la reserva de IONOS), sin
    corrección (`corregit: false`).
  - **La parte alta** (desde la 3.191.0, ADR 0123): `max_alta` y `min_alta`,
    con la diferencia de la parte alta de cada hora sumada a ECMWF antes de
    la máxima y la mínima, y la misma corrección.
  - **Cielo**: la nubosidad media de 7 a 21 h.
  - **Lluvia**: del ensemble de ECMWF (`ecmwf_ifs025`, 51 miembros), la parte
    de los miembros a los que llueve ese día (`C.UMBRAL_MM`, 0,2 mm, o más en
    el día) y la lluvia esperada, la media de lo que da cada miembro (ADR 0103).
    Desde la 3.249.0, la probabilidad de los días 3 a 7 se corrige con la
    lluvia medida en Montflorit (último apartado).
- **El icono del día**, con los de la gráfica y su regla (`celDia`): desde el
  50 % (`PROB_PLUJA`), lluvia (tormenta o nieve según el código); desde el
  20 % (`PROB_POSSIBLE`), posible lluvia; si no, el cielo (`celNuvols`).
- **La forma**: debajo de la gráfica y del radar, «Previsió de 7 dies», siete
  columnas a la vista sin desplazar (día, fecha, icono, máxima en rojo y
  mínima en azul, ADR 0063) y, solo si algún día llega a posible lluvia, una
  fila con su probabilidad. Cada columna lleva una frase para los lectores de
  pantalla. Mide unos 200 px de alto en el móvil. Los días, con sus
  abreviaturas normativas en minúscula (desde la 3.193.1; Juanjo): en catalán,
  las del IEC («dl.», «dt.»…); en castellano, las de la RAE («lun.», «miérc.»…). Delante, una columna de
  símbolos (desde la 3.191.2; Juanjo: «el % de abajo no se sabe lo que es»):
  «màx» en rojo, «mín» en azul y, solo si hay fila de lluvia, el paraguas de
  los tramos, cada uno con su descripción al pasar el ratón o al mantenerlo
  pulsado. Las filas tienen la misma altura en la columna de símbolos y en
  los días, para que queden alineadas; a 360 px cada día pasa de 47 a 41 px.
- **Consultas**: ECMWF sale cada seis horas; la semana se pide a Open-Meteo
  como mucho cada hora (`setmana-cache.json` en el registro) y la corrección,
  una vez al día. Son unas 50 consultas más al día, frente a unas 2.900 y un
  límite de 10.000 (ADR 0020 y 0101).
- **Se apunta para aprender**: cada vez que se calcula, la semana publicada va
  a `registre/setmana-AAAA-MM.jsonl`, para comprobar la probabilidad de
  lluvia con la que cae (el ensemble no tiene archivo de ejecuciones
  anteriores con el que comprobarla ahora).
- Si falla Open-Meteo, la semana de la pasada anterior; la página quita los
  días ya pasados.
- Se explica en «D'on surt» y en «Com funciona», con el error medido.

## Alternativas descartadas

- **ECMWF tal cual**: se equivoca más (abajo), siempre hacia el mismo lado.
- **ECMWF a 0,25°**: corregido, casi igual que el de 9 km, y sin corregir,
  bastante peor (máxima a un día vista: 2,20 °C frente a 1,50). Se queda el de
  9 km, el que ya usa la página.
- **Una regresión fija** (medido = a + b·previsto): mejor en la mínima a 4–7
  días vista, peor en la máxima. Una sola regla para todo (ADR 0105), y el
  sesgo móvil se adapta solo al cambio de estación.
- **Ventanas de 14 o de 60 días**: la de 30 se equivoca menos o igual en casi
  todos los casos.
- **La previsión municipal de AEMET o Meteocat**: es para todo Cerdanyola, sin
  la corrección de la riera, y Meteocat tiene un cupo de consultas que ya se
  reparte entre avisos y previsiones (ADR 0110).
- **El ensemble también para hoy y mañana**: contradiría la gráfica y los
  tramos, que salen de la previsión propia.
- **Columnas que se desplazan de lado, o una lista con barras**: la primera
  esconde días; la segunda ocupa unos 280 px. Juanjo eligió las columnas.

## Consecuencias

- La portada crece unos 200 px por debajo de la gráfica; lo que ya cabía en la
  pantalla del móvil no cambia.
- Del tercer día en adelante el número sale de otro modelo que la gráfica:
  entre mañana y pasado mañana puede haber un salto que no es del tiempo.
- La probabilidad de lluvia de la semana no se calibra como la de las horas
  (ADR 0012): solo se desplaza, desde la 3.249.0. Se dice en «D'on surt».

## Evidencia

`python3 calibracio/setmana.py --hores` (ECMWF 9 km, la estación con una
lectura por hora, como el registro del NAS; del 08-10-2025 al 05-10-2026,
281–325 días por antelación; semanas como bloques). Error medio absoluto en
°C y, entre paréntesis, la seguridad de la mejora (`remostreig.seguretat`;
gana desde 0,95):

| Días vista | Columna | Máxima: ECMWF → corregida | Mínima: ECMWF → corregida |
|---|---|---|---|
| 1 | mañana (sale de la página) | 1,44 → 1,16 (1,00) | 1,50 → 1,32 (0,99) |
| 2 | 3.º día | 1,54 → 1,29 (0,99) | 1,56 → 1,38 (0,98) |
| 3 | 4.º día | 1,60 → 1,37 (0,99) | 1,62 → 1,45 (0,97) |
| 4 | 5.º día | 1,68 → 1,48 (0,99) | 1,71 → 1,54 (0,95) |
| 5 | 6.º día | 1,74 → 1,58 (0,98) | 1,86 → 1,69 (0,94) |
| 6 | 7.º día | 1,78 → 1,63 (0,98) | 2,45 → 2,12 (0,99) |

La mejora es segura en todos los casos salvo la mínima a 5 días vista (0,94):
también ahí el error baja, y se aplica la misma regla (una sola para todo el
programa). El sesgo medio de ECMWF en el año: la máxima, 0,4–0,8 °C más baja
que la medida; la mínima, 0,7–1,2 °C más alta. Con las lecturas a la media
hora (sin `--hores`) sale lo mismo con centésimas de diferencia. Con el
registro del 04 al 22-10-2026, la corrección del 23-10 va de −0,5 a +0,7 °C.

## Riesgos y limitaciones

- **El ensemble anuncia más lluvia de la que cae** (comprobado el 23-12-2026).
  Desde la 3.249.0 se corrige, con una mejora que pasa la regla por poco
  (últimos apartados).
- Las horas con sol directo sobre el termómetro (ADR 0081) llevan la
  temperatura esperada en el registro; en el archivo de la validación, no. No
  suelen ser las de la máxima.
- La antelación se toma en días: lo que la página publica a las 23 h para
  pasado mañana está a algo menos de dos días vista.
- La semana de la reserva de IONOS va sin corregir.

## Validación

- `tests/test_setmana.py`: la corrección (el error medio de cada antelación,
  sin corregir con pocos días), los días incompletos fuera, la lluvia del
  ensemble y la semana sin ensemble.
- `tests/test_web.py` (`test_la_setmana_avui_i_dema_de_la_pagina_i_la_resta_d_ecmwf`):
  hoy y mañana de la página (hoy, con la mínima ya medida), la resta de los
  datos de la semana, los iconos y sin bloque sin datos.
- Con datos reales del 23-10-2026 en un servidor local: Chromium, Firefox y
  WebKit, a 360, 393 y 1280 px, en tema claro y oscuro, catalán y castellano,
  sin desbordamiento; axe-core sin incidencias.

## Cambio del 25-10-2026 (3.203.0): los litros si llueve y la ayuda de cada dato

Para saber si sería poca o mucha lluvia (Juanjo, 25-10-2026: «es para saber si
es una pequeña o gran lluvia»), debajo de la probabilidad, en los días con
lluvia posible, los litros por metro cuadrado más probables **si llueve**: la
mediana de las variantes del conjunto ECMWF que dan lluvia ese día
(`pluja_si_plou`) y, al pasar el ratón o mantenerlo pulsado, hasta dónde puede
llegar (`pluja_fins`, el percentil 90 de esas variantes). Hoy y mañana, la
suma de las horas con lluvia de la tabla. Sin decimales, porque la previsión a
varios días no da tanta precisión: «<1 mm», «3 mm».

No se usa la media de todas las variantes (`pluja_mm`, que se sigue
guardando): las secas la diluyen. El 25-10-2026, para el 31-10, la media daba
0,3 mm con una probabilidad del 14 %, cuando las variantes que veían lluvia
daban 1 mm y hasta 5.

La probabilidad, el dibujo del cielo y los litros llevan su explicación en el
`title` (el ratón, o el toque largo en el móvil): «Probabilitat que plogui en
algun moment del dia: 25 %», el nombre del cielo, «Si plou, el més probable en
tot el dia: 3 mm; fins a 9 mm» (que es de todo el día, dicho desde el
02-11-2026: sin decirlo, no se entendía). Las temperaturas ya la tienen en
«màx» y «mín».

## Cambio del 14-11-2026 (3.224.3): hoy, de todo el día también en la lluvia

A las diez de la noche de un día en que habían caído 1,7 mm, la columna de
«Avui» salía solo con nubes, sin paraguas ni litros, mientras «Ara» decía
«1,7 mm avui». Juanjo: «por qué pone que hoy no ha llovido?» y, al saber que
la lluvia era solo la de las horas que quedan, «pero el resto de datos no son
los que faltan, por qué la lluvia es distinta?». No había motivo: la máxima y
la mínima de hoy ya contaban lo medido (23-10-2026) y la lluvia no.

**Decisión.** Si hoy ya ha llovido (`ara_casa.pluja_avui`, el mismo dato del
«mm avui» de «Ara», con la lectura de hoy), la columna de hoy da lluvia
segura (100 % y el dibujo de la lluvia) y los litros caídos más los que aún
se esperan; el rótulo dice «Avui ja han caigut 1,7 mm» y, si se espera más,
cuánto (`casa.js`, `diesSetmana` y `textMmSetmana`).

**Lo que no se hace** (Juanjo, 14-11-2026: «el 3, no lo haremos»): el cielo
de hoy sigue siendo el de las horas que quedan cuando no ha llovido; para el
del día entero habría que publicar también las horas ya pasadas.

**Validación.** `tests/test_web.py`
(`test_la_setmana_avui_i_dema_de_la_pagina_i_la_resta_d_ecmwf`).

## Comprobación del 23-12-2026: la lluvia de los días 3 a 7, anunciada de más

Con dos meses de registro (del 23-10 al 22-12-2026), `python3
calibracio/setmana_pluja.py`. Un día es lluvioso si lo fue alguna de sus horas
(`aprenentatge.pluja_observada`, ADR 0070): 11 días de lluvia, 43 secos y 5
que no se sabe, que no cuentan. Cada día pesa uno por cada antelación, y los
intervalos, del 95 %, remuestrean por días.

| Columna | Anunciado de media | Días con lluvia | Diferencia |
|---|---|---|---|
| 3.º día | 34 % | 20 % | +13 puntos (de +7 a +21) |
| 4.º día | 36 % | 21 % | +15 (de +7 a +22) |
| 5.º día | 37 % | 21 % | +16 (de +7 a +25) |
| 6.º día | 37 % | 22 % | +15 (de +6 a +25) |
| 7.º día | 31 % | 22 % | +9 (de −1 a +18) |
| Todos | 35 % | 21 % | +14 (de +6 a +21) |

| Franja anunciada | Anunciado de media | Ha llovido |
|---|---|---|
| Menos del 5 % | 1 % | 0 % |
| 5–20 % | 12 % | 2 % |
| 20–50 % | 32 % | 13 % |
| 50–80 % | 65 % | 48 % |
| 80 % o más | 90 % | 77 % |

Distingue bien los días de lluvia de los secos (error de Brier de 0,119, frente
a 0,167 de decir siempre la frecuencia media), pero anuncia de más en todas las
franjas con lluvia. Si los cinco días dudosos se deciden con el total del día
de cada estación (`--dia-sencer`: 14 de lluvia y 45 secos), la diferencia es
de +11 puntos (de +3 a +19). Hipótesis no comprobada: el ensemble da la media
de una celda de unos 25 km y reparte lloviznas que el barrio no recoge.

**Corrección propuesta** (aplicada el 25-12-2026, apartado siguiente). Bajar la probabilidad con una
logística que solo desplaza, la misma para todos los días vista, ajustada cada
día con lo ya observado y aplicada solo mientras gane con la regla de siempre
(`remostreig.seguretat`, ADR 0105). Hoy dejaría un 30 % en un 14 %, un 50 % en
un 28 % y un 90 % en un 76 %.

- Con avance temporal (ADR 0106), empezando con 5 días de lluvia ya vistos, el
  error de Brier baja de 0,113 a 0,088, con una seguridad de 0,961 por días y
  1,0 por semanas (0,957 con `--dia-sencer`). La logística completa, también
  con pendiente, no llega: 0,896.
- **La prueba es justa**: en esa evaluación solo hay 5 días de lluvia. Con
  `--min 3`, la seguridad es de 0,968, pero con `--min 2`, de 0,792: ajustada
  con dos o tres días de lluvia, la corrección se equivoca a veces más que el
  ensemble. El desplazamiento de hoy (−0,96) tiene un intervalo del 95 % de
  −1,7 a −0,4.
- **El precio**: el dibujo de lluvia (50 % o más) saldría en menos días de los
  que llueve (del 76 % al 49 % de los casos) y acertaría más al salir (del 64 %
  al 77 %). Con lluvia posible o más (20 %) saldría el 89 % de los casos de
  lluvia, frente al 100 % de ahora. Son cifras con los mismos días del ajuste.
- Son dos meses de otoño: en otra estación el desvío puede ser otro, y por eso
  se reajustaría cada día.

## Cambio del 25-12-2026 (3.249.0): la lluvia de los días 3 a 7, corregida

Juanjo aprobó la corrección del apartado anterior («hazlo, sí»).

**Decisión.**

- `pluja_setmana.py` calcula una vez al día el desplazamiento con todo lo
  observado hasta ayer (`desplacament`) y `setmana.py` lo aplica a los días 3
  a 7 (`corregeix_pluja`). Hoy y mañana no se tocan: los pone la página con su
  previsión.
- Solo se aplica con 5 días de lluvia ya vistos o más y si gana al ensemble con
  avance temporal (`remostreig.seguretat`, 0,95). Se decide de nuevo cada día:
  si deja de ganar, la página vuelve sola a la probabilidad del ensemble.
- La probabilidad del ensemble se guarda en `probabilitat_model`, en el
  registro y en los datos publicados, y de ella se aprende: si se aprendiera de
  la publicada, la corrección se corregiría a sí misma.
- Los litros «si llueve» no cambian. `pluja_mm`, la media de todas las
  variantes, tampoco: la página no la enseña en esos días.
- La reserva de IONOS, sin registro, va sin corregir. Si el cálculo falla, esa
  hora va sin corregir y se prueba en la siguiente.
- `calibracio/setmana_pluja.py` usa las mismas funciones, así que lo que
  comprueba es lo que se aplica.

**Evidencia.** Con el registro del NAS hasta el 24-12-2026 (11 días de lluvia,
45 secos y 5 que no se sabe): desplazamiento de −0,97; error de Brier con
avance temporal, de 0,106 a 0,084; seguridad de 0,957 por días.

**Riesgo.** La seguridad está muy cerca del límite (0,961 el día 23, 0,957 el
25): mientras haya pocos días de lluvia, la corrección puede quitarse y volver
de un día para otro, y la probabilidad de un mismo día daría entonces un salto
que no es del tiempo. Si pasa, habría que decidir si se pide otro umbral para
quitarla que para ponerla.

**Validación.** `tests/test_setmana.py`: se corrige solo si gana, se aprende de
la del modelo y solo cambian los días 3 a 7.
