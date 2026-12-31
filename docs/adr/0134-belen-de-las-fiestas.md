# 134. Un belén pequeño en las fiestas

13-12-2026 · Aceptado · 3.245.0 · Revisado el 14-12-2026 (3.246.0), el 24-12-2026 (3.248.0 y 3.248.1)
y el 31-12-2026 (3.250.0)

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
  - desde el **primer día**, el abeto y el portal con el buey y la mula
    echados al fondo y el pesebre con paja, vacío, como en los belenes de
    casa, donde el niño se pone en Nochebuena. Al principio solo estaban el
    abeto y la estrella, y Juanjo vio la cabecera «desangelada hasta que no
    aparezca el belén» (14-12-2026); el portal desde el 14 fue la propuesta
    del agente, que aprobó. El buey y la mula van más tenues que las demás
    figuras, porque son del mismo color y, si no, se confundirían con María y
    José cuando llegan;
  - hasta el 24 a las 17:00, la estrella con la cola hacia
    oriente, de donde vienen los Reyes. La estrella sale el 14 pequeña y
    lejos, por ese lado, y se acerca un poco cada día hasta quedar sobre el
    portal la noche del 24 (idea del agente, que Juanjo aprobó: «me parece
    muy bien tu idea»). En los belenes de casa la estrella está desde el
    primer día; en el relato, guía hacia el portal: así cuenta las dos cosas;
  - desde el **24 a las 17:00**, María, José y el niño en el pesebre, que se
    quedan hasta el final. Era a las 20:00, por la cena de Nochebuena, hasta
    que Juanjo pidió esa misma tarde verlos «desde ahora»; que siga a las
    17:00 los demás años, como los Reyes, lo puso el agente;
  - el **24 y el 25**, enteros, nieva (Juanjo, 24-12-2026: «puedes poner nieve
    que cae hasta que acabe mañana?»). Que se repita cada año esos dos días lo
    puso el agente. La nieve cae solo dentro del dibujo, y no dentro del
    portal; los copos son blancos en el tema oscuro y azules en el claro,
    donde los blancos no se verían;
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
- **Que no esté quieto** (Juanjo, 14-12-2026: «la estrella podria ser
  titilante y los fuegos de año nuevo. no digo que sea una pelicula sino
  solamente que no se vea estatico»): la estrella titila (se encoge y se
  apaga un poco cada 2,2 segundos, con su halo) y los tres cohetes suben desde
  el suelo con su rastro y estallan arriba en chispas que se abren y caen un
  poco, por turnos, cada 3,9 segundos. Hasta la 3.249.1 eran dos estallidos
  fijos en el cielo, y a Juanjo le parecieron estrellas (31-12-2026: «se podria
  hacer que salgan de abajo y exploten luego?»). Uno sale entre el abeto y el
  portal y dos a la derecha, donde esos días aún no están los Reyes; el número
  y el sitio los puso el agente. El 24 y el 25, además, cae la nieve. Lo demás, quieto. Con «reducir el movimiento»
  en el sistema (`prefers-reduced-motion`), nada se mueve.
- Las figuras, del color del texto (oscuras en el tema claro, blancas en el
  oscuro); la estrella, las coronas y los regalos, dorados. La página lo mira
  cada minuto, así que cambia aunque esté abierta.

## Alternativas descartadas

- **Nieve que cae por toda la página, guirnaldas o cambiar el dibujo de «Ara»**: en una web del
  tiempo, unos copos se pueden leer como una previsión de nieve, y el dibujo
  de «Ara» tiene que decir siempre el cielo de verdad.
- **Que los Reyes se acerquen día a día desde Navidad**, como se hace en
  muchas casas: cambiaba lo ya decidido, que lleguen el 5 por la tarde.
- **El caganer**: a ese tamaño no se distinguiría.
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

3.250.0: dieciséis instantes del ciclo de los cohetes, en claro y en oscuro, en
Chromium, Firefox y WebKit, y la portada en móvil, tableta y ordenador.

3.248.1: captura del 24 a las 17:15, en claro y en oscuro, en ordenador y
móvil.

3.248.0: capturas del 24 y el 25, en claro y en oscuro, en ordenador, tableta
y móvil, en Chromium, Firefox y WebKit, y del dibujo ampliado en varios
momentos de la caída.

3.246.0: capturas del 14, el 20, la noche del 24, el 31 y el 6, en claro y
en oscuro, en ordenador y en móvil de 360 px, y del dibujo ampliado; el
movimiento, con capturas cada medio segundo. Todas las páginas en Chromium,
Firefox y WebKit, en móvil, tableta y ordenador.

3.245.0: capturas de los seis momentos y del recorrido de la estrella (14, 17, 20, 23
y 24) con el reloj fijado (Playwright, `clock`), en
claro y en oscuro, en ordenador y en móvil de 360 px; todas las páginas en
Chromium, Firefox y WebKit, en móvil, tableta y ordenador, sin errores ni
desbordamiento, y axe-core sin incidencias en la cabecera.
