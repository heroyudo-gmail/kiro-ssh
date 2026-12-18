"""Recompute Paper 9 descriptive results from saved CSVs only. No notebook execution."""
import csv
from pathlib import Path

import numpy as np
from scipy.stats import t, ttest_rel

ROOT = Path(__file__).resolve().parent
SEEDS = [13, 42, 101, 202, 303]
SHORT = SEEDS[:3]
P = 'FCL-PerCal'
R = 'FedReplay'
METRICS = ('avg_mcc', 'worst_phase_mcc', 'bwt_mcc')


def read(i):
    path = ROOT / 'notebooks' / f'out_p8_0{i}' / f'p8_0{i}_raw.csv'
    with path.open(encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh))


main, adaptation, sensitivity = map(read, [1, 2, 3])
methods = list(dict.fromkeys(r['method'] for r in main))
if (len(main), len(adaptation), len(sensitivity)) != (40, 40, 18):
    raise ValueError('Unexpected row counts')


def values(method, key, frac=None, size=None):
    rows = adaptation if frac is not None else sensitivity if size is not None else main
    group = [r for r in rows if r['method'] == method
             and (frac is None or float(r['adapt_frac']) == frac)
             and (size is None or int(r['buf_per_phase']) == size)]
    group.sort(key=lambda r: int(r['seed']))
    if [int(r['seed']) for r in group] != (SHORT if size is not None else SEEDS):
        raise ValueError((method, key, frac, size))
    return np.array([float(r[key]) for r in group])


def label(m):
    return 'FedAvg-Sqrt' if m == 'WCA-FedAvg' else m


def half(x):
    return t.ppf(.975, len(x)-1) * x.std(ddof=1) / np.sqrt(len(x))


def ci(x):
    return f'{x.mean():.4f} ± {half(x):.4f}'


def old_scores(m):
    final = np.mean([values(m, k) for k in ('mcc_t1_15', 'mcc_t2_17', 'mcc_t3_18')], axis=0)
    return final - values(m, 'bwt_mcc'), final


def holm():
    tests = {}
    for m in methods:
        if m != P:
            for k in METRICS:
                x, y = values(P, k), values(m, k)
                tests[m, k] = ttest_rel(x, y).pvalue
    adj = 0
    for i, key in enumerate(sorted(tests, key=tests.get)):
        adj = min(1, max(adj, tests[key]*(len(tests)-i)))
        tests[key] = adj
    return tests


def row(*items):
    return '| ' + ' | '.join(map(str, items)) + ' |'


def tables():
    yield 'Tabel 3b'
    adjusted = holm()
    for m in methods:
        if m != P:
            yield row(label(m), *(f'{(values(P,k)-values(m,k)).mean():+.4f} ({adjusted[m,k]:.4f})'
                                  for k in METRICS))
    yield 'Tabel 3c'
    for m in methods:
        first, last = old_scores(m)
        yield row(label(m), ci(first), ci(last), ci(last-first))
    yield 'Tabel 4'
    for frac in (.01, .05):
        for m in ('FedPer-Cal', 'FedEWC', R, P):
            yield row(f'{frac:.0%}', m, *(ci(values(m, k, frac)) for k in
                      ('emerging_recall', 'emerging_mcc', 'old_retention_mcc')))
    yield 'Tabel 4a'
    for frac in (.01, .05):
        for k, title in [('emerging_mcc', 'Domain baru'), ('old_retention_mcc', 'Retensi')]:
            x = values(P, k, frac) - values(R, k, frac)
            yield row(f'{frac:.0%}', title, f'{x.mean():+.4f}',
                      f'[{x.mean()-half(x):+.4f}, {x.mean()+half(x):+.4f}]')
    yield 'Tabel 5'
    for size in (100, 500, 1000):
        for m in (R, P):
            time = values(m, 'time_total_s', size=size)
            yield row(m, size, f"{values(m,'buffer_ram_kb',size=size).mean():.1f}",
                      f'{time.mean():.2f} ± {time.std(ddof=1):.2f}',
                      *(f'{values(m,k,size=size).mean():.4f}' for k in METRICS))


def plots():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    colors = ['#405570', '#007669', '#995222', '#733f89']
    folder = ROOT / 'figure'
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                        'axes.spines.left': False, 'axes.edgecolor': '#a8b4c0'})
    fig, ax = plt.subplots(figsize=(8, 4.4), layout='constrained')
    for i, m in enumerate(methods):
        first, last = old_scores(m)
        ax.plot([last.mean(), first.mean()], [i,i], color='#afbac4', lw=2)
    for j, title in enumerate(['When first learned', 'After final phase']):
        ax.scatter([old_scores(m)[j].mean() for m in methods], range(len(methods)),
                   color=colors[j], marker=['o','D'][j], s=50, zorder=3, label=title)
    ax.set_yticks(range(len(methods)), list(map(label, methods)))
    ax.invert_yaxis()
    ax.set_xlabel('Mean MCC across the first three domains')
    ax.grid(axis='x',alpha=.25)
    ax.legend(loc='lower center', bbox_to_anchor=(.5,1), ncol=2, frameon=False)
    fig.savefig(folder/'p8_retention_endpoints.png', dpi=220)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(9, 3.6), layout='constrained')
    order = ['FedPer-Cal','FedEWC',R,P]
    for ax, (k, name) in zip(axes, [('emerging_mcc','New domain'),('old_retention_mcc','Earlier domains')]):
        for i, m in enumerate(order):
            for j, frac in enumerate((.01,.05)):
                x = values(m,k,frac)
                ax.errorbar(x.mean(), i+.13*(2*j-1), xerr=half(x), fmt=['o','D'][j],
                            capsize=3, color=colors[j], label=f'{frac:.0%}' if not i else None)
        ax.set_title(name, loc='left')
        ax.set_xlabel('MCC')
        ax.grid(axis='x',alpha=.25)
        ax.set_yticks(range(4),order)
        ax.xaxis.set_major_locator(MaxNLocator(5))
    axes[0].invert_yaxis()
    axes[1].legend(ncol=2, loc='lower right', bbox_to_anchor=(1,1), frameon=False)
    fig.savefig(folder/'p8_adaptation_ci.png', dpi=220)
    plt.close(fig)


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    print(*tables(), sep='\n')
    if '--plots' in sys.argv:
        plots()
