"""Offline exploratory risk–coverage audit. No inference, policy execution or training."""
from pathlib import Path
import csv
import json
import math
import numpy as np

HERE = Path(__file__).resolve().parent


def audit(panel, score, gate, p, labels, margin):
    # Stable ID ordering for reproducibility. Report ties across the cutoff.
    order = sorted(range(len(labels)), key=lambda i: (abs(margin[i] - .5), i))
    for percent in (0, 5, 10, 20, 30, 50):
        k = round(len(order) * percent / 100)
        tied = k > 0 and abs(margin[order[k-1]] - .5) == abs(margin[order[k]] - .5)
        keep = order[k:]
        fp = sum(p[i] >= .5 and labels[i] == 0 for i in keep)
        fn = sum(p[i] < .5 and labels[i] == 1 for i in keep)
        print(f"{panel},{score},{gate},{k},{len(keep)},{fp},{fn},"
              f"{100*(fp+fn)/len(keep):.2f},{int(tied)}")


def main():
    data = HERE.parents[1] / "unswnb-15/data/UNSW_NB15_training-set.csv"
    with data.open(encoding="utf-8-sig", newline="") as f:
        labels = [int(row["label"]) for row in csv.DictReader(f)]
    scores = np.load(HERE / "out_l12_01/p_unsw_sf_seed42.npy", allow_pickle=False).tolist()
    source = HERE / "out_l12_03/results_366_gemini.jsonl"
    rows = sorted(map(json.loads, source.read_text(encoding="utf-8").splitlines()),
                  key=lambda row: row["flow_idx"])
    assert len(labels) == len(scores) == 82332 and set(labels) == {0, 1}
    assert len({r["flow_idx"] for r in rows}) == len(rows) == 366
    for r in rows:
        idx = r["flow_idx"]
        assert 0 <= idx < len(labels) and labels[idx] == r["true_label"]
        assert r["parse_ok"] and math.isclose(scores[idx], r["p_xgb"], abs_tol=1e-7)
        assert math.isclose(r["p_hyb"], (r["p_xgb"] + r["p_llm"])/2, abs_tol=1e-7)
    y = [r["true_label"] for r in rows]
    x = [r["p_xgb"] for r in rows]
    h = [r["p_hyb"] for r in rows]
    assert all(0 <= v <= 1 for v in scores + h)
    print("panel,score,gate,deferred,retained,FP,FN,error_pct,cutoff_tie")
    audit("selected", "XGB", "XGB", x, y, x)
    audit("selected", "fusion", "XGB", h, y, x)
    audit("selected", "fusion", "fusion", h, y, h)
    audit("full", "XGB", "XGB", scores, labels, scores)


if __name__ == "__main__":
    main()
