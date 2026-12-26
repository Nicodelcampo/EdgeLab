# Dos ideas de flujos sacadas de la web: ninguna pasa

Estado: EXPLORACION (sólo DESC). 38 variantes miradas. Operaciones y costos del motor de fichas; placebo: los demás días.
Herramientas: `bajar.py` (Tesoro y Fed, públicos), `medir.py`. Resultados en ATR de 20 sesiones.

## 1. Vender índices el día en que el Tesoro retira más de 25.000 millones netos
| Mercado, 09:30–15:55 | Días | Bruto | Costo | Neto | t | Placebo neto | p contra placebo |
|---|---:|---:|---:|---:|---:|---:|---:|
| ES | 259 | 0,015 | 0,046 | −0,031 | −0,75 | −0,068 | 0,16 |
| NQ | 261 | 0,032 | 0,031 | 0,001 | 0,03 | −0,065 | 0,07 |
| RTY | 153 | 0,024 | 0,019 | 0,005 | 0,09 | 0,017 | 0,60 |

- Esos días son algo peores que los demás en ES y NQ, pero no alcanza para pagar el costo. Desde la noche anterior tampoco paga en ES ni en NQ; en RTY da 0,011 (t 0,19).
- **Con reservas escasas, donde la idea debía andar, hay 26 días y el bruto es negativo en los tres mercados.** El tramo reportado por la fuente empieza en noviembre de 2025 y casi no cae en DESC: ahí no se refutó.
- Comprar los días de devolución neta pierde en ES y NQ (51–53 días); en RTY hay pocos.
- Como filtro del IBS: 28 días de retiro con neto −0,004 contra 0,091 en los neutrales. Son muy pocos para decidir.

## 2. Vender RTY contra ES en la semana previa al fin de mes (T−8 a T−3, corrida por T+1)
- Por sesión: 368 días, bruto 0,020, costo 0,053, **neto −0,032** (t −1,30). Con la noche: −0,027.
- Contra 15 ventanas desplazadas sale 4.ª y 7.ª: no se distingue. Desde 2022 el bruto es negativo.

## Qué sigue
- Cerradas las dos en esta forma. No se prueban umbrales ni horas vecinas.
- Divisas de fin de mes por país usa los índices de Dukascopy; hay copia privada en Kaggle (`nicolasbuttaro/edgelab-dukascopy-m1-20261222`), no hace falta la PC.
- Desequilibrio de cierre como interruptor nocturno: medido el mismo día, no agrega (`docs/research/desequilibrio_cierre_20261224/EXPLORACION.md`).
