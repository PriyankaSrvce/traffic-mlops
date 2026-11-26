"""Share of held-out rows with no / short / long queue 60 s ahead (for the dashboard ring chart).

Reads the production model's training data (DVC: data/sumo/queue_training_labels_v2.csv), keeps
the test seeds (123, 31415) and writes reports/phase3_drift/queue_distribution.json.
Short queue = up to 10 m (about one to two cars), long queue = more than 10 m.

Usage: python scripts/queue_distribution.py [--data data/sumo/queue_training_labels_v2.csv]
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TEST_SEEDS = [123, 31415]
SHORT_MAX_M = 10.0


def distribution(target: pd.Series) -> dict:
    n = len(target)
    return {"rows": int(n),
            "no_queue_pct": round(float((target == 0).sum()) / n * 100, 2),
            "short_queue_pct": round(float(((target > 0) & (target <= SHORT_MAX_M)).sum()) / n * 100, 2),
            "long_queue_pct": round(float((target > SHORT_MAX_M).sum()) / n * 100, 2)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, default=ROOT / "data/sumo/queue_training_labels_v2.csv")
    ap.add_argument("--output", type=Path, default=ROOT / "reports/phase3_drift/queue_distribution.json")
    a = ap.parse_args()
    frame = pd.read_csv(a.data, usecols=["seed", "queue_length_m_t_plus_60s"])
    result = distribution(frame[frame.seed.isin(TEST_SEEDS)]["queue_length_m_t_plus_60s"])
    result.update(source=a.data.name, source_sha256=hashlib.sha256(a.data.read_bytes()).hexdigest(),
                  test_seeds=TEST_SEEDS, short_queue_max_m=SHORT_MAX_M)
    a.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
