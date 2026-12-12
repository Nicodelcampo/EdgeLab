# ¿EMD adelanta a ES? Liderazgo en 1 y 5 minutos (pre-registro, 2026-12-12)

Estado: PRE-REGISTRO. Familia `AMPLITUD_INDICES`, campaña `LIDERAZGO_ES_EMD`, 1 prueba. Etapa EF2 (información, sin P&L).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pedido de Nico (2026-12-12): verificar si el MidCap (EMD) sirve como indicador líder del ES, como afirma un texto de internet.
Herramienta: `python tools/amplitud_es_emd.py liderazgo` → `LIDERAZGO_ES_EMD.json`. Sólo sesiones DESC 2018-01 .. 2026-09.

Antecedentes: «amplitud de mercado, pares ES/RTY/EMD, lead-lag» (`tools/antecedentes.py`): ninguna familia mide amplitud ni liderazgo
entre índices; EMD sólo se usó como destino de transferencia (IBS, Pre-FOMC, Z, SOM). Patrón señal-en-uno, ejecución-en-otro: U1-CRUZADO.
Potencia previa: ~1.300 sesiones DESC × 390 minutos ≈ 500.000 pares de 1 minuto: una correlación de 0,005 tiene error ≈ 0,0014; con
cluster por sesión el t es conservador. Sobra potencia; el riesgo es el artefacto, no el ruido.
Diagnóstico de mecanismo: negociación no sincrónica (Lo-MacKinlay 1990): EMD no opera en ~55 % de los minutos, y eso solo hace que
ES «lidere». Por eso se mide también la correlación sólo en minutos donde los dos operaron y en barras de 5 minutos.
Frecuencia: no aplica (medición descriptiva).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §4 (se publica la tabla completa de desfases), K60 sólo DESC.
Pregunta 1: ¿EMD en t predice ES en t+1 controlando ES en t? (coeficiente de EMD con t robusto por sesión).
Pregunta 2: ¿de dónde? Si existe, ¿sobrevive en minutos sincrónicos y en 5 minutos, y tiene el mismo signo en >= 2/3 de los años?

## Regla de decisión (fijada antes de correr)
- **EMD LIDERA** si: coeficiente de EMD(t) sobre ES(t+1) con |t| >= 3, mismo signo en >= 2/3 de los años, y la correlación
  EMD(t)→ES(t+1) en minutos sincrónicos es mayor en valor absoluto que ES(t)→EMD(t+1). Sólo entonces se diseñan reglas de entrada en
  ES con señal de EMD (pre-registro propio).
- **NO LIDERA** en otro caso: la idea del «indicador líder» queda descartada en esta escala; los filtros de amplitud del lote 3
  (régimen diario y divergencia a las 10:30) siguen igual, porque no dependen del liderazgo de minuto.

## Justificación económica
El precio se descubre primero en el contrato más líquido (ES); el chico lo sigue. Si EMD adelantara, sería por información propia del
segmento mediano (crédito, economía doméstica) que el ES incorpora tarde: un efecto así existiría, si acaso, en datos macro.

## Cómo podría refutarse
Si el coeficiente cambia de signo entre años o desaparece en minutos sincrónicos, es artefacto. Un |t| >= 3 con efecto económico
menor a 1 tick de ES por operación tampoco es operable (se informa el tamaño en puntos).
