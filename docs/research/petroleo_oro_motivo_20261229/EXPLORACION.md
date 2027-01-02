# Petróleo y oro con motivo propio: ninguna de las ocho paga (2026-12-29)

Estado: EXPLORACION, sólo DESC. Plan escrito y subido antes de medir: [IDEAS.md](IDEAS.md). Números: `TABLA.csv`; código: `medir.py`.
Frecuencia: de 0,5 a 5,3 días por mes cada una; 8,7 entre las ocho.
Lectura en dos preguntas: ¿gana? No: la mejor queda en cero neto. ¿De dónde? No hay señal: juntas dan bruto −0,006 rangos (t −0,4) y sus controles rinden más (+0,019).

**Variantes miradas: 8, una por idea.** En rangos medios.

| Idea | Operaciones | Bruto | Costo | Neto | Control (bruto) |
|---|---|---|---|---|---|
| DATO_CONFIRMA: seguir el golpe que coincide con una sorpresa de inventarios | 124 | +0,022 | 0,022 | 0,000 | +0,052 |
| DATO_DESMENTIDO: el precio va contra el dato | 76 | −0,034 | 0,024 | −0,058 | +0,059 |
| ESCASEZ: comprar la caída con inventarios bajos | 838 | −0,013 | 0,024 | −0,037 | +0,030 |
| CURVA: lo mismo según el cambio de contrato | 473 | −0,008 | 0,019 | −0,027 | +0,004 |
| SUSTO_DE_OFERTA: vender la suba con volatilidad implícita en alza | 94 | +0,007 | 0,020 | −0,014 | −0,020 |
| SUSTO_EN_ORO | 198 | +0,004 | 0,036 | −0,033 | −0,038 |
| ORO_SIN_MOTIVO: oro contra dólar y tasas | 131 | +0,013 | 0,033 | −0,020 | −0,006 |
| DEMANDA: petróleo, cobre y bolsa juntos | 141 | −0,001 | 0,020 | −0,022 | +0,040 |

## Qué se aprendió
- **El dato real de inventarios no ayuda después de las 10:35.** El golpe sigue más cuando el dato *no* sorprendió: lo que mueve es la diferencia con lo que esperaban los analistas, y ésa no es gratis. La aproximación con la estación no la reemplaza.
- **Nivel de inventarios y curva no ordenan la reversión del día siguiente.** En ESCASEZ el control gana al motivo: con inventarios bajos la caída sigue, no rebota.
- Ninguna llega al costo, así que no se abren variantes. Como grupo tampoco: neto −0,030, t −2,3.
- Sin mirar el futuro: alterando el precio desde cada hora de decisión en una de cada nueve sesiones, ninguna de las 503 señales revisadas cambia.

## Qué sigue
No insistir con petróleo y oro intradía sobre precio, inventarios de la EIA, curva u OVX. Reabrir sólo con la sorpresa contra el consenso de analistas (dato pago).
