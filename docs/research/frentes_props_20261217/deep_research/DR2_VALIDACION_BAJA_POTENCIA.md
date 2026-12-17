# Validación cuantitativa con baja potencia

Estado: REFERENCIA EXTERNA (deep research de Gemini, pedido por Nico con el prompt 2 de PROMPTS_DEEP_RESEARCH_2_Y_3.md; convertido de `Validación Cuantitativa con Baja Potencia.docx` el 2026-12-17). El código Python perdió la sangría al convertir; las fórmulas en Office Math no se exportaron. No es evidencia de EdgeLab: toda afirmación se verifica antes de usarla.

## Validación de ventajas de trading con muestra chica y potencia baja: guía escéptica para el protocolo S3

### Resumen ejecutivo y las 5 acciones recomendadas

Una pista intradía en perpetuos cripto como S3 (comprar caídas horarias >4 desvíos con volumen 3× el normal en el top 20, ~36 operaciones/mes, +30 pb netos por operación, t = 1,0 en 39 meses de descubrimiento, Sharpe anualizado implícito de 0,555) no puede confirmarse de manera aislada mediante una prueba de hipótesis binaria tradicional dentro de un presupuesto de 12 a 30 meses fuera de muestra [1]. La aritmética muestral impone un límite duro: distinguir un Sharpe real de 0,50–0,55 frente a cero con 80 % de potencia a nivel unilateral α = 0,10 requiere 15,0 a 18,1 años bajo normalidad i.i.d. y 22,2 a 26,6 años (266 a 319 meses) bajo colas gruesas, asimetría negativa y autocorrelación moderada [1]. Además, al surgir de un proceso que evalúa cientos de hipótesis al año, un t = 1,0 tiene una tasa de descubrimiento falso local (local FDR) de 73,5 % a 86,2 % bajo tasas base realistas (π₀ = 80–90 % de hipótesis nulas) y exige una contracción bayesiana de 75 % a 87 % hacia un Sharpe esperado posterior de 0,07–0,14 [1].

El consenso emergente de la literatura de 2023–2026 —desde el marco generalizado de Sharpe de López de Prado, Lipton y Zoonekynd (2025/2026) y la teoría de e-procesos de Ramdas, Wang y Grünwald (2024–2026), hasta la ley de conservación de validación temporal de Li (2026) y los contraejemplos formales sobre fallas de Benjamini-Hochberg bajo dependencia correlacionada de Dobriban (2026) y Lei (2026)— es claro: ningún ajuste inferencial crea potencia donde falta horizonte temporal [2]. El problema de S3 debe replantearse abandonando el salto binario («confirmar al 5 % → operar al 100 %, o descartar») para combinar higiene de errores estándar por episodio, agregación de evidencia ortogonal o alfa incremental y decisión económica continua bajo incertidumbre de parámetros [1].

#### Las 5 acciones recomendadas para tu sistema y para S3

Auditar el error estándar de S3 en DESC antes de gastar un solo mes de réplica (costo de muestra cero): Verificar que t = 1,0 no provenga de un cálculo a nivel de operación individual (que subestima el error estándar en ~3× ante cascadas simultáneas de liquidación y dispara los falsos positivos a 32,8–51,5 % [1]). Recalcular en DESC con retornos mensuales agregados, el estimador HAR de cosenos de igual peso (EWC; Lazarus et al., 2018) y error estándar jackknife agrupado por día/episodio (CRV3; MacKinnon, Nielsen y Webb, 2023), junto con un barrido de slippage adicional (+0 a +30 pb) y la correlación condicional con tu cartera confirmada [11]. Si el t robusto cae por debajo de 0,70 o si +15 pb de fricción extra anulan el edge, archivar S3 sin abrir REP ni holdout.

No abrir el holdout sellado por una pista aislada con t = 1,0 ni fragmentar los 30 meses OOS sin motivo: Tu compuerta actual en dos etapas (12m REP → 18m HO) reduce la potencia sobre S3 a apenas 5,1–7,3 % y deja una FDR posterior de 52,1–65,0 % bajo π₁ = 10 % [1]. Para hipótesis pre-registradas sin ajuste intermedio, consolidar una única apertura de 30 meses o evaluar S3 mediante una de dos pruebas más informativas: (a) test de spanning / alfa incremental contra tu cartera confirmada si S3 aporta diversificación real (con ρ = −0,15 frente a una cartera de SR = 1,50, la potencia en 30 meses sube a 43,9 % [1]); o (b) canasta pre-registrada de K = 4–6 mecanismos económicamente distintos y de baja correlación (ρ̄ ≤ 0,20), jamás variantes de una misma regla, ya que contaminar la canasta por debajo del punto de equilibrio de pureza diluye la potencia [1].

Reemplazar BH al 10 % por e-BH o control jerárquico empírico de Bayes, y no rellenar con historia cripto anterior: Preprints formales de 2026 muestran que BH no controla el FDR nominal bajo tests gaussianos correlacionados (inflación de al menos 1,21× a q = 0,10 en dos colas y mayor en una cola con dependencia negativa [5]). Tampoco sumes historia cripto previa no vista (pre-2021) al test confirmatorio: dada la compresión documentada de ineficiencias en perpetuos [14], añadir 24 meses de un régimen viejo con SR = 0,9–1,2 infla los falsos positivos de una estrategia hoy muerta de 10 % a 33,2–44,0 % [1]. Usá la historia previa únicamente como diagnóstico cualitativo separado.

Si S3 supera la auditoría microestructural, validar ejecución en micro-live (3–5 % de vol anual objetivo) y reemplazar el salto binario por tamaño continuo: El valor esperado de la información muestral (EVSI) de esperar 12 meses en paper trading es minúsculo (4–6 % del EVPI) [1], porque un año adicional apenas mueve la posterior del Sharpe pero oculta el verdadero riesgo de S3: el slippage durante cascadas de 4σ [16]. Desplegar micro-capital equivalente a ~6–10 % del Kelly plug-in (3–5 % de volatilidad anualizada, acorde con el óptimo bayesiano ajustado por colas gruesas [1]) durante 2–3 meses (~60–100 operaciones) para medir ejecución real; si la fricción supera en >15 pb al backtest, cortar de inmediato.

Sustituir e-procesos continuos por confirmación en 2 hitos pre-registrados y monitoreo de degradación con e-SR: Para SR = 0,50–0,55, un e-proceso continuo tarda una mediana de 155–182 meses (13–15 años) en cruzar E ≥ 10 y entrega solo 15,1 % de potencia en 36 meses (18m HO + 18m forward) [1]. Para confirmar en vivo tras el holdout, un diseño grupal secuencial de 2 miradas (p ≤ 0,0634 por mirada para α nominal total = 0,10) eleva la potencia a 38,1 % [1]. Para cortar estrategias degradadas sin matar prematuramente las buenas, emplear un e-detector Shiryaev-Roberts (e-SR) (Shin, Ramdas y Rinaldo, 2024) sobre H₀: SR ≥ 0,25–0,30 con ARL ≥ 90–120 meses, que reduce los cortes falsos de estrategias reales desde 34,1 % (stop por drawdown) a 7,6 % [1].

Nota sobre Google Drive y etiquetas epistémicas: No dispongo de acceso a Google Drive ni herramientas para guardar archivos en tu cuenta. Como alternativa directa, al final del informe incluyo un Catálogo descargable de papers con todos los enlaces verificados (arXiv, SSRN, JRSS, Princeton, Duke, CBS, CWI, EconStor) para guardarlos en tu carpeta. Cada bloque distingue entre [Evidencia sólida] (teoremas, revistas arbitradas o resultados Monte Carlo convergentes), [Evidencia débil] (preprints no arbitrados basados en simulaciones, revistas estudiantiles, blogs técnicos o heurísticas validadas en un solo activo) y [Opinión estadística] (criterio aplicado para tu protocolo).

### 1. Potencia estadística en backtests financieros y elección del error estándar

#### El muro matemático de la potencia frente a un Sharpe de 0,5

[Evidencia sólida] Un resultado estructural —no superable aumentando la frecuencia de muestreo— gobierna toda validación cuantitativa: la precisión con la que se estima el retorno medio y el Sharpe anualizado depende del horizonte temporal total en años, no de cuántas barras horarias se subdivida ese lapso (Merton, 1980 [18]; Lo, 2002 [20]). Bajo retornos i.i.d. normales de longitud T períodos con Sharpe por período SR, el error estándar asintótico del estimador plug-in es [20]. Sin embargo, los retornos financieros —y en particular las estrategias contrarian sobre caídas de perpetuos cripto— exhiben asimetría negativa, curtosis severa y dependencia serial [2].

Mertens (2002), Christie (2005) y Bailey y López de Prado (2012) extendieron la varianza asintótica a retornos estacionarios no normales en función de la asimetría γ₃ y la curtosis bruta γ₄ (donde una normal tiene γ₄ = 3, no curtosis en exceso) [20]. Recientemente, López de Prado, Lipton y Zoonekynd (2025/2026) (Journal of Portfolio Management, abril 2026; SSRN 5520741) derivaron mediante el método delta funcional una aproximación cerrada que incorpora conjuntamente autocorrelación de primer orden ρ, asimetría γ₃ y curtosis bruta γ₄ [2]:

Sobre el índice compuesto de hedge funds (enero de 1990 a noviembre de 2025), López de Prado et al. (2026) reportan un Sharpe estimado de 0,456 con desviación estándar corregida de 0,379 frente a 0,214 bajo el supuesto i.i.d. normal: ignorar no-normalidad y correlación serial subestima el error estándar en 43 % [2]. Asimismo, es crucial separar el Minimum Track Record Length (MinTRL) de Bailey y López de Prado (2012) —que calcula el mínimo de observaciones para alcanzar significancia (z_α) si el Sharpe observado se mantuviera idéntico, lo cual corresponde aproximadamente a 50 % de potencia— del tamaño muestral para lograr una potencia real de 80 % [1]: donde  denota el corchete de varianza generalizada evaluado en el Sharpe mensual [1].

En tu pista S3, con T = 39 meses de DESC y t = 1,00, el Sharpe anualizado implícito es exactamente 0,5547 (Sharpe mensual = 0,1601) [1]. Nuestros cálculos reproducen tus cifras bajo normalidad i.i.d. a nivel unilateral α = 0,10: en 12 meses de réplica la potencia es 15,8 % (efecto a la mitad, SR = 0,277) a 23,5 % (efecto entero, SR = 0,555), y en 30 meses (réplica + holdout) es 20,0 % a 34,4 % [1]. La tabla siguiente muestra los meses, años y operaciones (a 36/mes) necesarios para distinguir un Sharpe de 0,50 o 0,55 de cero, junto con la duración para 50 % de potencia (y el MinTRL de Bailey y López de Prado, que suma +1 y evalúa la varianza en SR observado) [1].

Fuente: Cálculos analíticos basados en la varianza generalizada de López de Prado, Lipton y Zoonekynd (2026) y el MinTRL de Bailey y López de Prado (2012) [1].

#### La señal diagnóstica oculta en S3: clustering de liquidaciones en perpetuos

[Evidencia sólida + Opinión estadística] Tus propios números de S3 encierran una pista reveladora: con 36 operaciones/mes (~432/año) y +30 pb netos por operación, si las operaciones fueran independientes, un Sharpe anualizado de 0,555 implicaría un Sharpe por operación de 0,0267 y una desviación estándar por operación de 11,24 % (1.124 pb) [1]. Esa dispersión es inusualmente alta para un horizonte intradía, salvo que refleje lo que la literatura de derivados cripto documenta ampliamente sobre los perpetuos: comovimiento extremo y cascadas sincronizadas de liquidación (Soska et al., 2021; He, Manela, Ross y von Wachter, 2022/2026; Liu, Tsyvinski y Wu, 2022 [15]). En la misma dirección —como evidencia descriptiva adicional de menor jerarquía—, un estudio reciente sobre 55.129 barras horarias de Binance 2020–2026 en NHSJS (Naredla, 2026; [Evidencia débil]) reporta curtosis en exceso de 28,6 a 161,7 en bases, retornos y tasas de funding impulsadas por episodios coordinados de liquidación [26].

Cuando Bitcoin sufre una caída horaria >4σ con 3× volumen, no dispara una señal aislada: activa simultáneamente 10 a 18 de los 20 perpetuos con correlación intra-episodio muy alta [15]. Si un episodio agrupa m = 10 operaciones con correlación ρ = 0,75, el factor de inflación de varianza (efecto Moulton) es 1 + (m − 1)ρ = 7,75, lo que multiplica el error estándar real por 2,78× [29]. Tus ~1.400 operaciones en 39 meses no constituyen 1.400 observaciones independientes; representan probablemente 150 a 240 episodios de estrés, con tamaños de clúster fuertemente asimétricos [1].

#### Efecto de heterocedasticidad, colas gruesas, autocorrelación y clustering sobre el estimador de SE

[Evidencia sólida] La econometría aplicada reciente permite jerarquizar los estimadores de error estándar y detectar dónde fallan en muestras cortas:

La autocorrelación rompe tanto los errores estándar clásicos como el Newey-West de libro de texto. Lazarus, Lewis, Stock y Watson (2018) (JBES) demostraron que usar el truncamiento convencional S ≈ 0,75 T^(1/3) junto con valores críticos normales produce graves sobre-rechazos en muestras finitas: con T = 200 y persistencia ρ = 0,5–0,7, un test al 5 % nominal rechaza 11,4–18,0 % de nulos [12]. Su recomendación práctica es usar estimadores Heteroskedasticity and Autocorrelation Robust (HAR) con ventanas largas y críticos fixed-b, en particular Equal-Weighted Cosine (EWC) con ν = ⌊0,4 T^(2/3)⌋ términos coseno y distribución exacta t_ν (en T = 200 reduce el tamaño empírico a 7,1–9,7 %, y en nuestra simulación cripto de T = 39 selecciona ν = 4 y logra 10,3 % al 10 % nominal y 5,7 % al 5 %) [1]. Nuestra simulación expone además una trampa muy común: aplicar la regla de ancho de banda largo de Newey-West (S = ⌈1,3 T^(1/2)⌉ = 9) con valores críticos normales en lugar de críticos fixed-b empeora la distorsión (14,6 % al 10 % nominal y 10,0 % al 5 %) [1].

El clustering de eventos con tamaños desiguales exige agrupar al nivel donde cesa la correlación contemporánea (episodio de crash o día calendario) y verificar el número efectivo de clústeres G* de Carter, Schnepel y Steigerwald (2017) (Petersen, 2009; Cameron, Gelbach y Miller, 2011; MacKinnon, Nielsen y Webb, 2023) [13]. Para una media muestral bajo el peor caso de correlación intra-clúster ρ = 1, este indicador se reduce a . En nuestra simulación S3, G = 233 episodios caen a G₁ = 154 y G = 184 días caen a G₁ = 116; cuando unos pocos días de pánico dominan el recuento, los errores agrupados estándar (CRV1) sobre-rechazan [1]. El jackknife por clúster (CRV3) y el wild cluster bootstrap (MacKinnon et al., 2023) mejoran la inferencia con pocos clústeres o tamaños heterogéneos, aunque agrupar solo por episodio o día no corrige la persistencia AR(1) entre episodios de días consecutivos (en la simulación, Event CRV3 y Day CRV1 aún rechazan 13,0–13,3 % a α = 0,10) [1].

El bootstrap por bloques studentizado domina sobre el bootstrap i.i.d. y sobre los HAC asintóticos en presencia de colas pesadas y volatilidad condicional (GARCH). Ledoit y Wolf (2008) mostraron que el bootstrap circular por bloques studentizado (o el stationary bootstrap con longitud geométrica de Politis y Romano, 1994, calibrado con Patton, Politis y White, 2009) supera a los métodos asintóticos en muestras finitas no normales [30]. Por el contrario, el bootstrap i.i.d. destruye la dependencia temporal y colapsa ante AR(1) positiva —un resultado confirmado por una auditoría Monte Carlo reciente (Canli, 2026; [Evidencia débil] working paper), donde el bootstrap i.i.d. rechazó 19,65 % de nulos al 5 % nominal con φ = 0,2 [33]. En nuestra simulación de 39 meses, el stationary bootstrap studentizado sobre retornos mensuales (b = 3) logra 11,0 % al 10 % nominal y 6,4 % al 5 % [1].

[Opinión estadística] Jerarquía recomendada de estimadores para S3: Como estándar confirmatorio primario, agregá el P&L a retornos mensuales de cartera (absorbiendo de raíz todo el clustering intradía y transversal dentro del mes) y reportá simultáneamente el test t mensual (t₃₈ en DESC), EWC HAR (ν = ⌊0,4 T^(2/3)⌋ con críticos t_ν) y stationary block bootstrap studentizado (b = 2–3 meses, B ≥ 5.000 réplicas). Como diagnóstico complementario por operación, utilizá CRV3 jackknife agrupado por día calendario junto con G*₁; una brecha grande entre el t mensual y el t agrupado por día delata heterocedasticidad severa entre meses calmos y meses de liquidación [1].

#### Código Python reproducible (Sección 1: potencia generalizada y auditoría de SE, sin scipy)

import math

import numpy as np

import pandas as pd

def norm_cdf(x):

return 0.5 * (1.0 + np.vectorize(math.erf)(np.asarray(x, float) / math.sqrt(2.0)))

def norm_ppf(p):

# Aproximación racional de Acklam (error < 1.15e-9)

p = np.atleast_1d(np.asarray(p, float))

a = [-3.969683028665376e1,  2.209460984245205e2, -2.759285104469687e2,

1.383577518672690e2, -3.066479806614716e1,  2.506628277459239e0]

b = [-5.447609879822406e1,  1.615858368580409e2, -1.556989798598866e2,

6.680131188771972e1, -1.328068155288572e1]

c = [-7.784894002430293e-3, -3.223964580411365e-1, -2.400758277161838e0,

-2.549732539343734e0,   4.374664141464968e0,   2.938163982698783e0]

d = [ 7.784695709041462e-3,  3.224671290700398e-1,  2.445134137142996e0,

3.754408661907416e0]

x = np.empty_like(p)

lo, hi = p < 0.02425, p > 1.0 - 0.02425

mid = (~lo) & (~hi)

if np.any(lo):

q = np.sqrt(-2.0 * np.log(p[lo]))

x[lo] = (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)

if np.any(mid):

q = p[mid] - 0.5; r = q * q

x[mid] = (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1.0)

if np.any(hi):

q = np.sqrt(-2.0 * np.log(1.0 - p[hi]))

x[hi] = -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)

return float(x[0]) if x.size == 1 else x

def sharpe_var_factor(sr_m, skew=0.0, kurt_raw=3.0, rho1=0.0):

"""Varianza asintótica generalizada de López de Prado, Lipton & Zoonekynd (2026)."""

return ((1 + rho1)/(1 - rho1)

- ((1 + rho1 + rho1**2)/(1 - rho1**2)) * skew * sr_m

+ ((1 + rho1**2)/(1 - rho1**2)) * ((kurt_raw - 1.0)/4.0) * sr_m**2)

def months_needed_power(sr_ann, power=0.80, alpha=0.10, skew=0.0, kurt_raw=3.0, rho1=0.0):

sr_m = sr_ann / math.sqrt(12.0)

f0 = sharpe_var_factor(0.0, skew, kurt_raw, rho1)

f1 = sharpe_var_factor(sr_m, skew, kurt_raw, rho1)

return ((norm_ppf(1 - alpha)*math.sqrt(f0) + norm_ppf(power)*math.sqrt(f1)) / sr_m) ** 2

def ewc_har_t(x):

"""Lazarus, Lewis, Stock & Watson (2018) Equal-Weighted Cosine HAR t-stat y g.l. nu."""

T = len(x)

nu = max(2, int(math.floor(0.4 * T**(2.0/3.0))))

xc = x - np.mean(x)

j = np.arange(1, nu + 1)[:, None]

basis = math.sqrt(2.0 / T) * np.cos(math.pi * j * (np.arange(T)[None, :] + 0.5) / T)

lrv = np.mean((basis @ xc)**2)

se = math.sqrt(max(lrv, 1e-12) / T)

return float(np.mean(x) / se), se, nu

def crv3_jackknife_se(y, cluster_ids):

"""CRV3 leave-one-cluster-out jackknife SE y clusters efectivos G*_1 (MacKinnon et al. 2023)."""

y = np.asarray(y, float)

n, ybar = len(y), np.mean(y)

_, inv = np.unique(cluster_ids, return_inverse=True)

G = int(inv.max()) + 1

n_g = np.bincount(inv)

s_g = np.bincount(inv, weights=y - ybar)

ybar_loo = ybar - s_g / (n - n_g)

se_crv3 = math.sqrt(((G - 1.0) / G) * np.sum((ybar_loo - np.mean(ybar_loo))**2))

g_star = float((np.sum(n_g)**2) / np.sum(n_g**2))

return se_crv3, G, g_star

print("Meses para 80% potencia (SR=0.50, a=0.10):")

print("  i.i.d. Normal :", round(months_needed_power(0.50, 0.80, 0.10), 1))

print("  Cripto real.  :", round(months_needed_power(0.50, 0.80, 0.10, -1.5, 12.0, 0.15), 1))

### 2. Corrección por selección: cuánto achicar un t = 1,0 elegido entre N candidatas

#### Por qué BH al 10 % por familia no protege un t = 1,0 en una fábrica de cientos de hipótesis

[Evidencia sólida] Cuando evaluás cientos de hipótesis por año y retenés una pista con t = 1,0 (p unilateral = 0,1587 en test individual), el valor está doblemente contaminado por selección y ruido. Además, dos resultados matemáticos recientes (preprints de julio y agosto de 2026) revelan vulnerabilidades estructurales en tu actual control Benjamini-Hochberg (BH) al 10 % por familia:

En primer lugar, BH falla en controlar el FDR nominal bajo dependencia gaussiana arbitraria. Contrariamente a una conjetura sostenida durante años (Benjamini, 2010), Dobriban (julio de 2026) construyó un modelo factorial de tests gaussianos de dos colas con certificado riguroso de aritmética de intervalos que demuestra que BH excede su nivel nominal (FDR > 0,0104 a q = 0,01) [5]. Un mes después, Lei (agosto de 2026) estableció cotas inferiores explícitas para todo q ∈ (0, 1): en dos colas, la inflación relativa alcanza 1,2094× a q = 0,10 (FDR ≥ 12,09 %) y 1,2571× a q = 0,05 (FDR ≥ 6,29 %) [7]. En tests unilaterales, BH sí conserva validez si todas las correlaciones entre nulos y las demás hipótesis son no negativas (condición PRDS de Benjamini y Yekutieli, 2001), pero si existen correlaciones negativas entre estrategias nulas y genuinas —común al comparar reglas long/short o momentum contra reversión—, Lei (2026) demuestra una inflación aún mayor que escala como [7]. Recurrir a Benjamini-Yekutieli (2001) restaura la garantía bajo dependencia arbitraria dividiendo q por el número armónico c(m) ≈ ln(m) + 0,577 (5,19× para m = 100), pero aniquila la potencia [34].

En segundo lugar, BH sufre efecto arrastre (piggybacking): cuando varias variantes fuertes de una familia son rechazadas, la recta paso arriba se relaja y deja entrar candidatos marginales en la frontera [36]. Y finalmente, controlar el FDR no responde la pregunta operativa central: cuál es el Sharpe verdadero esperado tras observar t = 1,0 para decidir presupuesto de riesgo y uso del holdout [37].

#### Comparación sistemática de los métodos de corrección por selección

[Evidencia sólida + Evidencia débil] La siguiente tabla contrasta los principales métodos de ajuste por selección —incluidos los aportes de 2023–2026—, sus supuestos críticos y dónde quiebran en series financieras reales:

#### ¿Cuánto hay que achicar un t = 1,0 elegido entre N candidatas?

[Evidencia sólida] Las dos tablas siguientes cuantifican el ajuste exacto para S3 (Sharpe anual bruto = 0,555 en T = 39 meses, error estándar bajo nula = 0,555) bajo los enfoques frecuentistas extremos y bajo modelos bayesianos empíricos [1].

A. Criterios frecuentistas de selección extrema (DSR y Harvey-Liu) para t = 1,0 en 39 meses:

Fuente: Cálculo analítico exacto con el Teorema de Estrategia Falsa (Bailey & López de Prado, 2014; López de Prado et al., 2026) y Haircut Sharpe (Harvey & Liu, 2015) [1].

B. Contracción Bayesiana Empírica (Shrinkage) para un candidato con t = 1,0 (SR bruto = 0,555, s = 0,555):

En el modelo jerárquico de Jensen, Kelly y Pedersen (2023), con prior continuo , la media posterior se encoge según [9]. Sin embargo, mientras Chen y Zimmermann (2023) estiman un achique promedio de solo 10–15 % para anomalías académicas ya publicadas con t > 2–3 [51], en un sistema propietario que testea cientos de ideas por año predomina una gran masa de hipótesis nulas. Un modelo Spike-and-Slab —fracción π₀ estrictamente nula y fracción 1 − π₀ con ventaja genuina — refleja con mucha mayor fidelidad tu problema real [1]:

Fuente: Cálculos bayesianos exactos verificados mediante simulación Monte Carlo sobre N = 100 candidatas [1].

En nuestra simulación Monte Carlo de selección entre N = 100 candidatas en 39 meses (donde una fracción π₁ = 5–15 % posee Sharpe real centrado en 0,55), un candidato observado cerca de t = 1,0 (rango 0,9–1,1) tiene un Sharpe verdadero medio de 0,040 (π₁ = 5 %, achique de 93 %) a 0,117 (π₁ = 15 %, achique de 79 %), prácticamente invariante a la correlación transversal (ρ = 0 frente a ρ = 0,5) [1]. Para el ganador máximo (argmax), el estimador James-Stein hacia la media global (Pav, 2026) reduce el RMSE de 1,29 (bruto) a 0,42 bajo independencia (π₁ = 5 %), aunque su ventaja cae a 0,72 vs 0,89 cuando un factor común de correlación ρ = 0,5 mueve conjuntamente a toda la familia [1].

[Opinión estadística] Regla práctica de achique para S3: Si S3 proviene de una búsqueda puramente exploratoria entre cientos de reglas, debés achicar su Sharpe en 80–90 % (hasta 0,06–0,11). Si cuenta con una hipótesis microestructural pre-registrada plausible (absorción de cascadas forzadas de liquidación en perpetuos, subclase donde tu tasa base histórica alcance π₁ ≈ 20 %), el achique defendible sigue siendo de ~75 % (Sharpe esperado posterior ≈ 0,14), muy por encima del recorte arbitrario de 50 % que suele usarse en la industria [1].

#### Código Python reproducible (Sección 2: Empirical Bayes Spike-and-Slab y James-Stein de Pav 2026)

import math

import numpy as np

def norm_pdf(x):

return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)

def spike_slab_posterior(sr_obs, se_sr, pi0=0.80, mu1=0.50, tau1=0.30):

"""Posterior Bayesiana exacta bajo prior: pi0 * delta_0 + (1-pi0) * N(mu1, tau1^2)."""

f0 = norm_pdf(sr_obs / se_sr) / se_sr

v1 = se_sr**2 + tau1**2

f1 = norm_pdf((sr_obs - mu1) / math.sqrt(v1)) / math.sqrt(v1)

p_h0 = (pi0 * f0) / (pi0 * f0 + (1.0 - pi0) * f1)

p_h1 = 1.0 - p_h0

post_var1 = 1.0 / (1.0 / se_sr**2 + 1.0 / tau1**2)

post_mean1 = post_var1 * (sr_obs / se_sr**2 + mu1 / tau1**2)

post_mean = p_h1 * post_mean1

post_sd = math.sqrt(max(0.0, p_h1 * (post_var1 + post_mean1**2) - post_mean**2))

return {"post_mean_sr": post_mean, "post_sd": post_sd,

"shrink_pct": 100.0 * (1.0 - post_mean / sr_obs), "local_fdr": p_h0}

def pav_james_stein_max(obs_sr_vec, se_sr):

"""Estimador James-Stein post-selección de Pav (2026, arXiv:2606.01650)."""

x = np.asarray(obs_sr_vec, float)

k = len(x)

xbar = np.mean(x)

ss = np.sum((x - xbar)**2)

sv = max(0.0, 1.0 - ((k - 2.0) * se_sr**2) / max(ss, 1e-12))

return float(xbar + sv * (np.max(x) - xbar))

se_39m = 1.0 / math.sqrt(39.0 / 12.0)  # 0.5547

for pi0 in [0.50, 0.80, 0.90]:

res = spike_slab_posterior(0.5547, se_39m, pi0=pi0, mu1=0.50, tau1=0.30)

print(f"pi0={pi0:.2f} -> E[SR]={res['post_mean_sr']:.3f} (achique {res['shrink_pct']:.0f}%), local FDR={res['local_fdr']*100:.1f}%")

### 3. Confirmación secuencial, e-procesos y combinación con un holdout sellado

#### Fundamentos (2023–2026): e-values, supermartingalas, GRO/GROW y confidence sequences

[Evidencia sólida] Un e-valor (e-variable)  para una nula compuesta  satisface  para todo  (Vovk y Wang, 2021; Ramdas et al., 2023; Grünwald, de Heide y Koolen, 2024; Ramdas y Wang, 2025) [4]. Un e-proceso  adaptado a la filtración  cumple  en cualquier tiempo de parada  dependiente de los datos (en particular, toda supermartingala no negativa con ). Por la desigualdad de Ville, rechazar en cuanto  garantiza control de error Tipo I válido en todo momento (anytime-valid):

Su dual son las secuencias de confianza (confidence sequences, CS), intervalos  con cobertura uniforme en todo  (Howard et al., 2021; Wang y Ramdas, 2023 para medias de colas pesadas estilo Catoni; Waudby-Smith y Ramdas, 2024 mediante apuestas acotadas) [58]. En el marco Safe Testing (Grünwald et al., 2024), el criterio óptimo equivalente a la potencia es GRO (Growth-Rate Optimal, maximizar , que iguala la divergencia de Kullback-Leibler) y su versión minimax GROW cuando se desconoce la magnitud de la alternativa [4].

Para evaluar retornos mensuales con varianza desconocida (H₀: δ = μ/σ ≤ 0), destacan tres construcciones de 2023–2026:

E-proceso t invariante a escala (mezcla sobre alternativas δ₊ > 0): Pérez-Ortiz et al. (2024), Wang y Ramdas (2024) y Grünwald y Koolen (2025) demostraron que la razón de verosimilitudes de la estadística t no central (definida sobre los invariantes maximales ) es una supermartingala válida para la nula compuesta unilateral δ ≤ 0 bajo datos gaussianos i.i.d. [61]. Promediar sobre una grilla discreta de alternativas δ₊ ∈ {0,08; 0,15; 0,25; 0,40} (Sharpe anual 0,28–1,39) produce un e-proceso de mezcla operable sin conocer δ ni σ [1].

Supermartingala auto-normalizada simétrica (de la Peña, 1999; Howard et al., 2021): , que tolera colas pesadas simétricas, pero pierde garantías si la nula presenta fuerte asimetría negativa o autocorrelación [1].

E-proceso de apuestas acotado (betting martingale) libre de modelo (Waudby-Smith y Ramdas, 2024; Wang, Wang y Ziegel, 2026 E-backtesting, Management Science): Si tu estrategia cuenta con un tope duro real de pérdida mensual X_t ≥ −c (por ejemplo, un stop de riesgo mensual de −3,5σ o −4σ), entonces para toda apuesta predecible f_s ∈ [0, 1/c) adaptada a la historia previa:

constituye una supermartingala exacta bajo  sin supuestos de normalidad, simetría ni homocedasticidad [59]. (Advertencia crítica: jamás recortes artificialmente datos históricos en −c si en vivo la pérdida puede traspasar ese límite, porque el truncamiento unilateral sesga al alza la media y destruye la validez).

#### ¿Cuánto tardan en rechazar en promedio con un Sharpe real de 0,5?

[Evidencia sólida] Los e-procesos resuelven el espiado continuo, pero no alteran la relación señal-ruido. Según la aproximación asintótica de Grünwald et al. (2024), el tiempo esperado de parada  hasta cruzar 1/α bajo un desvío mensual  satisface [4]:

Para SR = 0,50, eso implica una media asintótica de 221 meses (18,4 años) a α = 0,10 (E ≥ 10) y 288 meses (24,0 años) a α = 0,05 (E ≥ 20) aun conociendo σ y SR exactos [4]. Incluso bajo parada truncada optimizada para 80 % de potencia en la familia gaussiana ( con techo ; Grünwald et al., 2024 [4]), un Sharpe de 0,50 exige ~239 meses en promedio y un techo de ~412 meses. Con varianza desconocida, Wang y Ramdas (2024) probaron además que el ancho minimax de toda secuencia de confianza t escala inevitablemente como [62]. Nuestra simulación Monte Carlo de 3.000 trayectorias mensuales (censurada a 360 meses; nótese que la media censurada a 360m es menor que la media teórica sin censura por la cola derecha de los tiempos de cruce) confirma la extrema lentitud en horizontes prácticos [1]:

Fuente: Simulación Monte Carlo (3.000 réplicas mensuales, horizonte máximo 360 meses) implementada en Python puro [1].

Sobre mejoras de umbral: Ruodu Wang (2025, arXiv:2408.11307) probó que cuando un e-valor posee densidad decreciente bajo H₀, el umbral puede mejorarse hasta en un factor de 2 (1/(2α) en lugar de 1/α); sin embargo, esa condición aplica a distribuciones de horizonte fijo y no se traslada automáticamente a un e-proceso detenido en cualquier tiempo vía desigualdad de Ville [66].

#### Cómo usarlos sobre un flujo mensual, fijar la parada y combinarlos con un holdout sellado

[Evidencia sólida] Para desplegar un e-proceso sobre retornos mensuales manteniendo su validez estricta, fijá cuatro elementos antes de observar el primer dato nuevo:

Unidad de entrada sin autocorrelación: Ingresá retornos mensuales netos de la cartera (estandarizados ex-ante con la volatilidad de DESC para el betting acotado con tope real de riesgo, o crudos para el e-proceso t invariante a escala) [59]. Si DESC muestra autocorrelación mensual positiva, agregá en bloques bimestrales/trimestrales o aplicá desigualdades empíricas de Bernstein por bloques para series dependientes (Yuan, noviembre de 2026, arXiv:2512.01817 [67]).

Regla de parada pre-registrada: Definí ex-ante el umbral de rechazo E_tot(t) ≥ 1/α (p. ej. 10 para α = 0,10), un horizonte máximo de cierre n_max (24 o 36 meses) y un criterio de futilidad/abandono separado (Sección 6). Gracias al principio de optional continuation, detener antes por futilidad o extender el horizonte más adelante no invalida el control de error Tipo I [4].

Combinación multiplicativa exacta con el holdout sellado: Como el holdout sellado de 18 meses y el flujo futuro en vivo son cronológicamente disjuntos (e independientes bajo una nula de diferencia de martingala), la regla del producto de e-valores independientes (Vovk y Wang, 2021; Ramdas y Wang, 2025 [3]) es exacta y admisible:

Por qué evitar calibradores p-a-e y cuándo conviene un diseño grupal secuencial de 2 miradas: Ramdas y Wang (2025) muestran que convertir el p-valor del holdout a e-valor mediante calibradores (como 0,5 p^(−1/2) o p^(−1/2) − 1) desperdicia evidencia sustancial (por ejemplo, p = 0,01 pasa a e = 9, cuyo p-valor equivalente 1/e es 0,111) [3]. Debés calcular el e-valor nativo E_HO directamente sobre los 18 meses del holdout (en nuestra simulación gaussiana de 18m HO + 36m FW, el producto nativo y el flujo continuo único empatan en 20,1 % de potencia, superando al calibrador p-a-e con 18,0 % [1]). Aún más eficiente para S3: si podés disciplinarte a mirar el test formal en solo 2 hitos (mes 18 al abrir el holdout, y mes 36 tras 18 meses de forward) en vez de permitir parada libre cada mes, un diseño grupal secuencial de 2 miradas (z_c = 1,527, p ≤ 0,0634 por mirada para α nominal total = 0,10) alcanza 38,1 % de potencia en retornos cripto con colas gruesas frente a 15,1 % del e-proceso continuo [1]. La contrapartida es transparente: el e-proceso es mucho más conservador en la práctica (gasta solo 3,1 % de FPR empírico frente al 12,5 % del test grupal secuencial bajo asimetría negativa), por lo que entrega menor FDR (64,9 % vs 74,7 % con π₁ = 10 %) a costa de menos de la mitad de potencia [1].

#### Código Python reproducible (Sección 3: e-proceso t invariante a escala, betting acotado y producto Holdout × Forward)

import math

import numpy as np

def eproc_scale_inv_t_onesided(X, deltas=(0.08, 0.15, 0.25, 0.40)):

"""

E-proceso t invariante a escala de 1 cola (Pérez-Ortiz et al. 2024; Grünwald & Koolen 2025).

X: matriz (n_paths, T) de retornos mensuales. Devuelve E_t en cada mes t=1..T.

"""

X = np.atleast_2d(np.asarray(X, float))

n_sim, T = X.shape

csum, csum2 = np.cumsum(X, axis=1), np.cumsum(X**2, axis=1)

ns = np.arange(1, T + 1)[None, :]

u = csum / np.sqrt(np.maximum(ns * csum2, 1e-18))

E_mix = np.ones((n_sim, T))

z_grid = np.linspace(-7.0, 7.0, 35)

w = np.ones(len(z_grid)); w[1:-1:2] = 4.0; w[2:-2:2] = 2.0

w *= (z_grid[1] - z_grid[0]) / 3.0

for idx in range(1, T):

n = idx + 1

log_I0 = 0.5 * (n - 2) * math.log(2.0) + math.lgamma(0.5 * n)

e_sum = np.zeros(n_sim)

for d in deltas:

a = math.sqrt(n) * d * u[:, idx]

v_star = 0.5 * (a + np.sqrt(a**2 + 4.0 * (n - 1.0)))

v = v_star[:, None] + z_grid[None, :]

log_f = np.where(v > 1e-12, (n - 1.0)*np.log(np.maximum(v, 1e-12)) - 0.5*v**2 + a[:, None]*v, -1e9)

m_log = np.max(log_f, axis=1, keepdims=True)

log_In = m_log[:, 0] + np.log(np.sum(np.exp(log_f - m_log) * w[None, :], axis=1))

e_sum += np.exp(np.clip(-0.5 * n * d**2 + log_In - log_I0, -50.0, 50.0))

E_mix[:, idx] = e_sum / len(deltas)

return E_mix

def eproc_bounded_betting(X_std, loss_cap=3.5, bets=(0.05, 0.10, 0.18, 0.25)):

"""E-proceso libre de modelo para retornos con tope de pérdida real X >= -loss_cap."""

X = np.atleast_2d(np.asarray(X_std, float))

assert np.all(X >= -loss_cap - 1e-9), "loss_cap debe ser un tope real de riesgo, no un recorte artificial"

E = np.zeros_like(X)

for b in bets:

f = min(b, 0.95 / loss_cap)

E += np.exp(np.clip(np.cumsum(np.log(1.0 + f * X), axis=1), -50.0, 50.0))

return E / len(bets)

rng = np.random.default_rng(2026)

dm = 0.55 / math.sqrt(12.0)

X_ho = rng.normal(dm, 1.0, size=(2000, 18))

X_fw = rng.normal(dm, 1.0, size=(2000, 24))

E_tot = eproc_scale_inv_t_onesided(X_ho)[:, -1:] * eproc_scale_inv_t_onesided(X_fw)

print(f"Potencia combinada E_HO * E_FW(24m) >= 10 (SR=0.55): {np.mean(np.max(E_tot, axis=1) >= 10)*100:.1f}%")

### 4. Cómo sumar evidencia sin romper la validez: canastas, spanning, meta-análisis y partial pooling

#### La condición exacta de no-dilución en una canasta y por qué fallan las variantes de una misma regla

[Evidencia sólida] Agrupar K candidatas pre-registradas (estandarizadas a igual volatilidad) en una canasta de pesos iguales con un único test elimina la penalización por multiplicidad, pero solo aumenta la potencia bajo una condición algebraica exacta. Si una fracción p_true ∈ [0, 1] de las K estrategias posee Sharpe real SR₁ > 0, el resto (1 − p_true) es ruido (SR = 0), y la correlación promedio entre pares es ρ̄ ≥ 0, el Sharpe verdadero de la canasta es:

En consecuencia, agrupar en una canasta sube la potencia si y solo si la pureza supera el umbral de equilibrio p*:

Esta relación explica con precisión tu propia observación empírica de que agrupar variantes descorrelacionadas de una misma regla no suma como fuente de ganancia. Por un lado, existe el efecto dilución por contaminación: en una canasta de K = 10 estrategias con ρ̄ = 0,15, el punto de equilibrio es p* = 48,5 % [1]; si solo 2 de 10 tienen señal real (p_true = 20 %), el Sharpe de la canasta se desploma de 0,55 a 0,227 y la potencia a 30 meses cae de 34,0 % a 17,8 % [1]. Por otro lado ([Opinión estadística]), cuando se fabrican variantes «descorrelacionadas» de una misma regla (alterando umbrales de volumen, horarios o subconjuntos de monedas), la baja correlación suele deberse a que cada variante opera sobre subconjuntos disjuntos de eventos. Partir 36 operaciones/mes en 3 variantes disjuntas de 12 operaciones/mes reduce primero el Sharpe individual en ; promediarlas luego solo recupera el Sharpe original en vez de multiplicarlo por . La Ley Fundamental de la Gestión Activa (Grinold y Kahn [69]) solo amplifica el Sharpe cuando se combinan fuentes económicas independientes de información, no particiones de la misma señal.

#### Pruebas de alfa incremental (mean-variance spanning) contra una cartera confirmada

[Evidencia sólida] Si ya operás una cartera confirmada P, la pregunta relevante para S3 no es si tiene Sharpe positivo en solitario, sino si expande la frontera media-varianza de P (Huberman y Kandel, 1987; Gibbons, Ross y Shanken [GRS], 1989; Kan y Zhou, 2012; Barillas y Shanken, 2017; Barillas, Kan, Robotti y Shanken, 2020) [10]. Al regresar el retorno en exceso de la candidata sobre la cartera confirmada, , el incremento del Sharpe al cuadrado es exactamente [10]:

La varianza muestral del alfa estimado incluye el factor GRS por estimación de β:  (Lewellen, 2022; Barillas et al., 2020) [10]. Frente a una cartera confirmada de SR_P = 1,50 (SR mensual = 0,433, factor GRS = 1,1875), la correlación cambia radicalmente tanto el valor económico como la potencia estadística [1]:

Fuente: Fórmulas exactas de spanning / GRS (Gibbons et al., 1989; Barillas et al., 2020; Lewellen, 2022) evaluadas en Python [1].

Si tu cartera confirmada está expuesta a tendencia o carry y S3 absorbe caídas de liquidación con ρ ≤ −0,15, la prueba de alfa incremental sube tu potencia a ~44–49 % y añade ~+0,20 de Sharpe a la cartera total [1]. En cambio, si ρ ≥ +0,25, S3 resulta prácticamente indetectable y económicamente marginal. Dado que en cripto las correlaciones de cola convergen hacia +1 durante crisis de liquidez, el test de spanning debe emplear el estimador de varianza de largo plazo robusto a no-normalidad y heterocedasticidad de Barillas et al. (2020, Ec. A-46–A-48) o bootstrap por bloques de pares (r_{c,t}, r_{P,t}) [10].

#### Meta-análisis entre mercados y partial pooling jerárquico

[Evidencia sólida] El meta-análisis de efectos aleatorios (DerSimonian y Laird, 1986; Higgins y Thompson, 2002) y el partial pooling bayesiano jerárquico (Jensen, Kelly y Pedersen, 2023) permiten tomar prestada precisión entre M mercados o mecanismos emparentados descomponiendo cada alfa verdadero como , con varianza común  y específica [9]. En el modelo de Jensen et al. (2023, Proposición 3, Ec. 19), al acumular N factores/mercados con correlación residual ρ, la varianza posterior asintótica converge a [9]:

Esta fórmula explica dos callejones sin salida en tu universo. Primero, añadir más monedas dentro del top 20 cripto no multiplica la potencia: en cascadas de liquidación, los perpetuos se mueven bajo un factor común de liquidez (ρ muy alto) [15], por lo que el primer término domina y la varianza posterior apenas baja. Segundo, cruzar a mercados tradicionales (futuros de índices, FX, commodities) choca con heterogeneidad estructural τ_w²: a modo de referencia sobre cuánto distorsiona la heterogeneidad entre diseños, un estudio en PNAS (2024) sobre meta-análisis empíricos en ciencias sociales documentó un factor de inflación del error estándar  con mediana 3,36 (rango 1,92–10,44) [74]. Los perpetuos cripto operan 24/7 con motores automáticos de liquidación y pagos de funding cada 8 horas [76], un mecanismo ausente en futuros regulados con cierre diario y circuit breakers. Un partial pooling bien especificado detectará un I² alto y reducirá el préstamo de información casi a cero; forzar un pooling de efectos fijos (τ_w = 0) solo inflaría falsos positivos [9].

### 5. Particiones temporales: conservación, CPCV, walk-forward y presupuesto fijo de meses

#### La «Trinidad Imposible» de la validación temporal (Li, 2026)

[Evidencia sólida — prueba matemática en preprint de 2026] El debate entre walk-forward y Combinatorial Purged Cross-Validation (CPCV; López de Prado, 2018) se había apoyado en simulaciones sobre mercados sintéticos —como Arian, Norouzi Mobarekeh y Seco (2024, Knowledge-Based Systems), quienes hallaron menor PBO y mayor DSR para CPCV frente a walk-forward en un entorno sintético controlado [41]. En septiembre de 2026, Jiayu Li (arXiv:2609.29530) demostró una ley de conservación exacta que delimita formalmente ambos métodos [6].

Para todo esquema de validación sobre T períodos —definiendo suficiencia de entrenamiento α = min_i |R_i|/T, cobertura de test β = |⋃ E_i|/T, masa anti-causal Λ (fracción de entrenamiento posterior al test) y margen anti-causal δ (distancia al punto futuro más cercano usado para entrenar)— el Teorema 1 de Li (2026) demuestra [6]:

Sus implicaciones operativas para tu protocolo son directas. El walk-forward expansivo se ubica sobre la frontera de Pareto estrictamente causal (Λ = 0, α + β = 1): evita toda fuga futura, pero sufre escasez de entrenamiento en los primeros pliegues y menor cobertura de regímenes [6]. Purged K-Fold y CPCV maximizan cobertura (β = 1) pagando en distancia de embargo δ en vez de masa Λ; bajo procesos estacionarios de memoria corta (β-mixing), el sesgo estadístico decae como [6]. Sin embargo, la Proposición 7 y la Observación 4.4 de Li (2026) demuestran que el embargo solo neutraliza la dependencia estacionaria, pero no repara la ruptura de causalidad causada por no estacionariedad o cambios de régimen [6]. Entrenar o seleccionar hiperparámetros con datos de 2025–2026 para evaluar en 2021 mide si el modelo podría haber explicado el pasado conociendo la estructura futura, no si habría generado retornos en tiempo real [6]. Por ello, Purged CV/CPCV sirve como diagnóstico de estabilidad dentro de DESC, pero nunca debe sustituir a tu holdout cronológico sellado [6].

#### Mover meses de la réplica, presupuesto fijo de 30 meses OOS y riesgo de historia previa

[Evidencia sólida] Respecto a alterar tu partición actual (DESC ~58 % = 39m, REP ~17 % = 12m, HO ~25 % = 18m), la evidencia impone tres reglas claras:

No mover meses retroactivamente: Una vez inspeccionado DESC para descubrir S3, reasignar meses desde DESC hacia REP contamina la réplica con sesgo de selección, y mover meses desde REP hacia DESC tras ver un resultado débil equivale a reutilizar el conjunto de validación (Dwork et al., 2015 [81]; en simulaciones ilustrativas de Kinlay, 2026 [Evidencia débil], reevaluar candidatos en una trayectoria fresca y retener el máximo sigue fabricando un Sharpe espurio de 1,36 [44]). Cualquier reequilibrio de los porcentajes DESC/REP/HO (por ejemplo, pasar de 58/17/25 a 50/15/35 para ganar confirmación final a cambio de mayor ruido en descubrimiento) solo es válido ex ante para familias futuras nuevas antes de tocar sus datos.

Tamaño óptimo de la réplica dado un presupuesto fijo de 30 meses OOS (REP + HO = 30m): A diferencia del problema de división predictiva i.i.d. en regresión (Joseph, 2022, cuya razón óptima de entrenamiento/test es √p : 1 [83]), en validación de hipótesis con 30 meses OOS fijos el óptimo depende de si REP filtra múltiples candidatos antes de abrir el holdout [1]:

Fuente: Análisis exacto de potencia de compuertas en dos etapas con presupuesto OOS fijo de 30 meses [1].

Dos conclusiones operativas sobresalen: (a) tu división actual 12m REP / 18m HO ya está sobre el óptimo plano cuando REP actúa como filtro barato (con α₁ = 0,20–0,35 rechaza 65–80 % de los nulos sacrificando solo ~2,3 puntos de potencia frente al test unificado de 30m [1]); y (b) cuando una familia tiene una sola hipótesis pre-registrada y no hacés ninguna selección en REP, unificar 0m / 30m domina estrictamente en potencia (a α = 0,10 entrega 34,4 % frente al 7,3 % de atravesar dos compuertas consecutivas de 0,10 [1]).

Riesgo severo de sumar historia cripto previa no vista (pre-2021): En perpetuos cripto la microestructura cambió profundamente entre 2018–2021 y 2023–2026. He, Manela, Ross y von Wachter (2022/2026) documentan que las desviaciones respecto a precios de no-arbitraje disminuyen progresivamente conforme el mercado madura [14]; un informe de mercado de Sygnum (noviembre de 2026; [Evidencia débil]) destaca además la transformación estructural por los ETFs spot de Bitcoin (~1,29 millones de BTC) y la migración hacia DEXs de perpetuos como Hyperliquid [84], y Naredla (2026; [Evidencia débil]) observa compresión del basis y funding tras la quiebra de FTX [26]. A esto se suma un fuerte sesgo de supervivencia en el universo «top 20» histórico (tokens desaparecidos, migración de liquidez desde BitMEX a Binance; Soska et al., 2021; Liu, Tsyvinski y Wu, 2022 [25]). En nuestra simulación [1], si la ventaja de S3 murió en el régimen actual (SR = 0,0 en los 30 meses modernos) pero agregás 24 meses de historia antigua donde el edge era 0,9 o 1,2, la tasa de falsos positivos de declarar viva una estrategia muerta salta de 10 % a 33,2–44,0 % (y de 5 % a 21,3–30,4 %). Conclusión: no incorpores historia pre-2021 al test confirmatorio moderno; úsala únicamente como chequeo cualitativo auxiliar.

### 6. Decisión bajo potencia baja: valor de la información, bandits, Kelly incierto y abandono

#### Dimensionamiento defendible: Kelly bajo incertidumbre de parámetros y colas gruesas

[Evidencia sólida] Cuando la potencia está estancada en 20–34 %, un filtro binario («pasa p < 0,05 → tamaño lleno; falla → cero») destruye valor en ambas colas: deja pasar pocos edges moderados o sobre-asigna a los falsos positivos [1]. La teoría de decisión bayesiana (Berger; Avramov y Zhou, 2010; Pástor y Veronesi, 2009 [86]) reemplaza el salto binario por una función continua de asignación de riesgo y valoración económica de nueva muestra.

Bajo utilidad logarítmica (Kelly continuo, equivalente a media-varianza con γ = 1), la volatilidad anual objetivo con Sharpe conocido es σ* = SR (55,5 % para SR = 0,555, y 27,7 % en Half-Kelly [88]). Al introducir incertidumbre de estimación, la prescripción cambia drásticamente. En el marco frecuentista de Kan y Zhou (2007), para N = 1 estrategia en T = 39 meses, la parte insesgada del Sharpe mensual al cuadrado es [89]; exactamente en t = 1,0 (donde ), ese término es negativo (−0,00197) [1], empujando el peso óptimo sin prior ni diversificación prácticamente a cero. En el enfoque bayesiano (Avramov y Zhou, 2010; Baker y McHale, 2013 [87]), integrando la incertidumbre posterior (μ_post, v_post) en la varianza predictiva anual (1 + v_post) y aplicando un recorte empírico adicional de ~25 % por colas elípticas gruesas —consistente con la extensión de Kan-Zhou a distribuciones elípticas, que encuentra pesos óptimos de cartera media-varianza 24 % menores en promedio que bajo normalidad [8], y con la restricción convexa de drawdown de Busseti, Ryu y Boyd (2016) [93]

—, la volatilidad anualizada defendible es:

(Nota sobre Sukhov, 2026 [SSRN 6542019]; [Evidencia débil]: propone la regla heurística Beta-Binomial  con κ = 30–50. El propio autor aclara que κ es calibrado por simulación, no derivado de , y validado empíricamente en un único activo [futuros ES, 297 trades], por lo que no se usa como base primaria [94].)

Fuente: Cálculos analíticos de Kelly bayesiano con varianza predictiva y factor de colas gruesas c_tail = 0,75 [1].

[Opinión estadística] Mientras la evidencia de S3 permanezca en t ≈ 1,0, el presupuesto de riesgo defendible es 3 % a 5 % de volatilidad anualizada (6–10 % del Kelly plug-in, aproximadamente 1/10 a 1/5 de una manga madura), siempre sujeto a un tope duro de exposición simultánea en cascadas multi-moneda.

#### Valor Esperado de la Información Muestral (EVSI) y bandits no estacionarios

[Evidencia sólida] Evaluando el EVSI (Expected Value of Sample Information; Berger [86]; metodología Monte Carlo de dos niveles [96]) bajo utilidad cuadrática/logarítmica , emerge un hallazgo decisivo [1]. Bajo el prior realista (π₀ = 80 %, H₁ ~ N(0,5, 0,3²)), la utilidad anual inmediata con tamaño bayesiano es 86,4 pb/año y el valor de la información perfecta (EVPI) es 346,8 pb/año, pero el EVSI de esperar 12 meses adicionales de observación pasiva es apenas 20,9 pb/año (6 % del EVPI) y el de esperar 30 meses es 51,5 pb/año [1]. Bajo el prior escéptico (π₀ = 90 %), el EVSI de 12 meses cae a 8,1 pb/año (4 % del EVPI) [1].

La implicación económica es clara: esperar un año en paper trading para «medir mejor el Sharpe» casi no reduce la incertidumbre estadística (12 meses tienen SE = 1,00 en Sharpe anual) y se arriesga a perder la ventana del edge (Chen y Zimmermann, 2023 documentan una caída media del 26 % en los primeros 3 años OOS y ~50 % a largo plazo [51]). En cambio, operar en micro-live durante 2–3 meses (~60–100 operaciones) ofrece un EVSI alto frente a la incertidumbre microestructural (slippage efectivo en cascadas de 4σ, latencia y funding), que sí se resuelve en decenas de operaciones [11].

Respecto a Multi-Armed Bandits / Discounted Thompson Sampling (dTS) (Garivier y Moulines, 2011; Besbes, Gur y Zeevi, 2014; Shen et al., 2015; Huo y Fu, 2017; Raj y Kalyani, 2017 [97]), nuestra simulación de 4 estrategias durante 60 meses —donde S3 pasa de SR = 0,55 a SR = −0,20 en el mes 25— muestra que dTS (γ = 0,92, vida media ~8,3 meses) eleva el Sharpe medio de la cartera de 1,067 (1/N estático) a 1,163 (+0,095), aunque el reajuste de peso es gradual bajo ruido mensual (el peso de S3 desciende de 24,4 % a 19,7 %) [1]. Así, dTS funciona bien como asignador suave entre varias mangas en producción, pero no sustituye a un detector dedicado de degradación.

#### Criterios de abandono (kill-switches): drawdown vs. posterior bayesiano vs. e-detector Shiryaev-Roberts

[Evidencia sólida] Para cortar estrategias muertas sin apagar prematuramente una estrategia válida de SR = 0,55, la literatura reciente de detección secuencial no paramétrica (Shin, Ramdas y Rinaldo, 2024, E-detectors, NEJSDS; extensiones 2026 [100]) ofrece los detectores e-CUSUM y e-Shiryaev-Roberts (e-SR). Para monitorear H₀: SR ≥ SR_min (p. ej. 0,30) contra degradación, se calcula  y la recursión  con . Cortar cuando R_t ≥ A garantiza matemáticamente una longitud promedio hasta falsa alarma ARL ≥ A meses bajo toda estrategia sana con SR ≥ SR_min [17]. En nuestra simulación de 60 meses en vivo (3.000 trayectorias mensuales) [1]:

Fuente: Simulación Monte Carlo (3.000 réplicas, 60 meses) basada en Shin, Ramdas y Rinaldo (2024) [1].

Un stop ingenuo por drawdown elimina 34,1 % de las estrategias genuinas de SR = 0,55 (y la mitad de las de SR = 0,30), mientras un stop bayesiano puro casi nunca corta una estrategia muerta. El e-SR detector preserva 92,4 % de las buenas y detecta 59,7 % de las tóxicas; combinado con una auditoría de ejecución en los meses 1–3 (que elimina de inmediato estrategias con arrastre negativo por costos) y un circuit-breaker extremo en −2,5 σ anuales, entrega el balance óptimo [1].

### 7. Recomendación paso a paso para S3 y pistas parecidas (con simulaciones comparadas)

#### Simulación cabeza a cabeza de todas las opciones para S3

[Evidencia sólida] Evaluamos todas las arquitecturas sobre 5.000 trayectorias de 48 meses fuera de muestra (12m REP + 18m HO + 18m FW) generadas con retornos cripto de colas gruesas y asimetría negativa (mezcla t con 5,5 g.l. y choques bajistas, γ₃ ≈ −1,2, γ₄ ≈ 9, media exacta SR/√12, varianza 1) [1], y calculamos la utilidad económica esperada (Equivalente de Certeza en pb/año) sobre 20.000 trayectorias donde una fracción π₁ ∈ {10 %, 20 %, 35 %} tiene SR verdadero = 0,50 y el resto (nulos con costos en vivo) tiene SR neto = −0,10 [1].

Nota sobre P5: a los 30m, el detector e-SR (A = 60) ya cortó 15,4 % de los nulos y solo 4,8 % de las estrategias con SR = 0,55 [1]. La ligera inflación del FPR sobre el nivel nominal en los tests t (11,5 % vs 10 %; 6,6 % vs 5 %) es causada por la asimetría izquierda simulada [1].

Utilidad económica esperada (Equivalente de Certeza en pb/año de capital, N = 20.000 simulaciones):

Fuente: Simulación Monte Carlo de utilidad económica (20.000 réplicas) bajo selección con costos de operación en nulos [1].

#### Protocolo operativo paso a paso para S3 y pistas parecidas con t ≈ 1,0

[Opinión estadística fundamentada en las secciones 1–6]

##### Paso 0 — Triaje gratuito en DESC (0 meses OOS gastados)

Antes de abrir ningún bloque fuera de muestra, auditá cuatro puntos sobre los 39 meses de DESC. Primero, agregá el P&L a retornos mensuales de cartera y calculá ewc_har_t (ν = 4), stationary_block_boot (b = 3, 5.000 réplicas) y crv3_jackknife_se agrupado por día de evento con su G₁; si el t robusto cae por debajo de 0,70 o si G₁ < 60 días efectivos en 39 meses, archivá S3. Segundo, ejecutá un barrido de costos adicionales de +0 a +30 pb por operación para reflejar slippage extremo en liquidaciones [11]; si el retorno neto se anula antes de +15 pb extra (margen de seguridad inferior al 50 % de los +30 pb estimados), archivá S3. Tercero, medí la correlación de S3 con tu cartera confirmada (total y condicionada al peor decil de días de tu cartera); si ρ > +0,20 frente a una cartera con SR_P ≥ 1,2, descartá la pista por falta de alfa incremental. Cuarto, congelá código, parámetros, costos y lista completa de ensayos de la familia con un hash criptográfico en un registro append-only [103].

##### Paso 1 — Selección de la ruta confirmatoria sin malgastar el holdout

Si S3 aprueba el Paso 0, elegí una única ruta antes de tocar REP u HO:

Ruta A (preferida si disponés de 3–5 pistas hermanas de mecanismos económicamente distintos y ρ̄ ≤ 0,20): No abras el holdout por S3 sola. Conformá una canasta pre-registrada de K = 4–6 mecanismos ortogonales (cada uno aprobado en el Paso 0, jamás variantes de la misma regla) y ejecutá un único test sobre 30 meses OOS (solo si REP no se usó para seleccionar o ajustar ningún miembro; en caso contrario, únicamente sobre los 18 meses de HO) mediante stationary block bootstrap con umbral p_boot ≤ 0,05 unilateral.

Ruta B (si S3 es una pista única y exhibe ρ_DESC ≤ 0,0 con tu cartera confirmada): Evaluála mediante un test de spanning / alfa incremental () sobre los 30 meses OOS unificados (o 18m de HO si ya miraste REP), con errores estándar EWC HAR / bootstrap por bloques de pares y umbral α = 0,10 unilateral (t_α ≥ 1,31 en 30m).

Ruta C (si S3 es aislada y preferís reservar la apertura del holdout para candidatas más sólidas): Mantené el holdout sellado y pasá directamente al Paso 2 en micro-live económico, usando los retornos en vivo futuros como tu muestra limpia independiente.

##### Paso 2 — Validación microestructural en micro-live (meses 1–3, objetivo 60–100 operaciones)

Desplegá S3 con 3–5 % de volatilidad anualizada objetivo (~6–10 % del Kelly plug-in), tope duro de pérdida por episodio de −2,5 % del capital de la manga y límite estricto de exposición bruta simultánea en cascadas de 10+ monedas. Al completar 60–100 operaciones (~2–3 meses), compará la mediana y la media de la brecha (pb realizados − pb modelados en backtest) sobre los mismos eventos de mercado [11]. Si la fricción real supera en más de 15 pb por operación al modelo —o si las órdenes no se ejecutan en los picos de liquidez—, cortá S3 de inmediato.

##### Paso 3 — Confirmación secuencial y escalado continuo en vivo (meses 4–36)

Si elegiste la Ruta B y combinás 18m de holdout con 18m de live forward (= 36m), fijá ex-ante el diseño grupal secuencial de 2 miradas: declarar confirmación estadística en el mes 18 o en el mes 36 si p_boot ≤ 0,0634 (α nominal total = 0,10 unilateral; o p ≤ 0,0307 para α = 0,05) [1]. Si necesitás monitoreo mensual con parada libre sin fecha fija, utilizá el e-proceso de apuestas acotado sobre los retornos mensuales con tope real de pérdida (verificando ausencia de AR(1) positiva), multiplicado por el e-valor nativo del holdout, con umbral E_tot ≥ 10 [3]. En paralelo, para el capital real, actualizá cada trimestre la posterior bayesiana Spike-and-Slab (partiendo de π₀ = 0,85 para pistas con t ≈ 1,0) y ajustá la volatilidad objetivo de forma continua mediante [1]. Como criterio de abandono en vivo, aplicá un doble candado: (a) e-SR detector mensual sobre H₀: SR ≥ 0,25 con λ = 0,18 y umbral R_t ≥ 90 (ARL ≥ 90 meses para estrategias sanas [17]); y (b) circuit-breaker duro si el drawdown acumulado supera −2,5× la volatilidad anual objetivo de la manga.

##### Paso 4 — Higiene de cartera de investigación para futuras familias

Reemplazá BH al 10 % por e-BH (Wang y Ramdas, 2022 [104]) en familias correlacionadas o con miradas secuenciales, o por BY / Romano-Wolf StepM ante pruebas bilaterales o dependencia negativa (Dobriban, 2026; Lei, 2026 [5]). Registrá todos los ensayos —incluidos los descartados en DESC— en un libro inmutable para estimar empíricamente tu tasa base real π̂₁ por familia y mecanismo (Mulligan, 2024 [38]). Finalmente, mantené intacto tu bloque terminal sellado solo para auditoría anual de la cartera integrada completa, nunca para rescatar pistas individuales con t ≈ 1.

#### Código Python reproducible (Sección 7: simulador de protocolos, e-SR kill-switch y utilidad económica)

import math

import numpy as np

def run_s3_decision_sim(sr_true=0.50, sr_null=-0.10, pi1=0.15, n_sim=10000, seed=2026):

"""Compara protocolos binarios vs asignación bayesiana continua + e-SR kill-switch (sin scipy)."""

rng = np.random.default_rng(seed)

is_true = rng.random(n_sim) < pi1

sr_vec = np.where(is_true, sr_true, sr_null)

dm = sr_vec / math.sqrt(12.0)

# Retornos mensuales con colas gruesas y sesgo negativo (t_5.5 + choques bajistas)

u = rng.random((n_sim, 30)) < 0.10

sh = np.where(u, -2.0, 2.0 * 0.10 / 0.90)

raw = rng.standard_t(5.5, size=(n_sim, 30)) / math.sqrt(5.5 / 3.5) + sh

X30 = dm[:, None] + raw / math.sqrt(1.0 + 0.10*4.0 + 0.90*(2.0/9.0)**2)

# Estadísticos t de 12m REP, 18m HO y 30m unificado

t_rep = X30[:, :12].mean(1) / (X30[:, :12].std(1, ddof=1) / math.sqrt(12))

t_ho  = X30[:, 12:].mean(1) / (X30[:, 12:].std(1, ddof=1) / math.sqrt(18))

t_30  = X30.mean(1) / (X30.std(1, ddof=1) / math.sqrt(30))

# Críticos t exactos 1 cola: t_11(0.90)=1.363, t_17(0.95)=1.740, t_29(0.95)=1.699, t_29(0.90)=1.311

acc_p0b = (t_rep >= 1.363) & (t_ho >= 1.740)

acc_p1b = (t_30 >= 1.699)

acc_p1a = (t_30 >= 1.311)

# Asignación bayesiana continua post-30m (techo 15% vol, factor colas 0.75)

sr_hat30 = X30.mean(1) * math.sqrt(12.0)

s30 = 1.0 / math.sqrt(30.0 / 12.0)

l1 = np.exp(-0.5 * ((sr_hat30 - sr_true) / s30)**2)

l0 = np.exp(-0.5 * ((sr_hat30 - sr_null) / s30)**2)

p1_post = (pi1 * l1) / (pi1 * l1 + (1.0 - pi1) * l0)

mu_post = p1_post * sr_true + (1.0 - p1_post) * sr_null

var_post = p1_post * sr_true**2 + (1.0 - p1_post) * sr_null**2 - mu_post**2

vol_bayes = np.clip(0.75 * np.maximum(0.0, mu_post) / (1.0 + var_post), 0.0, 0.15)

# e-SR detector sobre H0: SR >= 0.25 durante los 30m (ARL >= 90m)

mu0_m, lam = 0.25 / math.sqrt(12.0), 0.18

r_esr = np.zeros(n_sim)

killed = np.zeros(n_sim, dtype=bool)

for t in range(30):

r_esr = (r_esr + 1.0) * np.exp(lam * (mu0_m - X30[:, t]) - 0.5 * lam**2)

killed |= (r_esr >= 90.0)

def ce_bps(vol):

return float(np.mean(vol * sr_vec - 0.5 * vol**2)) * 10000.0

print(f"=== Simulación S3 (pi1={pi1:.0%}, SR_true={sr_true}, SR_null={sr_null}) ===")

for name, vol in [("Desplegar 15% hoy", np.full(n_sim, 0.15)),

("P0b (12m->18m) @ 15%", np.where(acc_p0b, 0.15, 0.0)),

("P1b (30m a=0.05) @ 15%", np.where(acc_p1b, 0.15, 0.0)),

("P1a (30m a=0.10) @ 15%", np.where(acc_p1a, 0.15, 0.0)),

("P5 Bayes continuo (0-15%)", vol_bayes)]:

print(f"  {name:28s}: CE = {ce_bps(vol):+6.1f} pb/año")

print(f"  e-SR (A=90) corte a 30m -> Reales: {killed[is_true].mean()*100:.1f}%, Nulos: {killed[~is_true].mean()*100:.1f}%")

run_s3_decision_sim(pi1=0.15)

### 8. Auditoría escéptica: métodos que suenan bien pero fallan en series financieras y qué no se pudo verificar

#### Diez métodos populares que fallan en la práctica financiera

#### Qué no se pudo verificar en esta investigación

Guardado automático en Google Drive: No poseo acceso a tu cuenta de Google Drive ni capacidad de escritura externa; todos los enlaces verificados figuran en el catálogo siguiente para descarga directa.

Fórmulas cerradas de oFDR e Hybrid FWER-FDR en López de Prado, Lipton y Zoonekynd (2025/2026): Los extractos accesibles confirmaron la varianza autocorrelacionada no-normal y el teorema de estrategia falsa [2], pero no el álgebra cerrada completa de oFDR ni del umbral híbrido FWER-FDR; conviene revisar su código en https://github.com/zoonek/2025-sharpe-ratio [108].

Constantes exactas del Rademacher Anti-Serum (RAS) en Paleologo (2025) y tablas de Arian et al. (2024): Tanto el libro de Wiley (Paleologo, 2025) como el artículo publicado en Knowledge-Based Systems (Arian et al., 2024) están bajo muro de pago; las fórmulas de RAS provienen de resúmenes y repositorios secundarios [48], y los hallazgos de Arian et al. (2024) provienen del resumen y preprint SSRN 4778909 [41].

Propiedades empíricas exactas de S3 y tu cartera confirmada: Sin tus series reales de retornos desconocemos si tu t = 1,0 actual ya fue agregado mensualmente, los momentos empíricos (asimetría, curtosis, AR(1)), la correlación real ρ(S3, P) durante episodios de estrés y tu tasa base histórica π̂₁.

Mediciones empíricas publicadas de slippage en bps durante cascadas de liquidación 2024–2026: Aunque existen trabajos recientes sobre microestructura de perpetuos (He et al., 2022/2026 [14]; Ackerer et al., 2024 [111]; y referencias a working papers de 2026 sobre liquidez oculta en cascadas [16]), no hubo acceso a tablas empíricas de deslizamiento por tamaño de orden para entradas contrarian en caídas >4σ.

Validez externa de Bayesian Kelly de Sukhov (2026): Se trata de un working paper reciente (SSRN 6542019) con parámetro heurístico κ validado en un solo futuro (ES, 297 operaciones) [94]; por ello lo clasificamos como evidencia débil y apoyamos nuestras cifras de dimensionamiento en Kan y Zhou (2007), Avramov y Zhou (2010), Baker y McHale (2013), Busseti et al. (2016) y la extensión elíptica de Kan-Zhou [8].

### Catálogo de papers y fuentes verificadas (enlaces listos para tu carpeta de Google Drive)

##### Fuentes citadas

unknown_url

Sharpe Ratio Inference - Portfolio Management Research, https://www.pm-research.com/content/iijpormgmt/early/2026/03/02/jpm.2026.1.837.full.pdf

https://www.stat.cmu.edu/~aramdas/ebook-final.pdf

Safe Testing - Royal Statistical Society, https://rss.org.uk/RSS/media/File-library/Events/Discussion%20meetings/Preprint-Grunwald-24-Jan-2024.pdf

The Benjamini–Hochberg Procedure Can Fail to Control the FDR for, https://faculty.wharton.upenn.edu/wp-content/uploads/2017/06/bh.pdf

https://arxiv.org/pdf/2609.29530

How Much Can Gaussian Dependence Inflate the Benjamini, https://lihualei71.github.io/FDR_BH_gaussian_lower_bound_one_two_sided.pdf

Optimal Portfolio Choice with Fat Tails and Parameter Uncertainty, https://www.researchgate.net/publication/375602466_Optimal_portfolio_choice_with_fat_tails_and_parameter_uncertainty

Is There a Replication Crisis in Finance? - Sign in, https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf

Model Comparison with Sharpe Ratios - Cesare Robotti, https://www.cesarerobotti.com/wp-content/uploads/2019/04/BKRS-JFQA.pdf

Intraday Strategy looked promising in backtests but struggled in, https://www.reddit.com/r/algotrading/comments/1xg8blg/intraday_strategy_looked_promising_in_backtests/

HAR Inference: Recommendations for Practice - Princeton University, https://www.princeton.edu/~mwatson/papers/HAR_Inference_Recommendations_for_Practice.pdf

https://www.econstor.eu/bitstream/10419/247198/1/qed-wp-1456.pdf

[2212.06888] Fundamentals of Perpetual Futures - arXiv, https://arxiv.org/abs/2212.06888

Understanding Perpetual Futures in Crypto | PDF - Scribd, https://www.scribd.com/document/716585987/Fundamentals-of-Perpetual-Futures

Research catalogue — Boon Chuan Lim - singapore.to, https://singapore.to/research/

E-detectors: A Nonparametric Framework for Sequential Change, https://par.nsf.gov/servlets/purl/10485366

(PDF) What is the Expected Return on the Market?* - ResearchGate, https://www.researchgate.net/publication/304583503_What_is_the_Expected_Return_on_the_Market

Expected Stock Returns and Variance Risk Premia - Federal Reserve, https://www.federalreserve.gov/pubs/feds/2007/200711/

THE SHARPE RATIO EFFICIENT FRONTIER - David H Bailey, https://www.davidhbailey.com/dhbpapers/sharpe-frontier.pdf

(PDF) The Statistics of Sharpe Ratios - ResearchGate, https://www.researchgate.net/publication/228139699_The_Statistics_of_Sharpe_Ratios

Elements of Quant Investing (Book Series) — Wiki | SOPHIE, https://www.sophie-ai-finance.com/wiki/quant/elements-of-quantitative-investing

Cryptocurrencies Meet Equities: Risk Factors and Asset-pricing, https://www.emerald.com/books/edited-volume/13646/chapter/84358670/Cryptocurrencies-Meet-Equities-Risk-Factors-and

Common Risk Factors in Cryptocurrency | Request PDF, https://www.researchgate.net/publication/358555085_Common_Risk_Factors_in_Cryptocurrency

Towards Understanding Cryptocurrency Derivatives:A Case Study of, https://www.researchgate.net/publication/352115181_Towards_Understanding_Cryptocurrency_DerivativesA_Case_Study_of_BitMEX

Path Signatures for Regime Detection in Cryptocurrency Markets, https://nhsjs.com/wp-content/uploads/2026/08/Path-Signatures-for-Regime-Detection-in-Cryptocurrency-Markets-A-Rough-Path-Framework-Using-Spot-Perpetual-Basis-and-Funding-Rates.pdf

Path Signatures for Regime Detection in Cryptocurrency Markets, https://nhsjs.com/2026/path-signatures-for-regime-detection-in-cryptocurrency-markets-a-rough-path-framework-using-spot-perpetual-basis-and-funding-rates/

Are cryptos different? Evidence from retail trading | Request PDF, https://www.researchgate.net/publication/383631561_Are_cryptos_different_Evidence_from_retail_trading

Estimating Standard Errors in Finance Panel Data Sets - CDN, https://bpb-us-w2.wpmucdn.com/u.osu.edu/dist/7/36891/files/2020/03/PetersenRFS2009clusteringfixedeffectspaneldata.pdf

Robust performance hypothesis testing with the Sharpe ratio, http://www.ledoit.net/jef_2008pdf.pdf

Robust Performance Hypothesis Testing with the Sharpe Ratio, https://www.econ.uzh.ch/apps/workingpapers/wp/iewwp320.pdf

correction to “automatic block-length selection for the dependent, https://public.econ.duke.edu/~ap172/Patton_Politis_White_2009.pdf

The Null Zoo: Size and Power of Backtest-Overfitting Corrections on, https://arhancanli.github.io/null-zoo/null-zoo-v1.0.0.pdf

Benjamini-Yekutieli vs Benjamini-Hochberg FDR Control - MetricGate, https://metricgate.com/blogs/benjamini-yekutieli-vs-benjamini-hochberg-fdr/

Chapter 20 Hypothesis Testing | A Guide on Data Analysis, https://bookdown.org/mike/data_analysis/hypothesis-testing.html

Generalized Boundary FDR Control under Arbitrary Dependence, https://arxiv.org/pdf/2605.09953

Post Selection Estimation of Sharpe Ratios - arXiv, https://arxiv.org/pdf/2606.01650

Bayesian Estimation for Sharpe Ratios under Selection Bias, https://jmulligan.me/files/qmf_2024_bayes_sr_thresholding.pdf

Bailey_Lopez_de_Prado_2014_, https://www.scribd.com/document/1099248220/Bailey-Lopez-de-Prado-2014-Deflated-Sharpe-pdf

https://arxiv.org/pdf/2608.23808

Backtest overfitting: testing AI investment claims (Part 5) - Kinetic Alpha, https://www.kineticalpha.com/research/ai-wealth-part-5

THE PROBABILITY OF BACKTEST OVERFITTING - CiteSeerX, https://citeseerx.ist.psu.edu/viewdoc/download?repid=rep1&type=pdf&doi=10.1.1.431.3429

APJCRI Article Page - APJCRIWEB, http://apjcriweb.org/content/vol12no9/23.html

QUANTITATIVE RESEARCH AND TRADING - The latest theories, https://jonathankinlay.com/

False (and Missed) Discoveries in Financial Economics - Duke, https://people.duke.edu/~charvey/Research/Published_Papers/P143_False_and_missed.pdf

Backtesting - Duke, https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF

… and the Cross-Section of Expected Returns - Duke, https://people.duke.edu/~charvey/Research/Published_Papers/P118_and_the_cross.PDF

Rademacher Anti-Serum (RAS). Balaena Quant Insights: Issue 14, https://medium.com/balaena-quant-insights/rademacher-anti-serum-ras-08cef83f7102

A Season-Structured Validation and Governance Architecture for, https://www.preprints.org/manuscript/202608.0004

Reality Check and Predictive Ability Tests for Forecast Evaluation, https://cran.hafro.is/web/packages/RCtest/RCtest.pdf

https://arxiv.org/pdf/2209.13623

Tweedie's Formula and Selection Bias - ResearchGate, https://www.researchgate.net/publication/224049990_Tweedie's_Formula_and_Selection_Bias

Is There a Replication Crisis in Finance?, https://www.aeaweb.org/conference/2022/preliminary/paper/inGsbYZh

[2606.01650] Post Selection Estimation of Sharpe Ratios - arXiv, https://arxiv.org/abs/2606.01650

Hypothesis Testing with E-values - Emerald Publishing, https://www.emerald.com/ftstat/article/1/1-2/1/1332095/Hypothesis-Testing-with-E-values

[1912.06116] E-values: Calibration, combination, and applications, https://arxiv.org/abs/1912.06116

Game-theoretic statistics and safe anytime-valid inference, https://arxiv.org/abs/2210.01948

Catoni-style confidence sequences for heavy-tailed mean estimation, https://arxiv.org/abs/2202.01250

Estimating means of bounded random variables by betting, https://rss.org.uk/RSS/media/File-library/Events/Discussion%20meetings/Estimating-means-of-bounded-random-variables-by-betting.pdf

Time-uniform, nonparametric, nonasymptotic confidence sequences, https://arxiv.org/abs/1810.08240

Supermartingales for one-sided tests - CWI, https://ir.cwi.nl/pub/35763/35763.pdf

https://arxiv.org/pdf/2310.03722

Self-Normalized Concentration Inequalities of Marginal Mean ... - arXiv, https://arxiv.org/html/2512.01817v3

E-backtesting - IDEAS/RePEc, https://ideas.repec.org/a/inm/ormnsc/v72y2026i6p4952-4973.html

https://arxiv.org/pdf/2209.00991

Improved thresholds for e-values - arXiv, https://arxiv.org/pdf/2408.11307

https://arxiv.org/pdf/2512.01817

E-values: Calibration, combination and applications - Project Euclid, https://projecteuclid.org/journals/annals-of-statistics/volume-49/issue-3/E-values-Calibration-combination-and-applications/10.1214/20-AOS2020.pdf

anniversary - Portfolio Management Research, https://www.pm-research.com/content/iijwealthmgmt/21/3/local/complete-issue.pdf

Endnotes - Quantitative Asset Management, https://quantitativeassetmanagement.com/endnotes/

Risk optimizations on basis portfolios: The role of sorting - ORBi, https://orbi.uliege.be/bitstream/2268/252029/1/Smart_Beta_202004_SSRN.pdf

How many factors?, https://www.hec.ca/finance/Fichier/Lewellen2022.pdf

Methods to estimate the between‐study variance and its uncertainty, https://pmc.ncbi.nlm.nih.gov/articles/PMC4950030/

Heterogeneity in effect size estimates, https://research.hhs.se/esploro/fulltext/journalArticle/Heterogeneity-in-effect-size-estimates/991001591399506056?repId=1272852420006056&mId=1372852410006056&institution=46SSOE_INST

Heterogeneity in effect size estimates: Empirical evidence and, https://www.econstor.eu/bitstream/10419/283498/1/1877490210.pdf

Overview of Perpetual Futures and Their Pricing, https://www.math.elte.hu/thesisupload/thesisfiles/2026msc_actfinmat2y-dkec6w.pdf

Liquidation, leverage and optimal margin in bitcoin futures markets, https://www.researchgate.net/publication/352274559_Liquidation_leverage_and_optimal_margin_in_bitcoin_futures_markets

Advanced Cross-Validation in Finance | PDF - Scribd, https://www.scribd.com/document/741626696/Backtest-Overfitting-in-the-Machine-Learning-Era-A-Comparison-of-Out-of-Sample-Testing-Methods-in-a-Synthetic-Controlled-Environment

A Conservation Law among Training Sufficiency, Test Coverage, https://arxiv.org/html/2609.29530v1

Backtest overfitting in the machine learning era: A comparison of out, https://www.researchgate.net/publication/385070377_Backtest_overfitting_in_the_machine_learning_era_A_comparison_of_out-of-sample_testing_methods_in_a_synthetic_controlled_environment

Preserving validity in adaptive data analysis - PubMed, https://pubmed.ncbi.nlm.nih.gov/26250683/

Generalization in Adaptive Data Analysis and Holdout Reuse - arXiv, https://arxiv.org/pdf/1506.02629

(PDF) Optimal ratio for data splitting - ResearchGate, https://www.researchgate.net/publication/359714114_Optimal_ratio_for_data_splitting

Sygnum's annual outlook for 2027, https://www.sygnum.com/wp-content/uploads/2026/11/Sygnum-Sygnal-Outlook-Report-2027-FINALS-1.pdf

Literature: Liu, Tsyvinski & Wu (2022): Common Risk Factors in, https://github.com/8W9aG/open-familyoffice/issues/416

Decision Theory With Imperfect Information, https://dev.pdnfoundation.org/42IR920/88IR799326/PDF/decision__theory-with-imperfect_information.pdf

Bayesian Portfolio Analysis - IDEAS/RePEc, https://ideas.repec.org/a/anr/refeco/v2y2010p25-47.html

Kelly versus Classical portfolio theory, and the two kinds of, https://qoppac.blogspot.com/2018/06/kelly-versus-classical-portfolio-theory.html

Extend the ideas of Kan and Zhou paper on Optimal Portfolio, https://ora.ox.ac.uk/objects/uuid:8d4bc5f5-8f20-4089-a1e9-65796fabab5f/files/m50a78cf8afe0bb529555a5fc0290b6ec

The distribution of out-of-sample returns of estimated optimal portfolios, https://www.researchgate.net/publication/382367632_The_distribution_of_out-of-sample_returns_of_estimated_optimal_portfolios

Optimal Betting Under Parameter Uncertainty: Improving the Kelly, https://www.researchgate.net/publication/262425087_Optimal_Betting_Under_Parameter_Uncertainty_Improving_the_Kelly_Criterion

Optimal betting under parameter uncertainty: improving the Kelly, https://www.researchgate.net/profile/Rose-Baker-6/publication/262425087_Optimal_Betting_Under_Parameter_Uncertainty_Improving_the_Kelly_Criterion/links/54abd3ea0cf2ce2df669133d/Optimal-Betting-Under-Parameter-Uncertainty-Improving-the-Kelly-Criterion.pdf

Risk-Constrained Kelly Gambling arXiv:1603.06183v1 [q-fin.PM] 20, https://arxiv.org/pdf/1603.06183

The Kelly Criterion Dies From Its Own Success. A Bayesian Fix, https://ssukhovmkt.medium.com/the-kelly-criterion-dies-from-its-own-success-a-bayesian-fix-brings-it-back-79f4686d5a63

Bayesian-Kelly-Criterion-with-Parameter-Uncertainty - GitHub, https://github.com/sergeisukhovmkt/Bayesian-Kelly-Criterion-with-Parameter-Uncertainty

Estimating the Expected Value of Sample Information Using the, https://eprints.whiterose.ac.uk/id/eprint/87841/7/Estimating.pdf

Portfolio Choices with Orthogonal Bandit Learning - Semantic Scholar, https://www.semanticscholar.org/paper/Portfolio-Choices-with-Orthogonal-Bandit-Learning-Shen-Wang/fefbb122a2fd92a354647a7185e940cad6abdb60

Thompson Sampling for Non-Stationary Bandit Problems, https://openreview.net/pdf?id=ni2aOhI48P

Taming Non-stationary Bandits: A Bayesian Approach - alphaXiv, https://www.alphaxiv.org/abs/1707.09727

a nonparametric framework for sequential change detection - arXiv, https://arxiv.org/abs/2203.03532

E-detectors: A Nonparametric Framework for Sequential Change, https://nejsds.nestat.org/journal/NEJSDS/article/59/info

Non-partitioned e-detectors for nonparametric sequential change, https://arxiv.org/pdf/2607.28322

Thinking Fast, Trading Late:System One Decision Models vs the, https://arxiv.org/html/2611.03985v1

[2009.02824] False discovery rate control with e-values - arXiv, https://arxiv.org/abs/2009.02824

Distribution-free predictive inference for orders and ranks - arXiv, https://arxiv.org/pdf/2610.40340

Pseudo-Statistics and Quantitative Charlatanism - Sharpe Ratio, http://www.sharperat.io/do-not-deflate-I.html

The Reusable Holdout: - Semantic Scholar, https://pdfs.semanticscholar.org/b2e1/b216eda762e249456655ffbfc2e46a85d9e5.pdf

How to Use the Sharpe Ratio - SSRN, https://www.ssrn.com/abstract=5520741

joe-carr-data/sharpe-ratio-inference-replication ... - GitHub, https://github.com/joe-carr-data/sharpe-ratio-inference-replication

RSv618/rademacher-anti-serum: An implementation of ... - GitHub, https://github.com/RSv618/rademacher-anti-serum

Perpetual Inverse Swap Contract Analysis | PDF | Futures ... - Scribd, https://www.scribd.com/document/832475437/2310-11771v2

Is Your Sharpe Ratio Lying to You? Meet the Probabilistic ... - Medium, https://medium.com/@TheQuantPy/is-your-sharpe-ratio-lying-to-you-meet-the-probabilistic-sharpe-ratio-d06077e423e8

Establishing the risk denominator in a Sharpe ratio framework for, https://distantreader.org/stacks/journals-ojs/sajems/sajems-3467.htm

[2205.03285] Cluster-Robust Inference: A Guide to Empirical Practice, https://arxiv.org/abs/2205.03285

‪Hongjian Wang‬ - ‪Google Scholar‬, https://scholar.google.com/citations?user=zJQUMyAAAAAJ&hl=vi

[2410.23614] Hypothesis testing with e-values - arXiv, https://arxiv.org/abs/2410.23614

[2209.00991] E-backtesting - arXiv, https://arxiv.org/abs/2209.00991

Common Risk Factors in Cryptocurrency - IDEAS/RePEc, https://ideas.repec.org/a/bla/jfinan/v77y2022i2p1133-1177.html

Common Risk Factors in Cryptocurrency - NBER, https://www.nber.org/papers/w25882

Fundamentals of Perpetual Futures - IDEAS/RePEc, https://ideas.repec.org/p/arx/papers/2212.06888.html

Submitted via Regulations.gov, https://downloads.regulations.gov/CFTC-2026-1388-0113/attachment_1.pdf

Perpetual Futures Pricing - arXiv, https://arxiv.org/html/2310.11771v2

Extra material: Optimal Growth Portfolios with Risk Aversion - AMPL, https://ampl.com/mo-book/notebooks/06/optimal-growth-portfolios.html

### Tabla 1

| SR anual real | α unilateral | Potencia (1−β) | Régimen de retornos mensuales | Meses requeridos | Años requeridos | Operaciones (36/mes) | Ref. 50 % pot. / MinTRL |
|---|---|---|---|---|---|---|---|
| 0,50 | 0,10 | 80 % | Normal i.i.d. | 217,3 | 18,1 | 7.822 | 78,8 m (MinTRL: 80,7 m) |
| 0,50 | 0,10 | 80 % | Colas gruesas + sesgo (γ₃ = −1,5, γ₄ = 12) | 239,0 | 19,9 | 8.604 | MinTRL: 101,4 m (8,5 a) |
| 0,50 | 0,10 | 80 % | AR(1) ρ = 0,15 | 293,7 | 24,5 | 10.572 | MinTRL: 108,5 m (9,0 a) |
| 0,50 | 0,10 | 80 % | Cripto realista (γ₃ = −1,5, γ₄ = 12, ρ = 0,15) | 319,3 | 26,6 | 11.494 | MinTRL: 132,9 m (11,1 a) |
| 0,50 | 0,10 | 80 % | Reversión serial (γ₃ = −1,0, γ₄ = 10, ρ = −0,15) | 174,7 | 14,6 | 6.289 | — |
| 0,50 | 0,05 | 80 % | Normal i.i.d. | 297,8 | 24,8 | 10.721 | 129,9 m (MinTRL: 132,2 m) |
| 0,50 | 0,05 | 80 % | Cripto realista (γ₃ = −1,5, γ₄ = 12, ρ = 0,15) | 432,5 | 36,0 | 15.569 | MinTRL: 218,2 m (18,2 a) |
| 0,55 | 0,10 | 80 % | Normal i.i.d. | 179,7 | 15,0 | 6.470 | 65,2 m (5,4 a, pot. 50 %) |
| 0,55 | 0,10 | 80 % | Cripto realista (γ₃ = −1,5, γ₄ = 12, ρ = 0,15) | 266,4 | 22,2 | 9.591 | — |
| 0,275 | 0,10 | 80 % | Normal i.i.d. (mitad del edge de S3) | 716,2 | 59,7 | 25.783 | 260,6 m (21,7 a, pot. 50 %) |

### Tabla 2

| Método y referencia principal | Qué controla / estima | Supuestos críticos | Cuándo falla en finanzas |
|---|---|---|---|
| Deflated Sharpe Ratio (DSR) (Bailey & López de Prado, 2014; López de Prado et al., 2026) 2 | Probabilidad FWER de superar el máximo esperado bajo H₀ tras N_eff ensayos | Normalidad de los Sharpe muestrales; conocimiento exacto de N_eff y varianza transversal de ensayos; sin AR(1) en la versión de 2014 | En un preprint sobre 359.062 registros (Santoni et al., 2026; [Débil]), satura en 0,0 en 60–95 % de casos 40 . En una auditoría Monte Carlo (Canli, 2026; [Débil]), rechaza ≤1,58 % de nulos al 5 % nominal y logra solo 7–12 % de potencia incluso con SR = 2,0 en 2 años 33 . Error fatal si se ingresa SR anualizado en vez de por período 41 . |
| Probability of Backtest Overfitting (PBO / CSCV) (Bailey et al., 2014/2017) 42 | Probabilidad de que el ganador IS caiga debajo de la mediana OOS en particiones combinatorias | Estacionariedad intercambiable entre bloques; matriz completa de N ensayos; T suficiente para soportar S bloques | En nuestra simulación (T = 40m, S = 8), PBO < 0,50 deja pasar 51,5 % de nulos (un blog cuantitativo, Kinlay, 2026, reporta 55 % 44 ) y apenas separa un SR = 0,55 real (56,0 %) 1 ; además rompe causalidad temporal ante cambios de régimen 6 . |
| Haircut Sharpe y bounds HLZ (Harvey & Liu, 2015; Harvey, Liu & Zhu, 2016; Harvey & Liu, 2020) 45 | Recorte no lineal del Sharpe según p-valor ajustado (Bonferroni / Holm / BHY) y umbrales t > 3,0 | Conteo de ensayos (y supuestos de censura de publicación en HLZ); independencia o corrección AR(1) de Lo | Sin factor de Lo, un AR(1) de φ = 0,2 eleva los falsos positivos a ~19 % (Canli, 2026; [Débil]) 33 ; para pistas con t = 1,0, recorta el Sharpe a 0,000 desde N ≥ 5 sin ofrecer estimación útil de magnitud 1 . |
| Rademacher Anti-Serum (RAS) (Paleologo, 2025) 48 | Cota inferior probabilística del Sharpe penalizada por complejidad de Rademacher de la matriz de estrategias | Retornos acotados o sub-gaussianos; independencia temporal o bloques; matriz completa de variantes evaluadas | [Evidencia débil] Según implementaciones secundarias de Paleologo (2025), las cotas de muestra finita en T = 39m son muy conservadoras y suelen resultar negativas para edges moderados de SR = 0,5–1,0 48 . |
| Romano-Wolf StepM / Hansen SPA (White, 2000; Hansen, 2005; Romano & Wolf, 2005) 49 | Control FWER paso a paso mediante bootstrap por bloques sobre toda la matriz de retornos | Estacionariedad débil y bloque adecuado; requiere guardar la matriz completa de retornos de todos los ensayos | Pierde potencia si la familia se llena de variantes irrelevantes (parcialmente mitigado por el re-centrado de SPA) y exige disciplina total de registro 44 . |
| Empirical Bayes / Jerárquico (Efron, 2011; Jensen, Kelly & Pedersen, 2023; Chen & Zimmermann, 2023; Mulligan, 2024) 9 | Distribución posterior del Sharpe real y partial pooling por familia, mercado o mecanismo | Especificación razonable del prior (π₀, τ_c, τ_w) y covarianza residual; sensibilidad al file-drawer bias | Si el prior se estima solo con estrategias sobrevivientes o se subestima π₀, encoge demasiado poco; exige registrar tanto los experimentos fallidos como los exitosos 38 . |
| James-Stein post-selección (Pav, 2026, preprint arXiv) 37 | Estimador MSE-óptimo del Sharpe verdadero del ganador encogido hacia la media global de la familia | Intercambiabilidad y varianza conocida del error muestral; sensible a correlación común alta (ρ ≫ 0) | En las simulaciones de Pav (2026; [Débil] preprint), domina en RMSE a DSR/Expected-Max y a estimadores poliédricos (muy inestables), pero nuestra simulación confirma que con correlación común ρ = 0,5 su ventaja se reduce sensiblemente 1 . |

### Tabla 3

| N_eff (intentos independientes) | E[max t / H₀] | E[max SR / H₀] | DSR (Normal) | DSR (Cripto γ₃ = −1,5, γ₄ = 12) | Haircut Sharpe (Bonferroni) | Haircut Sharpe (BHY) |
|---|---|---|---|---|---|---|
| 1 | 0,00 | 0,00 | 83,7 % | 80,6 % | 0,555 | 0,555 |
| 2 | 0,52 | 0,29 | 68,1 % | 66,1 % | 0,264 | 0,033 |
| 5 | 1,19 | 0,66 | 42,5 % | 43,4 % | 0,000 | 0,000 |
| 10 | 1,57 | 0,87 | 28,7 % | 31,0 % | 0,000 | 0,000 |
| 20 | 1,90 | 1,05 | 18,8 % | 21,9 % | 0,000 | 0,000 |
| 50 | 2,28 | 1,26 | 10,5 % | 13,6 % | 0,000 | 0,000 |
| 100 | 2,53 | 1,40 | 6,7 % | 9,3 % | 0,000 | 0,000 |
| 300 | 2,90 | 1,61 | 3,2 % | 5,1 % | 0,000 | 0,000 |

### Tabla 4

| Modelo de prior sobre SR anual | Fracción nula π₀ | E[SR / t = 1,0] | Achique sobre 0,555 | DE posterior | P(SR > 0 / t = 1,0) | Local FDR P(H₀ / t = 1,0) |
|---|---|---|---|---|---|---|
| Normal(0, τ = 0,40) (optimista) | 0 % (continuo) | 0,190 | −66 % | 0,324 | 72,1 % | N/A |
| Normal(0, τ = 0,30) (moderado) | 0 % (continuo) | 0,126 | −77 % | 0,264 | 68,3 % | N/A |
| Normal(0, τ = 0,20) (escéptico) | 0 % (continuo) | 0,064 | −88 % | 0,188 | 63,3 % | N/A |
| Spike + Slab N(0,50, 0,30²) | 50 % | 0,303 | −45 % | 0,323 | 57,6 % | 40,9 % |
| Spike + Slab N(0,50, 0,30²) | 80 % | 0,136 | −75 % | 0,264 | 25,8 % | 73,5 % |
| Spike + Slab N(0,50, 0,30²) | 90 % | 0,071 | −87 % | 0,202 | 13,5 % | 86,2 % |
| Spike + Slab N(0,50, 0,30²) | 95 % | 0,036 | −93 % | 0,149 | 6,9 % | 92,9 % |
| Spike + Slab N(0,00, 0,50²) | 90 % | 0,023 | −96 % | 0,135 | 7,0 % | 90,6 % |

### Tabla 5

| SR anual real | α (umbral E) | Construcción del e-proceso | Pot. 12m | Pot. 18m | Pot. 30m | Pot. 60m | Pot. 120m | Mediana parada | Media (cens. 360m) |
|---|---|---|---|---|---|---|---|---|---|
| 0,275 | 0,10 (E ≥ 10) | Scale-Inv t-Mix (1 cola) | 0,1 % | 1,1 % | 3,9 % | 10,1 % | 16,4 % | >360 m | 287,7 m |
| 0,500 | 0,10 (E ≥ 10) | Oráculo GRO (SR y σ conocidos) | 0,0 % | 0,0 % | 0,6 % | 9,8 % | 37,4 % | 160 m | 188,2 m |
| 0,500 | 0,10 (E ≥ 10) | Scale-Inv t-Mix (1 cola) | 0,1 % | 1,7 % | 7,2 % | 20,8 % | 38,1 % | 182 m | 197,3 m |
| 0,500 | 0,10 (E ≥ 10) | Auto-normalizado simétrico | 0,2 % | 1,3 % | 5,8 % | 18,7 % | 35,8 % | 190 m | 202,9 m |
| 0,500 | 0,10 (E ≥ 10) | Apuestas acotadas (cap = 4σ) | 0,0 % | 0,1 % | 1,6 % | 12,7 % | 35,9 % | 181 m | 201,3 m |
| 0,500 | 0,05 (E ≥ 20) | Scale-Inv t-Mix (1 cola) | 0,0 % | 0,3 % | 2,4 % | 10,6 % | 24,6 % | 260 m | 236,9 m |
| 0,550 | 0,10 (E ≥ 10) | Scale-Inv t-Mix (1 cola) | 0,1 % | 1,8 % | 8,2 % | 22,5 % | 41,3 % | 155 m | 180,8 m |
| 0,550 | 0,05 (E ≥ 20) | Scale-Inv t-Mix (1 cola) | 0,0 % | 0,3 % | 2,9 % | 12,0 % | 28,5 % | 221 m | 219,9 m |
| 1,000 | 0,10 (E ≥ 10) | Scale-Inv t-Mix (1 cola) | 0,5 % | 6,2 % | 23,6 % | 58,1 % | 86,0 % | 52 m | 67,8 m |

### Tabla 6

| Correlación ρ con cartera confirmada (SR_P = 1,50) | SR_c mínimo para aportar valor | IR incremental (si SR_c = 0,55) | Nuevo SR de cartera | Ganancia ΔSR | Potencia test spanning en 30m (α = 0,10) |
|---|---|---|---|---|---|
| −0,20 (cobertura / contrarian) | −0,300 | +0,868 | 1,733 | +0,233 | 49,1 % |
| 0,00 (ortogonal) | 0,000 | +0,550 | 1,598 | +0,098 | 31,4 % |
| +0,15 (levemente positiva) | +0,225 | +0,329 | 1,536 | +0,036 | 21,1 % |
| +0,30 (positiva moderada) | +0,450 | +0,105 | 1,504 | +0,004 | 12,9 % |
| +0,50 (redundante) | +0,750 | −0,231 | 1,500 | 0,000 | 5,3 % |

### Tabla 7

| FPR objetivo total | División REP / HO | Umbrales α₁ / α₂ | Potencia (SR = 0,55) | Potencia (SR = 0,275) | Aperturas de HO por 100 nulos |
|---|---|---|---|---|---|
| 0,05 | 0m / 30m (Unificado) | — / 0,050 | 21,9 % | 11,3 % | 100,0 (sin filtro) |
| 0,05 | 6m / 24m | 0,35 / 0,143 | 19,4 % | 10,6 % | 35,0 |
| 0,05 | 12m / 18m | 0,35 / 0,143 | 19,6 % | 10,6 % | 35,0 |
| 0,05 | 12m / 18m | 0,20 / 0,250 | 19,3 % | 10,5 % | 20,0 |
| 0,05 | 15m / 15m | 0,20 / 0,250 | 19,5 % | 10,6 % | 20,0 |
| 0,05 | 18m / 12m | 0,35 / 0,143 | 18,5 % | 10,3 % | 35,0 |
| 0,01 | 0m / 30m (Unificado) | — / 0,010 | 7,3 % | 2,9 % | 100,0 |
| 0,01 | 12m / 18m | 0,20 / 0,050 | 6,4 % | 2,7 % | 20,0 |
| 0,01 | 15m / 15m | 0,10 / 0,100 | 6,4 % | 2,7 % | 10,0 |

### Tabla 8

| Modelo de dimensionamiento para S3 (t = 1,0 en 39m, SR bruto = 0,555) | E[SR] posterior | DE[SR] posterior | Vol. anual objetivo (Gauss) | Vol. anual ajustada colas gruesas | % del Kelly plug-in |
|---|---|---|---|---|---|
| Kelly plug-in ingenuo (ignora incertidumbre) | 0,555 | 0,000 | 55,5 % | 55,5 % | 100,0 % |
| Half-Kelly heurístico sobre SR bruto | 0,555 | 0,000 | 27,7 % | 27,7 % | 50,0 % |
| Bayes Normal τ = 0,30 (moderado) | 0,126 | 0,264 | 11,7 % | 8,8 % | 15,9 % |
| Bayes Spike+Slab π₀ = 80 %, H₁ ~ N(0,5, 0,3²) | 0,136 | 0,264 | 12,7 % | 9,5 % | 17,2 % |
| Bayes Spike+Slab π₀ = 90 %, H₁ ~ N(0,5, 0,3²) | 0,071 | 0,202 | 6,8 % | 5,1 % | 9,2 % |
| Bayes Spike+Slab π₀ = 90 % + 10 pb slippage oculto | 0,050 | 0,169 | 4,9 % | 3,7 % | 6,6 % |

### Tabla 9

| SR real en vivo | Regla de abandono | Tasa de corte en 60m | Tiempo medio hasta corte | P&L acumulado medio (en σ anuales) |
|---|---|---|---|---|
| +0,55 (buena) | Stop por drawdown (−1,73 σ anual) | 34,1 % (excesivo) | 50,7 m | +2,31 |
| +0,55 (buena) | e-SR Detector (H₀: SR ≥ 0,30, A = 120) | 7,6 % (óptimo) | 59,1 m | +2,70 |
| +0,55 (buena) | Stop bayesiano P(H₁ / datos) < 5 % | 0,0 % | 60,0 m | +2,73 |
| +0,30 (marginal) | Stop por drawdown (−1,73 σ anual) | 50,7 % | 45,4 m | +1,14 |
| +0,30 (marginal) | e-SR Detector (H₀: SR ≥ 0,30, A = 120) | 18,3 % | 57,6 m | +1,44 |
| 0,00 (muerta) | Stop por drawdown (−1,73 σ anual) | 70,7 % | 38,7 m | −0,04 |
| 0,00 (muerta) | e-SR Detector (H₀: SR ≥ 0,30, A = 120) | 38,1 % | 54,7 m | −0,08 |
| 0,00 (muerta) | Stop bayesiano P(H₁ / datos) < 5 % | 0,9 % (muy lento) | 59,9 m | −0,07 |
| −0,30 (tóxica) | Stop por drawdown (−1,73 σ anual) | 86,7 % | 31,4 m | −0,82 |
| −0,30 (tóxica) | e-SR Detector (H₀: SR ≥ 0,30, A = 120) | 59,7 % | 50,0 m | −1,27 |
| −0,30 (tóxica) | Stop bayesiano P(H₁ / datos) < 5 % | 6,8 % (inoperante) | 59,4 m | −1,53 |

### Tabla 10

| Protocolo evaluado (retornos cripto con colas gruesas y sesgo negativo) | FPR (SR = 0) | Pot. (SR = 0,275) | Pot. (SR = 0,55) | FDR post. (π₁ = 10 %) | FDR post. (π₁ = 20 %) |
|---|---|---|---|---|---|
| P0a (actual): 12m REP (p ≤ 0,10) → 18m HO (p ≤ 0,10) | 1,5 % | 3,5 % | 7,3 % | 65,0 % | 45,2 % |
| P0b (actual estricto): 12m REP (p ≤ 0,10) → 18m HO (p ≤ 0,05) | 0,6 % | 2,2 % | 5,1 % | 52,1 % | 32,5 % |
| P1a: Apertura única 30m (α = 0,10) | 11,5 % | 22,3 % | 35,1 % | 74,7 % | 56,7 % |
| P1b: Apertura única 30m (α = 0,05) | 6,6 % | 13,0 % | 23,1 % | 72,0 % | 53,4 % |
| P2a: Group-Sequential 2 miradas 18m + 18m (p ≤ 0,0634 c/u; α = 0,10) | 12,5 % | 22,7 % | 38,1 % | 74,7 % | 56,7 % |
| P2b: E-proceso multiplicativo nativo E_HO × E_FW (18m + 18m, E ≥ 10) | 3,1 % | 7,4 % | 15,1 % | 64,9 % | 45,1 % |
| P3a: Canasta limpia K = 5 (80 % reales, ρ̄ = 0,15, 30m, α = 0,05) | 5,7 % | 16,3 % | 35,6 % | 58,9 % | 38,9 % |
| P3b: Canasta contaminada K = 5 (20 % reales, ρ̄ = 0,15, 30m, α = 0,05) | 6,4 % | 8,5 % | 10,8 % | 84,1 % | 70,2 % |
| P4: Spanning vs cartera confirmada SR_P = 1,50 (si ρ = −0,15, 30m, α = 0,10) | 11,6 % | 30,8 % | 43,9 % | 70,4 % | 51,3 % |
| P5: Micro-live (4–5 % vol) + e-SR (A = 60) → promoción a los 30m (p ≤ 0,10) | 11,5 %* | 22,3 % | 35,1 % | 74,7 % | 56,7 % |

### Tabla 11

| Regla de decisión (SR real = 0,50 vs nulo neto = −0,10; techo vol = 15 %) | CE (π₁ = 10 %) | CE (π₁ = 20 %) | CE (π₁ = 35 %) |
|---|---|---|---|
| Descartar todo (asignación = 0) | +0,0 pb | +0,0 pb | +0,0 pb |
| Desplegar inmediatamente a tamaño lleno (15 % vol) | −173,0 pb | −82,8 pb | +44,2 pb |
| P0b: 12m REP (0,10) → 18m HO (0,05) a tamaño lleno (15 % vol) | +1,0 pb | +3,6 pb | +5,4 pb |
| P1b: Apertura única 30m (α = 0,05) a tamaño lleno (15 % vol) | +2,7 pb | +16,2 pb | +34,5 pb |
| P1a: Apertura única 30m (α = 0,10) a tamaño lleno (15 % vol) | +0,2 pb | +22,4 pb | +52,9 pb |
| P5: Dimensionamiento bayesiano continuo post-30m (0 a 15 % vol) | +4,1 pb | +29,7 pb | +96,5 pb |

### Tabla 12

| Método que «suena bien» | Por qué falla en series financieras / muestra chica | Evidencia y fuente |
|---|---|---|
| 1. DSR como compuerta única de producción | Satura en 0,0 en 60–95 % de registros (Santoni et al., 2026); sobre-conservador (≤1,58 % rechazo de nulos al 5 %, potencia 7–12 % incluso con SR = 2,0 en 2 años; Canli, 2026); asume normalidad de los Sharpe muestrales; error silencioso si se ingresa SR anualizado. | [Débil — preprints/WP] Santoni et al. (2026) 40 ; Canli (2026) 33 ; Pav (2026) 106 ; 41 . |
| 2. PBO / CSCV en horizontes de 3–4 años | Con T = 40m y S = 8, PBO < 0,50 deja pasar 51,5 % de búsquedas sin señal (55 % en Kinlay, 2026) y viola la causalidad temporal ante no estacionariedad. | [Sólida + Débil] Simulación propia 1 ; Li (2026) 6 ; blog Kinlay (2026) 44 . |
| 3. CPCV / Purged CV como reemplazo del holdout futuro | El embargo controla dependencia estacionaria (β-mixing), pero no repara cambios de régimen ni drift microestructural. | [Sólida — teorema en preprint 2026] Li (2026, Teorema 1 y Obs. 4.4) 6 . |
| 4. Benjamini-Hochberg (BH) con tests correlacionados | No controla el FDR nominal bajo correlación (inflación ≥1,21× a q = 0,10 en dos colas y mayor en una cola con correlación negativa) y permite arrastre de nulos junto a señales fuertes. | [Sólida — preprints 2026] Dobriban (2026) 5 ; Lei (2026) 7 ; 36 . |
| 5. Bootstrap i.i.d. y Newey-West de libro de texto | El bootstrap i.i.d. destruye autocorrelación (19,65 % falsos positivos al 5 % en Canli, 2026); NW con S ≈ 0,75 T^(1/3) y críticos normales rechaza 11,4–18,0 %; NW largo sin críticos fixed-b empeora la distorsión en T = 39. | [Sólida] Lazarus et al. (2018) 12 ; simulación propia 1 ; Canli (2026) 33 . |
| 6. E-procesos continuos para confirmar SR ≈ 0,5 | Tardan 13–22 años en mediana para cruzar E ≥ 10 (potencia de solo 7–8 % en 30 meses) y pierden control de error Tipo I bajo AR(1) positiva (ρ = 0,20 → 11,6 % al 10 %). | [Sólida] Grünwald et al. (2024) 4 ; simulación propia 1 . |
| 7. Inferencia condicional poliédrica (Polyhedral MLE) | Inestabilidad severa y RMSE explosivo cuando el mejor y segundo mejor Sharpe están cercanos. | [Débil — preprint 2026] Pav (2026) 37 . |
| 8. Reusable Holdout / Thresholdout (Dwork et al., 2015) | El ruido laplaciano de privacidad diferencial eclipsa por completo un SR = 0,5 cuando el holdout solo tiene 18–30 observaciones mensuales. | [Opinión] Dwork et al. (2015) requiere gran n acotado 82 . |
| 9. Half-Kelly sobre un Sharpe seleccionado con t ≈ 1 | Trata una estimación ruidosa y sesgada por selección como cierta, sobre-apostando 3×–6× respecto al óptimo bayesiano ajustado por colas gruesas. | [Sólida] Kan & Zhou (2007) 89 ; Baker & McHale (2013) 91 ; simulación propia 1 . |
| 10. Test a nivel de operación en eventos de pánico cripto | Trata cascadas simultáneas en múltiples monedas como independientes, subestimando el SE ~3× y disparando el error Tipo I al 30–52 %. | [Sólida] Petersen (2009) 29 ; MacKinnon et al. (2023) 13 ; simulación propia 1 . |

### Tabla 13

| Sección | Autor(es) y año | Título y publicación / preprint | Nivel de evidencia | Enlace directo verificado |
|---|---|---|---|---|
| 1–2 | López de Prado, Lipton & Zoonekynd (2025/2026) | How to Use the Sharpe Ratio / Sharpe Ratio Inference (SSRN 5520741; JPM, abr. 2026) | Sólida | https://www.ssrn.com/abstract=5520741 · https://github.com/zoonek/2025-sharpe-ratio 2 |
| 1 | Lo (2002) | The Statistics of Sharpe Ratios (FAJ 58(4):36–52) | Sólida | https://doi.org/10.2469/faj.v58.n4.2453 112 |
| 1 | Ledoit & Wolf (2008) | Robust performance hypothesis testing with the Sharpe ratio (JEF 15(5):850–859) | Sólida | http://www.ledoit.net/jef_2008pdf.pdf 30 |
| 1 | Bailey & López de Prado (2012) | The Sharpe Ratio Efficient Frontier (Journal of Risk 15(2):3–44) | Sólida | https://www.davidhbailey.com/dhbpapers/sharpe-frontier.pdf 20 |
| 1 | Petersen (2009) | Estimating Standard Errors in Finance Panel Data Sets (RFS 22(1):435–480) | Sólida | https://bpb-us-w2.wpmucdn.com/u.osu.edu/dist/7/36891/files/2020/03/PetersenRFS2009clusteringfixedeffectspaneldata.pdf 29 |
| 1 | Patton, Politis & White (2009) | Correction to "Automatic Block-Length Selection for the Dependent Bootstrap" (Econ. Rev. 28(4)) | Sólida | https://public.econ.duke.edu/~ap172/Patton_Politis_White_2009.pdf 32 |
| 1 | Lazarus, Lewis, Stock & Watson (2018) | HAR Inference: Recommendations for Practice (JBES 36(4):541–574) | Sólida | https://www.princeton.edu/~mwatson/papers/HAR_Inference_Recommendations_for_Practice.pdf 12 |
| 1 | MacKinnon, Nielsen & Webb (2023) | Cluster-Robust Inference: A Guide to Empirical Practice (J. Econometrics 232(2)) | Sólida | https://arxiv.org/abs/2205.03285 · https://www.econstor.eu/bitstream/10419/247198/1/qed-wp-1456.pdf 13 |
| 2 | Harvey & Liu (2015) | Backtesting (JPM 42(1):13–28) | Sólida | https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF 46 |
| 2 | Harvey, Liu & Zhu (2016) | … and the Cross-Section of Expected Returns (RFS 29(1):5–68) | Sólida | https://people.duke.edu/~charvey/Research/Published_Papers/P118_and_the_cross.PDF 47 |
| 2 | Harvey & Liu (2020) | False (and Missed) Discoveries in Financial Economics (JF 75(5):2503–2553) | Sólida | https://people.duke.edu/~charvey/Research/Published_Papers/P143_False_and_missed.pdf 45 |
| 2 | Bailey, Borwein, López de Prado & Zhu (2014/2017) | The Probability of Backtest Overfitting (J. Computational Finance) | Sólida | https://citeseerx.ist.psu.edu/viewdoc/download?repid=rep1&type=pdf&doi=10.1.1.431.3429 42 |
| 2 | Jensen, Kelly & Pedersen (2023) | Is There a Replication Crisis in Finance? (JF 78(5):2465–2518) | Sólida | https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf 9 |
| 2 | Chen & Zimmermann (2023) | Empirical Bayes / sesgo de publicación (arXiv:2209.13623, sep. 2023) | Sólida | https://arxiv.org/pdf/2209.13623 51 |
| 2 | Mulligan (2024) | Bayesian Sharpe Ratio Estimation under Selection Thresholding (QMF 2024) | Débil (slides) | https://jmulligan.me/files/qmf_2024_bayes_sr_thresholding.pdf 38 |
| 2 | Pav (2026) | Post Selection Estimation of Sharpe Ratios (arXiv:2606.01650, jun. 2026) | Débil (preprint) | https://arxiv.org/pdf/2606.01650 37 |
| 2 | Canli (2026) | Null Zoo — Auditoría Monte Carlo de DSR, Haircut y Bootstrap (WP, sep. 2026) | Débil (WP) | https://arhancanli.github.io/null-zoo/null-zoo-v1.0.0.pdf 33 |
| 2 | Santoni, Jouanne & Scullin (2026) | Equity Strategy Backtesting: Luck or Edge? The MinervaScore (arXiv:2608.23808, ago. 2026) | Débil (preprint) | https://arxiv.org/pdf/2608.23808 40 |
| 2 | Dobriban (2026); Lei (2026) | BH Failure & Worst-Case FDR Inflation under Gaussian Dependence (jul./ago. 2026) | Sólida (pruebas en preprints) | https://faculty.wharton.upenn.edu/wp-content/uploads/2017/06/bh.pdf · https://lihualei71.github.io/FDR_BH_gaussian_lower_bound_one_two_sided.pdf 5 |
| 3 | Vovk & Wang (2021) | E-values: Calibration, combination and applications (Ann. Stat. 49(3):1736–1754) | Sólida | https://arxiv.org/abs/1912.06116 56 |
| 3 | Howard, Ramdas, McAuliffe & Sekhon (2021) | Time-uniform, nonparametric, nonasymptotic confidence sequences (Ann. Stat. 49(2)) | Sólida | https://arxiv.org/abs/1810.08240 60 |
| 3 | Wang & Ramdas (2022) | False discovery rate control with e-values (e-BH, JRSS-B) | Sólida | https://arxiv.org/abs/2009.02824 104 |
| 3 | Ramdas, Grünwald, Vovk & Shafer (2023) | Game-Theoretic Statistics and Safe Anytime-Valid Inference (Stat. Sci. 38(4)) | Sólida | https://arxiv.org/abs/2210.01948 57 |
| 3 | Wang & Ramdas (2023) | Catoni-style confidence sequences for heavy-tailed mean estimation (SPA 163) | Sólida | https://arxiv.org/abs/2202.01250 58 |
| 3 | Grünwald, de Heide & Koolen (2024) | Safe Testing (JRSS-B 86(5)) | Sólida | https://rss.org.uk/RSS/media/File-library/Events/Discussion%20meetings/Preprint-Grunwald-24-Jan-2024.pdf 4 |
| 3 | Waudby-Smith & Ramdas (2024) | Estimating means of bounded random variables by betting (JRSS-B 86(1):1–27) | Sólida | https://rss.org.uk/RSS/media/File-library/Events/Discussion%20meetings/Estimating-means-of-bounded-random-variables-by-betting.pdf 59 |
| 3 | Wang & Ramdas (2024/2025) | Anytime-valid t-tests and confidence sequences (Sequential Analysis, arXiv:2310.03722) | Sólida | https://arxiv.org/pdf/2310.03722 62 |
| 3 | Grünwald & Koolen (2025) | One-sided sequential t-test supermartingale (CWI, oct. 2025) | Sólida | https://ir.cwi.nl/pub/35763/35763.pdf 61 |
| 3 | Ramdas & Wang (2025) | Hypothesis Testing with E-values (Foundations & Trends in Statistics 1(1–2):1–390) | Sólida | https://arxiv.org/abs/2410.23614 · https://www.stat.cmu.edu/~aramdas/ebook-final.pdf 3 |
| 3 | Wang (2025) | Improved e-value thresholds (arXiv:2408.11307, oct. 2025) | Sólida | https://arxiv.org/pdf/2408.11307 66 |
| 3 | Wang, Wang & Ziegel (2026) | E-backtesting (Management Science 72(6):4952–4973; arXiv:2209.00991v7, nov. 2026) | Sólida | https://arxiv.org/pdf/2209.00991 64 |
| 3 | Yuan (2026) | Self-Normalized Inequalities for Time Series with Sample Variance Only (arXiv:2512.01817, nov. 2026) | Sólida (prueba en preprint) | https://arxiv.org/pdf/2512.01817 67 |
| 4 | Barillas, Kan, Robotti & Shanken (2020) | Model Comparison with Sharpe Ratios (JFQA) | Sólida | https://www.cesarerobotti.com/wp-content/uploads/2019/04/BKRS-JFQA.pdf 10 |
| 4 | Lewellen (2022) | Estimating Alphas and Factor Model Comparison | Sólida | https://www.hec.ca/finance/Fichier/Lewellen2022.pdf 72 |
| 5 | Dwork et al. (2015) | The Reusable Holdout (Science 349) / Generalization in Adaptive Data Analysis | Sólida | https://arxiv.org/pdf/1506.02629 81 |
| 5 | Li (2026) | The Impossible Trinity of Time-Series Validation (arXiv:2609.29530, sep. 2026) | Sólida (prueba en preprint) | https://arxiv.org/pdf/2609.29530 6 |
| 5 | Liu, Tsyvinski & Wu (2022) | Common Risk Factors in Cryptocurrency (JF 77(2):1133–1177) | Sólida | https://www.nber.org/papers/w25882 118 |
| 5 | He, Manela, Ross & von Wachter (2022/2026) | Fundamentals of Perpetual Futures (arXiv:2212.06888v7, sep. 2026) | Sólida | https://arxiv.org/abs/2212.06888 14 |
| 5 | Ackerer, Hugonnier & Jermann (2024) | Perpetual Futures Pricing (NBER WP 32936 / arXiv:2310.11771) | Sólida | https://arxiv.org/html/2310.11771v2 121 |
| 5 | Naredla (2026) | Path Signatures for Regime Detection in Cryptocurrency Markets (NHSJS, ago. 2026) | Débil (revista estudiantil) | https://nhsjs.com/wp-content/uploads/2026/08/Path-Signatures-for-Regime-Detection-in-Cryptocurrency-Markets-A-Rough-Path-Framework-Using-Spot-Perpetual-Basis-and-Funding-Rates.pdf 26 |
| 6 | Baker & McHale (2013) | Optimal Betting Under Parameter Uncertainty: Improving the Kelly Criterion (Decision Analysis 10(3)) | Sólida | https://www.researchgate.net/publication/262425087_Optimal_Betting_Under_Parameter_Uncertainty_Improving_the_Kelly_Criterion 91 |
| 6 | Busseti, Ryu & Boyd (2016) | Risk-Constrained Kelly Gambling (J. Investing 25(3); arXiv:1603.06183) | Sólida | https://arxiv.org/pdf/1603.06183 93 |
| 6 | Shin, Ramdas & Rinaldo (2024) | E-detectors: A Nonparametric Framework for Sequential Change Detection (NEJSDS 2(2)) | Sólida | https://arxiv.org/abs/2203.03532 · https://par.nsf.gov/servlets/purl/10485366 17 |
| 6 | White Rose Research Online | Efficient Computation of EVSI (metodología Monte Carlo de dos niveles) | Sólida | https://eprints.whiterose.ac.uk/id/eprint/87841/7/Estimating.pdf 96 |
| 6 | Sukhov (2026) | Bayesian Kelly Criterion with Parameter Uncertainty (SSRN 6542019) | Débil (WP) | https://github.com/sergeisukhovmkt/Bayesian-Kelly-Criterion-with-Parameter-Uncertainty 95 |
