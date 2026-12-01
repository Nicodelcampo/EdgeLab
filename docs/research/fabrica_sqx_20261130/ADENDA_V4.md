# FABRICA_SQX — adenda v4: tanda 4, 48 estrategias diseñadas desde lo que EdgeLab ya sabe (pre-registro, 2026-12-01)

Estado: PRE-REGISTRO (adenda) — EF3. Se commitea ANTES de mirar un solo resultado de la tanda 4. De la prueba técnica en NQ, CL y USDJPY
sólo se leyeron conteos, horas de entrada, duraciones y lado; ni un P&L.
- **Pruebas:** +48, total 472. Selección y lectura sin cambios: ADENDA_V3 (V1 frecuencia, V2 movimiento/fricción, meseta, V3 correlación ≤ 0,5,
  K por potencia, placebo ≥ 10 semillas, una lectura de REP + HOLDOUT A5).
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Pedido de Nico (2026-12-01):** «50 estrategias distintas que se apalanquen de lo que vemos que funciona, que eviten los errores que ya se
  cometieron y no cometan nuevos, optimizadas en SQX, sin mecanismos inviables, que puedan cubrir costos, potencia, n, diversificación y
  frecuencia».
  - Se quedan en **48**: Nico eligió 48 sólidas antes que 50 con dos débiles. Sumar estrategias débiles alarga la confirmación
    (F-N-DILUYE-SOLO-CON-MECANISMOS-DISTINTOS, F-CONFIRMACION-LA-FIJA-LA-SENAL).
  - **Tenencia de fin de semana autorizada por Nico** (FACTORES la dejaba como decisión suya). Esas estrategias son operables con cuenta de
    broker de futuros, no en Lucid (F-LUCID-SIN-OVERNIGHT).
- **Código:**
  - `tools/sqx_plantillas_t4.py`: plantillas; reusa los bloques XML ya verificados de `sqx_plantillas.py`.
  - `tools/sqx_tanda_t4.py`: corrida en lote.
  - `tools/sqx_futuros_nt8.py`: futuros reales en SQX.
  - `tools/sqx_reloj_est7.py`: clones a EST+07.
  - Plan: `PLAN_T4.csv`, también agregado a `PLAN_CORRIDAS.csv` para la ingesta.

Antecedentes: `python tools/antecedentes.py "volatilidad comprimida noche globex tendencia multi-horizonte inventario EIA gotobi
pre-feriado" --familia FABRICA_SQX`.
- **Lo que se usa:**
  - C2VZ_INTRADIA: F-C2VZ-GLOBEX-SESION-CME es PISTA_VIVA y F-C2VZ-VENTAJA-NOCTURNA es NO_REPETIR para la versión de sesión regular. Por eso
    H01/H02 operan de NOCHE, no en la sesión regular.
  - TENDENCIA_NO_EQUITY: F-TENDENCIA-NO-EQUITY-MENSUAL, Sharpe 0,29, sin evidencia, viva. Pide «más información por mes (futuros reales,
    40–60 mercados)». H03/H04 se declaran ABAJO como apuesta de diversificación, no como candidatas a confirmar solas.
  - MVC1 (CTA multi-horizonte, PISTA_VIVA).
  - F-COMPRESION-VOL-CRECE.
  - Catálogo v1 de la fábrica para F14, F15, G15 y F04.
- **Lo que se evita (NO_REPETIR y contaminación):**
  - TSMOM semanal en CFD (F-LIT-MACRO-CFD): H03/H04 rebalancean cada 10 sesiones, multi-horizonte, en futuros reales donde los hay.
  - Turtles/Donchian/inside bar/ADX del catálogo SQX (F-SQX-CATALOGO-NO, F-MULTIACTIVO-MECANISMOS…).
  - Carril 2 fuera de acciones (F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES).
  - **Réplicas de Carril 2** (TOM, Turnaround Tuesday, Double 7, IBS): su HOLDOUT A5 ya se leyó; una copia en SQX no confirmaría nada.
  - C2VZ en sesión regular.

Cambio respecto a falla previa:
- **Datos:** índices sobre FUTUROS reales de NT8 (`FUT_*_EST7`, 2006+), no sobre CFD. El CFD pierde el 25–32 % de las noches de F02
  (`f02_f19_sin_forward_20261201/RESULTADO.md`).
- **Reloj:** los 4 símbolos que SQX tiene en UTC (CL, NG, SI, HG) corren sobre clones EST+07, verificados con `list_data detail=true`. El
  error del reloj UTC ya ocurrió dos veces (macro_literatura 2026-11-16 y GAUSSIAN-H4 hoy).
- **Frecuencia antes de leer (V1):** se ajustaron 2 umbrales SÓLO por conteo, sin un P&L.
  - H02: u 0,75 → 0,85; daba 5,8 operaciones por año y no llegaba a 30 en REP.
  - F14: u 0,3 → 0,15; daba 8 por año.
- **Errores de diseño cazados en la prueba técnica** (conteos y duraciones, sin P&L):
  - F15 a las 03:00 JST entraba en gotobis de sábado y la salida del sábado no existe → sólo lunes–jueves.
  - F14 sin salida de respaldo en cierres anticipados → ventana 15:00–16:59.
- **Piso de 0,5 puntos:** ninguna plantilla SQX lo tiene. El de `emitir_espaciadas` es del catálogo externo de EdgeLab.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8.
- K27/K29/K42/K49: potencia y V1.
- K30: M1 sin ticks; los stops son ≥ 0,5·ATR20 diario, decenas a cientos de ticks.
- K33/K34: spreads estimados de CL, NG, SI, HG y 6J, declarados.
- K48: hora a la que se conoce cada variable. Toda decisión usa el D1 con desplazamiento ≥ 1 y la M1 previa.
- K58: horas de NY.

Potencia previa:
- **Por estrategia**, conteo de la prueba técnica y de las reglas, sin P&L:
  - H01 ≈ 12,6/año;
  - H02 ≈ 19/año (u 0,85);
  - H03/H04 ≈ 27/año;
  - F14 50 y 21/año;
  - G15 ≈ 50/año;
  - F15 34 y 43/año;
  - H05 ≈ 8/año.
- **H05 queda al límite de V1** (≈ 165 operaciones en 20 años → ≈ 27 esperadas en REP). El calendario de feriados no se puede ajustar.
  Si no pasa V1, queda `SIN_POTENCIA` (viva), no refutada.
- **La confirmación es de la CANASTA (ADENDA_V3):** la potencia la decide `fabrica_sqx.py seleccionar/confirmar`, con K y Sharpe de
  la canasta. Ninguna regla de este tipo confirma sola (F-CONFIRMABILIDAD-EFECTO-POR-OP).

Diagnóstico de mecanismo:
- **Perillas de una sola posición, fijadas antes:** u de compresión, horizontes L, sentido y u de inventarios, hora e de gotobi, y la
  entrada noche/día de H05.
- **Número efectivo esperado:** ≈ 8 mecanismos. H03 y H04 son la misma idea con dos horizontes y su correlación se mide (V3 la filtra).
- **Lectura:** meseta por familia-instrumento; operaciones por celda; episodios por mes antes de cualquier «apagada».

## 1. Las 48 estrategias (justificación económica y cómo podría refutarse)
| Familia | N | Instrumentos (datos) | Regla | Por qué podría funcionar | Cómo se refuta |
|---|---|---|---|---|---|
| H01 VCN | 4 | NQ, ES, YM, RTY (futuros NT8 2006+) | ATR5 < 0,75·ATR20 del D1 cerrado → compra en la reapertura de Globex (primera vela 18:01–19:59), venta 09:31; stop 1·ATR20 | Volatilidad comprimida → deriva alcista que se cobra de noche (C2VZ-Globex, PISTA_VIVA, con la compresión en precio en vez del VIX) | Neto ≤ 0 o no supera al placebo |
| H02 VC3 | 4 | ídem | Misma entrada con u 0,85, venta a las 15:55 de la 3.ª sesión; stop 1,5·ATR20 | C2_VZ diaria mantiene 2–4 días | ídem |
| H03 TMH-L | 12 | NQ, ES, YM, RTY (futuros); oro y FX (Dukascopy EST+07, 2003+); plata, petróleo, cobre y gas (clones EST+07) | Cada 10 sesiones: 4·C[1] contra la suma de C[22], C[64], C[127] y C[253] (D1) → compra o vende 10 sesiones; stop 3·ATR20 | Prima de tendencia multi-horizonte (Moskowitz-Ooi-Pedersen; MVC1) | ídem; en especial, que el placebo la iguale |
| H04 TMH-M | 12 | ídem | Igual con L = 10/21/42/63 | Tendencia de mediano plazo | ídem |
| F14 EIA | 4 | CL (clon EST+07, 2011+) | Miércoles: movimiento 10:30→10:45 > u·ATR20 (u 0 / 0,15) → a favor (cont) o en contra (rev); salida 14:25; stop 0,5·ATR20 | Asimilación del dato de inventarios | ídem |
| G15 NG | 2 | NG (clon EST+07, 2012+) | Jueves, igual que F14 con u 0 | ídem | ídem |
| F15 gotobi | 2 | USDJPY (Dukascopy 2003+) | Días 5/10/15/20/25 de Tokio, hábiles: compra a las 03:00 o 07:00 JST, venta 09:55 JST; stop 0,5·ATR20 | Demanda de dólares de importadores en los días de liquidación | ídem, y contra días no gotobi (descriptivo) |
| H05 víspera | 8 | NQ, ES, YM, RTY (futuros) | Víspera hábil de feriado de EE. UU.: compra en la reapertura de Globex (noche) o 09:31 (día), venta 12:59; stop 1·ATR20 | Efecto pre-feriado (Ariel 1990) | ídem |

- **Aproximaciones declaradas:**
  - F15: el cambio de hora de NY se aproxima por mes (abril–octubre), así que 2–3 semanas al año quedan 1 h corridas. Se omite el «fin de
    mes» y los gotobis de fin de semana.
  - H05: sin Viernes Santo ni Juneteenth; Año Nuevo en sábado se trata como observado el viernes.
  - F14/G15: las semanas con feriado (el dato sale otro día) no se siguen. Cierres anticipados: la salida pasa a la sesión siguiente
    (4 operaciones en 15 años).
- **F04 del catálogo no se usa tal cual:**
  - su regla («compra al cierre de la víspera, vende al cierre siguiente») mide el día POSTERIOR al feriado y contradice su propia
    justificación;
  - H05 implementa la víspera;
  - F04 queda sin correr (motivo: inconsistencia del catálogo, no resultado).

## 2. Ejecución y sesgos
- **Datos:** toda la historia de cada símbolo (`SQX_DESDE=2003.6.1`) hasta 2026-09-29. Los bloques A5 los asigna la ingesta por día de NY.
  REP y HOLDOUT no se leen: sólo DESC, como en la ADENDA_V3.
- **Placebo:** modo `barras`, 10 semillas por símbolo, los mismos `.sqx` con prefijo NULO_.
- **Costos:** canónicos del futuro equivalente: NQ/ES/YM/RTY, GC, SI, CL, HG, NG, 6E, 6B y 6J.
- **Riesgos de sesgo:**
  - CFD ≠ futuro en oro, plata, energía y FX (base, roll): el precio del CFD es continuo y el futuro tiene roll.
  - Los futuros de NT8 son NO ajustados: el día del roll hay un salto. Las reglas de varios días pueden cruzarlo, y H03/H04 leen cierres D1
    de hasta 253 sesiones atrás a través de rolls. Es un sesgo conocido en tendencia. Se publica cuántas operaciones cruzan un roll.
  - Tenencia de fin de semana: el gap del lunes queda en el P&L, que es lo correcto.

## 3. Contador
- **+48 pruebas** en `TRIAL_REGISTRY_GLOBAL.jsonl` como `FABRICA_SQX_T4` (familia FABRICA_SQX), antes de correr.

## 4. Enmienda de integridad (2026-12-01, ANTES de leer un P&L de la tanda 4)
El chequeo de integridad de los reales (conteos, horas, duraciones y lado, sin P&L) encontró dos casos:
- **Hueco de datos en el petróleo:** LIGHTCMDUSD (Dukascopy) no tiene barras entre 2013-02-25 y 2013-05-23 (2.147 h). H03/H04 CL tienen
  una operación abierta a través del hueco (2.423 h).
  - **Regla:** se EXCLUYE de la lectura toda operación que cruza un hueco de datos de más de 72 h (sin contar fines de semana); su P&L es
    un salto, no un resultado de la regla.
  - Se publica cuántas quedan afuera por estrategia.
- **Gas en Thanksgiving:** G15 en NG entra el jueves de Thanksgiving (dato el miércoles en esas semanas; la regla no sigue el cambio).
  Sin velas a la tarde, sale el lunes (≈ 100 h, una por año).
  - Se CONSERVAN: es lo que haría la regla en vivo.
  - Se publica el resultado con y sin ellas.
