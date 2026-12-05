# C2VZ_GLOBEX: la señal C2_VZ dentro de la sesión CME (18:00 → 09:30 ET), en meses REP de A5 (pre-registro, 2026-11-30)

Estado: PRE-REGISTRO — EF3 (réplica en meses no usados para esta pregunta). Familia `C2VZ_INTRADIA` (padre `CARRIL2`). **Pruebas:** 1.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Módulo: `tools/c2vz_globex_20261130.py`.

Cambio respecto a falla previa: F-C2VZ-VENTAJA-NOCTURNA mostró que la ventaja de C2_VZ es nocturna y que la versión de sesión regular no
sirve. Esta regla opera justamente el tramo nocturno, pero dentro de una misma sesión CME: no cruza el plano diario de las props (16:45 ET).

Antecedentes:
- `c2vz_intradia_20261130/RESULTADO.md`: en DESC la noche da +0,067 ATR por día comprado (t 3,72).
- La idea de esta regla sale de mirar esos meses DESC. Por eso se prueba **sólo en los REP**.
- **Contaminación declarada:** los meses REP ya entraron en curvas descriptivas de C2_VZ swing (matriz de la cartera NT8), pero nunca en
  una descomposición día/noche ni en esta regla.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K27: potencia abajo;
- K34: costos canónicos;
- K40: stop al nivel;
- K58: hora de Nueva York;
- holdout A5 y TERMINAL sin leer.

Potencia previa: ≈ 160 días con señal en REP por índice, ≈ 600 sumando los 4.
- El efecto esperado sale de P2: +0,067 ATR por noche, que con stop 0,5 × ATR equivale a ≈ +0,13 R bruto, menos la fricción.
- Con +0,08 R neto y desvío 1, la potencia es ≈ 0,8 con n 600. Con la mitad, ≈ 0,35.

Diagnóstico de mecanismo: sin grilla. Una regla con parámetros fijados acá, los mismos que P1 salvo el horario. Episodios: R por mes y por
año.

## Regla
- Señal C2_VZ al cierre CBOE del día d.
- Compra al cierre de la vela 18:00 ET de la sesión CME que abre después (el domingo si d es viernes).
- Stop 0,5 × ATR20 de rangos regulares.
- Salida al cierre de la vela 09:30 ET siguiente.
- 4 índices juntos (NQ, ES, YM, RTY), R neto con costos canónicos, error estándar agrupado por día.
- Sólo operaciones cuya salida cae en un mes REP.

## Cómo se lee
- **A_FAVOR:** p ≤ 0,05 (una cola). Pasa a candidata para prop con plano diario y va a forward.
- **NO_CONCLUYENTE:** media > 0 con p > 0,05, con IC y efecto mínimo detectable.
- **EN_CONTRA:** media ≤ 0.

## Justificación económica
La prima nocturna de las acciones (Lou, Polk y Skouras 2019) se concentra cuando cae la volatilidad implícita: los fondos con control de
volatilidad y los vendedores de opciones agregan exposición. El tramo 18:00→09:30 es casi toda la noche, salvo 16:00–18:00, que incluye la
pausa diaria.

## Cómo podría refutarse
Media ≤ 0 en REP, o que el tramo 16:00–18:00 que queda afuera fuera el que tenía la ganancia.
