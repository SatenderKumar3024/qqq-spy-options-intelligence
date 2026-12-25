"""OPEN OIS: QQQ and SPY same-day options research. Research only; it places no orders."""
import json
from pathlib import Path

__version__ = "1.0.0"
ROOT = Path(__file__).resolve().parent.parent


def load_config(name):
    return json.loads((ROOT / "config" / f"{name}.json").read_text(encoding="utf-8"))
