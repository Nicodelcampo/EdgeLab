# Combinaciones intradía con motivo, y qué se puede hacer con Som, Franklin y FundedSync

Escrito el 2026-12-27 antes de medir. Sólo DESC. Pedidos de Nico: seguir con combinaciones con motivo en futuros intradía, elegidas con toda la historia; ver si U1 cruzado, Som y Franklin entran en props; ver si alguna de FundedSync se puede mejorar.

## 0. Lo que ya se sabe y no se repite
- Som y Franklin: el bruto existe hace 20 años, el neto casi no. No sirvieron: mover parámetros (81 y 32 variantes), sacar el trailing, stop, tamaño, ATR o VIX como único filtro, gamma, confluencia entre ellas, salida a las 15:30, otros mercados. Franklin comprado en NQ quedó en +0,121 R en HOLDOUT (t 1,6), con ventaja sobre comprar siempre; Som comprado no la tuvo.
- FundedSync: 70 filtros web, 2.430 lecturas de ticks, paredes de gamma, clima, estado de 20 sesiones, otras aperturas, topes en puntos: nada. El contexto 2 de 3 ayuda poco y queda en duda.
- Rupturas fuera del Nasdaq y reversión dentro del día: bruto negativo.
- Más de dos factores buscados a ciegas: nada fuera de la muestra. Acá los signos se fijan por motivo y **no se busca**.

## 1. En la cuenta
Som cerrando a las 15:55 (la versión de fábrica duerme abierta y Lucid no lo permite), Franklin en NQ y ES, y los 15 módulos. Un micro, precio y costo de hoy, desde 2018, con `en_cuenta.juzgar`: sola y sumada a ORB_NQ, dejando la parte que conservó su familia (rupturas 47 %, resto 30 %).

## 2. Un puntaje para mejorarlas, fijado antes
Una operación es **seguidora** si entra a favor de los 45 minutos previos; el módulo se clasifica por mayoría, sin mirar resultados. Cada condición vale un punto, a partes iguales.

| Seguidoras | Motivo |
|---|---|
| Ayer fue de ida y vuelta (cuerpo sobre rango menor a la mitad de su año) | los que quedaron de los dos lados tienen que salir |
| Abrió a favor de la operación | los que quedaron en contra de noche cubren de día |
| Los otros tres índices van para el mismo lado desde la apertura | es el mercado, no una empresa |
| Los 45 minutos previos van a favor | la presión sigue entrando |
| VIX de la víspera sobre la mitad de su año | coberturas obligadas a perseguir y más recorrido contra el costo |

| Contrarias | Motivo |
|---|---|
| Los otros tres índices no acompañan lo que se contradice | movimiento de pocas empresas |
| El precio ya se alejó 0,3 rangos o más del cierre previo | hay ganancia para tomar |
| VIX sobre la mitad de su año | se paga más por dar liquidez |
| Ayer fue de ida y vuelta | mercado sin dirección |

**Mejora** el módulo cuyo bruto crece con el puntaje (t de 2 o más por día), igual en años pares e impares, y que con 3 o más puntos queda mejor en la cuenta que completo. La prueba general es una sola: todos los módulos juntos.

## 3. Doce combinaciones nuevas en futuros
Un hecho central y cuatro condiciones con motivo; las dos direcciones en espejo. Entrada y salida a hora fija, stop de 0,4 rangos. Se juzga **3 de 4 condiciones o más**; el resto de los puntajes se muestra. «Fuerte»: 0,25 rangos medios o más.

| # | Mercados | Hecho | Condiciones | Ventana |
|---|---|---|---|---|
| 1 | índices | VIX de la víspera en su tercio alto y el índice abre arriba | VIX abre más bajo; la noche terminó en su mitad alta; ayer cerró en su mitad alta; los bonos no suben | 09:31–15:55 compra (espejo: VIX en su tercio bajo y abre abajo, vende) |
| 2 | índices | a las 15:00 el día va fuerte | rebalanceo obligado grande; los cuatro índices igual; VIX alto; la última hora va a favor | 15:00–15:55 a favor |
| 3 | índices | a las 12:00 un índice va fuerte y los otros no llegan a la mitad | VIX bajo; ayer también se separó para ese lado; bonos quietos; la noche no lo hacía | 12:00–15:55 en contra |
| 4 | oro, plata | el dólar se movió de noche (6E fuerte) | bonos a favor; tendencia de 20 días a favor; el otro metal igual; ayer quieto | 08:21–13:30 con el 6E |
| 5 | oro | los índices caen fuerte de noche | bonos suben; VIX alto; tendencia a favor; el oro ya sube | 09:31–13:30 compra (espejo: suben, vende) |
| 6 | petróleo | miércoles, reacción fuerte de 10:30 a 10:45 al inventario | tendencia de 20 días igual; índices igual; dólar flojo; la noche igual | 10:46–14:30 a favor |
| 7 | gas | jueves, reacción fuerte de 10:30 a 10:45 al inventario | tendencia igual; noche igual; ayer igual; abre a favor | 10:46–14:30 a favor |
| 8 | euro, libra | movimiento fuerte de 08:30 a 08:45 | bonos coherentes; oro coherente; tendencia igual; Londres igual | 08:46–12:00 a favor |
| 9 | yen | índices caen fuerte de noche | bonos suben; VIX alto; tendencia a favor; el yen ya sube | 09:31–15:00 compra (espejo) |
| 10 | bonos (ZN, ZB) | índices fuertes para un lado a las 11:00 | bonos ya se mueven al revés; VIX alto; oro acompaña al bono; tendencia del bono | 11:00–14:55 contra el índice |
| 11 | cobre, petróleo | índices suben fuerte de noche | dólar flojo; cobre y petróleo suben los dos; tendencia igual; VIX baja | 09:31–13:00 compra (espejo) |
| 12 | Nikkei | a las 09:30 Nueva York abre fuerte | yen flojo; tendencia igual; los cuatro índices igual; Tokio cerró para el mismo lado | 09:31–15:55 a favor |

**Pasa** la que con toda la historia gana neto con t de 2 o más, mismo signo en pares e impares, mejora al hecho solo y a condiciones corridas en el tiempo, y sirve en la cuenta sola o al lado de ORB_NQ. **Prueba general:** si el bruto crece con el puntaje en las doce juntas. Doce tesis por un corte: el mejor resultado se lee contra el mejor de doce al azar.
