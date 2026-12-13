# 134. Un belén pequeño en las fiestas

13-12-2026 · Aceptado · 3.245.0

## Contexto

Juanjo pidió un detalle navideño para Navidad, Fin de Año y Reyes: «solo un
detalle no un gran despliegue». Después fijó el periodo, del día siguiente
(14 de diciembre) al día después de Reyes, y lo que va apareciendo: antes del
24, una estrella; la noche del 24, el nacimiento bajo la estrella; el 5 por la
tarde, los Reyes; con las felicitaciones propuestas.

## Decisión

- Del **14 de diciembre al 7 de enero**, cada año, en hora de Madrid
  (`comu.etapaNadal`), en la cabecera de todas las páginas, un dibujo que
  crece (`comu.dibuixNadal`):
  - hasta el 24 a las 20:00, el abeto y la estrella con la cola hacia
    oriente, de donde vienen los Reyes. La estrella sale el 14 pequeña y
    lejos, por ese lado, y se acerca un poco cada día hasta quedar sobre el
    portal la noche del 24 (idea del agente, que Juanjo aprobó: «me parece
    muy bien tu idea»). En los belenes de casa la estrella está desde el
    primer día; en el relato, guía hacia el portal: así cuenta las dos cosas;
  - desde el **24 a las 20:00** (la cena de Nochebuena), el portal con María,
    José y el niño en el pesebre, que se queda hasta el final;
  - el **31 y el 1**, además, fuegos artificiales y, entre ellos, el año que
    empieza en dorado (el 31, el siguiente; el 1, el mismo), como pidió
    Juanjo («no deberia aparecer 2027?»);
  - desde el **5 a las 17:00** (cuando empiezan las cabalgatas), los tres
    Reyes con sus regalos, cada uno con su altura, su manto y su corona.
- Las horas las propuso el agente y Juanjo las aceptó al aprobarlo.
- **Felicitación**: «Bones festes!» / «¡Felices fiestas!»; el 25, «Bon
  Nadal!»; el 31 y el 1, «Bon any nou!»; el 6, «Bon dia de Reis!». En el
  ordenador, en la portada, delante de la frase de debajo del título; en las
  demás páginas, para los lectores de pantalla y al pasar el ratón.
- **En el ordenador**, el dibujo va entre el título y los botones y se encoge
  si no cabe. **En el móvil** la cabecera no tiene sitio («Montflorit» y los
  botones ocupan todo el ancho), así que va en una franja debajo, más pequeño
  y con la felicitación escrita al lado: unos 45 píxeles más de cabecera esas
  semanas.
- Las figuras, del color del texto (oscuras en el tema claro, blancas en el
  oscuro); la estrella, las coronas y los regalos, dorados. La página lo mira
  cada minuto, así que cambia aunque esté abierta.

## Alternativas descartadas

- **Nieve que cae, guirnaldas o cambiar el dibujo de «Ara»**: en una web del
  tiempo, unos copos se pueden leer como una previsión de nieve, y el dibujo
  de «Ara» tiene que decir siempre el cielo de verdad.
- **Solo los tres días señalados**: Juanjo prefirió todo el periodo.
- **Iconos sueltos (abeto, corona)**: a 20 píxeles no se distinguiría el
  nacimiento de los Reyes.
- **Tocar el dibujo para ver la felicitación en el móvil**: sobra, porque allí
  se lee escrita.

## Consecuencias

- Cada año igual, sin tocar nada. Para cambiar fechas u horas, `etapaNadal` y
  su prueba (`test_web.test_el_pessebre_de_les_festes`).
- El widget de Android no cambia: no lleva la cabecera.

## Validación

Capturas de los seis momentos y del recorrido de la estrella (14, 17, 20, 23
y 24) con el reloj fijado (Playwright, `clock`), en
claro y en oscuro, en ordenador y en móvil de 360 px; todas las páginas en
Chromium, Firefox y WebKit, en móvil, tableta y ordenador, sin errores ni
desbordamiento, y axe-core sin incidencias en la cabecera.
