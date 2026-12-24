# COT por clase de operador, dentro de la sesión (2026-12-21)

Estado: EXPLORACION (sólo DESC; nada confirmado). Medido con `python -m edgelab explorar cot_clases_sesion_20261221`; tabla en `TABLA.md`.

- **Qué se miró:** 18 variantes (3 grupos de 5 futuros × especuladores, especuladores con cambio mayor a 1 desvío, y comerciales o gestores × sesión CME entera o desde las 09:30). Todas van contra el cambio semanal de la posición neta y salen planas cada día. Los informes atrasados por cierres del gobierno quedan afuera.
- **Para intradía, no.** La dirección es la que predice la teoría sólo en especuladores (bruto de +0,012 a +0,042 R por día en la sesión entera; placebo 0,04 a 0,05 en materias primas e índices), pero el costo diario es 0,03 a 0,09 R. La mejor, índices con cambio grande, deja +0,009 R netos, Sharpe 0,13, p 0,35.
- **Comerciales y gestores no agregan nada:** ir contra ellos da un bruto de −0,010 a +0,009 R.
- **Qué queda:** el efecto se paga una vez por semana, no una vez por día. Como swing semanal de un solo costo ya está en seguimiento (`F-COT-LIQUIDEZ-SEMANAL`); esta corrida no lo mide y no justifica otra versión intradía.
