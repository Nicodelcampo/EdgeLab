# Decisiones del 2026-12-08 (delegadas por Nico: «Decidí todo»)

Estado: VIGENTE — siete decisiones pendientes que Nico delegó en la sesión en la nube el 2026-12-08, más el razonamiento (no un
script) sobre qué estrategias conviene modificar y volver a correr con expectativa de un resultado como U1-CRUZADO.

Nada de esto cambia gates, FDR, costos canónicos ni el protocolo de apertura, y nada habilita dinero real: eso sigue siendo de Nico.

## Las siete decisiones

| # | Tema | Decisión | Por qué |
|---|---|---|---|
| 1 | Pre-registro de SEGUNDO_INTENTO (K32) | **Opción A: fuera de la cadena.** 2 pruebas contadas (`HOLDOUT-A5-SEGUNDO-INTENTO-NQ-20261208`), acta `holdout_a5_segundo_intento_20261208/FUERA_DE_CADENA.md`. | Completar el pre-registro después de leer es retocarlo a posteriori. El holdout ya se leyó: lo honesto es contar y no promover. |
| 2 | Pre-registro de ZGAP M15 | **Lo mismo** (`HOLDOUT-A5-ZGAP-M15-20261208`, 2 pruebas). | Citaba un pre-registro que no existe y potencia 0,186. El resultado (−0,001 R/op) no promueve ni mata: NO_CONCLUYENTE. |
| 3 | Nulo del MOTOR_BUILDER | **Nulo primario «barras»** (bloques de 24–120 barras); «semanas» queda como diagnóstico secundario. Vale para la próxima corrida, no reinterpreta la anterior. | «Semanas» conserva hora, día y volatilidad, y en USDJPY le ganó a lo real: es un nulo demasiado parecido a la señal para servir de primario. |
| 4 | Fuente del «pin» de vencimiento de opciones | **No se paga una fuente.** Si se mide, es con un proxy ya disponible (GEX de SqueezeMetrics en el repo + strikes redondos), pre-registrado. Prioridad baja. | `F-FLUJOS-INST-20Y` no encontró ventaja en flujos institucionales; sin evidencia previa no se justifica el gasto. |
| 5 | HOLDOUT A5 del motor V2 con fricción | **Sí, recalcular**, con la misma regla y los mismos datos, como corrección de integridad (no es una apertura nueva). | El resultado publicado se calculó con fricción mal medida (K66). Corregir la cuenta no elige nada: sólo deja el número bien. |
| 6 | Canasta U1 de baja frecuencia | **Papel congelado, sin tamaño.** Futilidad: a las 60 sesiones con R acumulado ≤ 0 se cierra. | En réplica dio −0,011 R por sesión. No hay base para tamaño; el papel no cuesta. |
| 7 | Tamaño de U1-CRUZADO | **1 MNQ fijo** hasta que el e-proceso decida (e ≥ 10) o futilidad. Activarlo es de Nico. | Es la única regla con resultado fuera de muestra a favor (+7,0 R, 79 ops, p 0,02) y con N chico: un contrato micro limita el daño si fue suerte. |

La guarda `test_fuera_de_cadena_es_cerrada_y_esta_contada` pasa de 1 a 3 entradas, citando esta delegación.

## ¿Qué conviene modificar y volver a correr?

Pregunta de Nico: con el mismo método que dio U1-CRUZADO, ¿no deberían salir otras? Lo que el registro muestra:

- **El método, aplicado a otras selecciones, dio ≈ 0.** De unas 30 elecciones que llegaron a fuera de muestra, sólo U1-CRUZADO quedó
  positiva. Cartera v2: holdout +14,2 R (p 0,13) y después forward −18,3 R. Cartera v3: forward −25,1 R. Cosecha v4: −4,6 R en el
  terminal. Canasta U1 de baja frecuencia: −0,011 R/sesión. Rescates por tiers: 0 de 21.
- **Lo que distingue a U1-CRUZADO no es el embudo sino el mecanismo**: se lee la señal en un instrumento (zonas de desequilibrio del CFD
  USATECH, con su propio flujo de ticks) y se ejecuta en otro (NQ), con una regla congelada y validada en datos nunca vistos.
  `firma_regimen_generador_20261208` lo confirma desde otro lado: elegir bien dentro de una grilla genérica llega a ≈ 0; lo que rinde
  viene de un mecanismo con dirección propia.

Entonces, lo que tiene expectativa razonable de repetir es **el mismo mecanismo en pares análogos**, no más búsquedas.

### Se re-corre

1. **U1-CRUZADO trasladado: US500 → ES y USA30 → YM**, regla congelada sin tocar nada salvo la escala de precio. La banda W (40 pts) y la
   separación G (1 pt) se escalan por el rango M1 mediano del mes anterior / 6,25 (`u1_oro.escala_por_mes`, causal y ya existente;
   `RANGO_M1_202609` siembra el primer mes). Se valida en el TERMINAL sellado (desde la sesión del 2026-10-01), igual que el original.
   - **Por qué hay expectativa:** el mecanismo propuesto (el CFD ve flujo minorista y zonas que el futuro todavía no ajustó) no es
     propio del Nasdaq. ES y YM tienen sus CFD con ticks en el mismo dataset sellado.
   - **Por qué podría fallar:** ES es más líquido y más arbitrado que NQ (menos espacio entre CFD y futuro); YM tiene poca operación y
     fricción relativa mayor. Nunca se probó: es un traslado, no una réplica.
   - Pre-registro propio, k = 2 con BH, contado antes de correr.

### No se re-corre (y por qué)

- **SEGUNDO_INTENTO y ZGAP M15:** su HOLDOUT A5 está gastado. Modificar y volver a leerlo sería elegir con el holdout.
- **Cartera v2 / v3 / cosecha v4:** forward negativo con la regla congelada. Modificarlas ahora es ajustar a lo que ya se vio.
- **Gap ATR del marketplace:** es T con otra entrada (`AUDITORIA_PROFUNDIDAD.md`). No agrega mecanismo.
- **NR7:** el único bloque AlgoCloud con indicios repetidos; si se sigue, una sola especificación pre-registrada leída en REP de A5, no
  un barrido.
- **U1 en oro (USATECH → GC o XAU → GC):** el linaje `U1_ORO` ya leyó el terminal; repetirlo con otra variante sería un segundo intento
  sobre los mismos datos.
- **Pares «FRANKLIN_SUB»:** son módulos de FundedSync con REP dentro de la muestra del vendedor (`F-MESETAS-PARES-FRANKLIN-SUB`).

## Resultado del traslado (agregado el mismo día, corregido en la revisión de sesgo)

ES −0,109 y YM −0,133 R/op (30 y 19 operaciones, SIN_DECIDIR). La variante escalada sobre NQ dio −0,018 (32 operaciones), a ≈ 1,2
errores estándar del +0,089 original: compatible con fragilidad o con ruido. **La decisión 7 se mantiene como estaba** (1 MNQ fijo hasta
que el e-proceso decida; activa Nico). Una primera versión de esta sección recomendaba bajarla a papel; con este N no corresponde.
Detalle: `docs/research/u1_cruzado_traslado_20261208/RESULTADO.md` y `docs/research/REVISION_SESGO_20261208.md`.
