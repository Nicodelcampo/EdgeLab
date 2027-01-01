import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_el_enfoque_llega_en_cada_mensaje_a_los_tres_agentes():
    """Pedido de Nico (2026-12-29): que el enfoque se considere en cada mensaje, con cualquier agente."""
    import os, subprocess, sys
    texto = (ROOT / "config/enfoque.md").read_text(encoding="utf-8").strip()
    for d in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"): t = (ROOT / d).read_text(encoding="utf-8"); assert texto in t and len(t.encode()) < 24_000          # Antigravity corta en 24.000 bytes
    for f, ev in ((".claude/settings.json", "UserPromptSubmit"), (".codex/hooks.json", "UserPromptSubmit"), (".gemini/settings.json", "BeforeAgent")):
        c = json.loads((ROOT / f).read_text(encoding="utf-8"))["hooks"][ev][0]["hooks"][0]["command"]; assert f"tools/enfoque.py {ev}" in c
        r = subprocess.run([sys.executable, "tools/enfoque.py", ev], cwd=ROOT, capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "ascii"}); s = json.loads(r.stdout)["hookSpecificOutput"]
        assert s["hookEventName"] == ev and s["additionalContext"].startswith(texto)
