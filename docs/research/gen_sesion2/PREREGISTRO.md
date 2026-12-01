# GEN-SESION2: 9 mecanismos de sesión (tenencia larga, aptos para prop) en NQ, ES, YM y RTY — exploración DESC (pre-registro, 2026-12-01)

Estado: PRE-REGISTRO — se commitea antes de calcular cualquier desenlace con signo. Generado por `tools/generador_viable.py ... --exploratorio`
(compuertas v2) y completado.
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `GEN_SESION2`. **Módulo:** `edgelab/research/gen/sesion2.py`, instrumento-agnóstico, una prueba por mecanismo agrupada en
  los 4 índices. **Etapa:** EF3 (DESC exploratorio).
- **Pedido de Nico (2026-12-01):** revisar si el rango acotado de ORO-A5 venía de cómo se generó, corregir el motor y relanzar.

Cambio respecto a falla previa:
- **G2 de la v1 contaminaba el punto de partida.** Exigía |movimiento| ≥ 3 × fricción, así que la regla necesitaba acertar un tercio del
  movimiento típico sólo para cubrir el costo. Medianas de ese ratio: ORO-A5 5,6; gen_indices1 v1 7,4.
- **v2:** ventaja requerida = fricción / E|movimiento| ≤ 0,07 (ventaja máxima creíble por operación).
- **Tenencias largas dentro de la sesión CME:** desde las 18:00 o las 09:31 NY hasta las 16:40 NY. Son aptas para prop firm.
- **G4 agrupado:** MDE con el N efectivo, que descuenta la correlación de mercado entre índices (ρ̄ 0,87).
  - **Ningún** mecanismo es confirmable solo (VIABILIDAD.md). Por eso esta corrida es EXPLORATORIA.
  - REP individual: `SIN_POTENCIA_PREVIA` declarada de antemano. La confirmación se decide a nivel CANASTA (ADENDA_V3).
- **gen_indices1 v1 queda DESCARTADA sin leer** (`../gen_indices1/DESCARTADA.md`).

Antecedentes:
- Los de gen_indices1 (F-DIA-TENDENCIA-NO-ANTICIPABLE: sólo canales de reversión, sin continuación) y F-C2VZ-GLOBEX-SESION-CME.
- F-CONFIRMABILIDAD-EFECTO-POR-OP: la potencia la fija efecto × frecuencia, y este generador lo mide antes.
- El oro en sesión entera quedó afuera: la ventaja requerida en GC es > 0,07 en 6 de 11 celdas (`../gen_sesion2_conoro/`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8.
- K27/K29/K42/K49: potencia; REP no se gasta.
- K30: calibración.
- K48: ATR de sesiones cerradas.
- K58: zona horaria por reloj.

Potencia previa: G4 agrupado, en N efectivo de la lectura REP+HOLDOUT y MDE frente a la ventaja creíble (tabla de abajo). Ninguno la
alcanza: REP `SIN_POTENCIA_PREVIA`.

Diagnóstico de mecanismo:
- 9 reglas fijas de 7 mecanismos; dos tienen 2 celdas de umbral (VCS 0,7/0,8; NDR 0,4/0,7).
- Control de exposición: SES_SIEMPRE (compra de la sesión entera) para VCS.
- Se publican episodios.

## Reglas (justificación económica | cómo podría refutarse | N lectura / N efectivo | MDE / ventaja creíble, en R)
| Mecanismo-celda | Mecanismo | Justificación | Refutación | N | MDE / creíble |
|---|---|---|---|---|---|
| AER | asia_reversion_sesion | Europa y Nueva York corrigen un movimiento grande de Asia (poca liquidez) | Neto ≤ 0 | 418 / 198 | 0.1391 / 0.0373 |
| AFS | falso_quiebre_manana_sesion | El rango de la primera hora que se rompe y vuelve adentro antes del mediodía marca un día de rango: la vuelta al lado opuesto dura hasta el cierre | Neto ≤ 0 | 4596 / 1877 | 0.0299 / 0.0223 |
| LNR | londres_a_nueva_york_rev | Nueva York corrige el movimiento de la sesión europea (liquidez distinta); sólo el canal de reversión: la continuación es F-DIA-TENDENCIA-NO-ANTICIPABLE | Neto ≤ 0 | 540 / 261 | 0.1122 / 0.0339 |
| NDR_u0p4 | noche_vs_dia_reversion | La sesión regular corrige lo que movió la noche (inventario de dealers, tira y afloje noche/día), hasta el cierre | Neto ≤ 0 | 1468 / 660 | 0.066 / 0.0314 |
| NDR_u0p7 | noche_vs_dia_reversion | La sesión regular corrige lo que movió la noche (inventario de dealers, tira y afloje noche/día), hasta el cierre | Neto ≤ 0 | 383 / 184 | 0.1346 / 0.0345 |
| VCS_u0p7 | compresion_precio_sesion | Volatilidad comprimida → deriva compradora; la sesión CME entera (18:00 → 16:40) da recorrido suficiente para que el costo sea < 7 % del movimiento | Neto ≤ 0 o no supera a la compra de la sesión entera sin condición (control) | 430 / 228 | 0.0895 / 0.0235 |
| VCS_u0p8 | compresion_precio_sesion | Volatilidad comprimida → deriva compradora; la sesión CME entera (18:00 → 16:40) da recorrido suficiente para que el costo sea < 7 % del movimiento | Neto ≤ 0 o no supera a la compra de la sesión entera sin condición (control) | 1058 / 497 | 0.0656 / 0.0256 |
| VIE | viernes_reversion_sesion | El viernes se reducen posiciones antes del fin de semana: un movimiento grande de la sesión se corrige hasta el cierre | Neto ≤ 0 | 203 / 100 | 0.1422 / 0.0246 |
| VIS | vispera_feriado | Efecto pre-feriado (Ariel 1990) | Neto ≤ 0 | 212 / 68 | 0.1814 / 0.0269 |

## Decisión
- **DESC:** BH q 0,10 sobre el R bruto; nominación con `a5.nominar`.
  - Se publican también:
    - el neto con mini y micro;
    - el contraste con SES_SIEMPRE;
    - los años positivos;
    - el desglose por instrumento.
- **Nominadas:** pasan a la canasta de la fábrica (ADENDA_V3, con correlación y K por potencia). No a REP individual.
- **Si ninguna se nomina:** se publica el MDE, y el alcance es «estas reglas de sesión en índices con stop 1·ATR».
- **Datos:** M1 de futuros de NT8 en Kaggle, 2008-01-02 → 2025-07-31 (RTY desde 2017). Calibración con ticks del release, 2025-08-05 →
  2026-03-31.
