"""Export Paper 4 base models or compare two exports without loading foreign models."""
import argparse
import hashlib
import json
import platform
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
import xgboost

from p01_data import F
from p09_prepare import CACHE, D, OUT
from p15_stage2 import ALL, SEEDS, classifier

DEST = D.parent / "models_p4"


def digest(*arrays):
    h = hashlib.sha256()
    for a in arrays:
        h.update(str((a.shape, a.dtype.str)).encode())
        h.update(a.tobytes())
    return h.hexdigest()


def export():
    DEST.mkdir(exist_ok=True)
    with np.load(OUT / "c14.npz") as source:
        X, Y = source["x"], source["y"].astype(int)
    data = {}
    for day in ALL:
        with np.load(CACHE / f"{day}.npz") as f:
            data[day] = f["x"], f["y"]
    meta = dict(features=F, seeds=SEEDS, days=list(ALL), threshold=0.5,
                python=platform.python_version(), sklearn=sklearn.__version__,
                numpy=np.__version__, xgboost=xgboost.__version__, joblib=joblib.__version__,
                test={str(d): digest(*pair) for d, pair in data.items()}, train={}, models={})
    scores = {}
    for seed in SEEDS:
        # Same source split as p19_r3_policy.run(within=False).
        tr = np.random.default_rng(seed).choice(len(Y), 71000, replace=False)[:30000]
        meta["train"][str(seed)] = digest(X[tr], Y[tr])
        for kind in ("XGB", "RF", "LR"):
            name = f"{kind}_{seed}"
            print(name, flush=True)
            model = classifier(kind, seed).fit(X[tr], Y[tr])
            path = DEST / (name + ".joblib")
            joblib.dump(model, path, compress=3)
            restored = joblib.load(path)
            meta["models"][name] = hashlib.sha256(path.read_bytes()).hexdigest()
            for day, (x, _) in data.items():
                p = model.predict_proba(x)[:, 1].astype(float)
                np.testing.assert_array_equal(p, restored.predict_proba(x)[:, 1])
                scores[f"{name}_{day}"] = p
    np.savez_compressed(DEST / "scores.npz", **scores)
    meta["scores_sha256"] = hashlib.sha256((DEST / "scores.npz").read_bytes()).hexdigest()
    (DEST / "manifest.json").write_text(json.dumps(meta, indent=2), encoding="utf8")


def compare(local, cloud, output):
    a, b = [json.loads((p / "manifest.json").read_text(encoding="utf8")) for p in (local, cloud)]
    for key in ("features", "threshold", "seeds", "days", "train", "test"):
        if a[key] != b[key]:
            raise ValueError(f"Input berbeda: {key}")
    for folder, meta in ((local, a), (cloud, b)):
        if hashlib.sha256((folder / "scores.npz").read_bytes()).hexdigest() != meta["scores_sha256"]:
            raise ValueError(f"Arsip prediksi rusak: {folder}")
    rows = []
    with np.load(local / "scores.npz") as left, np.load(cloud / "scores.npz") as right:
        for seed in SEEDS:
            for model in ("XGB", "RF", "LR"):
                for day in ALL:
                    key = f"{model}_{seed}_{day}"
                    x, y = left[key], right[key]
                    if x.shape != y.shape or not x.size or not np.isfinite([x,y]).all():
                        raise ValueError(key)
                    diff = np.abs(x-y)
                    changed = int(np.sum((x >= a["threshold"]) != (y >= a["threshold"])))
                    rows.append(dict(model=model, seed=seed, day=day, n=x.size,
                                     max_abs=diff.max(), mean_abs=diff.mean(),
                                     changed=changed, match=diff.max() <= 1e-8 and changed == 0))
    result = pd.DataFrame(rows)
    result.to_csv(output, index=False)
    print(result.groupby("model").agg({"max_abs":"max", "changed":"sum", "match":"sum"}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--compare", type=Path, help="Extracted SageMaker models_p4 directory")
    args = parser.parse_args()
    if args.compare:
        compare(DEST, args.compare, DEST.parent / "model_comparison.csv")
    else:
        export()
