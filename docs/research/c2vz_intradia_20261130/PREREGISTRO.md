# C2VZ_INTRADIA: ¿la ventaja de C2_VZ se cobra de día o de noche? y su versión intradía en 4 índices (pre-registro, 2026-11-30)

Estado: PRE-REGISTRO — EF2 exploratorio, sólo meses DESC de A5 (2011–2026-09, M1 de NT8 cortado antes de 2026-10-01). Familia nueva
`C2VZ_INTRADIA` (padre `CARRIL2`). **Pruebas:** 2, familia BH q 0,10.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-11-30): «convertir a c2vz en intradía sin perder ventaja, u obtener una estrategia que se base en su lógica pero
  que sea intradía».
- Módulo: `tools/c2vz_intradia_20261130.py`.

Cambio respecto a falla previa: F-C2-VBB-DBO-P80 y F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES son otras reglas de Carril 2 (VBB, DBO, P80, o
transferencia a FX, materias primas y Tesoros). Acá la señal es C2_VZ sin cambios, en índices de acciones, y lo nuevo es la ejecución:
sólo la sesión regular, sin llevar posición de noche.

Antecedentes:
- `python tools/antecedentes.py "C2VZ compresion de volatilidad implicita version intradia sesion regular overnight" --familia CARRIL2`:
  sin una versión intradía previa.
- C2_VZ swing: correlación −0,45 mensual con T+R+Z; Sharpe 0,82 en NQ desde 2021-09 (`F-C2VZ-ESTABILIZA-CARTERA-INTRADIA`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K27: potencia declarada abajo;
- K34: costos canónicos de `edgelab/costos.py`;
- K40: stop al nivel;
- K58: hora de Nueva York;
- holdout A5 y TERMINAL sin leer.

Potencia previa: señal encendida (sin retornos) en 455 días DESC de NQ y ≈ 1.900 sumando los 4 índices. Con un efecto supuesto de
+0,05 R y desvío 1, potencia 0,28 en NQ sola y ≈ 0,7 con los 4 índices (hacen falta 2.474 para 0,8).
- P1 es exploratoria: un nulo no la mata.
- P2 tiene más potencia: mide retornos diarios sobre todos los días comprados.

Diagnóstico de mecanismo: sin grilla. Una regla con parámetros fijados acá, antes de mirar: stop 0,5 × ATR20 de rangos regulares, entrada
09:31 y salida 15:55 ET. Episodios: R por mes y por año, y peor mes.

## Pruebas
- **P1 (intradía), 4 índices juntos.**
  - Señal: la de C2_VZ al cierre CBOE del día d.
  - Operación el día hábil d+1: compra 09:31 ET, stop 0,5 × ATR20 (rangos 09:30–16:00 de los 20 días previos), salida 15:55.
  - Costos canónicos de cada índice. R neto por operación; error estándar agrupado por día.
  - Lee: media > 0, una cola.
  - Descriptivo: bruto, por índice, el control «la misma operación todos los días DESC» y el contraste señal − control.
- **P2 (descomposición).**
  - Días en que la regla swing de C2_VZ está comprada (entra al cierre de la señal y sale cuando se apaga o a las 10 sesiones).
  - Retorno de la sesión regular (09:31→16:00) contra el de la noche (16:00→09:31), en ATR20.
  - Se excluye la noche del lunes después del 2.º viernes de mar/jun/sep/dic (salto de contrato del M1 sin ajustar).
  - Lee: media de la sesión regular > 0, una cola. Descriptivo: la noche y la parte regular sobre el total.

## Cómo se lee
- **P1 pasa BH** → candidata intradía: va a la réplica (REP de A5) con la regla congelada.
- **P1 no pasa y P2 muestra que la ganancia es de noche** → C2_VZ no se convierte en intradía sin perder su ventaja. Se opera swing en una
  cuenta que permita mantener de noche, o no se opera.
- **P2 pasa y P1 no** → la ventaja diurna existe pero la ejecución de un día con stop corto no la captura. Se documenta qué falta (por
  ejemplo, el costo frente al recorrido) y no se ajusta mirando.

## Justificación económica
Cuando la volatilidad implícita cae fuerte, los que venden volatilidad y los fondos con control de volatilidad compran exposición (más
apalancamiento con menos vol): un flujo comprador que dura días. Ese flujo puede ejecutarse durante la sesión regular (reequilibrio de
fondos, cobertura de los creadores de mercado de opciones) o concentrarse en la apertura de la noche. La prima de la noche en acciones está
documentada (Lou, Polk y Skouras 2019: el retorno de las acciones viene sobre todo de noche).

## Cómo podría refutarse
- P2 con la sesión regular ≤ 0 y la noche positiva: la ventaja es nocturna.
- P1 con media ≤ 0, o igual al control (el filtro no aporta sobre comprar todos los días).
