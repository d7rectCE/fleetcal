# E01P prelaunch package

Full evaluation has **NOT STARTED**. Only protocol, implementation, tests, separate smoke and
bounded cost pilot are authorized. No approval file is supplied. [Protocol](../E01P-latent-calibration/README.md).

New modules use unique names to avoid collisions with old queue `engine` / `run_queue` imports.
`confirmation_engine.py` imports read-only frozen kernels; `confirmation_runner.py` pins provenance
and rejects a full launch without later coordinator authorization for the exact final digest.
`confirmation_summary.py` creates numerical reports only; no plotting code.

Commands from `code/`, existing environment only:

```powershell
.venv/Scripts/python.exe -B -X utf8 experiments/confirmation_queue/preflight.py --tests
.venv/Scripts/python.exe -B -X utf8 experiments/confirmation_queue/preflight.py --smoke
.venv/Scripts/python.exe -B -X utf8 experiments/confirmation_queue/preflight.py --pilot
.venv/Scripts/python.exe -B -X utf8 experiments/confirmation_queue/confirmation_runner.py --prepare
```

Run the long commands in a hidden background PowerShell, log output inside `preflight/`, record
the exit code. Each preflight invocation has a bounded child timeout and terminates only its owned
process tree on timeout. Pilot limit1180s leaves20s for parent overhead within the20min cap.
Tests cap290s leaves10s for overhead within5min. Python bytecode, Numba, matplotlib and pytest
temporary output are confined to the new preflight tree; no environment changes/installs.
Source hash changes invalidate preparation and, for compute sources, invalidate pilot cost.

Three numerical worker processes at most; BLAS/OpenMP/Numba thread environment is set to1 before
numeric imports. No threadpoolctl is installed, so none is added; settings are recorded explicitly.
The pilot measures actual repeats with3 concurrent processes and two fitted schemes, not oracle or
double-bootstrap work. Margin2 reuses latent values exactly.

Approval schema for a FUTURE authorized launch:

```json
{"authorized": true, "manifest": "<final manifest digest>", "coordinator_message": "<later approval reference>"}
```

Do not create this file merely because preparation/tests/pilot succeed. Reviewer approval and
coordinator authorization remain external gates. The full-run command is in the protocol.
Summaries require every registered part and use pooled cohorts for the four primary cells;
single-cohort cells and q=.05 are descriptive. All criteria remain fixed regardless of pilot outcomes.

Budget amendment2026-11-16: user said «Лимит не обязательно 8 часов, можно и больше».
Duration is now a forecast only; there is no8h launch gate or runtime deadline. The retained pilot
estimates4.6426h centrally /5.7180h with engineering allowance at3workers; actual time may exceed8h.
Historical `pilot.json.budget_pass` is preserved as evidence and ignored by authorization. Pilot
completion and unchanged compute hashes are still required. See [budget_decision.md](budget_decision.md)
and the current [preparation report](preflight/PREFLIGHT_REPORT.md). No pilot is repeated for this amendment.
