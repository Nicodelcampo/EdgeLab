# Primas swing (sin reversión en índices de EE. UU.) llevadas a intradía

EXPLORACION, sólo DESC. **≈120 variantes** (I1–I3 47, I4 12 + 8 posteriores, I5 14 + 30 de meseta y controles, I6 8, canasta 1). **Nada pasa la corrección. Sin candidatos.** R = ATR; costos de `edgelab/costos.py` en futuros; en CFD 1,25 × horquilla + 0,6 pb (supuesto declarado). Código: `base.py`, `senales.py`, `m1.py` a `m4.py`. Tablas: `I1_I3.csv`, `I4_I6.csv`, `I5_MESETA.csv`.

## 1. Por qué no se convierten las primas lentas (bruto por día contra costo, 2008+)
| Prima | Swing, bruto/día | Sesión CME | Noche | Sólo día | Costo |
|---|---:|---:|---:|---:|---:|
| Momentum bonos y metales | +0,0095 | −0,002 | +0,004 | −0,006 | 0,047 |
| Estación (oro, plata, crudo) | +0,0254 | +0,007 | +0,006 | 0,000 | 0,031 |
| Crédito | +0,0020 | −0,001 | +0,014 | −0,014 | 0,051 |
| MACRO_RP | +0,0045 | −0,001 | +0,005 | −0,003 | 0,059 |
| Tendencia MVC1 | +0,0056 | +0,002 | +0,004 | −0,003 | 0,043 |

- Lo que hay se gana de noche; de 09:30 a 15:55 es cero o negativo, como dice la literatura. Ni el swing bruto paga un costo diario: abrir y cerrar cada día cuesta entre 1,2 y 25 veces lo que rinde un día.
- Mejor concentración: tercio más fuerte de la tendencia, de noche: bruto +0,019 (p 0,005 contra señal corrida en el tiempo) y costo 0,041; neto −0,023.
- Coincidencia de 2 o 3 primas: neto −0,047 a −0,058. Límites a 0,25/0,50 ATR: 16 de 16 negativos.

## 2. Pre-FOMC (ES+NQ+YM en canasta, 2006+)
| Forma | n días | Bruto | Neto | Sharpe | Sin 3 mejores | 2018+ | p placebo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Noche 18:05–13:55 (ya conocida) | 85 | +0,103 | +0,074 | 0,48 | 0,28 | +0,066 | 0,10 |
| Víspera 09:30–15:55 + noche | 170 | +0,102 | +0,073 | 0,69 | 0,51 | **+0,018** | 0,011 |
| Noche, sólo con VIX sobre su media de 10 días | 41 | +0,181 | +0,154 | 0,53 | 0,31 | +0,132 | 0,039 |

- Sumar la víspera sube el Sharpe pero casi todo viene de antes de 2018, y en RTY da −0,012. Con stop de 1/1,5 ATR: Sharpe 0,51/0,63.
- Sin VIX en alza la noche da −0,002: el miedo parece ser la condición, pero son 41 eventos (p 0,066 contra otras noches con miedo).
- La conferencia de prensa **no** mejora (Sharpe 0,29) y su tramo 14:30–15:30 pierde (−0,076).

## 3. TEMPORADA_INTL4 (2016+)
- Conversión directa, tramo más largo que cotizó siempre (DAX/CAC 02:05–15:50 NY; Japón/Australia 20:05–15:50): bruto +0,026, costo 0,028, **neto −0,002**. Conserva el bruto diario del swing (+0,024) y el costo se lo come entero.
- **Lo más vivo:** igual, pero sólo si las últimas 5 sesiones suman menos de −1 ATR: 369 operaciones, 2,6 días/mes, bruto +0,092, neto +0,065 R (9,6 pb), Sharpe 0,66, sin 3 mejores meses 0,37, 2018+ +0,080, 9/11 años, 4/4 mercados; fuera de temporada −0,040. Con stop 1,5: 0,65; con stop 1: 0,59. No es «sólo día»: DAX/CAC 03:00–11:30 NY da 0,32 y horas de EE. UU. −0,014 neto.
- Meseta: 20 de 20 vecinos positivos (Sharpe 0,05 a 1,23; 2–5 sesiones mejor que 8–10). Corriendo la temporada al azar en cada trimestre: p 0,025 la regla, 0,022 el promedio de los 20 y 0,012 el mejor de los 20; pero 0,23 la regla contra el mejor de 20.
- En contra: t 1,72, que con 120 variantes no es nada; años pares +0,018 e impares +0,157; sin los 10 mejores días de 83 semanas queda +0,015; DAX 2013–15 −0,156 (27 ops); en EE. UU. 2006–15 −0,091 y 2016+ sin ventaja sobre su placebo (p 0,36). La tanda miró el corte de 5 días antes de la meseta. Es comprar caídas: se superpone con IBS.

## 4. Bonos, último día hábil
Bruto +0,056 en la hora previa a la toma de precio (p 0,001 contra otros días): el efecto existe, pero ZN+ZB cuestan 0,081. Neto −0,025. Corto después: −0,092. Las horas 15:00/16:00 son de memoria, no verificadas.

## 5. Canasta de lo que ganó (Fed víspera + noche, y temporada tras caída; 2016+, stop 1,5)
Sharpe 0,73 (sin 3 mejores 0,44), correlación −0,15, 3,8 días/mes. Elegida después de mirar: no cuenta como evidencia.

## 6. Avisos
- Husos verificados: DAX, CAC, Japón y Australia están en UTC (correlación con ES máxima a 0 h en todas las épocas del año).
- **Control del arnés:** el CAC en horas de EE. UU. reproduce lo publicado (+0,025 bruto a las 16:00). El **DAX no**: acá da +0,016 a +0,020 contra +0,030 publicado, neto +0,003 contra +0,021. La fuente es otra (`data/m1dk`, sólo precio de compra; el archivo con horquilla no está en esta copia) y no pude ver cuál manda. La pista del DAX depende de la fuente hasta que se comparen.
- Un límite sin llenar cuenta como 0 en su mercado. La primera cuenta promediaba sólo los llenados y daba Sharpe 1,04 falso; corregido.

## Sigue
Anotar en papel la temporada tras caída y la noche de Fed con VIX en alza; no gastar REP. Comparar las dos fuentes del DAX. No repetir las primas lentas en intradía.

## Réplica independiente (2026-12-25)
`replica_temporada.py <mercado> <hora de entrada NY> <carpeta>`: CAC, Japón y Australia con horquilla real, sin DAX. Temporada tras caída: 213 ops, +0,084 R, t 1,9 por día. Temporada sin caída −0,039; caída fuera de temporada −0,022. Mismo signo en los tres mercados; el CAC aporta casi todo (+0,162; Japón +0,040; Australia +0,036). Son menos operaciones que en la tanda porque exige 5 sesiones seguidas dentro del mismo bloque.
