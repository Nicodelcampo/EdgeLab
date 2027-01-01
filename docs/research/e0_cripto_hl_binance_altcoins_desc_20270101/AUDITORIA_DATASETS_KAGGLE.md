# Datasets de auditoría en Kaggle (`HL vs Binance` 23 mayores + 58 altcoins)

Estado: VIGENTE
Frecuencia: artefacto de auditoría y reproducibilidad (sin corridas).
Lectura en dos preguntas:
- **Pregunta 1 (¿dónde están los datos crudos para que otro agente audite todo offline?):** En el dataset **PRIVADO** de Kaggle **`nicolasbuttaro/edgelab-hl-binance-funding-audit-20270101`** (`36,84 MB` comprimidos en `5` archivos `.zip`, `934` JSONs crudos de `Hyperliquid`, `Binance USDT-M` y `Bybit`).
- **Pregunta 2 (¿qué no está en GitHub?):** Ningún dato crudo de mercado está en GitHub; sólo los scripts, pre-registros, resultados JSON/MD y este índice con checksums `sha256`.

## Archivos en Kaggle (`isPrivate: true`)

| Archivo `.zip` | Archivos JSON | Peso (MB) | `sha256` (prefijo) | Contenido |
|---|---:|---:|---|---|
| `hl_binance_cache.zip` | `115` | `12,90` | `dca75ce913805bbd` | `23` mayores `DESC/REP/HOLDOUT` (`2024-01-01 .. 2026-09-30T22:00Z`) |
| `hl_binance_cache_post0930.zip` | `115` | `1,27` | `d1a0926dfc886e36` | `23` mayores `POST_20260930` (`2026-09-28 .. 2027-01-01T16:00Z`) |
| `hl_binance_alt_cache.zip` | `240` | `8,64` | `c2d9e3a427268409` | `60` altcoins (`58` válidas) `DESC` A5 (`11` meses `2025–2026-09`) |
| `hl_binance_alt_rep_cache.zip` | `232` | `3,21` | `e13fabf2fe39d2e7` | `58` altcoins `REP` A5 (`2025-[1,5]`, `2026-[6,8]`) |
| `hl_binance_alt_ho_cache.zip` | `232` | `10,83` | `394e57e37f2792ac` | `58` altcoins `HOLDOUT` A5 + `POST_20260930` (`2025-[9,10,12]`, `2026-[1,4,9,10,11,12]`) |

## Cómo reproducir con otro agente
```bash
kaggle datasets download -d nicolasbuttaro/edgelab-hl-binance-funding-audit-20270101 --unzip -p ./audit_cache
```
Luego descomprimir los `5` `.zip` dentro de una misma carpeta y apuntar `CACHE_DIR` / `TAIL_DIR` / `REP_CACHE_DIR` / `HO_CACHE_DIR` de los scripts:
- `23` mayores: `docs/research/e0_cripto_hl_binance_funding_desc_20270101/` (`hl_bn_rep.py`, `hl_bn_holdout.py`)
- `58` altcoins + picos: `docs/research/e0_cripto_hl_binance_altcoins_desc_20270101/` (`e0_hl_bn_altcoins_desc.py`, `e0_funding_spikes_desc.py`, `e0_altcoins_spikes_desc.py`, `altcoins_rep.py`, `altcoins_holdout.py`)
