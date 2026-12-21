"""Adaptador de `LibroLord` para `Autopilot` con la misma interfaz que `AlphaInvesting`.

Permite que el ciclo del autopilot (`edgelab/autopilot/daemon.py`) opere en modo
`alpha_mode="lord"` usando `edgelab.funnel.libro_lord.LibroLord` (lock SO, reservas
idempotentes por `run_id`, sin el agotamiento irreversible de `AlphaInvesting`).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from edgelab.funnel.libro_lord import LibroLord, RUTA_CANONICA


class LordFDRAdapter:
    """Envuelve `LibroLord` exponiendo `wealth`, `bid`, `settle`, `open_bid`, `release` y `state`."""

    def __init__(
        self,
        path: Path | None = None,
        alfa: float = 0.05,
        *,
        permitir_otra_ruta: bool = False,
        familia_default: str = "AUTOPILOT",
    ):
        self.path = Path(path) if path is not None else RUTA_CANONICA
        self.alfa = float(alfa)
        self.familia_default = familia_default
        self.libro = LibroLord(self.path, alfa=self.alfa, permitir_otra_ruta=permitir_otra_ruta)
        self._meta_path = self.path.with_name(self.path.stem + ".autopilot_open.json")
        self.state = self._load()

    def _load(self) -> dict[str, Any]:
        abiertas: dict[str, Any] = {}
        if self._meta_path.exists():
            try:
                raw = json.loads(self._meta_path.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    abiertas = dict(raw.get("open", {}))
            except (OSError, ValueError):
                abiertas = {}
        return {"wealth": self.wealth, "open": abiertas, "mode": "lord"}

    def _guardar_abiertas(self, abiertas: dict[str, Any]) -> None:
        self._meta_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._meta_path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"open": abiertas}, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, self._meta_path)
        self.state = {"wealth": self.wealth, "open": abiertas, "mode": "lord"}

    @property
    def wealth(self) -> float:
        return float(self.libro.nivel(self.familia_default))

    def bid(self, campaign_id: str, n_tests: int, familia: str | None = None) -> float:
        fam = familia or self.familia_default
        abiertas = dict(self._load()["open"])
        if campaign_id in abiertas:
            return float(abiertas[campaign_id]["alpha"])
        res = self.libro.reservar(fam, campaign_id, etiqueta=f"autopilot:{campaign_id}")
        abiertas[campaign_id] = {
            "alpha": float(res["nivel"]),
            "n_tests": int(n_tests),
            "familia": fam,
            "t": int(res["t"]),
        }
        self._guardar_abiertas(abiertas)
        return float(res["nivel"])

    def settle(self, campaign_id: str, rejections: int, p_min: float | None = None) -> float:
        abiertas = dict(self._load()["open"])
        b = abiertas.pop(campaign_id)
        fam = str(b.get("familia") or self.familia_default)
        p_eval = float(p_min) if p_min is not None else (float(b["alpha"]) * 0.5 if rejections > 0 else 1.0)
        self.libro.resolver(fam, campaign_id, [(campaign_id, p_eval)])
        self._guardar_abiertas(abiertas)
        return float(self.libro.nivel(fam))

    def open_bid(self, campaign_id: str) -> dict[str, Any] | None:
        return self._load()["open"].get(campaign_id)

    def release(self, campaign_id: str, reason: str = "") -> bool:
        abiertas = dict(self._load()["open"])
        b = abiertas.pop(campaign_id, None)
        if b is None:
            return False
        fam = str(b.get("familia") or self.familia_default)
        # No se recarga ni se falsifica un rechazo: se resuelve con p=1.0 (sin pérdida fuera de regla) y se quita de abiertas
        try:
            self.libro.resolver(fam, campaign_id, [(f"released:{reason[:40]}", 1.0)])
        except KeyError:
            pass
        self._guardar_abiertas(abiertas)
        return True
