# Cambio de contrato y otras fechas con gente obligada

Escrito antes de medir. Sólo DESC. Las fechas salen de reglas de calendario conocidas de antemano; no se usa la fecha en que nuestra serie cambia de contrato.

| Fecha | Quién está obligado | Mercados | Lado esperado |
|---|---|---|---|
| ROLL_INDICE: días hábiles 5 a 9 del mes | fondos indexados de materias primas venden el contrato cercano | CL NG GC SI HG | baja |
| AVISO: 3 días hábiles antes del primer aviso de entrega | especuladores comprados que no pueden recibir | GC SI HG ZN ZB | baja |
| VENCE_ENERGIA: 5 días hábiles antes del último día de CL y NG | los mismos | CL NG | baja |
| ROLL_ACCIONES: del jueves 8 días antes del vencimiento al miércoles siguiente | fondos que pasan compras de futuros | ES NQ YM RTY EMD | sube |
| ROLL_DIVISAS: 5 días hábiles antes del último día | coberturas | 6E 6B 6J | sin lado |
| REBAL_SP y su lunes: tercer viernes de marzo, junio, septiembre y diciembre | fondos índice | índices | sin lado |
| RUSSELL: cuarto viernes de junio y los 4 días previos | fondos índice | RTY EMD ES NQ | sube RTY |
| MSCI: último día hábil de febrero, mayo, agosto y noviembre | fondos índice | índices y NKD | sin lado |
| VIX_VENCE: miércoles, 30 días antes del tercer viernes siguiente, y el día previo | creadores de mercado de VIX | índices | sin lado |
| COLLAR: último día hábil del trimestre y los 2 previos | un fondo muy grande que renueva opciones | ES NQ YM | sin lado |
| IMPUESTOS: 3 días hábiles hasta el 15 de enero, abril, junio y septiembre | quien vende para pagar | índices ZN ZB | baja |
| JAPON: últimos 5 días hábiles de marzo | repatriación | 6J NKD | sube 6J |
| OPCIONES_METAL: 5 a 3 días hábiles antes de fin de mes | cobertura de opciones | GC SI HG | sin lado |

- **Formas (6):** comprar de noche 18:05→09:30, en la rueda 09:31→15:55, las dos juntas 18:05→15:55; en la rueda, seguir a ayer y seguir a la noche; y 18:05→15:55 seguir a ayer. El signo contrario también cuenta (prueba a dos puntas). Sin stop: primero el bruto.
- **Contra qué:** se resta la media del mismo mercado, forma y año en los días que no son esa fecha.
- **Azar:** 500 corrimientos del calendario entero, comparando con la mejor de todas las celdas.
- **Pasa a mirarse de cerca** lo que tenga bruto mayor que el costo, t mayor que 2 y el mismo signo en años pares e impares. Son 14 fechas × 6 formas = 84 celdas.
- **Subas de margen:** el CME publica el historial, pero bloquea los pedidos automáticos; quedan pendientes de que Nico baje los PDF.
