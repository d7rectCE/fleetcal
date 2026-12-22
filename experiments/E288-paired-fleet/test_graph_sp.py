"""Run directly for R parity and a warmed 5000-row timing; pytest needs no R."""

import subprocess
from pathlib import Path
from time import perf_counter

import numpy as np
from graph_sp import _run, graph


def _fixture(n):
    rng = np.random.default_rng(288)
    return np.where(rng.random((n, 720)) < 0.2, 2.0, 0.75)


def _sr(lr, cut):
    first = np.full(len(lr), 721, dtype=np.int16)
    state = np.zeros(len(lr))
    for t, inc in enumerate(lr.T, 1):
        state = (state + 1) * inc
        first[(state >= cut) & (first == 721)] = t
    return first


def test_uniform():
    lr = _fixture(200)
    np.testing.assert_array_equal(_run(lr, 500.5, 0.0), _sr(lr, 500.5))


def test_boundaries():
    lr = np.full((200, 720), 0.01)
    lr[19, 0] = 100
    lr[[18, 20, 118], 1] = 5
    lr[17, 3] = 5  # both active vertices have fallen back below cut
    lr[199, -1] = 100
    expected = np.full(200, 721, dtype=np.int16)
    expected[[19, 18, 199]] = [1, 2, 720]
    got = graph(lr, 100.0)
    assert got.dtype == np.int16
    np.testing.assert_array_equal(got, expected)


def test_overflow_then_deactivation():
    lr = np.full((100, 720), 1e-14)
    lr[0, :2] = 1e200
    lr[1, 40] = 5  # would alarm if vertex 0 stayed active forever
    expected = np.full(100, 721, dtype=np.int16)
    expected[0] = 1
    np.testing.assert_array_equal(graph(lr, 100.0), expected)


def check_r():
    here = Path(__file__).resolve().parent
    lr = _fixture(100)
    cut = 500.5
    proc = subprocess.run(
        [
            "C:/Program Files/R/R-4.4.2/bin/Rscript.exe",
            "--vanilla",
            str((here / "check_graph_sp.R").relative_to(here.parents[2])),
            str(cut),
        ],
        cwd=here.parents[2],
        input="\n".join(map(str, lr.ravel())).encode(),
        stdout=subprocess.PIPE,
        check=True,
    )
    ref = np.fromstring(proc.stdout.decode(), sep=" ").reshape(2, 2, 100)
    uniform, adaptive = _sr(lr, cut), graph(lr, cut)
    assert np.any(uniform != adaptive)
    for result in ref:
        np.testing.assert_array_equal(result, [uniform, adaptive])
    print("R ARL/PFA x uniform/graph OK; different first times:", sum(uniform != adaptive))


if __name__ == "__main__":
    test_uniform()
    test_boundaries()
    test_overflow_then_deactivation()
    check_r()
    data = _fixture(5000)
    for threshold in (500.5, 1440000.0):
        start = perf_counter()
        graph(data, threshold)
        print(f"5000 x 720 cut={threshold}: {perf_counter() - start:.4f} s")
