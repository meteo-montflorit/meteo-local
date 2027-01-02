# 135. Contestar al revisor desde la agenda de Juanjo

Fecha: 2027-01-02 · Estado: aceptado

## Contexto

El revisor (ADR 0101) propone a veces un texto que no aplica sin permiso: manda
un mensaje de Telegram con «Aplicar» y «Dejar», que caduca a los dos días.
Juanjo dijo que entre tantos mensajes se le pasa alguno, y su agenda tiene
desde hoy una sección, «Para ti», con todo lo que espera algo de él.

## Decisión

- La agenda lee `revisor.json` y enseña las propuestas sin contestar. Para eso
  cada pregunta guarda también dónde está el problema, qué pasa, por qué y el
  texto de antes y el propuesto, que hasta ahora solo iban en el mensaje.
- La respuesta llega con `python3 revisor.py respon N aplica|deixa|desfes`.
  Hace lo mismo que el botón de Telegram (comparten `aplica_resposta`), pide
  publicar y quita los botones del mensaje. Una pregunta ya contestada o
  caducada, o una respuesta que no le corresponde, da error.
- El mensaje de Telegram sigue saliendo, y se puede contestar en cualquiera de
  los dos sitios: lo contestado en uno desaparece del otro.
- Las preguntas que hay que contestar al momento (niebla, pluviómetro, riera)
  siguen solo en Telegram: dejan de tener sentido a los pocos minutos.

## Validación

`tests/test_revisor.py` comprueba que una propuesta se aplica una sola vez, que
no admite una respuesta que no es la suya y que el mensaje se queda sin botones.
