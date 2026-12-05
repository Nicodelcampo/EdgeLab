# Pre-registro — CAMPANA-EMA-POC Campana de Volumen, Picos sin Tocar y EMAs hacia POC (2026-12-02)

Estado: preregistrado
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — aplican K1–K56 (causalidad K48, potencia K49, K32 pre-registro antes de P&L, K33 costos estimados declarados en CL, custodia A5 estricta < 2025-08-01).
North Star (`docs/NORTH_STAR.md`): sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Protocolo: `EF2` / A5 estricto (`DESC <= 2018-12-31`, `REP 2019-01-01..2025-07-31`, `HOLDOUT >= 2025-08-01` sellado e intocable).

Antecedentes: `tools/antecedentes.py` (`LUXIMB_HVN`, `LUXIMB_HVN2`, `PICOS_DEFENDIDOS`, `EMA_CROSS_CONTROL`, `EMA_VWAP`, `F-ORB-EMA20-NQ-STOP-OPUESTO`, `F-SQX-CATALOGO-NO`, `F-LUXIMB-HVN-DEFINICION`).

Cambio respecto a falla previa:
1. Contra `F-SQX-CATALOGO-NO` (VP POC USDJPY), `F-ORB-EMA20-NQ-STOP-OPUESTO` y `F-LUXIMB-HVN-DEFINICION` (`[NO_REPETIR]`): no se opera toque pasivo al POC ni pullback simple EMA20 en ORB, ni HVN con definición absoluta rígida. Aquí la campana (`POC`, `VAH`, `VAL`) es el área de valor de 70 % de volumen de la sesión previa `d-1`, se exige **alejamiento** (`> 0,50 ATR20`), **acercamiento sin tocar** `[VAL, VAH]`, **retroceso dejando picos cercanos** (medidos tanto en `ATR20` fijo como relativo a la excursión) e interacción/rebote en pares de EMA (`9/21`, `20/50`) operando hacia el `POC` con piso de riesgo `>= 0,60 * ATR20_D1`.
2. Se incluye `CAMP_CTRL_SIN_EMA` para aislar cuánto aporta el filtro/gatillo de las EMAs respecto a la pura estructura campana + picos.

Potencia previa: Evaluación agregada sobre 5 futuros M1NT8 ortogonales (`NQ, ES, GC, CL, 6E`, 2006/2008–2025-07; `conteo = 51` celdas totales <= 500 de K4). Se declara uso de spread estimado 1 tick para `CL` (K33). Criterio mínimo por celda: `n >= 30`, fricción `<= 0,08 R`, superación de `CAMP_CTRL_SIN_EMA` y del p95 del nulo de búsqueda.

Diagnóstico de mecanismo: `tablas.py explorar` evalúa qué par de EMAs (`CAMP_EMA9_21`, `CAMP_EMA20_50`, `CAMP_EMA_CRUCE`) y qué rasgo geométrico de las EMAs (`emas_alineadas_poc`, `emas_pendiente_poc`, `emas_comprimidas`, `emas_separadas`, `pico_rel_chico`, `rebote_fuerte`) aporta separación sobre `CAMP_CTRL_SIN_EMA` y entra fuera de `C4` en `edgelab.metasimu.confianza_v3` (`M = 51`).

- **Justificación económica:** Cuando el precio escapa de la zona de equilibrio de volumen previa (`[VAL, VAH]`), intenta regresar pero falla justo antes de tocar la campana y retrocede dejando liquidez concentrada (picos próximos), el re-acople dinámico hacia las EMAs muestra la recuperación del control por parte de los participantes que empujan la subasta de vuelta al `POC` (imán de valor justo previo).
- **Cómo podría refutarse:** (a) Si operar hacia el `POC` tras esta secuencia arroja `R neto <= 0` o no supera al nulo de búsqueda; (b) si las variantes con EMA (`9/21`, `20/50`, cruce) no mejoran a `CAMP_CTRL_SIN_EMA`, demostrando que las EMAs no agregan selección útil.

## Definiciones e hipótesis a explorar (`51` celdas totales)
1. `CAMP_EMA9_21` vs `CAMP_CTRL_SIN_EMA` (interacción y rebote hacia POC con EMAs 9/21).
2. `CAMP_EMA20_50` vs `CAMP_CTRL_SIN_EMA` (interacción y rebote hacia POC con EMAs 20/50).
3. `CAMP_EMA_CRUCE` vs `CAMP_CTRL_SIN_EMA` (alineación rápida/lenta a favor del regreso al POC).
4. Filtros causales de comportamiento de EMA y picos (`emas_alineadas_poc`, `emas_pendiente_poc`, `emas_comprimidas`, `emas_separadas`, `pico_rel_chico`, `rebote_fuerte` + VWAP).
