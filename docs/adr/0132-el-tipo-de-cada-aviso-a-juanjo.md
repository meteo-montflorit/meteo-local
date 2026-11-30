# 132. El tipo de cada aviso a Juanjo

Fecha: 2026-11-30 · Estado: aceptado (ampliado el mismo día al bot público, 3.243.1)

## Contexto

A Juanjo le llegan por Telegram, desde el bot de los agentes, avisos de muchos
programas suyos, y el 30-11-2026 dijo: «estoy recibiendo demasiados y se me
mezclan los mensajes si todo va con el mismo formato». Ese día `avisar-juanjo`
(el programa de su portátil y del NAS que manda esos avisos) pasó a poner una
cabecera en dos líneas: la primera, la que se ve en la notificación, con el
origen como etiqueta (`🌦️ #meteo` para este proyecto) y, si quien escribe lo
indica con `--tipo`, un rótulo resaltado; la segunda, quién escribe, de qué y
la hora. Los tipos son `fallo` (🔴), `resuelto` (🟢), `decide` (🟠, hace falta
su respuesta), `revisar` (👀 «PARA VER»), `hecho` (✅), `recordatorio` (🔔) e
`info` (sin rótulo). Los programas de Temps a Montflorit no lo indicaban.

## Decisión

Versión 3.243.0. Cada aviso de este proyecto a Juanjo lleva su tipo, elegido
por lo que dice:

- **fallo**: algo deja de funcionar y sigue así: una fuente o una estación que
  no responde (`fonts_falla.py`, `estacions.py`), el mapa de cortes de luz
  (`llum.py`), la API de Rodalies (`trens.py`), los avisos de peligro de
  Meteocat (`smp.py`), las observaciones de nubes de Sabadell (`nuvols.py`),
  la copia del registro (`nas/copia-registre.sh`), el pluviómetro que no marca
  la lluvia débil (`pluviometre.py`), lo que el reparador no ha podido arreglar
  (`reparador.py`), la reserva de IONOS que toma el relevo o falla
  (`reserva/reserva.py`) y las incoherencias que el revisor manda arreglar en
  el código (`revisor.py`).
- **resuelto**: lo mismo cuando vuelve, lo que un agente del reparador ha
  arreglado y publicado, el pluviómetro que ya marca la lluvia débil y el NAS
  que vuelve a publicar.
- **revisar**: lo que se aplicará solo si no lo para («s'aplicarà demà; per
  aturar-ho…»: método de `aprenentatge.py`, umbrales de «Si surts», llegada y
  final de la lluvia), el resumen de «Si surts», el borde de atrás del final de
  la lluvia, el pluviómetro dudoso y lo que el revisor ha corregido solo (con
  su botón de deshacer).
- **decide**: lo que pide su respuesta: las preguntas con botones de
  `confirmacio.py` (lluvia, niebla, riera), las propuestas del revisor (aplicar
  o dejar), el resultado del final de la lluvia («digues a Claude si cal
  treure-ho») y las comprobaciones que terminan en «decideix» (vecinas del
  viento) o en pedir la clave de AEMET (lluvia de Sant Cugat); si el resultado
  dice que no vale la pena, **info**.
- **info**: cambios que el programa ya ha hecho y solo cuenta (radar que manda,
  mezcla de modelos del cielo).

Cómo va:

- Las llamadas directas a `avisar-juanjo` pasan `--tipo`.
- `avis_privat.envia(…, tipus=…)` lo pasa por la variable `AVISAR_TIPO`, igual
  que pasa quién escribe por `AVISAR_AGENTE`, porque el `avisar-juanjo` de la
  reserva (`reserva/avisar-juanjo`) solo entiende `--asunto`. El tipo se guarda
  también en la cola de pendientes, para que el reintento salga igual.
- El `avisar-juanjo` de la reserva arma con esas dos variables la misma
  cabecera que el del NAS, en texto plano (`🌦️ #meteo · 🔴 FALLO`, y debajo
  `⚙️ Temps a Montflorit · meteo-local, reserva · HH:MM`); antes ponía
  «[meteo-local, reserva]» delante del texto.
- Lo que escribe por la API del bot sin pasar por `avisar-juanjo`
  (`confirmacio.capcalera`, `revisor.envia`) usa `avis_privat.capcalera`, que
  copia el formato de `avisar-juanjo`: las preguntas, con `decide` y el
  engranaje de un programa; el revisor, con el robot de Claude, en HTML.

## Alternativas descartadas

- **Deducir el tipo del texto en `avis_privat`** (por ejemplo, «torna» →
  resuelto): frágil con textos en catalán y castellano que cambian; el tipo lo
  pone quien sabe qué está avisando.
- **Pasar `--tipo` también a la reserva**: su `avisar-juanjo` es un `sh` mínimo
  que solo entiende `--asunto`, y un aviso con una opción desconocida se
  perdería justo cuando el NAS está caído.

## Consecuencias

- Los tipos y rótulos están copiados en `avis_privat.TIPUS` y en
  `reserva/avisar-juanjo`: si `avisar-juanjo` cambia los suyos, se cambian
  también aquí.
- Un aviso nuevo a Juanjo tiene que elegir su tipo; sin él sale como `info`.

## Ampliación: lo que el bot público manda a Juanjo (3.243.1)

El mismo 30-11-2026 Juanjo pidió que el tipo llegara a todos sus mensajes,
también a los que el bot público de IONOS (`bot/bot.py`, ADR 0034) le manda en
privado con el bot de los agentes. `avisa_juanjo(text, tipus="info")` y el
informe de los lunes (`bot.py informe`) ponen delante la cabecera de
`avis_privat.capcalera` (`⚙️ Temps a Montflorit · bot de Telegram · HH:MM`):
**info** para las altas y bajas del bot, del canal y de los avisos de la web
(`bot/push.py`) y para el informe; **fallo** para el aviso que caduca sin
llegar al canal o a los suscriptores. Si `avis_privat` no se pudiera cargar,
sale al menos `🌦️ #meteo`. Lo que el bot manda al público no cambia.

## Validación

- Pruebas: `tests/test_avis_privat.py` (el tipo va por la variable y se
  conserva en la cola; la cabecera), `tests/test_reparador.py` (fallo y
  resuelto), `tests/test_fonts_falla.py`, `tests/test_plugim.py` y
  `tests/test_revisor.py` (la cabecera nueva).
- `AVISAR_PROBAR=1 avisar-juanjo --de "Temps a Montflorit" --asunto meteo-local
  --tipo decide …` y `AVISAR_TIPO=resuelto`, sin enviar nada; el
  `avisar-juanjo` de la reserva, con un `curl` de prueba que solo enseña lo
  que mandaría.
