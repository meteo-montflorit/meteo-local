# 133. La temperatura al amanecer

12-12-2026 · Aceptado · 3.244.0

## Qué se observó

En 260 de 354 días con lecturas de la estación entre el 08-10-2025 y el
05-10-2026, la temperatura al salir el sol era inferior a la de dos horas
antes (lecturas a la media hora más cercana). Bajó en promedio 0,49 °C,
frente a 0,61 °C en las dos horas anteriores. Es frecuente que continúe el
enfriamiento. No hay evidencia de un acelerón diario. Los términos de hora
y estación del año del ADR 0017 dejan un error cálido cerca del amanecer.

## Decisión

Se conserva el ajuste del archivo con estación. Sobre su error restante se
ajusta un término suave centrado en la salida del sol de cada fecha en UTC
(Astronomy Engine, ya incluido para la Luna). Se eligió una anchura de 1,5 h
por la ventana de una a dos horas investigada. La intensidad se estima con
los datos, independientemente de la bajada media observada. La fórmula está
en [Estadística](../estadistica.md#3-la-temperatura-regresión-lineal).

Se aplica antes de promediar los extremos del tramo (ADR 0036), también al
comparar el candidato diario con el archivo. El modelo sin estación y el
candidato local mantienen sus ajustes. Una copia diaria del archivo de una
versión anterior se sustituye al leerla. Si gana el candidato local, se usa
tal cual. No se toca la observación ni se corrige dos veces la mínima.

## Comprobación

Con los datos locales de calibración, `calibracio/estacio_casa.py` reproduce
el ajuste (43 099 casos, hasta el 06-10-2026). Cada partición de la validación
semanal ajusta también el término nuevo solo con sus semanas de entrenamiento.

Prueba temporal con el registro del 08-10 al 11-12-2026, 65 días. En
`aprenentatge.mostres()` se seleccionan las horas finales UTC con temperatura
observada y vector completo. Se compara `temperatura` con y sin el último
rasgo y su peso, contra la misma lectura en punto. Se remuestrean los días
de las observaciones con `remostreig.seguretat` (ADR 0105).

| Muestra | Casos | Error absoluto medio antes → después | Remuestreos favorables |
|---|---:|---:|---:|
| Todas las horas | 35 532 | 0,961 → 0,947 °C | 98,0 % |
| Desde dos horas antes hasta dos después de salir el sol | 5 920 | 1,099 → 1,024 °C | 98,7 % |

En esa franja el sesgo baja de +0,47 a +0,09 °C. En el conjunto de horas
pasa de −0,05 a −0,13 °C. La mejora se refiere al error absoluto. Por
separado, a cinco horas o menos de antelación, la mejora en la franja
solo gana el 88,9 % de los remuestreos. Falta comprobar otras estaciones
del año con nuevas previsiones reales.

Como contraste, se tomó la primera previsión registrada entre las 21 y
las 22 h locales del día anterior. En las cinco horas desde tres antes
hasta dos después de la salida del sol redondeada a la hora, 49 de 64
mínimas de cinco minutos quedaron por debajo del mínimo de los tramos
previstos. Al descontar a cada tramo publicado la media de las dos
correcciones y redondear a décimas, el error absoluto medio estimado pasa
de 1,14 a 0,96 °C. Es una reconstrucción sobre cifras ya redondeadas.
La mínima de esta franja puede diferir de la del día completo.
