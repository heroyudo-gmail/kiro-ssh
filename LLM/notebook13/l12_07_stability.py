"""Audit the frozen B4 policy without tuning on either test split."""
import pandas as pd
from l12_06_boundary import LIMIT, OUT, summarize


def select_b4(rows):
    candidates = summarize(rows)
    feasible = candidates[candidates.ok].sort_values(
        ["C", "L", "tau"], ascending=[False, True, True])
    return None if feasible.empty else feasible.iloc[0].tau


def main():
    report = []
    for name in ("selection", "UNSW", "two", "CIC"):
        runs = pd.read_csv(OUT / f"{name}_runs.csv")
        b = runs[runs.model == "B4"]
        if name == "selection":
            assert b.groupby("seed").tau.nunique().eq(21).all()
            tau = select_b4(b)
            assert tau is not None
            loo = pd.DataFrame([{"omitted": i, "tau": select_b4(b[b.seed != i])}
                                for i in sorted(b.seed.unique())])
            loo.to_csv(OUT / "leave_one_seed_out.csv", index=False)
            print("Reference", tau, loo.tau.value_counts(dropna=False))
        else:
            assert b.tau.eq(tau).all()
        fixed = b[b.tau == tau]
        assert len(fixed) == fixed.seed.nunique() == 20
        fail = fixed[list(LIMIT)].gt(pd.Series(LIMIT), axis="columns")
        report.append(dict(sample=name, tau=tau, **fail.sum().to_dict(),
                           any_failure=fail.any(axis=1).sum(), max_D=fixed.D.max()))
    result = pd.DataFrame(report)
    result.to_csv(OUT / "failure_counts.csv", index=False)
    print(result)


if __name__ == "__main__":
    main()
