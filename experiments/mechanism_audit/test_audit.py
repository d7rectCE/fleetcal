"""Mutation tests of audit rejection paths; no simulations."""

import copy
import json
import unittest

import numpy as np
import validate_completed as audit


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((audit.QUEUE / "manifest.json").read_text(encoding="utf-8"))
        cls.digest = audit.hashlib.sha256(audit.engine.canonical(cls.manifest).encode()).hexdigest()
        cls.examples = {}
        for group in "EFGH":
            task = next(t for t in cls.manifest["tasks"] if t["group"] == group)
            with np.load(audit.runner.result_path(task), allow_pickle=False) as data:
                cls.examples[group] = (task, {k: data[k] for k in data.files})

    def test_real_schemas(self):
        for task, data in self.examples.values():
            audit.validate_payload(data, task, self.digest)

    def reject(self, group, change):
        task, original = self.examples[group]
        data = copy.deepcopy(original)
        change(data)
        with self.assertRaises(ValueError):
            audit.validate_payload(data, task, self.digest)

    def test_metadata(self):
        self.reject("E", lambda d: d.update(manifest=np.array("wrong")))

    def test_labels(self):
        self.reject("F", lambda d: d.update(variants=d["variants"][::-1]))

    def test_shape(self):
        self.reject("E", lambda d: d.update(p=d["p"][:, :, :1]))

    def test_nonfinite_diagnostic(self):
        self.reject("F", lambda d: d["estimates"].__setitem__((0, 0), np.nan))

    def test_grid_and_range(self):
        self.reject("G", lambda d: d["p"].__setitem__((0, 1, 0), 0.0015))
        self.reject("E", lambda d: d["p"].__setitem__((0, 0, 0), 0))

    def test_ties_exceed_adjusted_count(self):
        self.reject("G", lambda d: d["ties"].__setitem__((0, 0), 999))

    def test_tolerance_monotonicity(self):
        def break_order(data):
            data["p"][0, 0, 0], data["p"][0, 1, 0] = 1, 1 / 4001

        self.reject("H", break_order)

    def test_real_interval_error_rejected(self):
        with self.assertRaises(ValueError):
            audit.checked_error_lengths(0, 0.0001, 0.001)

    def test_roundoff_only(self):
        lengths, bound = audit.checked_error_lengths(0, 5.421010862427522e-20, 0.00095944328970128)
        self.assertEqual(lengths[0], 0)
        self.assertGreater(bound, 5.421010862427522e-20)

    def test_null_roles(self):
        cfg = {"delta": 0.25, "tol": 0.25}
        self.assertEqual(audit.role("H", cfg, "oracle_zero"), "power")
        self.assertEqual(audit.role("H", cfg, "oracle_tol"), "null_boundary")


if __name__ == "__main__":
    unittest.main()
