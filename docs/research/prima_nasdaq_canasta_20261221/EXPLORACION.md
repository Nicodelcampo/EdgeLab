# Prima de volatilidad del Nasdaq: comprar los índices en la sesión siguiente (2026-12-21)

Estado: EXPLORACION (sólo DESC, 2011–2025; nada confirmado). Medido con `python -m edgelab explorar prima_nasdaq_canasta_20261221`; tabla en `TABLA.md`.

**Regla:** si la prima de QQQ (IV de 30 días al cuadrado menos varianza realizada de 20 días, foto de las 16:00) está en el quintil alto de los últimos 252 días, comprar a las 18:05 y salir a las 16:35.

- **Qué se miró:** 12 variantes acá, 36 en los dos lotes anteriores (`iv_nasdaq_sesion_20261221`, `prima_iv_sesion_20261221`) y unas 13 de robustez.
- **Neto en los cuatro índices:** +0,099 R por día de señal, 4,4 días por mes, Sharpe 0,73, p 0,017, placebo 0,003, 4/4 mercados. Los días sin señal dan −0,020 R. Con stop de 1,5 ATR, Sharpe 0,72.
- **Estable en el tiempo:** +0,10, +0,11 y +0,08 R en las tres épocas.
- **Suma a lo que hay** (con stop de 1,5 ATR, 98 meses): correlación mensual 0,06 con C2_VZ y 0,35 con IBS. Las tres juntas dan 10 días por mes y Sharpe 0,74; IBS y C2_VZ solas, 0,43.

**Lo que la debilita**
- Se eligió mirando: salió de 20 variantes, y los cuatro índices se mueven juntos, así que 4/4 no son cuatro pruebas.
- Depende de cómo se mida la prima. Aguanta con percentil de 126 o 504 días, con IV de 7 días y con VXN (t de la diferencia 2,0 a 3,0); se cae con varianza de 10 o 40 días (0,8 y 1,4) y con el cociente en vez de la resta (−0,9).
- Sólo paga el quintil alto; no hay gradiente.
- Es pariente de C2_EVRP (CARRIL2), que compra con prima mayor que cero y mantiene varios días.

**Qué sigue**
- No gastar REP con esta pata sola: potencia 45 % en 30 meses.
- Seguirla en papel con VXN, que es público y diario, y confirmar junta la familia de sesión entera (IBS, C2_VZ, prima) cuando Nico lo decida.
