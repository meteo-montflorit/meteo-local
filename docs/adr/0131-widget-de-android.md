# 131. Widget de Android con la tarjeta de «Ara»

Fecha: 2026-11-24 · Estado: aceptado (la parte de los datos, publicada; la app 1.1.0, probada por Juanjo en su móvil desde la prueba interna; la 1.1.1, con la gota de la lluvia, enviada a revisión de Google para producción el 24-11-2026 a las 10:50 y retirada sin publicar esa tarde; la 1.1.2, con el 4×2 rehecho, que la sustituye con las mismas notas de la versión, enviada a revisión para producción el 24-11-2026 a las 17:26 y publicada en Google Play el 25-11-2026 a las 8:52; la 1.1.3, con el botón que pone el widget de un toque, enviada a revisión el 28-11-2026 junto con la ficha nueva y publicada en Google Play el 30-11-2026; la 1.1.4, con la tarea programada que lo pone al día, enviada a revisión el 02-12-2026)

## Contexto

El 24-11-2026 Juanjo preguntó si se podía poner en la pantalla de inicio de
Android la tarjeta de «Ara» de la portada (la frase del día, la lluvia
prevista, la temperatura, la máxima y la mínima, el dibujo del cielo y la
Luna). Lo pidió completo, con el título «Temps a Montflorit (Cerdanyola)» y
«con aspecto profesional, como los del tiempo de grandes aplicaciones», y sin
la hora del dato, como los widgets de tiempo de Google («los widgets de tiempo
creo que no llevan la hora, hay que inspirarse en ellos»). Se aceptó la
propuesta del agente de avisar solo cuando el dato sea viejo.

La app de Play es una TWA (ADR 0082): la web dentro de Chrome, sin código
propio. Un widget de Android sí necesita código propio, y no puede mostrar
una página web: se dibuja con las piezas de Android (textos, imágenes). El
estándar de widgets para webs instaladas solo funciona en Windows.

## Decisión

Versión 3.239.0 de la web; versión 1.1.0 (código 2) de la app; con la gota de la lluvia, 3.239.1 y 1.1.1 (código 3).

- **Los textos, del mismo código de la web.** `giny.js` carga `comu.js`,
  `grafica.js` y `casa.js` (y `montflorit/es.js` para el castellano) en Node
  con un DOM mínimo, llama a `blocAra`, la función que pinta la tarjeta, y
  lee sus textos. El resultado es `giny.json`, de unos 2 KB, con la tarjeta
  en catalán y en castellano: título, frase, línea de la lluvia, temperatura,
  máxima y mínima con la comparación con ayer, la hora del sol en el alba y
  la posta, la fase de la Luna, las pastillas (lluvia de ahora, viento) y el
  cielo (fondo y dibujo). Nada de la lógica se repite en Java: el widget dice
  lo mismo que la web, con la zona por defecto (la riera). La cuenta atrás de
  la lluvia («d'aquí a unes 10 hores») va aparte, con su hora y los textos de
  `textCompte` en cada idioma, y el widget la vuelve a calcular cada vez que
  se pinta, porque los datos pueden tener media hora.
- **Lo genera el NAS en cada publicación** (`publica.sh`, después de
  `montflorit.json`) y va a IONOS con los demás datos; `reserva/rep-dades.sh`
  acepta `giny.json` desde esta versión. También va en la copia de la web en
  GitHub, de donde lo lee el widget si IONOS no responde. Si Node falla, no
  se publica y el widget se queda con el anterior. La reserva de IONOS no
  tiene Node: si el NAS cae, el widget dice de cuándo son los datos.
- **El widget** (`android/giny/`): `GinyProvider` descarga `giny.json` cada
  media hora (el mínimo de Android, `updatePeriodMillis`), lo guarda y lo
  pinta. Si no puede descargarlo, vuelve a probar a los 10 minutos (una
  alarma inexacta, sin permisos) y, mientras no tiene datos, tocarlo lo
  vuelve a pedir. Cinco formas según el tamaño, con las medidas de un Pixel
  (24-11-2026: el 4×1 mide unos 290×90 dp; el 2×2, 140×185; el 4×2,
  290×185, y el 4×3, 290×280):
  - **una fila** (menos de 125 dp de alto): dibujo, temperatura, lugar,
    máxima y mínima;
  - **pequeña** (menos de 220 dp de ancho): «Montflorit», dibujo,
    temperatura, máxima y mínima, y la frase si mide 260 dp de alto o más;
  - **mediana baja** (de 125 a 170 dp de alto): título, frase en dos líneas,
    temperatura, dibujo y «Avui: màx. 15°, mín. 5° · semblant a ahir»;
  - **mediana alta** (de 170 a 250 dp, el 4×2 de la mayoría de móviles y la
    que sale al ponerlo): lo mismo con la frase en tres líneas, como la
    tarjeta de la web;
  - **grande** (250 dp o más, el 4×3): la tarjeta entera, con la lluvia
    prevista en la pastilla azul de la web, el sol y la Luna.

  Android 12 o posterior recibe una forma para cada tamaño que puede tener el
  widget (en vertical y en horizontal) y elige él; con el tamaño de verdad, el
  widget mide si la comparación con ayer cabe en la misma línea y, si no, la
  pasa a la de abajo (en la mediana alta) o la deja (en la baja). En Android
  11 o anterior, el widget elige la forma con el tamaño que le da el
  lanzador. Al tocarlo se abre la app. En el selector de widgets, una muestra
  con un día de ejemplo (Android 12 o posterior) o una captura del widget de
  verdad en el idioma del móvil (antes).
- **El aspecto, el de la tarjeta.** Los fondos de los 15 cielos se fotografían
  de `web/estil.css` con Chromium y los dibujos son los mismos de Meteocons,
  en WebP (108 KB en total); los colores del texto de cada cielo (los dos
  textos, el rojo de la máxima, el azul de la mínima y si llevan el reborde
  blanco) se leen del CSS con el navegador y se escriben en `GinyEstil.java`.
  Lo hace `android/giny/recursos.py`, que hay que volver a ejecutar si
  cambia la tarjeta. La Luna se dibuja como `dibuixLluna` (`GinyLluna`).
  Esquinas redondeadas con el radio del sistema en Android 12 o posterior;
  letra del sistema.
- **Sin la hora del dato**: con datos de 2 horas o más, el título añade «dades
  de fa 3 h» («datos de hace 3 h»; en la fila y la pequeña, «fa 3 h») y la
  temperatura sale en gris.
- **El idioma, el del móvil**: catalán si el móvil está en catalán; si no,
  castellano. El widget no puede leer el idioma elegido dentro de la app.
- **Fuera de `app/src`.** `bubblewrap update` borra `app/src` entero y lo
  vuelve a generar (comprobado al subir a la 1.1.0: se llevó el widget). El
  código y los recursos del widget están en `android/giny/main/`;
  `android/construeix.sh` los copia a `app/src/main/` y
  `android/giny/manifest.py` pone el receptor y el permiso de internet en el
  manifiesto antes de compilar. Las copias no van al repositorio
  (`android/.gitignore`).

## Cambio del 24-11-2026: la gota de la lluvia en los widgets pequeños

Juanjo, ya con el widget de 4×2 en su móvil, preguntó «lo de la lluvia no
sale?»: la línea de la lluvia solo cabía en el de 4×3. Aprobó la propuesta de
una gota con la lluvia en corto, al estilo de los widgets de tiempo («sí,
hazlo»). Desde la 3.239.1, `giny.js` da también `gota`, con el mismo criterio
que la línea de debajo de la frase (`titularAra`): si llueve, «Plou»
(«Llueve»); si el radar la ve llegar, la hora o la franja del radar; si no, la
primera hora de lluvia prevista y su probabilidad («19 h · 22 %»). Sin
lluvia, nada. En la mediana, entre la temperatura y el dibujo; en la pequeña,
debajo de la máxima y la mínima, y en la de una fila, como tercera línea si
mide 70 dp de alto o más. La gota es «droplet» de Lucide, en el azul de la
mínima de cada cielo. La app pasa a la 1.1.1.

## Cambio del 24-11-2026 (tarde): el 4×2 aprovecha el espacio

Juanjo, con el 4×2 en su móvil (la 1.1.0): «hay mucho espacio vacío en la
tarjeta. La nube es diminuta y cabría perfectamente lo de la lluvia y la
luna si el espacio estuviese mejor aprovechado; solo sale completo y le
añado una fila más». App 1.1.2 (código 4).

- **La nube era diminuta por el dibujo**: los de Meteocons llevan mucho margen
  transparente (la nube ocupa el 66 % del ancho y el 40 % del alto de su
  cuadro), así que en la caja de 56 dp quedaba de unos 37×22 dp.
  `recursos.py` los recorta ahora a lo dibujado, con 4 px de margen, y todas
  las formas los muestran más grandes con las mismas cajas.
- **El 4×2 (la mediana alta y la baja) reparte el espacio con la medida de
  verdad** (`GinyProvider.disposa`): la gota y la Luna van una sobre otra al
  lado de la temperatura, alineadas contra el dibujo, si caben de ancho y de
  alto; si no, bajan a una línea propia debajo de la máxima y la mínima, si
  hay alto para ella, y si tampoco, se quedan fuera (primero la Luna: la
  lluvia importa más). El dibujo ocupa el alto que queda en la fila de la
  temperatura y, en Android 12 o posterior, el ancho que dejan la gota y la
  Luna (de 56 a 100 dp en la alta; de 48 a 72 en la baja). La frase manda:
  entera hasta tres líneas en la alta (dos en la baja), y nunca menos de dos,
  como antes; la comparación con ayer que no cabe tras la máxima y la mínima
  va debajo solo si sobra sitio. La Luna sale cuando sale en la web (cerca de
  una fase principal); el sol sigue solo en la grande.
- Al cambiar el tamaño de letra del sistema, el widget conserva las medidas
  anteriores hasta su siguiente actualización (media hora como mucho): Android
  no avisa al widget de ese cambio.

Validación: en el emulador (Android 15), con pantalla de 1080×1920 y de
1080×2400, densidades de 420, 480, 500 y 540 ppp y letra al 100, 115 y 130 %:
el 4×2 alto y el bajo con la gota y la Luna al lado, la Luna que pasa a su
línea al estrechar el widget a 3×2, la Luna que se queda fuera en el 4×2
bajo con letra al 130 %, el 2×2 con la nube más grande y la grande forzada
en una compilación de prueba. Dos fallos encontrados así y corregidos: la
estimación de alturas, demasiado prudente, cortaba la frase en una línea y
quitaba la Luna donde cabía, y el texto de la Luna se cortaba («15:…») sin
un margen de seguridad en el ancho. Sin probar: el móvil de Juanjo y Android
11 o anterior. Caso límite que queda como antes: el 4×2 bajo con letra al
130 % recorta un poco la parte de arriba de la temperatura.

## Cambio del 28-11-2026: que la gente sepa que hay widget

Juanjo: «la gente que usa android no sabe que la app tiene un widget». Se
aceptó dar el aviso donde lo ve quien ya tiene la app y donde lo ve quien
la puede instalar (versión 3.241.0 de la web):

- **Dentro de la app**, una tarjeta bajo «Ara»: «Novetat: el temps a la
  pantalla d'inici. Mantén el dit sobre un espai buit de la pantalla d'inici,
  tria «Ginys» (o «Widgets») i busca Montflorit al dia.», con un botón
  «Entesos» que la quita para siempre en ese dispositivo
  (`meteo.oferta-giny`). Sale solo si la web se abre desde la app
  (`dinsApp`, el referrer `android-app://`): en iPhone o con la web
  instalada no hay widget. Mientras sale, la oferta de avisos (ADR 0080)
  espera a otra visita, para que no haya dos tarjetas bajo «Ara»; esto lo
  decidió el agente. En castellano dice «elige «Widgets»», que es como lo
  llama Android en castellano.
- **El enlace del pie** a Google Play (ADR 0082) dice ahora «amb giny per a
  la pantalla d'inici» («con widget para la pantalla de inicio»).
- **La ficha de Google Play**, con un apartado del widget en la descripción
  larga y una captura del widget en una pantalla de inicio
  (`android/fitxa/`).

## Cambio del 28-11-2026 (segunda parte): ponerlo de un toque

Juanjo aprobó también el botón que añade el widget de un toque (app 1.1.3,
código 5; web 3.242.0):

- **La app dice si se puede.** `android/giny/main/.../LauncherActivity.java`
  es la de Bubblewrap con un cambio: si el móvil tiene Android 8 o más y su
  lanzador admite poner widgets desde una app
  (`AppWidgetManager.isRequestPinAppWidgetSupported`), abre la web con
  `?giny=1`. `construeix.sh` la copia encima de la que genera Bubblewrap.
- **La web lo recuerda y lo quita de la dirección** (`appPosaGiny` en
  `comu.js`, en `sessionStorage`, como `dinsApp`). Con él, la tarjeta dice
  «Posa el temps del barri a la pantalla d'inici del mòbil, sense haver
  d'obrir l'app.», con «Afegeix-lo» y «Ara no»; sin él (la app 1.1.2 o un
  lanzador que no lo admite), las instrucciones de antes con «Entesos».
- **«Afegeix-lo» abre `intent://posa-giny#Intent;scheme=montflorit;…`**, que
  Chrome pasa a `PosaGiny`, una actividad sin pantalla que llama a
  `requestPinAppWidget`: Android enseña su cuadro con el widget («Añadir a
  pantalla de inicio») y lo pone donde haya sitio. La tarjeta no vuelve a
  salir, se acepte o no el cuadro.
- **La ficha de Google Play** (descripción y captura del primer cambio) y la
  app 1.1.3 se enviaron a revisión juntas el 28-11-2026 y Google las publicó
  el 30-11-2026.
- **En castellano la web no sabía que estaba en la app** (3.242.1): la
  portada pasa a `/es/` según el idioma del móvil antes de que `comu.js`
  apunte el referrer `android-app://`, y la página nueva ya no lo tiene. Lo
  apunta ahora el guion del idioma (`IDIOMA_RECORDAT` de `montflorit.py`)
  antes de cambiar de página. Afectaba también al enlace a Google Play del
  pie, que salía dentro de la app, y al nombre propio de la app. Se vio
  probando la app 1.1.3 en un emulador en castellano.

## Cambio del 02-12-2026: que se ponga al día también en los móviles que recortan las actualizaciones

Juanjo: «el widget no se actualiza desde hace dos días. si va a funcionar así
de mal habrá que quitarlo». El servidor publicaba bien (`giny.json` de hacía
5 minutos) y el código del widget no había cambiado desde la 1.1.2. En su
móvil (Honor VKP-NX9, Android 17), mirado por depuración inalámbrica:

- **El Honor cambió la actualización de media hora por una diaria.** En
  `dumpsys alarm`, la de Android (`APPWIDGET_UPDATE`, 201 veces hasta
  entonces) dejó de saltar el 30-11-2026 a las 9:37, la misma mañana en que
  se instaló la 1.1.3, y en su lugar hay una del sistema de Honor
  (`hihonor.intent.action.APPWIDGET_UPDATE_HONOR`) cada 24 horas con hasta 18
  de margen.
- **Ya antes fallaban descargas**: el reintento de los 10 minutos
  (`GINY_REFRESCA`) había saltado 73 veces, señal de que, con la app
  congelada en segundo plano, a menudo no tenía red.
- **Las tareas del JobScheduler de otras apps sí se cumplen** en ese móvil
  (Telegram, el teclado con WorkManager), cada pocos minutos.
- Y un defecto propio: el aviso de datos viejos solo sale si el widget se
  vuelve a pintar, así que, sin actualizaciones, enseñaba los datos viejos
  como si fueran de ahora.

Se aceptó la propuesta del agente («hazlo»). App 1.1.4 (código 6):

- **Una tarea del JobScheduler** (`GinyFeina`) cada 30 minutos, con 10 de
  margen para que el sistema la junte con otras, que solo se pone en marcha
  con red: descarga `giny.json` y vuelve a pintar el widget. Se programa al
  recibir la actualización de Android (también la que llega al arrancar el
  móvil o al instalar la versión) y al abrir la app, solo si no lo está ya
  (volver a programarla reiniciaría la cuenta); se quita al quitar el último
  widget, junto con el reintento. La actualización de Android se queda como
  segunda vía. Pide además el permiso de ver el estado de la red
  (`ACCESS_NETWORK_STATE`, de los que no se preguntan), que Android exige
  para una tarea con condición de red: sin él, la app se caía al programarla
  (visto en el emulador). Si el sistema la rechaza, el widget sigue como
  antes y no se cae.
- **Al abrir la app**, si hay algún widget puesto, se pone al día
  (`LauncherActivity.posaAlDiaGiny`).
- Sin `WorkManager`, que obligaría a añadir una biblioteca al proyecto de
  Bubblewrap: el JobScheduler de Android basta desde Android 7 (el mínimo de
  la app).

Validación, en el emulador de Android 15 con el widget puesto: al instalar la
1.1.4, Android la programa sola (cada 30 minutos, con condición de red);
forzada con `cmd jobscheduler run -f`, la tarea acaba en menos de un segundo,
la app descarga unos 10 KB y el widget enseña los datos del momento; al abrir
la app, otros 10 KB de la app en primer plano. Sin probar: el móvil de Juanjo
hasta que Google publique la versión (sobre la app de Play no se puede
instalar una compilada aquí, por la firma), y quitar el último widget.

## Alternativas descartadas

- **Rehacer en Java la lógica de la tarjeta**: dos programas que dirían cosas
  distintas en cuanto cambiara uno (ADR 0101, «todo lo que dice la web tiene
  que cuadrar»).
- **Que el NAS dibuje el widget como imagen**: el mismo aspecto sin esfuerzo,
  pero el texto no se adapta al tamaño ni se lee con el lector de pantalla, y
  pesa más.
- **Leer `montflorit.json` desde el widget**: 60 KB cada media hora en lugar de
  2 KB, y habría que repetir la lógica.

## Riesgos

- Android puede retrasar las actualizaciones con el móvil en reposo, y
  algunos fabricantes las recortan (el Honor de Juanjo, a una al día): por eso
  la tarea programada desde la 1.1.4. El aviso de datos viejos solo sale
  cuando el widget se vuelve a pintar.
- En Android 11 o anterior, sin esquinas redondeadas.
- Solo en la app de Play: en iPhone o con la web instalada no hay widget.
- Play revisa la versión nueva: la app pide ahora el permiso de internet (de
  los que no se preguntan) y sigue sin recoger datos.

## Validación

- `tests/test_giny.py`: la tarjeta de los datos del 24-11-2026 a las 9:05 en
  catalán y en castellano, la línea de la lluvia con la cuenta atrás aparte,
  los textos de la cuenta atrás, el cielo de noche, sin datos de ahora, y que
  cada cielo y cada dibujo que puede pedir `casa.js` tiene su recurso en la
  app. `tests/test_rep_dades.py`: IONOS acepta `giny.json`.
- Con los datos de las 9:00 del 24-11-2026, `giny.js` da lo mismo que la
  tarjeta de la web que Juanjo capturó esa mañana.
- La app 1.1.0 compila (`android/construeix.sh`, APK de 1,2 MB, AAB de
  1,3 MB; pide además el permiso de internet).
- En el emulador de Android 15 con la pantalla de un Pixel 7 (1080×2400, 420
  ppp), con los datos publicados: la mediana alta, la grande, la pequeña y la
  de una fila, en castellano y en catalán (el idioma de la app cambiado con
  `cmd locale set-app-locales`), y con los fondos de noche, alba y lluvia, el
  aviso de datos viejos y la frase en la pequeña forzados en compilaciones de
  prueba que no se guardaron. Al tocarlo se abre la app. El lector de
  pantalla lee «Temps a Montflorit (Cerdanyola). 8 °C. Aquest matí…».
- Dos fallos encontrados así y corregidos: Android no deja usar `Space` en un
  widget («Class not allowed to be inflated»), y el 4×2 del Pixel es más alto
  de lo previsto y salía la forma grande cortada.
- Sin probar: Android 11 o anterior (no hay imagen del emulador) y el móvil de
  Juanjo.
