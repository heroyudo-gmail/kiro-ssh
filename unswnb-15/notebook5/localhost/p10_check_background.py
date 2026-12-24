"""Validate the leaf formula against all coalitions of a four-feature model."""
from math import comb
import numpy as np
from p09_background import explain, fit


def check():
    rng = np.random.default_rng(13)
    x = rng.normal(size=(300, 4)).astype('float32')
    y = (x[:, 0] * x[:, 1] + x[:, 2] - x[:, 3] > 0).astype(int)
    model = fit(x, y, 'XGB', 42)
    a, b = x[:6], x[6:26]
    phi, base = explain(model, a, b)
    values = {}
    for i in range(16):
        z = np.where([(i >> j) & 1 for j in range(4)], a[:, None, :], b[None, :, :])
        margins = model.predict(z.reshape(-1, 4), output_margin=True)
        values[i] = margins.reshape(6, -1).astype(float).mean(1)
    expected = np.stack([
        sum((values[i + 2**j] - values[i]) / (4 * comb(3, i.bit_count()))
            for i in range(16) if not (i >> j) & 1)
        for j in range(4)], axis=1)
    error = np.abs(phi - expected).max()
    print('Maximum absolute error', error)
    assert error < 3e-7 and np.allclose(base, values[0], atol=3e-6, rtol=0)


if __name__ == '__main__':
    check()
