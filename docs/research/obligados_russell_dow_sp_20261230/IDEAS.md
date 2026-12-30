# Tres reglas con motivo para Russell, Dow y S&P de día (2026-12-30)

Escrito y subido antes de medir. Sólo DESC. Nico dio el sí a volver a buscar reglas nuevas en estos tres mercados.

**Por qué acá.** `donde` da lugar al lado de ORB_NQ en RTY, YM y ES de día. La vara es de unos 23 a 34 USD brutos por operación con cinco días por mes.

**Diseño fijo, por lo aprendido hoy.** Se mira a las 10:30, se entra a las 10:31 y se sale a las 15:55. Stop de 0,5 rangos si sigue un movimiento y de 2 rangos si compra una caída. LIDER y ROTACION se miden solas y con el contexto de dos de tres (ayer de ida y vuelta, VIX sin salto, noche a favor), que ya existe. RECOMPRAS va sola: comprar una caída y pedir que la noche haya ido a favor se contradice.

**Contado antes de medir, sin mirar ganancias.** Ninguna cambia si se alteran los precios desde las 10:30 (0 de 12 sesiones en cada mercado). Días por mes desde 2020: LIDER 5,9 y RECOMPRAS 5,7. ROTACION con 0,3 rangos daba 2,5 y no servía en la cuenta; se bajó a 0,15 sin ver ganancias y da 3,1 en el Russell y 3,4 en el Dow.

## Los tres motivos
**1. LIDER: los otros mercados ya se movieron y el índice va atrasado.** Un fondo que maneja acciones, bonos, petróleo y divisas reparte el ajuste en horas. La relación cambia de signo según la época (en 2022 el bono arrastraba a las acciones para el mismo lado; en 2015, al revés), por eso se estima cada día con las 60 sesiones previas: cuánto suele moverse el índice de 16:00 a 10:30 según ZN, CL y 6E. Se opera hacia lo que piden los tres si el pedido está en el 40 % más grande de las 250 sesiones previas y el índice hizo menos de la mitad. *Control:* mismo pedido, con el índice ya puesto al día. *Antecedente:* los cruces de a pares con signo fijo dieron que no (`cruces_mercados_20261226`); acá el signo sale de la época y se piden los tres juntos.

**2. ROTACION: sale plata de tecnológicas y entra en el resto.** Un gestor que tiene que estar siempre invertido no se va a caja: vende unas y compra otras, y tarda el día. Si a las 10:30 el Nasdaq va más de 0,15 rangos contra ayer para un lado y el Dow (o el Russell) va para el otro, se sigue al Dow (o al Russell). *Control:* el Dow o el Russell igual de movidos con el Nasdaq para el mismo lado. *Antecedente:* apostar a que la diferencia vuelve dio que no; el líder seguía.

**3. RECOMPRAS: las empresas compran sus acciones en las caídas, salvo cuando lo tienen vedado.** Las recompras son de los mayores compradores de acciones de EE. UU. y suelen poner órdenes abajo del precio. Antes del balance la mayoría se frena: desde unas dos semanas antes de fin de trimestre hasta que presenta. Con el índice 0,3 rangos o más abajo a las 10:30: con ventana abierta, comprar; con ventana cerrada (del 15 del último mes del trimestre al 24 del mes siguiente), vender. Mercados: S&P y Dow. *Controles:* el Russell, cuyas empresas recompran poco, tiene que dar menos; y las mañanas de suba, donde no hay motivo. *Límite conocido:* algunas empresas siguen comprando con un plan automático durante la veda.

## Criterio (cinco pruebas)
1. Neto con t de 2,5 o más, agrupado por día.
2. Gana más que su control, y p de 0,05 o menos al correr los avisos en el tiempo.
3. Neto positivo antes y desde 2018, en cada mercado, y sin sus diez mejores días.
4. RECOMPRAS: además ganan en bruto las dos mitades (comprar con ventana abierta y vender con ventana cerrada).
5. En la cuenta, con un contrato por día, suma al lado de ORB_NQ.

Lo que no llegue en bruto al costo se corta sin variantes. No se abre REP ni HOLDOUT.
