# Mapa de estado de EdgeLab: lo que cambió el 11 de diciembre (PR 205 a 215)

Estado: VIGENTE (corte 2026-12-12 00:20 UTC). Fuente en el repo de la sección 0 del Doc «EdgeLab: estado unificado, sanitización y gobernabilidad (11-dic-2026)». El resto del Doc es la auditoría de la mañana del 11-dic y no se reescribió.

Ningún edge nuevo pasó. Cinco ideas se descartaron, tres pasan al forward y por primera vez se midió cuánto detecta la cadena de confirmación: 16 % de las señales reales de 0,10 R por operación. Nada está mergeado: los 11 PR están en borrador hacia `foundation/f0b-compatibility-probe`, con el orden escrito en `docs/research/ORDEN_MERGE_20261211.md` (209, 206, 210, 212, 207, 211, 205; el 213 va después del 210 y el 215 después del 209). Las secciones 1 a 9 del Doc son la auditoría de la mañana del 11-dic.

## Edges e ideas

| Idea | Estado ahora | Dato que decide | PR |
|---|---|---|---|
| Pre-FOMC en 8 futuros | Forward sin réplica | +6,0 pb por fecha (t 1,59), N efectivo 5,03, no concluyente | 205 |
| Reversión corta en índices (SPY+QQQ, Connors) | Entra al forward como hipótesis aparte | Pre-registro contado antes del primer forward | 207 |
| COT liquidez, materias primas | Forward con prioridad baja desde 2027-01 | +0,10 desvíos por mes (t 0,48), sin potencia | 211 |
| GEX, día de tendencia | Vuelve a pista viva | Pasó LORD (p 0,0102); el descarte era por potencia | 215 |
| Donchian oro, IBS-NQ | Vivos sin potencia | Próximo paso: forward, sin transferir a otros futuros | 215 |
| Anuncios macro | Pre-registrado, sin correr | Pasa las puertas de costo y potencia | 211 |
| Tesoros fin de mes en otras clases | Descartado | −13,1 pb por fecha (t −2,02) | 205 |
| Subastas del Tesoro | No repetir | Lo que paga es el fin de mes, ya en forward | 205, 211 |
| COT liquidez, financieros | Descartado | +0,06 desvíos por mes (t 0,39), sin prior | 211 |
| Volumen anormal y reversión | Descartado con potencia | El costo supera al bruto 1,7 a 6 veces en tasas | 211 |
| Rotación ES/oro sin ajuste de roll | Fuera del pozo 2027 del motor | K68/K70; no cambia la cartera 2026 | 207 |
| Cuatro filtros (contexto HFT, apertura 20 s, filtros de contexto, motor de estados de dos días) | Pasan de refutados a «se miró sin potencia» | MDE entre 0,11 y 0,47 R, encima de lo que la cadena detecta | 215 |
| Transferencia entre clases | 0 de 7 | El conteo incluye pruebas sin potencia | 205, 215 |

## Herramientas

| Herramienta | Qué cambió | PR |
|---|---|---|
| Banco de señales plantadas | Primera medida de la cadena estándar: detecta 16 % a 0,10 R; sin la puerta MDE80, 38 % con hasta 6,1 % de falsos | 210 |
| Evaluador | Control de Nullius y control contra cero por días: no se adoptan (suben los falsos); sigue E0 | 213 |
| Metamodelo sin fricción | No se adopta; se sigue ordenando por t | 212 |
| Mini-Builder y SQX en el banco | Corriendo en Kaggle | 212 |
| Evaluador de canasta (pooling parcial) | Pre-registrado, sin resultado | 213 |
| Asignador de presupuesto | CORRER, SUBIR_N, BAJA_PRIOR o COSTO_ALTO antes de gastar la réplica; puertas rápidas de costo, potencia y prior | 211 |
| Mapa de potencia por clase | N efectivo: índices de EE. UU. 1,28, tasas 1,07; la frecuencia y otra clase son las palancas | 211 |
| Generador por transferencia | Arma y mide hipótesis mecanismo × futuro; la canasta suma un mercado sólo si sube el N efectivo | 205 |
| Forward diario sellado y e-proceso | ETF, FX y tasas diarios en el espejo sellado; 8 patas calibradas en Kaggle (v3); motor V3-C 2027 con un comando el 1-ene. Sharpe 1 tarda unos 6,8 años en cruzar el umbral del e-proceso | 207 |
| EdgeLabCartera en NT8 | Recupera fills sin aviso; 0 descuadres en el arnés con los modos OCO 0 a 5 | 208 |
| Integridad y documentos | Grafo de errores K por hash, índices por script con chequeo en CI, ESTADO_VIVO y CANASTAS_VIGENTES sin las carteras v2, v3 y B, doctrina en borrador, FACTORES y registro global que se unen entre ramas | 209 |
| Datos crudos nuevos | Notebooks de M1 para índices de Francia, Hong Kong y Australia y cruces del yen, sólo DESC y REP, corriendo | 214 |
| Archivo de ramas | Registro de 109 ramas con su etiqueta verificada; no se borró ninguna (el remoto respondió 403) | 206 |

## Lo que avanzó de la sanitización (sección 5 del Doc)

- Carteras refutadas listadas como vigentes: resuelto en 209.
- Reglas de holdout y hash viejo en AGENTS: AGENTS y CURRENT citan A5, A6, LECTURA-A1 y el hash vigente (209). La enmienda de la North Star sigue sin hacer.
- Correcciones K a medio propagar: K69 y K71 con avisos (209); conclusiones sin sostén marcadas (215). K68 y K70 tienen candidatas por cita sin decidir.
- Entrada múltiple: ESTADO_VIVO se genera por script (209); los puntos de entrada viejos no se archivaron.

## Qué queda para Nico

1. Revisar y mergear los 11 PR en el orden escrito. FACTORES y el registro global se unen con el resolver del 209 en un merge local, porque GitHub no corre ese driver.
2. La puerta MDE80 en la réplica cambia la semántica de validación, que la regla del repo le reserva. La ronda 2 confirma con E0 sin la puerta (211, 213).
3. Forward: subir una vez el caché de desarrollo a Kaggle y dejar el notebook semanal con sus secretos (207).
4. Convertir en datasets privados las salidas de los notebooks del 214 con «New Dataset».
5. Demo de EdgeLabCartera en NT8 y sondeo de Dukascopy (208): los dos necesitan la PC.
6. Borrar las 109 ramas archivadas (206): necesita su sí y la sesión local.
7. Enmienda de multiplicidad global (211) y decisión 1 de la doctrina (209): borradores sin firmar.
