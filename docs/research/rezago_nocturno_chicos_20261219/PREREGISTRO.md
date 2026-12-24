# Pre-registro: rezago_nocturno_chicos_20261219 (`REZAGO_NOCTURNO`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-19
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`
Herramienta: `tools/rezago_nocturno_chicos_20261219.py` (arma las operaciones; `edgelab.sdk.regla_fija.correr` mide, decide y guarda).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `python -m edgelab buscar "RTY ES valor relativo intradia small cap lidera"` → sin familia de rezago entre índices de EE. UU. en la
noche; `valor_relativo_intradia_20261217` (plata/oro, euro/libra, RTH, NO_PASA_DESC) es otra hipótesis (reversión de la diferencia de la
mañana). Desacople absoluto ES–NQ en RTH con L2 (Astra, 17 sesiones): 0–2 eventos, sin medir ganancias. NO_REPETIR=[ninguno directo].
Cambio respecto a falla previa: no es reversión de una diferencia sino continuación del rezago del índice chico donde la negociación es fina
(sesión nocturna), según la literatura de lead-lag por thin trading (`docs/research/SSRN_COMBINACIONES_20261219.md`, C2).
Potencia previa: con el t que dé DESC, `python -m edgelab potencia --t <t> --meses <meses DESC> --desde 2006-05` antes de abrir REP;
REP se abre sólo si la potencia es ≥ 0,5 (con 42 meses REP hace falta t DESC ≈ 2,6). Si no alcanza, el resultado es TRIAJE y REP no se gasta.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** el índice grande incorpora la información primero; el chico la incorpora tarde porque de noche casi no se
  negocia (literatura: entre 45 y 66 % del lead-lag entre índices se explica por negociación fina; el chico además sobrerreacciona). Si el
  chico no acompañó un impulso de ES, su precio vigente es viejo y debería ponerse al día en los minutos siguientes.
- **Cómo podría refutarse:** neto ≤ 0 en DESC; no le gana a la misma operación en los impulsos donde el chico sí acompañó (placebo `NADA`);
  se anula con costo adverso; en REP NO_GANA.

## Regla (congelada)
- Datos: M1 NT8 sin ajustar de ES, RTY (desde 2017-07) y EMD (desde 2006); sesiones con empalme en cualquiera de los dos mercados afuera (K68).
- Ventana nocturna NY: 18:30 → 08:30 (fuera la reapertura de las 18:00 y los datos de las 08:30).
- Precio vigente por minuto: último cierre (el chico puede no operar ese minuto). Retorno de 5 minutos r = log(c_t / c_{t−5}) en pb.
- Desvío σ de ES: raíz de la media de r² de 5 minutos (muestreado cada 5) de las 20 sesiones previas. Beta del chico: cov/var de 5 minutos
  de las 60 sesiones previas. Ambos corridos una sesión (causales).
- Impulso: |r_ES| ≥ 3σ. Después de un impulso, 30 minutos sin otro.
- **EVENTO** (rezago): el chico se movió, en la dirección de ES, menos de la mitad de beta·r_ES. **NADA**: el chico acompañó (placebo).
- Operación: entrada a la apertura de la primera vela real del chico entre t+1 y t+3 minutos, en la dirección de ES; salida a la apertura de
  la primera vela real entre 15 y 18 minutos después de la entrada. Sin stop. Si no hay vela real de entrada o de salida, no hay operación.
- Unidad: 1 R = σ de ES llevado a 15 minutos (σ·√3), en pb. Costos canónicos del contrato completo (`friccion_rt_puntos`, base y adverso).
- Pruebas: `RTY_REZAGO` y `EMD_REZAGO` (2), BH q 0,10 en DESC; REP sólo de las nominadas.

K68: excluye — saltos de empalme roll_nt8 excluidos en futuros NT8 (en cualquiera de los dos mercados).
Diagnóstico de mecanismo: no aplica — umbrales fijados acá (3σ, mitad de beta, 15 minutos) sin búsqueda de grilla.
Pregunta 1: serie neta mensual en DESC con bootstrap (`regla_fija`), BH q 0,10 sobre 2 pruebas; REP de las nominadas con LECTURA-A1.
Pregunta 2: exceso frente a la misma operación en los impulsos `NADA` (400 sorteos de igual cantidad) y por época (`por_epoca`).
Encaje: cuenta=intradia_prop; ops_mes=9.2; ops_rep=270; potencia_rep=0.5; bruto_sd=0.5

Nota de encaje: conteo previo sin ganancias (`--contar`, DESC): RTY 151 eventos en 62 meses (2,44/mes), EMD 943 en 138 meses (6,83/mes);
juntos ≈ 9,2/mes. `ops_rep` ≈ 6,8 × 34 + 2,4 × 17 meses REP. `potencia_rep` = 0,5 es la condición para abrir REP, no una estimación.
`bruto_sd` de `python -m edgelab movimiento` a 15 minutos de noche: EMD 0,43–0,50 sd (JUSTO), RTY 0,28–0,39 sd.
Frecuencia: ≈ 9,2 operaciones por mes entre los dos chicos (EMD 6,8; RTY 2,4); reporte en R neto por mes y meses positivos.
Encaje en props: la sesión nocturna es parte del día operativo de Lucid (desde las 18:00), operación de 15 minutos sin overnight de cuenta.
