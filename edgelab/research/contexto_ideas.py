"""Contexto para proponer ideas (agente de sesión, proponente del Debian o un deep research externo): necesidades de Nico, lo que ya
murió y por qué, lo vivo, el costo de hoy por mercado y los datos locales. `python -m edgelab contexto-ideas --write`.

Motivo (2026-12-17): el deep research de Gemini propuso 10 ideas y 7 ya estaban medidas y cerradas en el repo; dos más no encajaban
con las cuentas de Nico. Lo que el proponente no ve, lo vuelve a proponer.

K68: excluye — sólo lee el último cierre DESC como precio de referencia para expresar costos en pb; nunca calcula retornos ni cruza empalmes de roll."""
from __future__ import annotations

import datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SALIDA = ROOT / "docs/research/CONTEXTO_PARA_PROPONER.md"
MICROS = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K", "GC": "MGC", "SI": "SIL", "CL": "MCL", "HG": "MHG", "6E": "M6E", "6B": "M6B"}


def _ultimo_precio(sym: str, root: Path) -> float | None:
    """Cierre de la última vela de un mes DESC del parquet M1 NT8 (nunca HOLDOUT, EMBARGO ni TERMINAL), leyendo grupos de filas desde el
    final y sólo `datetime` y `close` (no carga el archivo)."""
    import pyarrow.parquet as pq
    from edgelab import holdout
    f = root / "data/m1nt8" / f"{sym}_M1_nonadj_utc.parquet"
    if not f.exists(): return None
    p = pq.ParquetFile(f)
    for g in range(p.num_row_groups - 1, -1, -1):
        x = p.read_row_group(g, columns=["datetime", "close"]).to_pandas().reset_index()
        ok = [holdout.a5_bloque(int(d)) == "DESC" for d in x["datetime"].dt.strftime("%Y%m%d")]
        x = x[ok]
        if len(x): return float(x["close"].iloc[-1])
    return None


def costos_hoy(root: Path | None = None) -> list[tuple[str, str, float, float]]:
    """(mercado, contrato operado, precio, ida y vuelta en pb al precio de la última vela DESC local) para los M1 NT8 disponibles."""
    from edgelab import costos
    r = root or ROOT; out = []
    for f in sorted((r / "data/m1nt8").glob("*_M1_nonadj_utc.parquet")):
        s = f.name.split("_")[0]; px = _ultimo_precio(s, r)
        if not px: continue
        for c in dict.fromkeys((MICROS.get(s, s), s)):
            try: out.append((s, c, px, round(costos.friccion_rt_puntos(c, "base") / px * 1e4, 2)))
            except Exception: continue                                    # contrato sin costo canónico (o estimado, K33): no se lista
    return out


def markdown(root: Path | None = None) -> str:
    from edgelab.research import encaje, factores
    r = root or ROOT; es = factores.cargar(r / "docs/research/FACTORES.jsonl")
    L = ["# Contexto para proponer ideas en EdgeLab", "",
         f"Estado: VIGENTE — generado por `python -m edgelab contexto-ideas --write` ({dt.date.today().isoformat()}); no editar a mano.",
         "Pegarlo entero en un prompt de investigación externa, o leerlo antes de proponer. Toda idea nueva sale con su línea «Encaje:».", "",
         "## 1. Necesidades de Nico (config/necesidades.json)", "", encaje.resumen(r), "",
         "Cada idea propuesta tiene que traer: cuenta, operaciones por mes, operaciones esperadas en meses de réplica, y para intradía el "
         "bruto necesario de `python -m edgelab movimiento`. Si no llega a los mínimos, no se propone. Lo declarado se verifica: `regla_fija` cuenta las operaciones reales en DESC y no abre REP si no llegan.", "",
         "## 2. Por qué mueren las ideas acá (lecciones)", "",
         "- Intradía: el bruto de 1–4 pb que dejan los efectos publicados no paga el viaje; mirar el bruto 2022–2026 contra el costo de hoy (tabla 4).",
         "- Efectos publicados se apagan después de publicarse (apertura europea, pre-FOMC, última media hora): exigir bruto reciente, no histórico.",
         "- Pocos eventos (8 por año) no se pueden confirmar en los meses de réplica: descartados de entrada.",
         "- Variantes de una regla muerta (otro umbral, otra hora) no son ideas nuevas: cambian el estimador, no el mecanismo.", "",
         f"## 3. Ya medido y cerrado (NO_REPETIR, {sum(e['estado'] == 'NO_REPETIR' for e in es)})", ""]
    corto = lambda s, n: (s[:n] + "…") if len(s) > n else s
    for e in sorted((e for e in es if e["estado"] == "NO_REPETIR"), key=lambda e: e["fecha"], reverse=True):
        L.append(f"- `{e['id']}`: {corto(e['factor'], 170)} — {corto(e['siguiente'], 120)}")
    L += ["", f"## 4. Costo de hoy por mercado (ida y vuelta, pb, al precio de la última vela DESC local)", "", "| Mercado | Contrato | Precio | Costo pb |", "|---|---|---|---|"]
    L += [f"| {s} | {c} | {px:,.2f} | {pb} |" for s, c, px, pb in costos_hoy(r)]
    vivas_todas = sorted((e for e in es if e["estado"] in ("PISTA_VIVA", "EN_SEGUIMIENTO")), key=lambda e: (e["fecha"], e["id"]), reverse=True)
    vivas_det = vivas_todas[:40]
    vivas_resto = vivas_todas[40:]
    L += ["", f"## 5. Vivo (PISTA_VIVA y EN_SEGUIMIENTO — {len(vivas_todas)} activas en total; top {len(vivas_det)} en detalle)", ""]
    L += [f"- `{e['id']}` ({e['estado']}): {corto(e['factor'], 150)} — {corto(e['siguiente'], 110)}" for e in vivas_det]
    if vivas_resto:
        L += [
            "",
            f"### Resto de pistas activas ({len(vivas_resto)} entradas compactas — ninguna truncada)",
            "",
            "| ID | Estado | Fecha | Dónde | Resumen |",
            "|---|---|---|---|---|",
        ]
        for e in vivas_resto:
            resumen_c = corto(e.get("factor", "").replace("|", "/").replace("\n", " "), 80)
            donde_c = corto(str(e.get("donde", "")).replace("|", "/").replace("\n", " "), 24)
            L.append(f"| `{e['id']}` | {e['estado']} | {e.get('fecha', '')} | {donde_c} | {resumen_c} |")
    L += ["", "## 6. Datos locales", "", "M1 NT8 en `data/m1nt8/` (los de la tabla 4), Dukascopy y cripto según `config/datasets_locales.json`; "
          "no hay segundos ni terceros vencimientos ni fed funds. Nico descarga NT8/JForex a pedido.", ""]
    return "\n".join(L)


def escribir(root: Path | None = None) -> Path:
    r = root or ROOT; out = r / "docs/research/CONTEXTO_PARA_PROPONER.md"
    out.write_text(markdown(r), encoding="utf-8", newline="\n"); return out
