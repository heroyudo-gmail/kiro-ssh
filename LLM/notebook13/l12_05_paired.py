"""Paired, stratified resampling of saved classifications. No LLM calls."""
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import json
import math
import numpy as np

SOURCE = Path(__file__).resolve().parent / "out_l12_03/results_366_gemini.jsonl"


def compare(rows, draws=10000, seed=42):
    """Estimate fusion minus XGBoost error counts, keeping sampling quotas fixed."""
    groups = defaultdict(list)
    for row in sorted(rows, key=lambda r: r["flow_idx"]):
        y = row["true_label"]
        zone = row["zone"]
        assert y in (0, 1) and row["parse_ok"]
        assert math.isclose(row["p_hyb"], (row["p_xgb"] + row["p_llm"]) / 2)
        category = row["true_attack_cat"] if zone == "Confident_Attack" else ""
        x = int((row["p_xgb"] >= .5) != y)
        h = int((row["p_hyb"] >= .5) != y)
        groups[zone, y, category].append(h - x)
    rng = np.random.default_rng(seed)
    boot = np.zeros((draws, 2), dtype=int)
    counts = np.zeros((2, 3), dtype=int)
    for (_, label, _), values in sorted(groups.items()):
        a = np.asarray(values)
        counts[label] += np.bincount(a + 1, minlength=3)
        boot[:, label] += rng.choice(a, size=(draws, len(a))).sum(axis=1)
    delta = counts[:, 2] - counts[:, 0]
    print("numpy", np.__version__, "draws", draws, "seed", seed, "strata", len(groups))
    print("corrected, unchanged error status, newly wrong (normal / attack)", counts.tolist())
    for r in (1, 2, 5, 10):
        sample = boot[:, 0] + r * boot[:, 1]
        estimate = int(delta[0] + r * delta[1])
        print("FN/FP", r, "delta", estimate, "95% percentile interval",
              np.percentile(sample, [2.5, 97.5]).tolist())
        if r == 1:
            print("error difference (percentage points)", estimate * 100 / len(rows),
                  np.percentile(sample * 100 / len(rows), [2.5, 97.5]).tolist())
    return counts


if __name__ == "__main__":
    raw = SOURCE.read_bytes()
    records = [json.loads(line) for line in raw.splitlines()]
    assert len(records) == len({r["flow_idx"] for r in records}) == 366
    print("input sha256", sha256(raw).hexdigest())
    compare(records)
