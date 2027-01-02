# Gigantes después de su balance: la ruptura no paga; seguir el día desde las 11:30 queda como pista chica

Estado: EXPLORACION, sólo días DESC (163 meses, 2003 a 2026). No abre REP ni HOLDOUT.
Frecuencia: unas 3 operaciones por mes con las 30 más operadas y 5,5 con las 60, muy juntas en las semanas de balances.
Lectura en dos preguntas: (1) ¿gana neto? La principal no: +20 pb por día con t 1,3, y en los meses impares pierde. (2) ¿De dónde sale lo que hay? Del balance: las mismas gigantes sin balance dan cero.

Protocolo escrito antes: `IDEAS.md`. **134 cortes** (`GIGANTES.csv`, `CONTEXTO.csv`). Pb netos por día operado, con costo por acción. 480 balances de 87 empresas.

**No se descargó nada:** el repo ya tenía todas las acciones de EE. UU. por minuto en días DESC (`../acciones_rupturas_picos_20261226`), con las dadas de baja y con pre-mercado, o sea mejor que Dukascopy para esto.

| Regla, gigantes con balance | Ops | Neto | t | Un minuto tarde | Meses pares / impares | Hasta 2016 / desde 2017 |
|---|---|---|---|---|---|---|
| **Principal: ruptura de 15 minutos** | 431 | +20,1 | 1,3 | +18,4 | +56,5 / −10,2 | +6,4 / +34,5 |
| Ruptura de 5 minutos | 455 | +13,9 | 0,8 | +17,5 | +34,9 / −3,6 | +19,3 / +8,4 |
| Ruptura de 30 minutos | 403 | +16,8 | 1,3 | +14,7 | +28,1 / +7,3 | +0,8 / +33,5 |
| Seguir el salto 09:35 | 440 | −9,4 | −0,6 | −0,4 | −15,3 / −4,6 | −22,5 / +4,7 |
| **Seguir lo hecho a las 11:30** | 438 | **+26,5** | **2,4** | +22,5 | +26,1 / +26,8 | +22,3 / +30,8 |

- **El contexto no ayuda** a la principal: con 2 de 3 a favor +12,8 y sin eso +23,0. En el Nasdaq el contexto era todo; acá no. La pista del Nasdaq no se explica por lo que hace la propia acción.

## La pista: a las 11:30, seguir para donde va desde la apertura
Entrar a las 11:30 del lado en que la acción se movió desde las 09:30, stop de 1 ATR, salida al cierre.

| | 15 más operadas | 30 | 60 | Balance, no gigante | Gigante sin balance |
|---|---|---|---|---|---|
| Neto | +20,5 (t 1,4) | +26,5 (t 2,4) | +15,5 (t 2,1) | −1,6 (t −0,5) | +0,9 (t 0,2) |

- **A favor:** sólo aparece donde el motivo lo pide (gigante y con balance), en las dos mitades, antes y después de 2017, y aguanta un minuto tarde.
- **En contra:** es la mejor de 26 y contra el azar da **p 0,13**: no alcanza. Sin los 10 mejores días queda en +7,1. Con stop de 0,4 ATR baja a +19,7 (t 2,0). No era la principal.
- **No conviene abrirla:** REP y HOLDOUT de acciones con balance ya se gastaron y tienen menos días que DESC. Si afuera queda la mitad, el t esperado es cercano a 1: la lectura no decidiría nada.

## Controles y límites
- Las operaciones de la principal y de las 11:30 se rehicieron vela por vela sin el motor (`verificar.py`): sin diferencias. Los 3.252 días son DESC.
- Cada día sólo están las unas 65 acciones con volumen de apertura mayor que lo normal: un balance tranquilo no aparece. Se sabe a las 09:35, no mira el futuro.
- Costo estimado, no medido. La lista de balances sólo tiene empresas que siguen cotizando.

## Qué sigue
No seguir con balances en acciones: ya van cuatro intentos (ruptura, salto, vela y gigantes) y lo leído afuera no alcanzó. La pista de las 11:30 queda anotada.
