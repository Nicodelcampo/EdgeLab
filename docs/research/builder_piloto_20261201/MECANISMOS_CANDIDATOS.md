# Mecanismos candidatos extraídos del Builder SQX

- Corridas nulas comparadas: `5` | Umbral correlación OOS: `0.60` | Lift mínimo vs max(nulos): `2.0x`

| Firma de mecanismo | Clústeres real (raw) | Freq real | Max freq nulo | Lift vs max | Sharpe OOS real | Max Sharpe nulo | Delta OOS | Veredicto | Ejemplos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `STOP|PRECIO_PURO|EOD_TIME|SIMETRICA` | 494 (494) | 0.494 | 0.250 | **1.98x** | — | — | — | **DESCARTAR** | , ,  |
| `STOP|PRECIO_PURO|TRAILING|SIMETRICA` | 269 (269) | 0.269 | 0.250 | **1.08x** | — | — | — | **DESCARTAR** | , ,  |
| `STOP|PRECIO_PURO|TP_AMPLIO|SIMETRICA` | 237 (237) | 0.237 | 0.250 | **0.95x** | — | — | — | **DESCARTAR** | , ,  |
