from __future__ import annotations

import hashlib
import json
import os
import sys
from importlib.metadata import distributions
from pathlib import Path

os.environ["DO_NOT_TRACK"] = "1"
os.environ["NML_DISABLE_USAGE_LOGGING"] = "1"


def main():
    import nannyml
    import numpy as np
    import pandas as pd
    from kernel import chunk_mae, fit_upper

    assert nannyml.__version__ == "0.13.1"
    reference = np.resize(np.array([0.0, -1.0, 0.25, 0.5, 1.0, -0.125, 1.5]), 2048)
    reference[-8:] = 2.0
    observed = np.repeat(np.array([0.5, 1.0, 2.0, 3.0, 0.75] * 6), 24)

    def frame(values):
        return pd.DataFrame({"y": values, "prediction": np.zeros_like(values)})

    calculator = nannyml.PerformanceCalculator(
        y_pred="prediction", y_true="y", problem_type="regression", metrics=["mae"], chunk_size=24
    )
    calculator.fit(frame(reference))
    fit_frame = calculator.calculate(frame(reference)).filter(period="analysis").to_df()
    assert len(fit_frame) == 86 and fit_frame[("chunk", "start_index")].iloc[-1] == 2040
    output = calculator.calculate(frame(observed)).filter(period="analysis").to_df()
    api_upper = output[("mae", "upper_threshold")].to_numpy()
    api_lower = output[("mae", "lower_threshold")].to_numpy()
    api_scores = output[("mae", "value")].to_numpy()
    upper = float(fit_upper(reference, 24, 3.0))
    scores = chunk_mae(observed, 720, 24)
    np.testing.assert_allclose(api_upper, upper, atol=1e-12, rtol=0)
    np.testing.assert_allclose(api_scores, scores, atol=1e-12, rtol=0)
    assert np.array_equal(api_scores > api_upper, scores > upper)
    assert np.array_equal(output[("mae", "alert")], (api_scores > api_upper) | (api_scores < api_lower))
    assert np.any(scores > upper) and np.any(scores <= upper)
    package_path = Path(nannyml.__file__).parent
    nannyml_sources = {
        path.relative_to(package_path).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(package_path.rglob("*.py"))
    }
    receipt = {
        "python_version": sys.version,
        "python_executable": sys.executable,
        "package_versions": {item.metadata["Name"]: item.version for item in distributions()},
        "nannyml_sources": nannyml_sources,
        "reference_sizes": [24] * 85 + [8],
        "analysis_chunks": 30,
        "native_upper_api": float(api_upper[0]),
        "native_upper_kernel": upper,
        "max_score_diff": float(np.max(np.abs(api_scores - scores))),
        "max_upper_diff": float(np.max(np.abs(api_upper - upper))),
        "upper_flags_match": True,
        "two_sided_flags_match": True,
    }
    with (Path(__file__).resolve().parent / "api-parity.json").open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, ensure_ascii=False, indent=2, sort_keys=True)
    print("Deterministic NannyML parity: 86 fit chunks, 30 analysis chunks; scores, upper threshold and flags match.")


if __name__ == "__main__":
    main()
