# De swing a intradía: señal como dirección, señal como pata, y tope diario de la banda NQ

Estado: EXPLORACION_DESC, salvo la última sección, que relee una REP ya abierta. HOLDOUT sin abrir. Nada confirmado.

## 1. Señal swing como dirección de reglas intradía que ya operan: no
11 señales × 9 reglas; 174 celdas con datos (a favor y en contra), placebo de calendario corrido.
- 10 celdas con p < 0,05 contra 8,7 esperadas. Pasan BH 10 %: R con VIX estresado (n 5, no se lee) y Franklin en contra de una caída fuerte (−0,339 R, n 91, p 0,001).
- La banda A2 comprando tras una caída fuerte da −0,125 R contra +0,197 del resto (p 0,985): otra vez tendencia y reversión chocan.
- Post hoc: RQ5 comprando en cambio de mes, 4 índices, +0,177 R de diferencia, p 0,031. Salió de mirar esta tabla: sólo sugerencia.

## 2. Señal swing como pata dentro de la sesión (18:30–15:55, stop 1,5 ATR, 4 índices)
Sharpe diario neto: IBS<0,10 0,16; pre-FOMC 0,33 (37 fechas); cambio de mes 0,33; comprar siempre 0,02 (2018-26).
**IBS<0,10, 18:05, por período: 0,91 (hasta 2017), 0,75 (2018-21), −0,24 (2022-26).** Toda la historia 0,58, en línea con lo registrado (0,65 la canasta).
IBS<0,20 hace lo mismo: −0,22 en 2022-26. Sin stop: −0,24 y +0,19. La REP ya leída dio 1,02 mezclando años: conviene partirla por período antes de darle tamaño.
Correlación con la banda ≈ 0, pero sumarlas baja el Sharpe (1,69 → 1,24).

## 3. Tope diario de la banda A2 NQ (R por operación; 2018-26 y 2022-26)
| Tope | R por mes | 2022-26 | Peor día | Peor racha |
|---|---|---|---|---|
| ninguno | 3,38 | 3,00 | −3,29 | 17,3 |
| tras 1 pérdida | 3,06 | 2,36 | −1,21 | 12,0 |
| tras 2 / máximo 2 | 3,32 | 2,90 | −2,23 | 17,0 |
| máximo 1 | 2,99 | 2,55 | −1,21 | 11,1 |

Cuenta Lucid 50K, sola y con tope tras 1 pérdida: pasa 74 % (medido), 49 % (mitad), 26 % (sin ventaja).
R+Z sola, al tamaño de mayor valor esperado: 55 % con la mitad; con la banda y contratos enteros, 41 %. En 150K, 54 % y 54 %, con menor valor esperado.
Con tamaño ideal sin redondear, R+Z+banda pasa más (63 % contra 53 %) pero vale menos: en cuentas chicas manda el tamaño mínimo de 1 MNQ (riesgo mediano 175 USD).

## Límites
Series, topes y cuentas usan los mismos datos con los que se eligió la regla: optimista. R y Z vienen elegidos por su vendedor. ATR y tendencia se calculan sólo con sesiones DESC, que tienen huecos.

## Actualización: la REP de IBS partida por período
Con permiso de Nico se partió la REP que `ibs_giro_rep_20261222` ya había abierto (`FIJA_ST15`); no se leyó nada nuevo. R medio por día con señal, neto, y Sharpe diario:

| Período | DESC | REP | Juntos | IC 90 % juntos |
|---|---|---|---|---|
| hasta 2017 | +0,133 (1,03; 147 días) | +0,096 (0,79; 38) | +0,125 (0,98) | 0,06 a 0,19 |
| 2018-21 | +0,049 (0,49; 73) | −0,102 (−1,13; 28) | +0,007 (0,07) | −0,09 a 0,10 |
| 2022-26 | −0,026 (−0,28; 105) | +0,238 (2,74; 33) | +0,037 (0,40) | −0,04 a 0,12 |

**Corrige la sección 2: «se apaga desde 2022» no se sostiene.** Lo que se ve es una ventaja menor desde 2018, sin poder distinguirla de cero ni descartar que siga.
La REP reciente es de 33 días y la diferencia con DESC (p 0,019) no tiene explicación: no se usa para elegir. Es un corte posterior al dato, no una confirmación.
