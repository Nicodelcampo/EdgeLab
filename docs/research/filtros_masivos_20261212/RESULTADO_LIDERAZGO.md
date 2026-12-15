# ¿EMD adelanta a ES? NO: es ES el que adelanta a EMD en ~1 minuto (resultado, 2026-12-12)

Estado: RESULTADO del pre-registro `PREREGISTRO_LIDERAZGO.md` (1 prueba, `LIDERAZGO_ES_EMD`). Datos: `LIDERAZGO_ES_EMD.json`.
Sólo DESC 2018-01 .. 2026-09 (1.269 sesiones), minutos RTH 09:31–16:00 NY.

| Medida | 1 minuto | 5 minutos |
|---|---|---|
| EMD(t) → ES(t+1), correlación (sólo minutos sincrónicos) | +0,0014 | −0,0141 |
| ES(t) → EMD(t+1), correlación (sincrónicos) | **+0,0915** | +0,0138 |
| Coeficiente de EMD(t) sobre ES(t+1), controlando ES(t), t por sesión | −0,08 | 0,23 |
| Años con el coeficiente positivo | 6/9 | 6/9 (con signos y tamaños que van y vienen) |
| Correlación contemporánea | 0,76 | 0,85 |

**Veredicto por la regla pre-registrada: NO LIDERA** (|t| muy lejos de 3; la correlación hacia adelante es nula).
- Lo que sí aparece es lo contrario: **ES adelanta a EMD en 1 minuto** (0,09), y a los 5 minutos ya se absorbió (0,01). Es la
  formación de precios esperada (el contrato líquido descubre primero; Lo-MacKinlay 1990).
- El texto de internet tenía el sentido al revés para minutos. Corrección también a un dato que di en el chat: EMD opera en el **95 %**
  de los minutos RTH (en 24 h es ~44 %: la iliquidez es de la noche, no de la sesión de NY).
- **Consecuencia para EdgeLab:** no se diseñan entradas en ES con señal de minuto de EMD. Los filtros de amplitud diarios y la
  divergencia de las 10:30 (lote 3) no dependen de esto y siguen.
- Pista no medida como P&L: el rezago de EMD respecto de ES (0,09 a 1 minuto) se operaría en EMD, con tick de 0,10 = USD 10 y
  spread no medido (K33); con una correlación de 0,09 el movimiento esperado es muy inferior a un tick. No se persigue.

Diagnóstico de mecanismo: la correlación sincrónica y la total son casi iguales, así que lo de 1 minuto no es artefacto de minutos sin
operación sino rezago real de EMD.
Frecuencia: no aplica.

Lectura en dos preguntas: ¿gana? no aplica, no se midió P&L; ¿de dónde? EMD no adelanta a ES (t −0,08): no hay señal que operar.
