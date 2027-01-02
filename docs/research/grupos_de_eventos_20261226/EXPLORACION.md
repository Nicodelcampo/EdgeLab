# Buscar por grupo: los eventos no arman uno; los grupos que tenemos ya operan 18 días por mes

Estado: EXPLORACION, sólo DESC. No se leyó REP ni HOLDOUT.
Frecuencia: la canasta de eventos daba 5,6 días por mes y pierde; los grupos que ya existen, juntos, 18 días por mes desde 2020.
Lectura en dos preguntas: ¿gana neto? El grupo de eventos, no. ¿De dónde sale lo que gana? De cuatro grupos ya conocidos.

Motivo: las reglas sueltas operan muy poco. Ideas y criterio, escritos antes de medir, en `IDEAS.md`.

## 1. Un mecanismo en todos los eventos: no
La regla del BCE en 8 grupos de noticias, 5 clases de mercados y 3 esperas, a favor y en contra (240 lecturas).
- Todo junto: bruto −0,001 ATR contra 0,042 de costo.
- **Eligiendo grupos en una mitad de los años y midiendo en la otra: 851 días, neto −0,041 por día (t −2,8).** Igual que eligiendo con días sin noticia (−0,046; p 0,39).
- Índices en contra tras el empleo parecía fuerte (t 3,9 con 30 minutos de espera). Elegido en impares, en pares da −0,055.

## 2. Divisas después de cualquier banco central: tampoco
Fue el único grupo positivo en las dos mitades: 176 días, +0,108 neto (t 2,8). Sacando el BCE en euro y libra, que eligió la regla, +0,092 (t 1,9). Con la regla congelada, en cuatro divisas que nadie había mirado y sumando Canadá:

| | Ops | Días | Bruto | Neto | t |
|---|---:|---:|---:|---:|---:|
| **Conjunto nuevo** | 262 | 138 | 0,010 | **−0,006** | −0,2 |
| BCE | 92 | 51 | 0,035 | +0,019 | 0,4 |
| Canadá | 91 | 46 | −0,031 | −0,047 | −1,2 |
| Inglaterra | 48 | 27 | 0,047 | +0,030 | 0,3 |

No pasa. **`BCE_SIGUE` baja de pista a seguimiento:** queda en euro y libra, sin réplica.

## 3. Los grupos que ya tenemos
Una apuesta por grupo y día (promedio de sus patas), neto en R.

| Grupo | Días por mes desde 2020 | R por día, pares / impares | Hasta 2019 / desde 2020 |
|---|---:|---:|---:|
| Rupturas del Nasdaq | 11,3 | 0,242 / 0,149 | 0,278 / 0,181 |
| Eventos (yen, Fed, BCE, tercer viernes) | 4,6 | 0,145 / 0,113 | 0,134 / 0,119 |
| Metales de noche | 5,9 | 0,102 / 0,081 | 0,069 / 0,129 |
| Miedo y opciones en índices | – | 0,041 / 0,072 | 0,073 / 0,027 |

Entre rupturas, eventos, metales y miedo la correlación diaria es casi cero. Juntos operan 18 días por mes desde 2020 y suman 3,6 R por mes arriesgando 1 R por grupo; el peor mes, −4,8 R. **Es DESC, donde se eligieron: no es lo esperable.**

**El problema no es la frecuencia, es cuánto se achican.** En los meses de REP y HOLDOUT ya leídos (`canasta_total_rep_holdout_20261226`), la canasta de 18 pasó de Sharpe 2,27 a 0,69. ORB_NQ (0,160 a 0,137) y RUPTURA_PREVIA (0,327 a 0,305) casi no se achicaron; metales y miedo perdieron la mayor parte. Eso describe, no sirve para elegir.

## Avisos
- Japón entra desde 2011, Australia desde 2016 y Suiza desde 2015. Las fechas anteriores se agregaron a `FECHAS.json` después de esta lectura y no se usaron.
- La punta de USDCAD y NZDUSD es estimada. No cambia nada: el bruto ya es casi cero.
- Nueva Zelanda quedó afuera: decide en el corte diario del mercado.
- HistData no entregó 2026.
