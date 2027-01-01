# Pre-registro DESC: `e0_letf_salida_props_desc_20261231`

Estado: `PREREGISTRO_DESC` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=12.0; ops_rep=300; potencia_rep=0.80; bruto_sd=0.15
Mecanismo: Rebalanceo obligatorio al cierre (15:30-16:00 NY) de ETFs apalancados 3x/inversos (TQQQ/SQQQ, UPRO/SPXU) y cobertura delta de dealers que continúa el retorno del día. Antecedentes revisados vía `tools/indagar_previo.py`: `F-FLUJO-OBLIGADO-CIERRE-EXISTE-NO-PAGA` (NO_REPETIR para abrir trades nuevos) y `F-FF1-LETF-CIERRE-B` (PISTA_VIVA abierta explícitamente como regla de salida/timing de posiciones ya abiertas). Aquí NO se abre ninguna operación nueva.
Placebo: Ventana previa 14:00->14:25 NY y días quietos (|ret_day| < 0,5 %), además del control de días fuertes a favor de la posición (sign(ret_day) == +lado).
Presupuesto_friccion: Costo marginal = 0 R (sólo anticipa el cierre de 15:55 a 15:30 NY en posiciones de `ORB_NQ` y `RUPTURA_PREVIA` ya abiertas; cero comisión o spread adicional).
E0_previo: Este documento define exclusivamente el diagnóstico `E0` sin grilla (`K=4` umbrales/controles congelados) sobre anatomía física `15:30->15:55 NY` y delta exacto en operaciones reales `DESC` de `ORB_NQ.csv.gz` y `RUPTURA_PREVIA.csv.gz`.

## 1. Objetivo
Verificar si el empuje obligado al cierre (`15:30 → 15:55 NY`), que no paga el spread de una entrada aislada (`+3–4 pb` bruto), sí mejora el resultado neto con **costo marginal cero** cuando se usa para **cerrar a las `15:30 NY` posiciones ya abiertas** de `ORB_NQ` y `RUPTURA_PREVIA` que vienen en contra de un día direccional fuerte.

## 2. Protocolo congelado (`SOLO DESC` A5)
- **Datos:** `nicolasbuttaro/edgelab-nt8-m1-futuros` (`NQ`, `ES` M1) + `docs/estrategias/ORB_NQ.csv.gz` y `docs/estrategias/RUPTURA_PREVIA.csv.gz` (que traen `entra_ny`, `sale_ny`, `precio_entrada`, `precio_salida`, `stop`, `U`, `R_bruto`, `costo`, `R_puntos` exactos).
- **Filtro A5:** exclusivamente meses `DESC` (`< 2026-09-30T22:00:00Z`).
- **Parte 1 — Anatomía física `15:30 → 15:55 NY` (`NQ` y `ES`, `2010–2026-09` `DESC`):**
  - `ret_day = close(15:30) / prev_close(16:00) - 1`.
  - Retorno firmado en la dirección de `ret_day` (`sign(ret_day) * (close(15:55)/close(15:30) - 1)`) por quintiles de `|ret_day|` y umbrales `>= 0,75 %`, `>= 1,0 %`.
  - Placebos: `14:00 → 14:25 NY` y días quietos `|ret_day| < 0,5 %`.
- **Parte 2 — Impacto marginal cero en `ORB_NQ` y `RUPTURA_PREVIA`:**
  - Seleccionar operaciones con `sale_ny > 'YYYY-MM-DD 15:30'`.
  - Verificar paridad `close/open(15:55)` vs `precio_salida` del CSV.
  - Medir `delta_R = R_salir_1530 - R_original` cuando:
    - Día fuerte **en contra** (`sign(ret_day) == -lado` y `|ret_day| >= 0,75 %` o `>= 1,0 %`).
    - Control: día fuerte **a favor** (`sign(ret_day) == +lado`).
  - Reportar `n_abiertas_1530`, `n_afectadas`, `delta_R_medio`, `delta_R_total`, `t_cl`, `ea/la` (`<= 2019` vs `2020–2026`), `ev/od`.
- **Criterio de corte (`Kill gate`):** si `delta_R_medio <= 0`, `t_cl < 1,65`, o no se sostiene en `2020–2026` (`la`), cerrar como `NO_REPETIR`. No abrir `REP` ni `HOLDOUT`.
