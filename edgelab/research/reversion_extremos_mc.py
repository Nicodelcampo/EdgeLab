"""REV-EXTREMOS-MC (2026-12-02): Reversión de extremos intradía desde apertura NY (inspirado en F19 rev, pctl=1.0).

Tesis monodireccional (regla 2026-12-02: nunca mezclar cont/rev en la misma familia):
- Cuando el precio se extiende desde la apertura regular de NY (`09:30 America/New_York`, DST-aware)
  más de `k * ATR_d` (`k = 1.25, 1.50, 2.00`) en cierre de vela M5 dentro de `09:35–14:30 NY`,
  se entra en reversión hacia el equilibrio intradía con stop amplio (`0.75 * ATR_d`, fricción << 0.08 R),
  target `1.5 R` y cierre máximo al fin de sesión (`15:55 NY`).
- La dirección contraria (continuación) se registra exclusivamente como `CONTROL` pareado.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.research.orb_v2_multiclase import FUENTE_COSTO
from edgelab.research.orb_v3_mecanica import cerrar_velas_m5, iterar_sesiones_causales

NOMBRE = "REV-EXTREMOS-MC"
ACEPTA_SPREAD_ESTIMADO = (
    "docs/research/tablas/REV-EXTREMOS-MC/PREREGISTRO.md — CL usa spread estimado 1 tick (K33)"
)
EJECUCIONES = [("PRECIOS", "obj", "stop", "fin_t")]
DEFINICIONES = [
    "REV_EXT_060",
    "REV_EXT_085",
    "REV_EXT_110",
]
CONTROLES = [
    "CONT_EXT_060",
    "CONT_EXT_085",
    "CONT_EXT_110",
]
CONTROL = {
    "REV_EXT_060": "CONT_EXT_060",
    "REV_EXT_085": "CONT_EXT_085",
    "REV_EXT_110": "CONT_EXT_110",
}
FILTROS = {
    "manana_ny": ("mo_ent", "<=", 720.0),
    "tarde_ny": ("mo_ent", ">", 720.0),
    "vela_rechazo": ("rechazo_pct", ">=", 0.35),
    "ext_fuerte": ("ext_atr", ">=", 0.95),
}
PREFLIGHT_PRECIO = (None, 0.25)

NY_OPEN_MO = 570   # 09:30 NY
NY_ENT_END = 870   # 14:30 NY
NY_FIN_MO = 955    # 15:55 NY

UMBRALES = [
    (0.60, "REV_EXT_060", "CONT_EXT_060"),
    (0.85, "REV_EXT_085", "CONT_EXT_085"),
    (1.10, "REV_EXT_110", "CONT_EXT_110"),
]


def eventos(ctx: dict) -> pd.DataFrame:
    """Genera eventos causales de reversión (y control de continuación) en extremos intradía desde NY Open."""
    all_defs = DEFINICIONES + CONTROLES
    rasgos = ["mo_ent", "rechazo_pct", "ext_atr"]
    cols = ["k", "lado", "ref", "ext", "rg", "obj", "stop", "fin_t"] + rasgos + all_defs

    filas: list[dict] = []

    for s in iterar_sesiones_causales(ctx):
        if not s["puede_emitir"] or not np.isfinite(s["atr_d"]) or s["atr_d"] <= 0.0:
            continue
        atr_d = float(s["atr_d"])
        o, h, l, c, v, mo, t_arr = s["o"], s["h"], s["l"], s["c"], s["v"], s["mo"], s["t_arr"]

        rel_ny = s["rel_idx"][mo[s["rel_idx"]] >= NY_OPEN_MO]
        if not len(rel_ny):
            continue
        velas_m5 = cerrar_velas_m5(rel_ny, NY_OPEN_MO, o, h, l, c, v, mo)
        if not velas_m5:
            continue

        open_ny = float(velas_m5[0]["o"])
        if not np.isfinite(open_ny) or open_ny <= 0.0:
            continue

        done = {u: False for u, _, _ in UMBRALES}
        rg_stop = 0.50 * atr_d

        for bar in velas_m5:
            mk = int(bar["mo"])
            if mk <= NY_OPEN_MO or mk > NY_ENT_END:
                continue

            ref = float(bar["c"])
            disp = ref - open_ny
            ext_atr = abs(disp) / atr_d
            if ext_atr < 0.60:
                continue

            # Dirección de reversión: si subió mucho (+), short (-1); si cayó mucho (-), long (+1)
            lado_rev = -1 if disp > 0.0 else 1
            vrng = max(float(bar["h"] - bar["l"]), 1e-12)
            # Mecha en contra del extremo (rechazo)
            if disp > 0.0:
                rechazo_pct = float((bar["h"] - max(bar["o"], bar["c"])) / vrng)
            else:
                rechazo_pct = float((min(bar["o"], bar["c"]) - bar["l"]) / vrng)
            fin_t = int(t_arr[bar["k"]]) + max(60, int(NY_FIN_MO - mk) * 60)

            def _emit(defn: str, ld: int) -> None:
                stop_px = ref - ld * rg_stop
                if ld > 0 and stop_px <= 0.0:
                    stop_px = max(1e-6, ref * 0.5)
                rg_pos = abs(ref - stop_px)
                if not (np.isfinite(rg_pos) and rg_pos > 0.0):
                    return
                obj_px = ref + ld * (1.5 * rg_pos)
                if ld < 0 and obj_px <= 0.0:
                    obj_px = max(1e-6, obj_px)
                row = {
                    "k": int(bar["k"]),
                    "lado": int(ld),
                    "ref": ref,
                    "ext": ref,
                    "rg": float(rg_pos),
                    "obj": float(obj_px),
                    "stop": float(stop_px),
                    "fin_t": fin_t,
                    "mo_ent": float(mk),
                    "rechazo_pct": rechazo_pct,
                    "ext_atr": float(ext_atr),
                }
                for dn in all_defs:
                    row[dn] = (dn == defn)
                filas.append(row)

            for umb, d_rev, d_ctrl in UMBRALES:
                if not done[umb] and ext_atr >= umb:
                    done[umb] = True
                    _emit(d_rev, lado_rev)
                    _emit(d_ctrl, -lado_rev)

    if not filas:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame(filas, columns=cols)
