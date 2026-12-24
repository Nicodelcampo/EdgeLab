# Auditoría de `walls_01` (Astra): IV Walls y Gamma Walls

Estado: EXPLORACION (sólo DESC; nada nominado). Carpetas citadas: `E:/EdgeLab-turnos/flujo_20261222/`.

2026-12-23. Sólo lectura de la carpeta de Astra. No se miró qué hizo el precio después de los niveles de Astra, ni REP ni HOLDOUT. Los resultados que se citan al final son de mediciones propias en DESC, con otra fuente de IV.

## Dictamen
- **El trabajo es prolijo y honesto:** los hashes de las tablas, los conteos (847/848, 139/114) y los placebos (677/678/582/639 en QQQ; 499/500/514/506 en SPY) se reproducen. Todas las fechas son DESC, con embargo, según la máscara oficial. El placebo no usa datos futuros.
- **Tiene dos errores que mueven los niveles** (hora y viernes) **y un diseño que no puede contestar la pregunta.**
- **La mitad IV ya estaba medida con resultados** el 2026-12-22 y dio negativo. El reporte no lo sabe.
- **Recomendación:** no seguir certificando datos ni comprarlos. Cerrar IV Walls y confluencias. Gamma, como mucho, una lectura barata en DESC.

## Lo que el reporte dejó pendiente y se puede contestar con los datos
| Pendiente | Respuesta | Evidencia |
|---|---|---|
| ¿A qué hora es la foto de opciones? | **Cerca de las 16:05 NY**, no 15:59 | El ruido entre futuro y ETF es mínimo a las 16:05–16:06: QQQ 2,2 pb contra 5,7 a las 15:59; SPY 1,7 contra 4,6 |
| ¿El interés abierto mira el futuro? | **No.** Es el del arranque del día D | El cambio de OI de D a T cabe en el volumen de D en 98 % de los contratos que cambiaron; en el volumen de T, sólo en 61–63 % |
| ¿Alcanza para usarlo en la sesión siguiente desde las 09:30? | **Sí, para investigar** | Las dos cosas existen antes de las 16:15 de D |

No queda probado que el proveedor no haya recalculado IV o gamma después. Eso importa para operar, no para descartar la idea.

## Errores a corregir
1. **Hora de referencia.** `F` es de las 15:59 y las opciones de ~16:05. Los cuatro niveles se corren una mediana de 0,05 semianchos y más de 0,10 en 23–26 % de los días. Ese 0,10 es justo el umbral de confluencia: con la hora y el viernes corregidos sobreviven 111 de 139 en QQQ y 81 de 114 en SPY.
2. **Viernes.** La banda usa siempre un día calendario, pero la IV del viernes reparte su variación en tres. La banda del viernes sale 0,72 % contra ~1,1 % los otros días en QQQ (0,46 % contra ~0,8 % en SPY). Corregida es 1,73 veces más ancha y queda en línea. Son casi 1 de cada 5 sesiones con paredes demasiado cerca del precio, que se tocan de más.

   Fórmula: `IV × √(días calendario al vencimiento / 365 / sesiones al vencimiento)`.

## Problemas de diseño
3. **El placebo IV no prueba «opciones contra nada».** Por construcción es la misma banda con otra IV (±25 %), y queda siempre a 0,15–0,25 semianchos de la real. Es la misma pared corrida, un control que ya se midió.
4. **El placebo está cargado hacia adentro:** 57–58 % cae más cerca del precio que la pared, así que se toca antes y más. En 96 % (QQQ) y 93 % (SPY) de los días los donantes de arriba y abajo son los mismos: no son controles independientes. Tienen unos 5 meses de antigüedad mediana y uno se reutiliza hasta 18 veces.
5. **La cobertura del placebo no es pareja:** en SPY, 5 % de los días de 2018 y 20 % de 2019, contra 73–83 % en 2021–2025. La comparación sería casi sólo reciente.
6. **La «pared» gamma suele ser el precio actual.** Está a 1 dólar o menos del ETF en 35 % (QQQ) y 44 % (SPY) de los casos, y es múltiplo de 5 en 55–60 %. La gamma de un vencimiento corto siempre es máxima cerca del precio. El control tiene que ser el strike vecino a igual distancia y redondez.
7. **Las confluencias son casi todas azar.** Con la pared gamma de una fecha cercana salen 124 ± 10 en QQQ (reales 139) y 102 ± 9 en SPY (114).

## Potencia
Con ~39 % de días que tocan una pared (medido antes en ES y NQ), 80 % de potencia y tres placebos por caso:

| Capa | Toques | Diferencia mínima detectable en acierto |
|---|---:|---:|
| IV QQQ | ~264 | 10 puntos |
| Confluencia QQQ | ~54 | 22 puntos |
| Confluencia SPY | ~44 | 24 puntos |

Con Holm sobre seis pruebas empeora. Las confluencias no se pueden evaluar con esta muestra.

## Lo que ya estaba medido (DESC, 2010–2026)
- **IV Walls:** 12 variantes, todas negativas. Con IV corta de ES y NQ a 1 semiancho: 42 % de rebote, bruto −0,14 R, neto −0,25 R. Contra la pared corrida: −0,04 R (t −1,4). Contra volatilidad histórica: +0,01 R (t 0,2). Carpeta `pdf_iv_walls`.
- **Techo y piso:** 12 variantes, todas negativas en neto. Carpeta `pdf_ceiling_floor`.
- **OMM:** 8 variantes declaradas, sin ventaja. Una novena, elegida después de mirar, daba positivo en NQ: *seguir* la ruptura de la banda, lo contrario de lo que dice el vendedor. Carpeta `pdf_omm`.
- **Esa novena se probó hoy en cinco mercados y no se sostiene.** Con la banda de 1 movimiento esperado, NQ da +0,023 ATR neto (t 1,25), pero ES, YM, RTY y oro juntos dan −0,019 (t −1,7), y desde 2018 cero (−0,002). Script `seguir.py`.
- **Límite:** esa medición usó otra fuente de IV y todos los años desde 2010; no son exactamente los niveles de Astra. La comparación que propone Astra (IV contra volatilidad histórica) es la misma y ya dio cero.

## Si se quiere cerrar gamma
Una sola lectura en DESC, exploratoria:
- Pared de máxima gamma contra el strike vecino del mismo lado, de igual redondez, a ±1–2 strikes.
- Sólo paredes a más de 0,25 semianchos del precio.
- Usar `niveles_corregidos_QQQ.csv` y `niveles_corregidos_SPY.csv`, de esta carpeta.
- Si no le gana al vecino, cerrar.

Expectativa baja: los estudios externos ya leídos no encuentran diferencia contra strikes comunes.

## Visor
Funciona y muestra lo que dice. Hereda los dos errores de arriba. Le falta avisar cuándo la pared gamma está pegada al precio.

Scripts: `aud.py`, `aud2.py`, `aud3.py`, `corregir.py`.
