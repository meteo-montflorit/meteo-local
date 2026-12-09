# 120. Los autobuses del barrio: horas de paso e incidencias del AMB

Fecha: 2026-10-22 · Estado: aceptado

## Contexto

El transporte público de «Si surts» solo hablaba de los trenes de Cerdanyola
(ADR 0029): de los autobuses no había datos en tiempo real. El 14-10-2026 las
líneas urbanas de Cerdanyola (CV) aparecieron por primera vez en el tiempo
real del AMB (GTFS-RT). Antes de usarlas se midió durante una semana si eran
de fiar (`calibracio/mostreig_busos.py`, una lectura cada 2 minutos en el
NAS).

Con esos datos se hizo una propuesta en una rama de prueba, que Juanjo fue
ajustando en pantalla el 22-10-2026: trenes y autobuses en apartados
separados de «Si surts»; las horas de cada línea en «Consultes», con las
líneas plegadas para mirar solo la que interesa. Ese mismo día pidió ponerlo
en producción, con la etiqueta «Nou!» en «Consultes» y en «Busos» durante
tres días, que desaparece al abrir cada una, y no en «Si surts».

## Decisión

- **`busos.py`** calcula en cada pasada, sin IA, las líneas del barrio:
  CV1 (Canaletes – Flor de Maig), CV4 (La Farigola – Can Cerdà) y CV5 (FGC
  Bellaterra – Parc Tecnològic), con las paradas del barrio o a tocar en el
  orden en que pasa el autobús. Para cada parada, las horas de paso: las del
  horario oficial (GTFS) corregidas con el tiempo real; si el tiempo real de
  un viaje no trae esa parada, se le aplica el retraso de la parada más
  cercana que sí trae. Y los avisos del AMB (GTFS-RT de alertas) para esas
  líneas, vigentes o futuros, en catalán y castellano tal como los publica.
- **El horario oficial se baja una vez al día.** Es un ZIP de 8,5 MB que el
  AMB renueva cada noche y que cubre unos seis días: se guarda solo lo que
  hace falta (unos 90 KB, `busos-horari.json` en el estado del NAS). Si un
  día no se puede bajar, sirve el guardado mientras cubra hoy (cuatro días).
- **Sin tiempo real**, salen las horas del horario y el pie de la consulta lo
  dice («Hores de l'horari de l'AMB: ara no arriben les del temps real»).
- **«Consultes › Busos»**: cada línea, plegada, con un triángulo de aviso en
  el título si tiene incidencias; abierta, la incidencia, cada sentido con
  sus paradas y las dos próximas horas, y los enlaces al recorrido y al
  horario del AMB en PDF.
- **«Si surts»**: dentro del transporte público, un apartado «Busos» con las
  incidencias de esas líneas a la hora elegida y un enlace a «Consultes».
  Las incidencias de los autobuses no cambian el nivel del transporte
  público, que sigue decidiéndolo el estado de los trenes.
- **«Nou!»** en la pestaña «Consultes» y en la opción «Busos» hasta el
  25-10-2026 a las 10:00, o hasta que se abre cada una en ese dispositivo
  (`FI_NOU_BUSOS` en `web/comu.js`).
- El AMB se acredita en «Fonts» con su licencia.

## Alternativas descartadas

- **Bajar el horario en cada pasada** (cada 15 minutos): unos 800 MB al día
  para un archivo que cambia una vez al día.
- **Que las incidencias de los autobuses bajen el nivel del transporte
  público**: un desvío de una línea no impide ir en tren ni en otra línea, y
  el nivel dejaría de decir lo mismo que hasta ahora.
- **Las líneas desplegadas**: con tres líneas y dos sentidos la consulta era
  larga; Juanjo pidió plegarlas.

## Consecuencias

- Una fuente más que puede fallar: si falla, la consulta dice «Ara aquesta
  consulta no està disponible» y el error va al registro (`errors` de
  `casa.json`), como las demás.
- El bot de Telegram responde a **/busos** (desde la 3.182.0, a petición
  de Juanjo el mismo 22-10-2026) con lo mismo que la web: cada línea con sus
  incidencias, cada sentido con sus paradas y las dos próximas horas, el
  horario en PDF y la hora de los datos (`bot.text_busos_bot`). En la web,
  «Consultes › Busos» se sigue dibujando con los datos, no con ese texto,
  para poder plegar las líneas.
- **En el resumen del día** (desde la 3.225.3; Juanjo, 18-11-2026: «habla de
  los trenes, pero nunca habla de los autobuses»), una línea debajo de la de
  los trenes, solo en el de hoy, como ellos (`bot.text_busos_resum`): «🟢
  Busos del barri (CV1, CV4, CV5) sense incidències» o, en ámbar como los
  trenes con incidencias, cada incidencia que aún no ha acabado y empieza
  antes de medianoche, con la línea, el título del AMB y cuándo; sin las horas
  de paso, que están en /busos. Sale siempre, también sin incidencias: si no,
  no se sabría si no pasa nada o si no se mira. Si no llegan los avisos del
  AMB (`busos: avisos` en `errors`), dice que no hay datos, no que no hay
  incidencias. En la web, la línea lleva a «Consultes › Busos»
  (`comu.detallLinia`). Hasta entonces no estaba porque los autobuses llegaron
  después del bot y nadie la añadió.
- El muestreo de `calibracio/mostreig_busos.py` sigue en marcha en el NAS.
- **Sin el horario al día** (desde la 3.243.3): si el horario no se puede
  bajar y el guardado ya no llega a hoy, se usan del guardado las líneas, los
  nombres de las paradas y los PDF, que no caducan, para seguir dando las
  incidencias; las líneas salen sin sentidos ni horas, con `sense_horari`, y
  la web y /busos dicen que el AMB no deja bajar el horario y que las
  incidencias sí llegan. El error (`busos: horari: …`) sigue en `errors`, así
  que la fuente sigue fallando para `fonts_falla` hasta que vuelva el horario.
  Motivo: del 03 al 09-12-2026 el AMB respondió «401 No autorizado» al ZIP
  del horario (también la copia diaria de la Mobility Database se quedó en la
  del 02-12), y el 06-12, al caducar el guardado, la web se quedó sin
  autobuses, también sin las incidencias, que seguían llegando. El tiempo
  real y los avisos siguieron abiertos. Se escribió al AMB con el formulario
  de su página de datos abiertos, y el 09-12 contestó que había sido una
  incidencia, ya resuelta: el ZIP vuelve a bajar sin clave y las horas
  volvieron solas en la siguiente pasada. Este camino se mantiene para el
  próximo corte. Comprobado con el horario guardado en el NAS y
  la respuesta real del AMB, y en pantalla en Chromium y Firefox, escritorio
  y móvil.

## Evidencia

- Fuentes: horario `https://www.ambmobilitat.cat/OpenData/google_transit.zip`
  (`feed_info.txt` del 22-10-2026: del 22 al 27 de octubre), tiempo real
  `https://www.ambmobilitat.cat/transit/trips-updates/trips.bin` y avisos
  `https://www.ambmobilitat.cat/transit/alerts/alerts.bin`.
- Licencia: CC BY 4.0, la general de los datos abiertos del AMB según sus
  [condiciones de uso](https://www.amb.cat/web/area-metropolitana/dades-obertes/condicions-d-us),
  que piden citar la fuente; no se ha encontrado una ficha propia de estos
  conjuntos con otra licencia.
- Muestreo del 15 al 21-10-2026 (`docker exec meteo-local python3
  /proyecto/calibracio/mostreig_busos.py resum`): todos los viajes previstos
  de la CV1, la CV4 y la CV5 aparecieron en el tiempo real (salvo uno de la
  CV5 el 20 y el 21) y casi todos antes de salir; en las paradas del barrio,
  entre 5 y 15 minutos antes de pasar, la hora de la CV1 se equivocaba
  típicamente en 0,7-1,2 minutos, y del 65 al 83 % de las lecturas, en menos
  de 2 minutos.
- Las horas de los avisos vienen en hora local escrita como si fuera UTC: el
  22-10-2026 el desvío de la CV1 «hasta el viernes a las 23:59» llegaba como
  23:59Z.

## Riesgos y limitaciones

- La precisión solo se ha medido en la CV1; de la CV4 y la CV5 se sabe que
  aparecen en el tiempo real, no cuánto aciertan.
- Las horas del GTFS se cuentan, como dice el formato, desde las 12 del
  mediodía menos 12 horas (desde la 3.199.1). Hasta entonces se contaban desde
  la medianoche local, y este riesgo decía que solo fallarían los viajes de
  madrugada: era falso. El día del cambio de hora (25 o 23 horas) medianoche
  y «mediodía menos 12 h» no son el mismo momento, y todos los buses sin
  tiempo real salían una hora antes (en octubre) o después (en marzo) el día
  entero. Lo encontró el inventario de horas del 25-10-2026, el mismo día del
  cambio; `tests/test_busos.py` lo comprueba con ese día.
- La página de condiciones de uso del AMB y el formato de sus feeds pueden
  cambiar sin aviso.

## Validación

- `tests/test_busos.py`: el calendario del horario (también las
  excepciones), la corrección con el tiempo real, la lectura del protobuf, los
  avisos con su hora y el horario guardado cuando no se puede bajar.
- Comparado con el prototipo de la rama de prueba el 22-10-2026: mismas horas
  e incidencias. Probado en Chromium y Firefox, móvil y ordenador, tema claro
  y oscuro.

## Cambio del 25-10-2026 (3.202.0): el horario guardado lleva su forma de cálculo

El horario del día se guarda en `busos-horari.json` y se reutiliza hasta el
día siguiente. El del 25-10-2026 se guardó a las 0:00 con el cálculo anterior
a la 3.199.1 y llevó todo el día los autobuses sin tiempo real una hora
adelantados. Desde la 3.202.0 el archivo lleva `format` (`FORMAT_HORARI`): el
de hoy solo vale si tiene el formato de ahora; si no, se vuelve a calcular.
Sin red, se sigue sirviendo el guardado de pocos días, aunque sea de antes:
solo fallaba los días del cambio de hora.

## Cambio del 06-11-2026 (3.212.4): el certificado intermedio va con el programa

Desde las 10:45 del 06-11-2026 el servidor de l'AMB (`www.ambmobilitat.cat`)
envía solo su certificado, sin el intermedio de GlobalSign («GlobalSign RSA
OV SSL CA 2018») que lo une a la raíz. Los navegadores lo van a buscar solos
(la dirección va dentro del certificado), pero Python no, y todas las
lecturas fallaban con `CERTIFICATE_VERIFY_FAILED`: los autobuses se quedaron
sin tiempo real ni avisos. Comprobado con `openssl s_client`: «unable to
verify the first certificate».

El intermedio es público y lo publica GlobalSign
(<http://secure.globalsign.com/cacert/gsrsaovsslca2018.crt>, válido hasta el
21-11-2028). Se guarda en `tercers/` y `busos.context_tls` lo añade a los
certificados de confianza del sistema: la cadena se sigue verificando entera
hasta la raíz de GlobalSign, no se desactiva ninguna comprobación. Si el AMB
vuelve a enviar la cadena completa, no cambia nada.

Riesgo: el certificado del AMB caduca el 15-11-2026. Si el nuevo cuelga de
otro intermedio y el servidor sigue sin enviarlo, volverá a fallar; el aviso
de fuente caída lo dirá y habrá que guardar el intermedio nuevo.

## Cambio del 14-11-2026 (3.221.1): las paradas que toca cada aviso

El 14-11-2026 la CV1 tenía dos avisos del AMB a la vez, «Desviament
provisional a Cerdanyola sense afectació a parades…» y «…afectant
parades…», y con solo el título parecían contradecirse (revisor). En el
GTFS-RT de alertas eran dos avisos distintos: el segundo nombraba, además de
la línea, tres paradas (`informed_entity` con `stop_id`), todas del centro.
El horario guardado lleva ahora el nombre de las paradas de las líneas del
barrio (`parades`, de `stops.txt`; `FORMAT_HORARI` 3, así que el del día se
vuelve a calcular), y cada aviso, la lista de las que toca (`parades`), que
la web y /busos añaden al final: «Parades afectades: Escoles - Belles Arts,
Sant Ramon - Ptge. Codonyers, Mare de Déu del Pilar - Pl. Sant Ramon». Los
nombres van como los publica el AMB. Las paradas que no son de esas líneas
no se dicen. Pruebas: `tests/test_busos.py`, `tests/test_bot.py` y
`tests/test_web.py`.

## Cambio del 23-11-2026 (3.238.3): el resumen de hoy dice también los avisos de otro día

La línea de los autobuses del resumen de hoy solo contaba los avisos que
empiezan antes de medianoche. El 23-11-2026 por la tarde decía «Busos del barri
(CV1, CV4, CV5) sense incidències» mientras «Si surts» daba un desvío de la CV1
a partir del día siguiente a las 9:00, y el revisor lo señaló como
contradicción. Desde la 3.238.3, si hoy no hay ninguno pero sí los hay más
adelante, la línea sigue en verde y dice «sense incidències avui» seguido de
esos avisos, con su día y hora como en «Si surts» («…; CV1: Desviament
provisional…, a partir del dimarts 24 a les 9:00»). Si hay alguno hoy, la
línea queda como antes, en ámbar y solo con los de hoy. Prueba:
`tests/test_bot.py` (`test_resum_amb_els_busos`).
