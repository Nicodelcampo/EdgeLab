# Revisión propia de Claude: dónde me equivoqué y dónde fui demasiado estricto (2026-11-28)

Estado: REVISIÓN — pedido de Nico: «iterá en tu trabajo para mejorarlo, corregir errores y determinar dónde fuiste demasiado estricto en
fulminar ventajas».
- Alcance: lo que hice entre el 27 y el 28-nov.
- Los números nuevos son sensibilidades de pruebas ya contadas, marcadas como tales. No cambian veredictos pre-registrados: cambian
  cómo se leen.

## Resumen
| # | Lo que dije | Problema | Lectura corregida |
|---|---|---|---|
| 1 | M5: «el edge del motor es exposición» | **Demasiado estricto.** Timing Top-10 Sh 0,19 con IC 95 % [−0,41; 0,80]. Con 126 meses, el efecto mínimo detectable es 0,51 (0,77 con potencia 0,8). La exposición tampoco pasa BH | **NO_CONCLUYENTE en timing.** Lo que muestra M5 es que la medida del meta-simulador mezclaba exposición (≈ 0,5) con timing. No muestra que el timing sea 0 |
| 2 | «El prior no es ciego al futuro» | **Demasiado estricto.** Preferir el lado comprado en índices se apoya en la prima de riesgo de acciones, conocida mucho antes de 2012 | El prior usa conocimiento disponible ex ante. El problema es otro: lo que aporta es exposición, y se lo midió como si fuera timing |
| 3 | BONOS-ROTACION «EN_CONTRA, no explotable» | **Demasiado estricto en GD30/AL30.** El costo venía de una foto de spreads posterior al cierre (≈ 2,5 veces el de la rueda), y la réplica tiene 11 meses | Con el costo de rueda (×0,4): GD30/AL30 **DESC +0,25 %/mes (t 2,01)**, REP −0,12 (t −0,83, 11 meses, sin potencia). La canasta pre-registrada sigue EN_CONTRA a ×1. **GD30/AL30 pasa a NO_CONCLUYENTE**, con costo de rueda para verificar |
| 4 | MVC4 «es beta, no fuente nueva» | **Correcto como timing, demasiado tajante como cartera.** Es una prima no-equity con correlación 0,04 con Carril 2 | No es una ventaja de timing, pero sí una pata diversificadora legítima, valuada como prima (Sharpe esperado bajo, ≈ 0,3) |
| 5 | Plan: T y R en Europa «dieron cero antes de costos» | **Impreciso.** Con costo proporcional: bruto t +1,05 en todo el período (T DAX y CAC levemente +); ≈ 0 desde 2020 | «Débil antes de 2020 y ≈ 0 desde 2020». No hacer variantes sigue siendo razonable |
| 6 | Cripto spot 2018–2020 «la mitad no era operable» | **Demasiado estricto.** Antes de 2019 había margen en otras plataformas para las monedas grandes | Falta publicar la pata compradora sola; no se descuenta la confirmación |
| 7 | «No operar Carril 2 afuera» | **Bien como ventaja de timing, estricto como prima.** Afuera, desde 2009, la regla sigue positiva (Sh 0,31 sin VBB), aunque no le gana a su control | Afuera no hay evidencia de timing desde 2009; como exposición diversificada no es inútil, pero no es lo que se busca |
| 8 | Pre-FOMC «se sostiene después de publicarse» | **Demasiado permisivo** (ya corregido): con el calendario limpio, desde 2015 da t 0,68 | Sin cambios respecto de la corrección |

## Errores de método que dejo como práctica
- **Leer un nulo sin potencia como refutación:** en los puntos 1 y 3 escribí veredictos fuertes con intervalos que incluían efectos
  útiles. Todo NO_CONCLUYENTE publica su intervalo y su efecto mínimo detectable (ya era regla: «un nulo sin MDE no distingue ausencia de
  falta de poder»). Lo incumplí.
- **Usar un costo de una foto mala:** la foto de spreads posterior al cierre (K34) se usó como costo base. Un costo estimado tiene que
  ser representativo del momento en que se opera, y si no lo es, se publica su sensibilidad antes de dictar veredicto.
- **Confundir de dónde sale el conocimiento con sesgo retrospectivo:** antes de llamar retrospectivo a un prior, verificar si ese
  conocimiento existía antes del origen.

## Pendiente que esto abre
- **GD30/AL30:** medir la rotación con el costo de rueda grabado (planilla de Masella, `tools/bonos_masella_grabar.py`) en cuanto haya
  meses suficientes, y la versión con banda muerta.
- **Meta-simulador:** correr M5 con `--completo` en la máquina de Antigravity (más series → más potencia para el timing), y M6 con timing
  como medida principal.
- **Cripto OFI/CM4:** pata compradora sola en spot 2018–2020.

Aporte al referente: recupera como NO_CONCLUYENTES dos líneas que había dado por muertas (el timing del motor y la rotación GD30/AL30) y
deja como práctica no dictar veredictos fuertes sin intervalo ni costo representativo.

## Actualización (M5 v3, 100 desplazamientos)
Con 100 desplazamientos, la Top-10 da timing 0,29 (t 0,95) y exposición 0,38 (t 1,22); las no validadas, timing 0,21. La ventaja del
motor es ≈ mitad timing y mitad exposición, y ninguna parte se distingue de cero. Los números de la fila 1 de la tabla (v1, 20
desplazamientos) quedan reemplazados por estos.
