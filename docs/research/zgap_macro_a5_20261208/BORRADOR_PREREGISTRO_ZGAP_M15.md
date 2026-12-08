# BORRADOR DE PRE-REGISTRO `HOLDOUT A5` — `ZONAS_GAPS_M15` (`ZGAP_NQ_M15`)

> **ESTADO: BORRADOR PARA APROBACIÓN DE NICO — `HOLDOUT A5` AÚN SELLADO**
> Este documento NO abre el holdout ni escribe en `docs/research/HOLDOUT_VENTANAS.jsonl`. La apertura requiere confirmación explícita de Nico y verificar `holdout_ventanas.problemas(...)` antes de ejecutarse.

## 1. Auditoría de Gobernanza (`docs/research/HOLDOUT_VENTANAS.jsonl`)
- **Registro histórico existente (línea 9):** `{"tipo": "apertura", "familia": "ZONAS_GAPS", "cid": "ZGAP-NQ-CANASTA", "desde": 20261001, "n_fijo": 530}`.
  - Dicho registro corresponde a una apertura A4 terminal (`>= 2026-10-01`) de `zonas_gaps` M1/canasta antigua, **NO** a la partición intercalada `HOLDOUT A5` (`2018-01..2026-09`).
  - Esta campaña macro `M15` se identifica bajo la clave distinta **`ZONAS_GAPS_M15`** (`cid = ZONAS_GAPS_M15::holdout_a5_20261208`, ventana `2018-01-02 .. 2026-09-30`), manteniendo **`TERMINAL >= 2026-10-01` 100% SELLADO**.
  - Antes de ejecutar la lectura única, deberá verificarse `holdout_ventanas.problemas("ZONAS_GAPS_M15", 20180102, "ZONAS_GAPS_M15::holdout_a5_20261208") == []` y `plan_potencia` (`K27`).

## 2. Reglas Congeladas (`cortes_e0` solo sobre `DESC`, `fric_base / risk <= 0,08`)
- **Regla Primaria:** `M1_c0_o0_m1_e11(FAV_LIM)` (`NQ` M15, `zonas_gaps`, celda=`[1, 0, 0, 1, 3, 2, 2, 2, 2, 4, 11]`, ejecución=`('FAVOR', 'LIM15', 1.5, 0.5, 0)`).
  - Evidencia previa (`DESC -> REP`): `DESC n=2009` (`+0.100 R`), `REP n=651` (`+0.112 R`, `adv=+0.098 R`, `p_ses=0.0504` [borde `0,05`], `q_BH=0.050`, `p_null=0.050`).
- **Regla Secundaria / Par Decorrelacionado:** `M1_c0_o0_m0_e23(CON_LIM)` (`NQ` M15, celda=`[1, 0, 0, 0, 3, 2, 2, 2, 2, 4, 23]`, ejecución=`('CONTRA', 'LIM15', 1.5, 0.5, 0)`, `DESC n=3214` `+0.046 R` -> `REP n=990` `+0.031 R`, combo 50/50).

## 3. Reglas de Ejecución, Costos y Sizing Congeladas
- Instrumento y tick: `NQ` / `MNQ` (`$2,00/pt`), velas causales `M15` con ticks intrabarra M1 (`cargar_ctx_macro(..., tf_min=15)`), `retraso = 0`.
- Costos (`edgelab.costos`): `base = 1.55 pts` (`1R >= 19.32 pts`) y `adverso = 2.05 pts`.
- Regla de sizing condicional (`Spearman(stop, R) = +0.555` en `DESC`, Régimen A (`> +0,12` -> piso obligatorio `fric/R <= 0,08` + `inv_stop_floor_min1`, nunca `cap` estrecho)): reportar `1 MNQ fijo` (`REP=$+6,006`, `Ret/MDD=2.19`) y `inv_stop_floor_min1` con piso `<= 0,08 R` a `1R=$200` (`REP=$+15,584`, `Ret/MDD=2.94`).

## 4. Criterios Cuantitativos de Aprobación en la Lectura Única `HOLDOUT A5`
- La regla primaria `M1_c0_o0_m1_e11(FAV_LIM)` **APRUEBA** si y solo si en `HOLDOUT A5` (`2018-01 .. 2026-09`) cumple simultáneamente:
  1. `n >= 200` operaciones válidas (`fric/R <= 0,08`);
  2. `neto_R > +0,05 R` y `adverso_R > 0,0 R`;
  3. `p_ses <= 0,05` (`a5.cluster`) y `p_null <= 0,05` (`B=500` volteos por sesión);
  4. `sesgo_puntos_ok == True` (`PF_R > 1,0` y coherencia entre `R` y puntos).
- Se reportará en la misma lectura el desempeño del combo 50/50 `FAV_LIM + CON_LIM` y la correlación realizada frente a `G3_1ET_MESETA_DECORR`.