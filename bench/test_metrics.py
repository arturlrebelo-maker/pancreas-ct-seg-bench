import numpy as np
from bench.metrics import dice, hd95


def test_dice_and_hd95():
    a = np.zeros((20, 20, 20), bool); a[5:10, 5:10, 5:10] = True
    b = np.roll(a, 2, axis=0)
    assert dice(a, a) == 1.0 and hd95(a, a, (1, 1, 1)) == 0.0
    assert 0 < dice(a, b) < 1 and abs(hd95(a, b, (1, 1, 1)) - 2.0) < 1e-6
    assert np.isnan(hd95(a, np.zeros_like(a), (1, 1, 1)))
