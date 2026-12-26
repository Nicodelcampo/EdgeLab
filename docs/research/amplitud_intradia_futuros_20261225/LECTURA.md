# LECTURA — amplitud interna de acciones para operar ES, NQ, YM y RTY (2026-12-25)
Estado: EXPLORACION, sólo días DESC.

Escrita antes de medir nada contra el futuro del índice. Exploración: sólo días DESC, nada queda confirmado.

## Qué ya se probó en el repo
- **La amplitud intradía de acciones nunca se midió.** `AMPLITUD_INDICES` (112 pruebas) usa otros índices (EMD, RTY) y régimen diario.
- **NO_REPETIR cercanos:** `F-DIA-TENDENCIA-NO-ANTICIPABLE` (precio, volumen, gap y noche no anticipan si el día sigue: AUC 0,45–0,55),
  `F-DIA-TENDENCIA-CLASES-NUEVAS-NULAS` (amplitud entre índices: 0,49–0,53), `F-RELATIVO-INTRADIA-CLASES-NO`, `F-VALOR-RELATIVO-INTRADIA`.
- **Vivo:** ORB de NQ con contexto (+0,007 ATR neto por operación; vara a superar o a ayudar).

## Qué dice la literatura
| Trabajo | Qué encuentra | Qué uso |
|---|---|---|
| Gao, Han, Li y Zhou 2018 | la primera media hora predice la última (R² 1,6 %), más con volatilidad y volumen | empuje de la mañana |
| Baltussen, Da, Lammers y Martens 2021 | lo que va del día predice los últimos 30 minutos en 60 futuros; se devuelve en días. Sharpe 0,87–1,73 antes de costos | hora 14:30 y control con el propio índice |
| Aleti, Bollerslev y Siggaard 2025 (sólo el resumen) | los retornos de factores de acciones predicen el mercado dentro del día, sobre todo con incertidumbre | dispersión y sección cruzada |
| Chinco, Clark-Joseph y Ye 2019 | pocas acciones con noticias adelantan al resto un minuto; una réplica en acciones grandes no lo encuentra | no pasar a minutos |
| Connolly y Stivers 2003 | con más dispersión, el índice repite más su movimiento (semanas) | dispersión: ¿seguir o volver? |
| Stoll y Whaley 1990 | el futuro adelanta a las acciones unos 5 minutos | la amplitud puede llegar tarde: medir contra el propio índice |
| Zarattini, Aziz y Barbon 2024 (resumen de terceros) | momento intradía en SPY, Sharpe 1,33 | ya cubierto por ORB |

No apareció ningún trabajo que mida subas menos bajas intradía contra el resto del día. Lo que circula son guías sin estadística.

## Datos y controles
- Acciones: `r_AAAAMM.npz`, unas 870 por día con más de 30 millones de dólares diarios (medidos antes), sin ETF. 883 días de elección en 57 meses.
- Futuros: M1 de NT8, sin días de empalme. ES 862 días, NQ 861, YM 861, RTY 367 (desde 2017).
- Reloj comprobado: SPY contra ES a la misma marca, correlación 0,979; corrido un minuto, 0,80 y 0,74.
- La amplitud de las T se conoce a las T+1 min; se entra en la apertura de T+1. Salida 15:55. Unidad: ATR de 20 días previos.
- No son los integrantes de cada índice: es la amplitud del mercado líquido. Costo fijo en puntos: pesa mucho antes de 2018 (NQ 0,024 ATR
  de mediana contra 0,002 hoy), por eso el bruto se muestra siempre al lado.

## Lista cerrada
Amplitud: % sobre apertura, sobre cierre de ayer y sobre precio medio del día; igual ponderada y por dólares.
1. **Divergencia** 10:00, 10:30, 11:30, 13:00, 14:30: índice de un lado (0; 0,1; 0,2 ATR) y mayoría del otro (50 % o 45/55 %); y amplitud sobrante
   después de descontar el índice. Hasta 15:55 y a 60 min.
2. **Empuje** 09:45, 10:00, 10:30: ≥ 70/80/85/90 % del mismo lado, hasta 12:00 y 15:55, a favor (el signo negativo es el agotamiento).
3. **Filtro** de comprar o vender a hora fija, y acuerdo de la amplitud con cada operación de ORB.
4. **Dispersión, correlación y concentración** de la mañana (tercios): ¿la tarde sigue o devuelve? 11:00, 12:00, 13:00.
5. **RTY menos NQ** según chicas menos grandes y según igual menos ponderada; dos costos.
6. **Corto:** amplitud floja (≤ 40/30/20 %) sola, con índice arriba, con apertura en alza, con concentración o correlación alta.

Además, cada medida entra en una regresión con el recorrido del índice desde la apertura y desde ayer. **Control obligatorio:** la misma regla con el
índice, eligiendo igual cantidad de días. Si la amplitud no agrega, es «no». Elegir en ELECCION; hasta 3 reglas leen RESERVA una sola vez.
