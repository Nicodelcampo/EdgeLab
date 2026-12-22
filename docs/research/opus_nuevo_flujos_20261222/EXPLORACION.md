# Flujos forzados y horarios institucionales, intradía (DESC)

Estado: EXPLORACION (sólo DESC, 1.179 mediciones contando controles, REP y HOLDOUT sin leer). Nada de esto está confirmado.

1 R = rango medio 18:00–16:40 de las 20 sesiones previas (por 0,75 cuando hay stop 0,75). Costos de `edgelab/costos.py` (oro con MGC, crudo y otros con el contrato grande). Empalmes excluidos. La señal usa precios hasta T y entra en T+5 min. Horarios de Londres, Tokio y Shanghái convertidos fecha por fecha, con cambio de hora.

## Qué se miró

| Mecanismo | Mejor resultado | Lectura |
|---|---|---|
| Rebote o continuación tras la liquidación (CL, NG, GC, SI, HG, ZN, ZB) | bruto ≤ 0,024 R, costo 0,019–0,08 | No paga ninguno |
| ETF apalancados hacia la liquidación (NG, CL, SI, GC) | plata: bruto +0,022 R (t 3,3), costo 0,045 | El empuje aparece, pero es la mitad del costo |
| Fixing de Londres 16:00 (6E, 6B, 6J), 15:00 (GC, SI), cierre LME (HG) | bruto ≤ 0,019 R | No paga |
| Ventana Platts del crudo (11:00–11:30 NY) | seguir si > 0,25 R: bruto +0,051, neto +0,030, 1,7 por mes, Sharpe 0,35, p 0,13 | Poca frecuencia y signo contrario al esperado (se esperaba reversión) |
| Cierre de Europa en ES/NQ/YM/RTY | bruto +0,017 R, neto −0,018 a −0,028 | No paga |
| EIA/API del crudo y previa del gas | neto entre −0,004 y +0,003 R | No paga (igual que F-NG-EIA-CONTINUACION) |
| Viernes en metales y crudo | oro: neto +0,048 R, Sharpe 0,40, p 0,09; canasta de metales 0,28 | Débil |
| Vencimiento de opciones de metales (corto 3 últimos días) | plata neto +0,052 R, p 0,08; por día del mes no hay forma clara | Parece azar |
| **Seguir la sesión china en oro** | ver abajo | Única pista |

## Pista: seguir en Londres y Nueva York el movimiento de la sesión china del oro

Regla central: movimiento de GC de 19:00 NY a 15:00 de Shanghái (02:00 o 03:00 NY) mayor que 0,30 rangos medios; se entra a favor 5 minutos después, stop 0,75 rangos, salida 16:30 NY.

| Umbral | Ops/mes | Bruto | Neto | Neto adverso | Sharpe | Desde 2022 | Sin 3 mejores meses | p | Años + |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0,25 | 5,2 | +0,102 | +0,057 | +0,044 | 0,56 | 1,46 | 0,37 | 0,031 | 14/19 |
| **0,30** | 3,95 | +0,116 | +0,071 | +0,058 | 0,58 | 1,39 | 0,35 | 0,025 | 15/19 |
| 0,35 | 2,8 | +0,172 | +0,127 | +0,114 | 0,84 | 1,65 | 0,66 | 0,004 | 15/19 |

A favor
- Crece con el tamaño del movimiento: nada por debajo de 0,2 rangos.
- Se concentra en el cierre de Shanghái. Con igual tenencia de 7 h y cortando a otras horas, sólo 02:00 y 03:00 NY dan neto claro en oro. El movimiento previo a la apertura china no sirve.
- Placebos (300 repeticiones cada uno): lado al azar p 0,003, calendario corrido p 0,003.
- Plata y cobre van en el mismo sentido en el bruto; divisas y bonos no.
- Todos los umbrales de 0,20 a 0,45, stops y dos salidas dan neto positivo en oro. Retrasar la entrada hasta 2 h la conserva.
- Repetida con velas de 1 minuto da lo mismo. Correlación mensual con IBS10 de −0,15; mezcla a igual riesgo: Sharpe 0,92 contra 0,62 de IBS10 sola (en esta medición simplificada).

En contra
- BH sobre todo lo mirado: q = 1,0. No sobrevive a la corrección.
- Nulo de selección dentro de la familia (436 celdas, lado al azar): la mejor celda (0,86) da p 0,01, pero la regla central (0,58) da p 0,17. No cuenta los otros mecanismos mirados antes.
- La ganancia sale de las ventas (umbral 0,30 sin stop: neto +0,108 contra −0,016 en compras).
- En invierno casi no paga (+0,027 R; verano +0,089). En verano el corte coincide con la apertura de Londres, así que puede ser eso y no Shanghái.
- 2008–2016 casi nulo; 2019 pierde 4,1 R. Caída máxima 10,8 R. Con costo doble queda en +0,026 R.
- Sharpe mensual 0,58 en 130 meses (t ≈ 1,9): REP solo (37 meses) tendría t esperado ≈ 1,0. Un resultado nulo ahí no diría nada.

## Qué queda y qué se descarta
- Queda como pista débil: oro, umbral 0,30. No alcanza para gastar REP sola. Sirve sumar evidencia fuera de esta muestra (futuros de Shanghái, si se consiguen) o llevarla en papel.
- Se descartan como reglas solas: liquidaciones, ETF apalancados en energía y metales, fixing de Londres, Platts, cierre de Europa, EIA/API.
- Anotado sin perseguir: el lunes largo en índices (18:30–16:30) apareció al mirar controles: neto +0,068 R, Sharpe 0,76, 4/4. No se contrastó.

Sin medir: feriados de EIA (se tomó siempre el miércoles o jueves), spread real de madrugada antes de 2025.

Scripts: `panel.py`, `base.py`, `tanda1.py` a `tanda4.py`, `dst.py`. Números: `TANDA1.json` a `TANDA4.json`. `panel/` es caché local, no va al repo.
