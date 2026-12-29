# Russell, Dow y oro: quién tiene que cerrar durante horas (2026-12-29)

Estado: CERRADA. Seis ideas, una versión de cada una, más siete repeticiones en otros mercados sólo para informar. Sólo DESC, desde 2010 (Russell desde 2017). Motivos subidos antes de medir (`IDEAS.md`).
Frecuencia: 0,4 a 2 operaciones por mes cada una.
Lectura en dos preguntas: ¿gana neto? No, ninguna (mejor t neto 0,67). ¿De dónde sale? En las tres primeras hay un empujón chico y real de quien está atrapado; paga el costo y casi nada más.

| Idea | Operaciones | Bruto (rangos) | Costo | Neto | t neto | p de la causa | USD brutos por micro desde 2020 | Lo que pide la cuenta |
|---|---|---|---|---|---|---|---|---|
| 1 Fondos vendidos, Russell sube | 86 | +0,048 | 0,015 | +0,033 | 0,67 | 0,77 | 18 | 51 |
| 2 Fondos vendidos, Dow sube | 144 | +0,032 | 0,025 | +0,006 | 0,20 | 0,31 | 12 | 58 |
| 3 Gestores comprados, oro baja | 154 | +0,042 | 0,034 | +0,009 | 0,26 | 0,11 | 21 | 71 |
| 4 Bono baja, Russell débil | 134 | +0,016 | 0,018 | −0,002 | −0,07 | 0,76 | −4 | 41 |
| 5 Oro vendido por efectivo | 47 | −0,030 | 0,033 | −0,063 | −1,13 | 0,85 | −34 | 141 |
| 6 Refugio en oro | 57 | −0,054 | 0,037 | −0,092 | −1,81 | 0,83 | 2 | 159 |

Ninguna pasa el punto 1 fijado antes (t neto de 2 o más). La vara por haber mirado seis era t bruto 2,41; la mejor dio 1,27.

**Lo que sí se ve.** Juntando 1, 2 y 3 con sus repeticiones (diez mercados, 1.417 operaciones, 928 días): bruto +0,040 rangos, t 3,05, a favor en nueve de diez mercados y en los tres períodos (+0,035 antes de 2020, +0,044 en 2020-2022, +0,050 desde 2023). Neto +0,010, t 0,76. Es la misma historia que `F-ESPECULADORES-APRETADOS-EXISTE-NO-PAGA`, ahora con la tabla correcta de la CFTC: el efecto existe y vale poco más que el costo. No es una confirmación independiente: comparte años y mercados con aquella.

**Error de diseño mío.** Fijé umbrales que dejan 0,4 a 2 días por mes. Con tan pocos días la cuenta pide entre 41 y 159 USD por micro: cinco de las seis eran EN VANO antes de medir. `exige` lo dejaba pasar porque juzga por Sharpe anual.

**Controles.** 0 señales cambian al alterar los precios de hoy desde las 10:00. La posición usada es la del informe ya público (domingo siguiente). Una lectura contrastada con la API oficial de la CFTC (Russell, 13/09/2022): coincide.

## Qué queda para las próximas
- `edgelab/sdk/causa.py`: la vara completa en una función, y `alcanza`, que con las fechas de las señales dice si vale medir **antes** de mirar ganancias.
- `python -m edgelab.sdk.cot`: baja las posiciones de la CFTC en cualquier máquina; antes sólo andaban en la PC de Nico.
- El sesgo de quien está atrapado sirve, a lo sumo, para elegir entre operaciones que ya pagan su costo. No como regla propia.
