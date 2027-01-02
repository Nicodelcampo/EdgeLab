# Tres reglas con motivo para Russell, Dow y S&P: ninguna gana (2026-12-30)

Estado: EXPLORACION, sólo DESC; REP y HOLDOUT no se leyeron. Motivos y criterio escritos antes de medir en [IDEAS.md](IDEAS.md). El plan estaba guardado en git antes de medir, pero la subida terminó mientras corría la medición; desde ahora `tanda.exigir_subido` lo impide.
Frecuencia: 4 a 6 días por mes cada una.
Lectura en dos preguntas: Pregunta 1, ninguna gana neto; ya en bruto dan cero o menos. Pregunta 2, ningún motivo se ve en los precios: dos dan peor que su control y la tercera, igual.

**Cuánto se miró:** 3 reglas, 5 pruebas declaradas. Los cortes por mercado y lado son descripción.

| Regla | Ops | Bruto (rangos) | Costo | Neto | t neto | Control, bruto | p corriendo los avisos |
|---|---:|---:|---:|---:|---:|---:|---:|
| LIDER | 1.026 | −0,032 | 0,033 | −0,065 | −3,8 | −0,004 | 0,98 |
| LIDER con contexto | 417 | −0,048 | 0,035 | −0,082 | −3,7 | +0,005 | |
| ROTACION | 511 | +0,001 | 0,028 | −0,028 | −1,4 | −0,001 | 0,46 |
| ROTACION con contexto | 220 | +0,016 | 0,027 | −0,012 | −0,4 | +0,006 | |
| RECOMPRAS | 1.179 | −0,010 | 0,042 | −0,052 | −2,6 | +0,006 | 0,80 |

En la cuenta ninguna suma: al lado de ORB_NQ restan de 18 a 133 USD.

## Lo que se aprendió
- **El índice atrasado no se pone al día.** Si bonos, petróleo y euro piden un movimiento y el índice no lo hizo a las 10:30, el resto del día va un poco en contra. Operarlo al revés daría +0,032 en bruto, justo lo que cuesta: tampoco sirve.
- **Las recompras no se notan en la tarde de una caída.** Comprar con ventana abierta da −0,009 en bruto y vender con ventana cerrada, −0,012. El S&P y el Dow no se distinguen del Russell.
- **La rotación no sigue ni vuelve.** El Russell suelto da +0,018 neto (t 0,6), y −0,040 sin sus diez mejores días.
- **El costo pesa distinto.** Operar un día cuesta 0,017 rangos en el Russell, 0,037 en el Dow y 0,047 en el S&P: a igual ventaja, el Russell pide menos de la mitad.

**Qué sigue:** no hacer variantes de estas tres. Mirar a las 10:30 y seguir o comprar hasta el cierre en estos índices ya se probó con motivos de otros mercados, de fechas, de posiciones y ahora de recompras y rotación, sin ventaja nueva.
