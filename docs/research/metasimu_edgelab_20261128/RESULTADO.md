# META_SIMULADOR_EDGELAB — Resultados y Leyes Empíricas (Módulos M0–M4)

Estado: RESULTADO — `15` pruebas pre-registradas en [PREREGISTRO.md](PREREGISTRO.md), simulando `EdgeLab` en `7` orígenes (`2012..2024`) sobre `27` series reales de 20 años (`21` D1 + `6` H1 intradía) y `1.370` estrategias (`685` reales + `685` placebos `GEN_NULO`). **`HOLDOUT A5` (`1.403` días) y `TERMINAL >= 2026-10-01` sellados en `NaN`.**

> **AFECTADO por K69 (2026-12-05)**: cifras del motor calculadas con el caché anterior a la corrección de fricción de USDJPY. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

![Benchmark EdgeLab Actual](m4_benchmark_edgelab_actual.png)

## 1. Respuestas Cuantitativas Directas del Simulador

| Pregunta | Evidencia medida en `2012–2026-09` (`M2` + `M3`) | Conclusión operativa |
| :--- | :--- | :--- |
| **¿El generador es el edge vs azar?** | `P5` con `GEN_EDGELAB_PRIOR`: **`Sh OOS = +0,697`** (`100%` orígenes `+`, `FDR = 0,301`). `GEN_NULO` (mismas frecuencias/costos, signo aleatorio): **`-0,245`** (`P5`), **`-0,420`** (`P1`). En walk-forward 14a: `PRIOR_P5` **`+0,703`** vs `NEUTRO_P1` `+0,180` vs `NULO_P1` **`-0,313`**. | **Sí:** sin un generador + protocolo con edge, el azar pierde por fricción; el generador `P5` sostiene **`+0,70`** neto en 14 años. |
| **¿Aumentar `N_strats` diluye la incertidumbre sin validar 1×1?** | Con estrategias que **no** pasan validación individual (`0,8 <= t_IS < 2,0`): `K=1` da **`Sh OOS = -0,024`**, `K=5` **`+0,631`**, `K=50` **`+0,620`** (`P>0 = 71,4%`). Con `Greedy_Decorr`: `K=1` **`0,465`** → `K=10` **`0,885`** → `K=50` **`0,786`** (`100%` orígenes `+`). | **Sí:** promediar muchas estrategias decorrelacionadas rescata señales individuales inciertas (`-0,024 → +0,62`), saturando con `|corr|<0,25` en `K=10..50`. |
| **¿Cantidad óptima de estrategias (`K*`) y de qué depende?** | **`Arch_Balanced`** (equilibrada entre 5 arquetipos): pico en **`K = 10`** (**`Sh OOS = 1,096`**, `K=5: 1,066`, `K=15: 0,949`), luego baja en `K=50` (`0,567`) al meter cola débil. **`Greedy_Decorr`**: se estabiliza en **`K = 10..50`** (`0,77–0,89`, peor origen `p10 = +0,267`). | **`K* = 10–25`** estrategias reales **ortogonales y equilibradas por arquetipo**. Más allá de ~25 solo suma si `N_eff` crece sin degradar calidad/costo. |
| **¿Alta frecuencia `H1` (`100` reglas) vs Swing `D1`?** | En `H1` (`>120 tr/año`): `K=1` `0,174` → `K=10..50` **`0,448`** (`2x estrés = 0,368`, retiene `82%` ante 2x costo!), pero topeado en **`N_eff = 5,44`** por tener solo `6` activos. En `D1`: `K=25` **`0,627`** (`2x = 0,321`, `N_eff = 23,7`), pero `K=50` colapsa a `0,119` a `2x`. | `H1` en conjunto **resiste mejor el 2x estrés** (`0,368`), pero hoy está limitado en `N_eff` por `6` activos; la regla óptima mezcla **alta frecuencia en varios activos + swing `D1` multi-activo** evitando la cola lenta D1 (`K>25`). |
| **¿Uni-activo vs Multi-activo (`N_assets`)?** | `1` activo: `Sh OOS = 0,310` (`P>0 = 65,7%`). `3` activos: `0,526`. `6`: `0,559`. `12`: `0,764`. **`27` activos: `0,829` (`P>0 = 85,7%`, `N_eff = 15,83`)**. | **Palanca #1 más potente:** pasar de `1` a `27` activos multiplica por **`2,7×`** el Sharpe OOS. |
| **¿Cuánto tiempo pasado (`N_time`)?** | `2y`: `0,682`, `4y`: `0,489`, `6y`: `0,514`, `10y`: `0,758`, **`Expanding (10–18y)`: `0,940` (`Retención 0,417`)**. | Las ventanas cortas (`4–6y`) confunden ruido de régimen; **`Expanding` (>=10y)** casi duplica el `Sh OOS` (`0,940 vs 0,489`). |
| **¿Qué rasgos del presente predicen el futuro (`N=4.679`)?** | Top IC (clúster 7 orígenes): `t_IS` (`+0,325, t=+10,99`), `Sharpe_IS` (`+0,324`), `Calmar_IS` (`+0,313`), **`multiasset_pass_rate` (`+0,312, t=+8,09`)**, `pct_anios_pos` (`+0,296`), **`retencion_2x_IS` (`+0,238, t=+10,94`)**. **Contra-intuitivo:** **`R2_linealidad` tiene `IC = -0,169` (`t=-10,38`)**. | Curvas «demasiado rectas/lineales» en IS suelen reflejar sobreajuste o MR frágil; predicen mejor `multiasset_pass_rate`, supervivencia `2×` fricción y estabilidad anual que la linealidad visual. |
| **¿Cuánto decaen y cada cuánto regenerar?** | Cartera `K=1` cae a **`-0,844`** en meses `7–12`, mientras `K=10/50` amortiguan (`+0,247 / -0,001`) y siguen positivas hasta **`25–36m` (`+0,47–0,65`)**. En walk-forward 14a: `Frozen_2012` **`0,703`**, `Regen_24m` `0,668`, `Regen_12m` `0,636`, `Regen_6m` `0,586`, `Regen_3m` **`0,473`**, `RegimeAdapt_6m` `0,551`. | **Hallazgo crítico:** regenerar rápido (`3–6m`) o rotar por Sharpe reciente de 12m **destruye retorno** por *performance-chasing* de régimen. El motor rinde mejor **congelado / regenerado cada `>= 24m`** con ventana `Expanding`. |
| **¿Qué estructura de Descubrimiento/Réplica funciona mejor?** | `P1_Naive_IS`: `Sh OOS = 0,244–0,313` (`FDR = 0,48–0,49`). `P3_Interleaved_A5`: `0,360–0,457`. `P2_Split_Chrono`: `0,769–0,776` (`FDR = 0,385`). **`P5_EdgeLab_Full`** (`A5 + MultiAsset + 2x + top5 + Decorr`): **`0,697–0,728` (`P>0 = 100%`, mínimo `FDR = 0,292–0,301`)**. | Combinar **puerta reciente cronológica** + **transferencia multi-activo** + **estrés 2×** + **Greedy Decorrelación (`<0,25`)** reduce los falsos descubrimientos a **`~0,29`** manteniendo `100%` de orígenes positivos. |

## 2. Calibración Empírica de Confianza del EdgeLab Actual
| Frente / Cartera actual | `Sh Ref.` (`muestra`) | `Protocolo / N` equiv. | `P(OOS 24m > 0)` | `Haircut empírico` | **`Sh OOS calibrado`** | Palanca de mayor ROI hoy |
| :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **`Carril2_Sell16`** | `1.06` (`HO_63m_abierto`) | `P5_EdgeLab_Full` (`K=16, A=5`) | `100.0%` | `0.379` | **`0.65`** | Ya maduro; sumar N_assets (Macro RP / Cripto OFI) sube P(OOS>0) y reduce MDD. |
| **`Cripto_OFI_Canasta`** | `0.93` (`Pre_32m+HO_18m`) | `P3+P4` (`K=2, A=25`) | `85.7%` | `0.189` | **`0.441`** | Aumentar N_strats ortogonales cripto (K=2 -> K=5..10 con CM4/XSMOM) sube Sh OOS de ~0.68 a ~0.88. |
| **`CM4_Flow_Efficiency_14d`** | `1.38` (`DR_51m+Pre_32m`) | `P4_MultiAsset_Transfer` (`K=1, A=25`) | `85.7%` | `0.312` | **`0.431`** | Combinar CM4 con OFI1 (corr=-0.041 en Spot) antes de abrir A5; evita riesgo K=1 (ver Port_K1 7-12m=-0.84). |
| **`Pool_20y_3F_TradFi`** | `1.07` (`DR_186m`) | `P5_EdgeLab_Full` (`K=3, A=18`) | `100.0%` | `0.379` | **`0.406`** | Subir K=3 -> K=8..10 patas macro D1 decorrelacionadas (Eje 1: K=3->10 sube Sh OOS +0.25). |
| **`CME_Intradia_TR_INTRA8`** | `0.6` (`Dev_cauta`) | `H1_K10_Decorr` (`K=8, A=4`) | `71.4%` | `0.164` | **`0.448`** | Sumar activos H1 más allá de 4 índices CME (N_eff H1 hoy tope=5.44) y evitar regen <24m. |
| **`Meta_Motor_vNext_Propuesto`** | `1.81` (`Simulado_IS`) | `P5 + Arch_Balanced` (`K=15, A=27`) | `100.0%` | `0.417` | **`1.096`** | Operar el motor completo K=10-25 decorrelacionado multi-arquetipo y no sobre-regenerar (<24m). |

## 3. Documentos de Detalle por Módulo
- Arquitectura y bitácora: [ARQUITECTURA_MODULOS.md](ARQUITECTURA_MODULOS.md)
- Módulo 2 (4 ejes de `N` y protocolos `P1..P5`): [M2_LEYES_N_Y_PROTOCOLOS.md](M2_LEYES_N_Y_PROTOCOLOS.md)
- Módulo 3 (predictores causales, half-life y regeneración): [M3_PREDICTORES_DECAIMIENTO_REGIMEN.md](M3_PREDICTORES_DECAIMIENTO_REGIMEN.md)

Diagnóstico de grilla: no aplica — meta-simulación walk-forward causal de protocolos congelados sin optimización sobre tramos futuros.
Episodios: evaluado en `7` orígenes (`2012..2024`) y serie continua `2012–2026-09` (`DESC+REP` A5); `HOLDOUT A5` (`1.403` días) sellado en `NaN`.

Aporte al referente: calibra empíricamente el valor del motor EdgeLab (`+0,70` neto vs `-0,31` del azar), fija `K* = 10–25` decorrelacionado multi-activo con regeneración lenta (`>= 24m`) y cuantifica la confianza realista de cada frente actual en 0.0s.
