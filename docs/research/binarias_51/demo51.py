"""Observación manual de ejecución. Nunca envía órdenes."""

from medir51 import D, P, pd, np


def agenda():
    x = pd.read_csv(P / "DEMO50.csv")
    a = x[x.par == "USDJPY"].copy()
    a["par"] = "AUDJPY"
    a["spread_max_previo_pips"] = np.nan
    b = a.copy()
    b["segundos"] = 900
    y = pd.concat([a, b, x], ignore_index=True)
    y["pago_antes_pct"] = ""
    y["clic_utc"] = ""
    y["vencimiento_tipo"] = ""
    y["importe_unitario"] = ""
    return y.sort_values(["senal_utc", "par", "segundos"])


def auditar(x):
    y = x.copy()
    cols = ["plataforma", "regular_u_otc", "par", "segundos"]
    if (
        y.empty
        or y[cols].isna().any().any()
        or y.duplicated(cols + ["senal_utc"]).any()
    ):
        raise ValueError("Faltan identificadores o hay señales duplicadas")
    if not y.estado.isin(
        ["liquidada", "rechazada", "no_ofrece", "sin_senal", "ausente"]
    ).all():
        raise ValueError("Registrar cada estado")
    ok = y.estado == "liquidada"
    if (
        not y.loc[ok, "resultado"].isin(["gana", "pierde", "devuelve"]).all()
        or not y.loc[ok, "pago_pct"].between(0, 100).all()
    ):
        raise ValueError("Falta resultado o pago real")
    for col in ["clic_utc", "aceptada_utc", "vence_utc", "senal_utc"]:
        y[col] = pd.to_datetime(y[col], utc=True, format="mixed")
        if y.loc[ok, col].isna().any():
            raise ValueError("Falta reloj")
    y["proceso_s"] = (y.aceptada_utc - y.clic_utc).dt.total_seconds()
    y["demora_s"] = (y.aceptada_utc - y.senal_utc).dt.total_seconds()
    y["error_plazo_s"] = (y.vence_utc - y.aceptada_utc).dt.total_seconds() - y.segundos
    if (y.loc[ok, "proceso_s"] < 0).any():
        raise ValueError("Relojes incompatibles")
    y["retorno"] = np.where(
        y.resultado == "gana",
        y.pago_pct / 100,
        np.where(y.resultado == "pierde", -1.0, 0.0),
    )
    y.loc[~ok, "retorno"] = np.nan
    y["pago_delta"] = y.pago_pct - y.pago_antes_pct
    y["adverso_pips"] = 100 * (
        (y.bid_inicio + y.ask_inicio) / 2
        - y.apertura
        + y.cierre
        - (y.bid_fin + y.ask_fin) / 2
    )
    for c in ["proceso_s", "demora_s", "error_plazo_s", "pago_delta", "adverso_pips"]:
        y.loc[~ok, c] = np.nan
    for key, g in y.groupby(cols):
        yield dict(
            zip(cols, key),
            avisos=len(g),
            liquidadas=g.retorno.count(),
            rechazo=(g.estado == "rechazada").sum(),
            ausentes=(g.estado == "ausente").sum(),
            p50=g.proceso_s.median(),
            p95=g.proceso_s.quantile(0.95),
            demora_total=g.demora_s.median(),
            desvio_plazo=g.error_plazo_s.median(),
            cambio_pago=g.pago_delta.mean(),
            adverso_pips=g.adverso_pips.mean(),
            ev=g.retorno.mean(),
            ev_aviso=g.retorno.sum() / len(g)
            if not (g.estado == "ausente").any()
            else np.nan,
        )


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        print(pd.DataFrame(auditar(pd.read_csv(sys.argv[1]))).to_string(index=False))
    else:
        agenda().to_csv(D / "DEMO51.csv", index=False)
