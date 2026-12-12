# Adopción: confirmación con forward de una sola mirada y BH q 0,08 (2026-12-12)

Estado: ADOPTADA en el código del PR 225 (rama `claude/muestra-nulos-20261212`) por la regla fijada antes de correr
UMBRAL_MUESTRA_20261212 (PREREGISTRO.md §Regla). Nico aprobó sumar el PR 225 el 2026-12-12 («Si sumalo e Iterá aplicando lo nuevo sobre
lo anterior»). Registrada en `docs/research/CAMBIOS_DE_MEDICION.jsonl` como `CM-CONFIRMACION-FORWARD-Q008`.

## Qué se adoptó
- `analizar_tabla.congelar(..., horizonte_forward_meses=24)` (o 12): el horizonte entra al hash de las congeladas. Empieza el mes
  siguiente al del congelado.
- `analizar_tabla.confirmar`: si las congeladas declaran forward, recorta la tabla a la ventana declarada + los meses del horizonte, falla
  con «mirada anticipada» si los datos no llegan al último mes, y aplica BH con `Q_BH_FORWARD = 0,08`. Una sola vez: `tools/tablas.py
  confirmar` ya se niega a una segunda corrida sobre el mismo hash.
- Sin forward, todo sigue igual (E0, q 0,10). La apertura del holdout no usa el forward (`con_forward=False`).
- CLI: `tools/tablas.py congelar ... --forward 24`.

## Por qué q 0,08 y con qué mundos
| Etapa | Mundos | Semilla | Qué decidió |
|---|---|---|---|
| Calibración | 8.000 nulos (1.000 por familia × 4 familias × 2 nulos: neto cero y realista) | 20261213 | q* = el mayor q de la grilla (0,10 … 0,005) cuyos falsos no superan los de E0 a q 0,10 en ambos nulos: 0,08 para F12, F24 y P12 |
| Verificación | 12.000 nulos nuevos (1.500 por familia × 4 × 2) | 20261214 | falsos de la alternativa a q 0,08 − E0 a q 0,10: IC superior ≤ 0,01 en los dos nulos — pasan las tres |
| Potencia | 2.800 mundos con efecto (0,10 R × 400; 0,05 / 0,15 / 0,25 R × 100; por familia) | 20261213 | F24 detecta 0,482 contra 0,340 (+0,142 [+0,122, +0,163]) |

Elegida F24 sobre F12 porque detecta más (+0,142 contra +0,084) con los mismos falsos; F12 queda permitida si la idea no puede esperar
(el horizonte se elige antes de congelar, nunca después de mirar). P12 queda como borrador de enmienda
(`docs/incidents/BORRADOR_AMENDMENT_HOLDOUT-A7_PARTICION_1-2_2026-12-12.md`), sin firmar.

## Lo que no cubre
- La fuente de forward versionada (PR 207) tiene que producir la tabla de los meses posteriores al congelado; este cambio sólo exige que
  esté completa antes de mirar.
- Los resultados ya confirmados con E0 no se re-miden: el cambio rige para lo que se congele desde ahora.
