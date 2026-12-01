# Generador viable de estrategias — guía

Estado: VIGENTE (2026-12-01). Código: `edgelab/research/generador_viable.py`, `tools/generador_viable.py`; plantillas en
`config/generador/`; tests: `tests/test_generador_viable.py`, `tests/test_ejecucion_salida_por_hora.py`.

**Para qué.** Generar muchas ideas DISTINTAS con un punto de partida válido: antes de gastar una corrida se descarta toda regla que
podía morir por costo, fricción, N, potencia, reglas de prop firm o repetición. Es la etapa previa a la cadena estándar.

## Flujo
1. **Plantillas** (`config/generador/plantillas_*.json`): cada una declara:
   - el mecanismo, los instrumentos, el reloj, la condición, el lado, la entrada, la salida y el stop;
   - una grilla CHICA de variantes;
   - la justificación económica, cómo se refuta y la fuente.
2. **`python tools/generador_viable.py generar <plantillas> NQ,ES,YM,RTY <NOMBRE> [presupuesto]`** escribe:
   - en `docs/research/gen_<nombre>/`: `VIABILIDAD.md/.csv` (cada regla con cada compuerta y su motivo), `REGLAS.json`,
     `CAMPANA_<INST>.json` y `PREREGISTRO_BORRADOR.md`;
   - en `edgelab/research/gen/<nombre>_<inst>.py`: los módulos `tablas`.
3. **Cadena estándar:**
   1. completar el borrador → commit;
   2. `registro_global.py preregistrado` (cuenta TODAS las generadas);
   3. `tablas.py preflight` + `lanzar … M1NT8:<INST>:20080102:20250731` (Kaggle);
   4. `a5_campana.py calibrar_m1/lanzar_ticks/calibracion`;
   5. DESC → REP con potencia → simulación de prop firm sólo con confirmadas.

## Compuertas (sin retornos con signo; cada una es un error que EdgeLab ya pagó)
| | Qué exige | Por qué |
|---|---|---|
| G0 | causalidad: decisión en la primera M1 de una ventana de 5 min; salida por HORA (`fin_t`, motor único) | «la última vela antes de T» y «k + minutos» miraban o se corrían con el futuro (ORO-A5, 2026-12-01) |
| G1 | fricción/riesgo ≤ 0,08 R con el mini (≤ 0,12 R con el micro) | EXTERNAS-28: 110/114 muertas por stops chicos |
| G2 | movimiento sin signo de la tenencia ≥ 3 × la fricción | ORO-A5: en 30 min el oro no paga el costo aunque el stop sea ancho |
| G3 | ≥ 30 operaciones en DESC y ≥ 30 esperadas en REP y en HOLDOUT A5 | EXPZ, LuxImb, ORB, GEX: «vivas sin potencia» |
| G4 | efecto mínimo detectable de UNA lectura REP+HOLDOUT, al nivel LORD++ y con potencia 0,8, ≤ 0,10 R; desvío del R sin signo | K27/K42/K49 |
| G5 | (marca, no descarta) apta para prop: todas las salidas antes de las 16:45 NY dentro de la sesión CME, y riesgo de 1 micro ≤ 25 % del DLL del plan de referencia | Lucid y similares cierran todo a las 16:45; F-LUCID-SIN-OVERNIGHT |
| G6 | mecanismo fuera de `config/generador/no_repetir.json` (NO_REPETIR y contaminados) y sin repetir > 60 % de (sesión, lado) de otra elegida | lo refutado no se repropone; «N diluye sólo con mecanismos distintos» |
| G7 | presupuesto de pruebas: orden por información (MDE), topes por mecanismo (4) e instrumento (12) | volumen de ideas sin pagar en falsos positivos |

## Primera generación: `gen_indices1` (2026-12-01)
- **Resultado:** 84 reglas sobre NQ, ES, YM y RTY; 48 viables; **36 elegidas, todas aptas para prop**, de 10 mecanismos distintos.
- **Descartes:**
  - 32 por potencia (G3/G4);
  - 12 por topes de diversidad;
  - 4 son controles.
- **Lanzamiento:** pendiente de completar el borrador del pre-registro.
- **Lo que destapó:** el desfase de la salida «k + minutos». Se corrigió en el motor (`fin_t`), y ORO-A5 se relanzó.

## v2 (2026-12-01): compuertas corregidas, modo agrupado y modo exploratorio
- **G2 (corrección):** ventaja requerida = fricción / E|movimiento de la tenencia| ≤ 0,07. La v1 (|mov| ≥ 3 × fricción) admitía reglas que
  necesitaban acertar ~1/3 del movimiento sólo para cubrir el costo (ORO-A5 mediana 5,6; gen_indices1 7,4). Hoy la tabla muestra
  `edge_requerido` por regla.
- **G4 (corrección):** MDE ≤ 0,07 × media |R|, la ventaja creíble con la misma vara que G2. La v1 comparaba con 0,10 R fijo.
- **Modo agrupado** (por defecto):
  - una prueba por mecanismo-celda en todos los instrumentos de la campaña;
  - N efectivo = Σ n / (1 + (m̄ − 1)·ρ̄), con ρ̄ la correlación de los retornos de MERCADO entre instrumentos;
  - un módulo instrumento-agnóstico y una campaña A5 multi-instrumento.
- **Modo exploratorio** (`--exploratorio`): elige lo que cubre costo y N en todos los instrumentos (G1–G3). G4 queda como información, REP
  individual `SIN_POTENCIA_PREVIA` declarada, y la confirmación es de canasta.
- **Hallazgo:** con estas compuertas ningún mecanismo de las bibliotecas actuales es confirmable solo. Ver
  `AUDITORIA_SESION_20261130_20261201.md` §7–§8.
- **Generaciones:**
  - `gen_indices1`: v1, DESCARTADA sin leer;
  - `gen_sesion2`: v2 exploratorio, 9 mecanismos-celda, lanzada;
  - `gen_sesion2_conoro`: el mismo con oro, 0 viables.
