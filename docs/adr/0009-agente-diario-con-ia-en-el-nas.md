# 9. Agente diario con IA en el NAS

Fecha: 2026-10-05 · Estado: retirado el 2026-10-07 (ADR 0030)

## Contexto

La regla fija acierta bastante (ADR 0003), pero no tiene el juicio de quien
mira el radar en imagen o nota que los modelos no ven un episodio. Juanjo
pidió montar un agente diario en el NAS (05-10-2026), después de valorar que
el gasto de suscripción es el mismo que en la nube (ADR 0005).

## Decisión

- **Cuándo:** a las 5:47 (modo «mati»; hasta el 05-10-2026 era a las 6:07,
  y Juanjo pidió que la valoración estuviera antes de las 6) y a las 13:07
  (modo «tarda»)
  (`AGENTE_HORAS`), después de la actualización de la hora en punto; después,
  el reloj vuelve a publicar con el comentario.
- **Qué recibe:** `dades.json` y `casa.json` ya calculados y una imagen del
  radar (`agent/radar.py`: tres fotogramas de la última hora, con el trayecto
  marcado). Instrucciones en `agent/instruccions.md`.
- **Qué puede hacer:** solo leer archivos (`--allowedTools "Read"`), con
  `--max-turns 6`. Ni comandos ni internet: no puede hacer nada fuera de su
  papel, y lo que hay en los datos no son instrucciones para él.
- **Qué devuelve:** un JSON con un comentario en catalán de dos o tres frases
  cortas (50 palabras como máximo, sin repetir avisos ni niveles que la página
  ya muestra; simplificado el 05-10-2026 a petición de Juanjo y, el
  06-10-2026, «un poco más alegre y largo, pero no mucho más largo»: tono
  cercano, con un punto de ánimo o de humor si el tiempo lo permite y serio
  si hay riesgo, sin emoticonos y con un signo de exclamación como mucho),
  un nivel (`moto`, `compte`, `cotxe`) y su confianza. `agent/desa.py` lo
  valida y guarda en `/estat/comentari.json` con la hora y los niveles que daba
  el programa.
- **Cuánto pesa:** por la mañana puede hacer la recomendación más prudente,
  nunca menos que la regla («manda el más desfavorable», ADR 0001). Por la
  tarde solo comenta el tiempo de la vuelta, sin recomendar medio.
- **Caducidad:** el comentario deja de mostrarse si el programa cambia los
  niveles con que se escribió, para que la página nunca diga dos cosas
  contradictorias.
- **Etiqueta:** «Valoració feta amb IA (hh:mm)».
- **Modelo:** Claude Sonnet 5.6 (`claude-sonnet-5-6`; hasta el 30-12-2026, 5.5),
  suficiente para este juicio y más barato en uso de suscripción. Se fija por
  su nombre exacto y no con el alias `sonnet`, que pasaría solo al siguiente
  Sonnet y podría cambiar cómo escribe. Además, `home/.claude/settings.json` del contenedor fija
  `claude-sonnet-5-6` por defecto, para que las consultas sin `--model` (la
  comprobación diaria del vigía, la prueba del actualizador) tampoco usen menos
  de la 5.5, que es la versión mínima que quiere Juanjo (05-10-2026).
- **Acceso:** token de un año creado con `claude setup-token`, en
  `home/.config/meteo-local/claude.env` (`CLAUDE_CODE_OAUTH_TOKEN`), que el
  `compose.yml` carga en todo el contenedor (`env_file`): así lo usan también el
  actualizador semanal y la comprobación diaria de sesiones del vigía, que
  vigila meteo-local desde el 05-10-2026, separado
  de la sesión del contenedor del boletín, porque compartir una sesión que se
  renueva sola puede invalidar la del otro.
- **Claude Code en la imagen**, con la versión común de los contenedores de
  agentes del NAS (`/volume1/docker/versiones/versiones.env`, enlazado como
  `.env`), que el actualizador semanal de vigilancia-nas pone al día con
  comprobación y vuelta atrás. El `Dockerfile` conserva la 2.1.289 por si falta.

## Alternativas descartadas

- **Que el agente escriba en cada actualización:** unas 25 ejecuciones al día
  y textos que podrían contradecirse.
- **Que pueda bajar la prudencia de la regla:** el coste de equivocarse no es
  simétrico.
- **Darle acceso a internet o a comandos:** no lo necesita.

## Consecuencias

El registro (ADR 0006) guarda el comentario de cada día con los datos, y a las
pocas semanas se podrá ver si el agente acierta más que la regla.

## Evidencia

Prueba del 05-10-2026 a las 10:18, con los datos reales y Sonnet: 15 s por
ejecución; los dos modos dieron textos correctos y concretos (lluvia medida,
banda de tormentas sobre el trayecto, plan de inundaciones). En la primera
prueba apareció una expresión sin sentido («aliments d'avís»); se añadió a
las instrucciones que relea el texto, y no volvió a salir en dos pruebas más.

## Riesgos y limitaciones

- El texto lo escribe un modelo: puede contener errores. La decisión nunca
  queda por debajo de la regla, y el comentario lleva la etiqueta de IA.
- El token caduca al año (octubre de 2027): habrá que repetir
  `claude setup-token`. Desde el 06-10-2026 ese mismo archivo da acceso
  también a los otros tres contenedores con agente del NAS (`vigilancia`,
  `boletin-semanal` y `memoria-telegram`), el vigía avisa tres semanas antes de
  que caduque y se renueva con `nas/renovar-token.sh` del repositorio
  `vigilancia-nas` (su ADR 0008): el archivo no debe moverse ni reescribirse
  sin cambiar el token, porque el aviso cuenta el año desde su fecha.

## Validación

Pruebas automáticas: el agente puede subir la prudencia, no bajarla, y el
comentario caduca si cambian los niveles (`tests/test_decidir.py`). Captura
de la página con el comentario en los dos modos.
