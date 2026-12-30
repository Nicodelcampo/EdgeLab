# Tres controles de base: motivos, datos y noticias

Estado: EXPLORACION

Escrito antes de medir. Pedido de Nico del 2026-12-30.

1. **Motivos** (`motivos.py`): ¿qué rasgo observable del motivo, medido en la mitad de los años, anticipa la ganancia neta en la otra mitad? Tres rasgos que un motivo verdadero debería dejar: la señal gana más que el mismo horario sin señal; el día con señal el mercado se mueve más (hay alguien operando); gana en todos los mercados que nombra. Se comparan con mirar sólo lo ganado. Una fila por señal, las dos direcciones (pares a impares y al revés), azar por permutación. Ya se sabe que el texto del motivo, la dosis y las horas vecinas no anticipan (F-TRIAGE-SENALES-TEXTO-NO-SUMAN, F-REGLA-GENERICA-CONSERVA-5): no se repiten.
2. **Competencia** (mismo script): ¿cuántas ideas buenas descarta? Las 24 nuevas de `tanda_acuerdos_20261230` ya mostraron orden −0,02.
3. **Noticias** (`noticias_libro.py`): sin ganancias. Spread y deslizamiento de una orden a mercado con medio segundo de demora, de 10 minutos antes a 30 después de los datos de 08:30, 10:00 y 14:00, contra el mismo minuto de los días sin dato. ES y NQ con ticks; los demás con la última punta de cada minuto. Sesiones de DESC 2025-07 a 2026-09. Decide cuántos minutos pagan más costo y cuánto.
4. **Datos** (`python -m edgelab datos --revisar`): velas, reloj y cambio de contrato de los 16 futuros. Lo nuevo es buscar cambios de contrato **escondidos dentro de la sesión**: en las semanas de cambio, saltos de un minuto que caen siempre a la misma hora.
