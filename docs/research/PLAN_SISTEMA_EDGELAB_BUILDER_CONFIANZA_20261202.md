# Plan Maestro: Sistema EdgeLab + Builder V2 → Canastas de Confianza V3 en Dinero Real (2026-12-02)

Estado: VIGENTE (arquitectura operativa + roadmap Go/No-Go)
North Star (`docs/NORTH_STAR.md`): sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Documentos base:
- Calibración histórica: `docs/research/metasimu_confianza_v3_20261201/RESULTADO.md` (`Solo_C1`, `N_eff objetivo = 3..6`)
- Integración Builder + Embudo + XML: `docs/research/builder_piloto_20261201/PROPUESTA_MECANISMOS_BUILDER_SQX.md`, `tools/sqx_builder_v2.py`, `tools/sqx_extraer_mecanismos.py`
- Reglas de proceso y guardas: `docs/research/LEER_ANTES_DE_CADA_CORRIDA.md` (`v6`, K1–K58)

---

## 1. Demanda objetivo de Confianza V3 (qué exige la cartera real)

Según la calibración walk-forward de `META_SIMULADOR_CONFIANZA_V3` (`16` orígenes anuales `2010–2025`, `10% vol` causal en `DESC+REP` A5):

| Escenario | `N_eff` | `Sh OOS (1x)` | `Sh Timing` | `Sh 2x` | `P(OOS > 0)` | `p10 Sh` | `MDD@10%` |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Inventario actual (`Solo_C1`) | `1,25` | `+0,929` | `+0,792` | `+0,846` | `73,3 %` | `-0,432` | `-20,39 %` |
| **Meta de salida real (`N_eff = 3`)** | **`3,20`** | **`+1,135`** | **`+1,021`** | **`+1,024`** | **`81,2 %`** | **`-0,248`** | **`-20,41 %`** |
| Rango óptimo objetivo (`[3, 6]`) | `3–6` | `+0,97..+1,14` | `+0,87..+1,02` | `+0,80..+1,02` | `69–81 %` | `-0,71..-0,25` | `-20..-27 %` |
| Trampa de dilución (`C1+C2+C3`, `N_eff=20`) | `12,71` | `+0,487` | `+0,357` | `+0,094` | `62,5 %` | `-1,282` | `-26,81 %` |

**Conclusión de diseño (no negociable):**
1. **Calidad antes que cantidad:** jamás se rellena con `C2/C3` para inflar el número de estrategias (`Sh 2x` cae de `+1,02` a `+0,09` y `Sh Alpha` se vuelve negativo).
2. **Meta concreta para lanzar capital real escalonado:** alcanzar **`N_eff ∈ [3, 6]`** con estrategias **`C1`** (o excepcionalmente `C2` de peso `0,6` sólo si aporta **`ΔN_eff >= 0,30`** con `Sh 2x >= 0,65`).
3. **Requisitos mínimos de admisión de cualquier estrategia candidata:**
   - **Fricción estructural:** `fric_r <= 0,08 R` (piso de stop `>= 0,60 * ATR20_D1` o equivalente en volatilidad diaria).
   - **Resistencia a costos reales y dobles:** retención `2x >= 0,65` y `t_is >= 2,0`, `t_reciente > 0,5`, `>= 60 %` años positivos.
   - **Presión de búsqueda acotada:** `M <= 150` celdas por módulo (`t_adj(M)` no se destruye al penalizar por DSR).
   - **Ortogonalidad real:** correlación diaria contra la cartera ya admitida **`rho <= 0,35`** y **`<= 0,50`** contra cualquier miembro individual.

### Cuotas de diversificación y ortogonalidad (Matriz de Demanda)

Para que `N_eff` llegue a `4–6` sin concentrarse en un único régimen de mercado, la fábrica llena explícitamente **cuotas por clase × horizonte × arquetipo**:

| Dimensión | Cuota mínima para salir a real | Qué familias/carriles la cubren hoy o en curso |
| --- | --- | --- |
| **Índices US (`NQ, ES, YM, RTY`)** | `1–2` estrategias `C1` | `RQ5` (*Noise-Band*, pista viva), `F02`/`F19` en revisión `T4`, `ORB-30M-RR1` |
| **FX (`6E, 6B, 6J / USDJPY`)** | `1–2` estrategias `C1` | `F15__USDJPY` (candidata `C2` previa), `V2_NOISE_STRUCT` en `6E`, `EUROPE-BREAK`, `BUILDER-V2 EURUSD` |
| **Energía y Metales (`CL, NG, GC, SI`)** | `1` estrategia `C1` | `CL OR30_CONSOL+vwapD_hacia` (`C3` como capa), `BUILDER-V2 GC/CL`, `CAMPANA-EMA-POC` |
| **Tasas / Bonos (`ZB, ZN`) y Macro/Calendario** | `1` estrategia `C1` | Regla fin de mes Tesoros (`ZN/ZB`, ya documentada en `FACTORES`), flujos nocturnos/CME (`C2_VZ` Globex) |
| **Horizonte + Arquetipo** | `>= 2` horizontes (`Intradía` + `Swing/Overnight`) y `>= 3` arquetipos (`Momentum/Breakout`, `Reversión estructural`, `Estacionalidad/Flujo`) | Evita que toda la canasta dependa del mismo tipo de día intradía |

---

## 2. Arquitectura estandarizada en 5 etapas (EdgeLab + Builder V2)

Todo candidato entra por una única tubería auditada. El **SQX Builder** entra únicamente como **generador de ideas pre-2012 condicional**; **EdgeLab** conserva el control exclusivo de causalidad, partición A5, multiplicidad y decisión.

```mermaid
flowchart TD
    E0A["Carril A: Hipotesis EdgeLab / SSRN"] --> PRE["Puerta Unica: Pre-registro + K51 + PREFLIGHT OK"]
    E0B["Carril B Condicional: SQX Builder V2 (IS 2003-2008 / OOS 2009-2011)"] --> GATE{"Separa vs 5-10 Nulos en OOS + Embudo <= 2011?"}
    GATE -->|"No"| NO_B["Builder = NO_GO (se cierra carril B, 0 horas perdidas)"]
    GATE -->|"Si"| XML["sqx_extraer_mecanismos.py: PROMOVER (Lift >= 2x, 0 Shift0, clusters >= 2)"]
    XML --> DEST["Destilar a regla simple 1-2 params + chequeo SPP meseta"]
    DEST --> PRE

    PRE --> E1["Etapa 1: DESC rapido en 5 futuros ortogonales (Kaggle 3 cuentas)"]
    E1 --> CV3{"Confianza V3: Bandas C1 o C2 + rho <= 0,40?"}
    CV3 -->|"C3 / C4"| ARCH["Descartar o guardar solo como palanca en FACTORES.jsonl"]
    CV3 -->|"C1 o C2"| E2["Etapa 2: Expansion 14 futuros M1NT8 + Stress 2x >= 0,65 + Nulo Timing"]

    E2 --> E3["Etapa 3: Validacion Ciega A5 (Congelar + K51 + 1 lectura REP LORD++ + 1 Holdout)"]
    E3 --> E4["Etapa 4: Ensamblado Solo_C1 (N_eff 3-6) + Simulador Prop/Real EV/mes"]
    E4 --> PAPEL["Papel 30-60 dias en EdgeLabCartera (hora Chicago, ordenes reales)"]
    PAPEL --> REAL["Capital Real Escalonado + Vigilancia e-proceso + Regeneracion 12m"]
```

### Reglas duras entre etapas (cero excepciones)
1. **Prohibido portar estrategias genéticas crudas de SQX:** ningún árbol con `3+` indicadores y decimales finos pasa de Etapa 0. Sólo se extrae la **familia de mecanismo** (`PROMOVER`) y se reescribe como regla simple con justificación económica.
2. **Separación estricta de fechas para evitar contaminación:**
   - **Builder V2 + Embudo SQX:** estrictamente **`2003-06-01 → 2011-12-30`** (guarda dura en `tools/sqx_builder_v2.py::validar_fecha_techo_2011`).
   - **EdgeLab `DESC` + `REP` (A5):** **`2012-01-01 → 2025-07-31`** (`tablas.py`).
   - **Holdout A5:** **`>= 2025-08-01` / `>= 2026-10-01` sellado**, lectura única por familia con potencia previa `>= 0,80` al alfa reservado K42.
3. **Capas de entrada y palancas:** si una regla (como `CONSOL` + VWAP + día previo en `F-ORB-CONSOL-VWAP-PREV-RANGE`) rinde bien como filtro pero no alcanza `C1` por sí sola, pasa a **`FACTORES.jsonl` como `PALANCA_DE_DISENO`**, nunca como estrategia independiente.

---

## 3. Sistema operativo anti-errores y máxima eficiencia

### A. Guardas automáticas ya activas en el repo
- **Causalidad en código (`preflight.py` + `tablas.py preflight`):** detecta automáticamente cualquier lookahead (corte barra a barra) y horario DST (`America/New_York` y `Europe/London`) antes de permitir lanzar a Kaggle.
- **Custodia y vigencia (`K41` + `edgelab/holdout.py` + `K51`):** bloquea tablas de código viejo, impide leer holdout en exploración y exige `TRIAL_REGISTRY_GLOBAL.jsonl` antes de lanzar.
- **Motor único (`ejecucion.py`) + Fricción real (`costos.py`):** cálculo uniforme en `R` (sizing equivalente a riesgo constante por operación) y chequeo automático de `fric_r <= 0,08 R`.
- **Protección SQX (`sqx_reiniciar.py` + `sqx_builder_v2.py`):** respaldo automático de databanks en memoria antes de reiniciar por RAM (`> 8 GB`) y `stop_project` explícito en cada corrida.

### B. Tres simplificaciones operativas clave para multiplicar velocidad sin errores
1. **Un solo escritor por vez en SQX (`cola_t4_20261201.txt`):** nunca correr el Builder en paralelo con la fábrica SQX. Todo lo local pasa secuencialmente por la cola (`T4/T5` → `BUILDER-V2` → `ORB-V2 placebos`).
2. **Paralelismo externo en 3 cuentas Kaggle + descarga local única (`M1NT8`):**
   - Repartir campañas independientes entre **`nicolasbuttaro`**, **`nicobuttaro`** y **`nicolasbutta`** (hasta `15` kernels corriendo en simultáneo sin tocar el CPU de la PC).
   - Opcional de velocidad: descargar `edgelab-nt8-m1-futuros` (`~1,04 GB`) a `data/m1nt8` permite correr pre-tests y expansiones `DESC` de `14` futuros localmente en minutos sin esperar turnos de Kaggle.
3. **Regla de parada temprana por Confianza V3:** toda exploración `DESC` pasa por `Confianza V3` inmediatamente al bajar (`tablas.py explorar`). Lo que cae en `C4` sin señal multivariante **se archiva en el momento** (cierre limpio en `FACTORES.jsonl` si aporta lección, cero horas gastadas en retestear o sobre-optimizar).

---

## 4. Roadmap ejecutable en 4 fases (criterios Go/No-Go)

### Fase 1 — Decisión del Builder + Cosecha de corridas en curso *(Días 1–4)*
1. **Kaggle (en curso hoy en las 3 cuentas):**
   - Bajar y evaluar con Confianza V3: `ORB-30M-RR1` (`nicolasbuttaro`), `IMP-ESF-PICOS` (`nicobuttaro`), `CAMPANA-EMA-POC` (`nicolasbutta`) y `EUROPE-BREAK` (en cola).
   - **Criterio de paso:** promover a Fase 2 sólo las celdas/variantes que entren en **`C1` o `C2`** con `n >= 30`, `fric_r <= 0,08 R` y superen al control pareado.
2. **SQX local (sin interrumpir la cola actual):**
   - Cerrar `T4` (incluyendo `HG s9–10`), `ORB2K03` y auditar `T5`; correr selección mecánica sobre `F15__USDJPY`, `F02__NQ`, `F19__NQ` con costo `2x` real para verificar si alguna clasifica a `C1/C2`.
   - Apenas libere SQX, lanzar **`BUILDER-V2`** (`python tools/sqx_builder_v2.py correr --simbolo EURUSD_M1_dukas --nulos 5 --spread 2.0 --objetivo-candidatas 20000`, luego `embudo` y `extraer`).
   - **Decisión Go/No-Go del Builder:**
     - **GO:** si `REAL` supera a los `5` nulos en `q90/q99` OOS (`2009–2011`) tras el embudo `<= 2011` **y** `sqx_extraer_mecanismos.py` devuelve `>= 1` familia `PROMOVER` (`Lift >= 2,0x`, `clusters >= 2`, `delta_oos > 0`). Se extiende entonces a `GC` y `CL`.
     - **NO-GO:** si vuelve a empatar o quedar debajo de los nulos. Se cierra el Carril B definitivamente y todo el cómputo se dedica al Carril A + MetaSimu.

### Fase 2 — Llenar huecos de ortogonalidad hacia `N_eff = 3–6` *(Días 5–14)*
Atacar exclusivamente los **huecos vacíos de la Matriz de Demanda**:
1. **`ORB-IMOM-DEMORA` (Carril A — fusión SSRN + EdgeLab):**
   - Combinar la palanca recién registrada **`F-ORB-CONSOL-VWAP-PREV-RANGE`** (`CONSOL` + VWAP + día previo estrecho/inside) con la **Noise Area horaria de Zarattini (`SSRN 4824172` / `RQ5`)** como **demorador de entrada** y umbral escalado causal por **`VIX9D/VIX`** (con validación reciente `VIX1D`). Medir contra ORB sin demora y placebo de misma espera.
2. **Estrategias de Tasas / Bonos / Swing–Overnight (para ortogonalidad real `rho <= 0,35`):**
   - Promover y empaquetar las pistas vivas de **Tesoros fin de mes (`ZN/ZB`)** y **Globex CME (`C2_VZ` / sesiones nocturnas)** a formato uniforme compatible con `MetaSimu V3` y prop firms (sin riesgo fin de semana).
3. **Destilación de mecanismos del Builder (si Fase 1 = GO):**
   - Reescribir los `2–4` mecanismos `PROMOVER` de `EURUSD`, `GC` y `CL` en módulos `tablas.py` de `1–2` parámetros redondos + diagnóstico `SPP` de meseta en SQX (`DESC`).

### Fase 3 — Confirmación ciega A5 y Paridad NT8 *(Semanas 3–4)*
1. **Expansión 14 futuros + Stress `2x`:** correr `tablas.py` sobre los `14` futuros `M1NT8` para cada candidata `C1` seleccionada y validar retención `>= 65 %` a costo `2x` + nulo de timing (`100` desplazamientos).
2. **Confirmación ciega (`REP` + `HOLDOUT` único):**
   - Congelar hipótesis con `tablas.py congelar` y registrar K51 antes de tocar `REP`.
   - Leer `REP` una vez con el nivel LORD++ asignado.
   - Abrir `HOLDOUT` **una sola vez por familia** únicamente cuando la potencia previa al alfa reservado K42 sea **`>= 0,80`**.
3. **Paridad de ejecución en `EdgeLabCartera`:**
   - Validar operación por operación Python vs NinjaTrader 8 (`EdgeLabCartera` con órdenes reales por módulo, **PC/NT8 en hora Chicago**, sin adaptador de una vela tarde `F-NT8-ADAPTADOR-UNA-VELA-TARDE`).

### Fase 4 — Ensamblado de canasta, Simulación Prop/Real y Despliegue *(Mes 2)*
1. **Ensamblado (`Confianza V3`):** seleccionar la canasta **`Solo_C1`** con **`N_eff ∈ [3, 6]`** (admitiendo `C2` peso `0,6` sólo si `ΔN_eff >= 0,30` y `Sh 2x >= 0,65`), verificando `rho <= 0,35` con la cartera.
2. **Sizing en cuenta Prop y Cuenta Propia:**
   - Simular en el simulador de cuentas con `DLL` intradía + trailing drawdown aplicando `F-PROP-POR-MES-VS-POR-INTENTO-C` (optimizar `EV/mes` neta de ventaja contraída, `~2` micros por estrategia en 150K como punto robusto).
3. **Papel en vivo (`30–60` días) → Capital real escalonado:**
   - Operar la canasta congelada en sim/papel verificando que slippage y latencia coincidan con el modelo `1x` canónico.
   - Pasar a dinero real escalonado (`1 micro` → tamaño objetivo) con **vigilancia secuencial (e-proceso)**, parada automática si cae el e-valor o supera la pérdida máxima estructural esperada, y **recalibración causal de pesos cada `12` meses** sin tocar parámetros internos.

---

## 7. Reglas Metodológicas Validadas (Actualización 2026-12-02)

Cuatro mejoras concretas incorporadas al método tras evaluar `212` estrategias SQX + `7` tandas multi-activo en Kaggle:

1. **Meseta Monodireccional (corrección crítica detectada en `F19`):**
   - Nunca mezclar direcciones opuestas (`cont` + `rev`) dentro de la misma `familia` en la fábrica SQX. En `F19`, `sentidocont` (`t = -3.5..-4.5`) destruyó la mediana y la regla `>= 2/3` de meseta de `sentidorev` (`t = +1.11..+2.32`, `pctl_vs_placebo = 0.8..1.0`).
   - **Regla estándar:** cada `familia` debe tener **una sola tesis direccional**; la dirección opuesta se declara aparte como `CONTROL` (igual que en `analizar_tabla.py`), jamás promediada en la misma meseta.
2. **Embudo de Placebos en 2 Pasos (ahorro masivo de cómputo):**
   - Antes de encolar placebos multisemilla (`10` semillas) para una tanda nueva, correr primero los **reales en `DESC`** (~5 min).
   - No gastar cómputo en placebos de familias que ya fallan en reales (`t_mediano <= 0` o `viables == 0`, como `ORB2 K01–K05` o `T5 J03–J05`), salvo cuando el pre-registro de una tanda cerrada (`T4`) lo exija para la compuerta `V4`.
   - Además, mantener la optimización de `sqx_placebo_local.py` (CSV cacheado por instrumento + escritura vectorizada + `sqx_vivo.py` 1 vez por instrumento), que redujo los placebos de `~9.5 min/semilla` a `~1–3.4 min/semilla`.
3. **Métrica de Frecuencia Informativa No Excluyente (`ops/mes`):**
   - Integrada en `edgelab/research/analizar_tabla.py` (`OPS_MES_MIN = 2.0`, `OPS_MES_IDEAL = 15.0`) con etiquetas `BAJA` (`< 2/mes`), `OK` (`>= 2/mes`) y `ALTA` (`>= 15/mes` ≈ ~1/día) visibles tanto en la tabla principal de `EXPLORACION.md` como en la tabla de `Confianza V3`.
   - No excluye celdas de baja frecuencia (que igual pueden aportar a una canasta combinada), pero diferencia de inmediato estrategias de flujo diario confirmables solas de nichos raros.
4. **Priorización por Arquetipos con Fricción Viable (`H1/D1` + Flujos + Reversión Extrema):**
   - Las reglas M1 de objetivo corto (`RR 1:1`, `ORB-30M-RR1`) pierden sistemáticamente contra la fricción (`0.05–0.08 R` vs `~0.01 R` bruto).
   - El motor de descubrimiento (Kaggle 3 cuentas + piloto `BUILDER-V2`) concentra cómputo en los **4 arquetipos con ventaja observada + viabilidad `V1+V2` en `DESC`**:
     1. **Flujo horario FX** (`USDJPY`: `F15` `t=+2.73`, `J01` `t=+2.56`, `pctl=1.0`).
     2. **Reversión extrema intradía** (`NQ/YM/ES`: `F19 rev` `t=+1.11..+2.32`, `pctl=0.8–1.0`).
     3. **Sesión / Noche en índices** (`F02`: `NQ t=+2.40`, `RTY t=+1.76`, `pctl=1.0`).
     4. **Tendencia `H1/D1`** (`H04/H03` + descubrimiento estructural con `BUILDER-V2`).

