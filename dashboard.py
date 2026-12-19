"""Build the portfolio view from the public, synthetic aggregate export."""

import csv
import json
from pathlib import Path

from figures import models

ROOT = Path(__file__).parent


def load(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))


def build():
    signals = load("results/signals.csv")
    scores = load("historical.csv")
    assert (
        len(signals) == len({(r["day"], r["brand"], r["topic"]) for r in signals}) == 48
    )
    assert sum(int(r["posts"]) for r in signals) == 480
    assert all(0 <= int(r["complaints"]) <= int(r["posts"]) for r in signals)
    assert len(scores) == 5
    assert all(0 <= float(r[k]) <= 1 for k in ("macro_f1", "accuracy") for r in scores)
    alerts = [r for r in signals if r["action"] == "Review"]
    assert len(alerts) == 1 and alerts[0]["topic"] == "withdrawals"
    assert float(alerts[0]["change_pp"]) == 50
    models(scores)
    template = (ROOT / "view.html").read_text(encoding="utf-8")
    payload = json.dumps([signals, scores], separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    assert template.count("__PAYLOAD__") == 1
    dest = ROOT / "docs/index.html"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(template.replace("__PAYLOAD__", payload), encoding="utf-8")


if __name__ == "__main__":
    build()
