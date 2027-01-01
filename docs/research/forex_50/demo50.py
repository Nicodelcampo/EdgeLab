"""Agenda para observación manual. No envía órdenes ni usa datos de mercado."""

from recortar50 import D, pd
from edgelab.sdk import calendario_japon as jp


def agenda():
    dias = sorted(
        set().union(*(jp.dias_de_pago(2027, 2027, d) for d in [5, 10, 15, 20, 25]))
    )
    for dia in dias:
        t = pd.Timestamp(str(dia) + " 00:55:00", tz="UTC")
        for par, h in [("USDJPY", 300), ("EURJPY", 300), ("GBPJPY", 30)]:
            yield dict(
                senal_utc=t.isoformat(),
                buenos_aires=t.tz_convert("America/Argentina/Buenos_Aires").isoformat(),
                par=par,
                lado="PUT",
                segundos=h,
                spread_max_previo_pips=1 if h == 300 else "",
                spread_observado_005459="",
                plataforma="",
                regular_u_otc="",
                estado="",
                pago_pct="",
                aceptada_utc="",
                vence_utc="",
                apertura="",
                cierre="",
                resultado="",
                bid_inicio="",
                ask_inicio="",
                bid_fin="",
                ask_fin="",
                notas="",
            )


if __name__ == "__main__":
    pd.DataFrame(agenda()).to_csv(D / "DEMO50.csv", index=False)
