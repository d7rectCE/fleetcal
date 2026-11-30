# Brief Codex: E01P protocol, implementation and cost pilot — NO FULL LAUNCH YET

16.11.2026. Follow-up to completed E–H technical audit. Coordinator retains scientific decisions. User authorized new hypothesis-driven experiments via project workflow, but this Task authorizes protocol/code/tests/pilot ONLY. Full queue requires a later coordinator message after independent prelaunch review.

## Workspace and protected files

Root C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект. Read root/code AGENTS, .agents/skills/experiment/SKILL.md, project-reviewer and relevant instructions; preserve existing dirty tree. No commits/push/dependency installs/worktrees/subworkers. Do not alter fleetcal, venv, old E01–O raw/code/protocols, old audit files, chapter/PDF/DOCX, existing plans/readmes/state. Only write NEW code/experiments/E01P-latent-calibration/**, code/experiments/confirmation_queue/**, code/tests/test_confirmation_queue.py, and NEW code/docs/project/stage1-gap-audit-2026-11-16.md. If any exists, inspect before modifying; don't overwrite user files.

## Project contract (not silently changed)

User's desired wrapper gives significance per model and fleet; alpha .05 intuitive user-facing threshold, methods free. Current provided stage1 requires fixed-ref score + horizon maximum bootstrap + multiplicity with E[V] primary, synthetic feasibility, metrics, package, PH/ADWIN integration with river, mentor signoff by24.11. New series is narrow OPTIONAL extension to feasibility/early-stage2 calibration, not a condition to hold stage1 open forever and not a replacement of that roadmap. No FWER switch. No ready-product or universal-new-method claims.

## Frozen candidate hypotheses proposed by coordinator

Already observed: E01F latent signed->abs reduces false rates greatly but t3 CUSUM q=.005 remains .0067 (67/10000, CI above nominal); E01G double bootstrap modestly improves a different Gaussian AR1 task at244 worker-hours, so DO NOT repeat G. I/M highlight that changing score can hide loss increases; here retain absolute-loss score and change calibration. Next question: can a cheap prespecified conservative margin give usable reference-only significance, and does it transfer to mild ARMA misspecification?

H_P1 (calibration, primary): for CUSUM .25 at q=.005, latent signed->abs with REPORTED p_adj=min(1,2*p_latent) has false-alarm probability bounded by .005 within Monte-Carlo uncertainty, separately in (a) t3 AR1(.6) and (b) t3 ARMA(1,1)(.6,.4). R10000 independent full ref+monitor periods per DGP, two prespecified seed cohorts5000 each. Acceptance: one-sided Clopper–Pearson upper bound at confidence97.5% PER DGP <=.005 (Bonferroni two cells for joint95%). Compute exact binomial upper, not nominal-in-CI. If not met: not accepted or inconclusive as appropriate, never retune factor/seed/B midrun. Alpha=.05 q results descriptive secondary. No acceptance q=.0005.

H_P2 (nontrivial detection): same margin-arm CUSUM at q=.005 detects a sustained scale increase x1.5 starting at tau72 (hour index0-based) by H720 with one-sided CP lower97.5% >=.5 per DGP (two primary cells joint95%). R1000 per DGP/scenario, seed cohorts500 each. Count only FIRST alarms >=tau and <H as discoveries; earlier alarms separate false/early, not successful detection. Also scale x1.25 with sameR as descriptive sensitivity. Do not assert superiority at unequal false rates or negligible power loss. Both H_P1 andH_P2 required for narrowly qualified candidate usability; this is not a guarantee over all processes or over whole p-CDF.

Margin2 is chosen based on historical results, therefore this is a new search-derived candidate evaluated on NEW heldout seeds, not a preregistered discovery independent of prior F. It is a simple conservative adjustment, not methodological novelty or replication of Gandy/Capizzi.

## Exact proposed experiment

- n2000, H720, bootstrapB4000, tol0, specs CUSUM .25 and nonoverlap mean168 (baseline). Identical observed absolute-loss trajectories for all methods.
- Arms: direct_abs_t; latent_t_then_abs; latent_margin2 uses SAME latent bootstrap and p from previous arm then min(1,2*p). Thus only TWO costly fits/bootstrap per repeat, margin adds no resampling.
- Fit only original signed ref for latent, absolute ref for direct; the extra signed information must be explicit. In every synthetic pair generate ref and monitor before applying abs and reestimate synthetic abs ref mean/sd for scores. Recover signed mean consistently with frozen E01F. Preserve continuous state through ref/monitor boundary. No using mon for fit/normalization. Reuse frozen functions in imports only or copy transparently into new engine with provenance; don't modify old imports/scripts.
- DGP a: same finite-burn t3 AR1 as F, phi.6, marginal sd1, physical mean0. DGP b: phi.6, theta.4, unit-variance independent t3 innovations (t3/sqrt3), ARMA output standardized by KNOWN POPULATION variance (1+theta^2+2phi*theta)/(1-phi^2), not sample ref+monitor. Use sufficiently long burn (e.g.3000) for ARMA; document difference from control and F, do not call exact replication. Absolute values AFTER generation. Power multiply signed monitor observations at index>=72 by1.25 or1.5 around physical zero before abs.
- Scalar p = (1+#{M*>=M})/(B+1); max over H, first-crossing thresholds consistent with p rules for each arm and q. Margin threshold equivalent raw q/2, exact tie/grid tests required. At most one alarm per model/period. For homogeneous null K10, E[V]=10*falseRate; empirical independent groups of10 can be derived from heldout periods if useful, but not pretend a correlated/mixed-null park or common/local detector was tested.
- R total24000 evaluation repeats (2DGP*(10000null+1000power1.25+1000power1.5)), two independent seed cohorts with disjoint paths/seedsequence; no shared learned oracle thresholds. No known-DGP arm needed here; point to F existing oracle evidence, not a new competing product.
- Base seed2026111601 and SHA256 config/group/cohort/chunk with collision guards; old seeds untouched. All planned configs explicitly frozen in manifest with versions, source/protocol hashes and archive.
- Record p for direct/latent (and margin derivable), maxima, first crossings per q/spec, tau, cohort and metadata, fit diagnostics and wall times, without storing huge trajectories. Reproducible summaries allcells: N/count/rate/CI, exact upper/lower primary bounds, E[V] implication, prechange alarms, detection fractions and delays conditional on detection, misses, paired method differences with caveats.
- Include evaluation of q .05 and .005. Empirical nominal control at these points only; do not say all p are superuniform. State B resolution and Monte Carlo calibration uncertainty.

## Compute and workflow gates

Historical wording below: the dated amendment at the end supersedes ONLY the full-run hard8h gate.

Max3 worker processes and numerical thread pools1 perworker; use numba to minimize overhead. Full-run HARD BUDGET: predicted wall<=8h at3workers based on full-size timing pilot, no hidden doublebootstrap. Pilot max20min wall includingJIT, measure up to3 full-size representative repeats per DGP and separately both schemes, no scientific selection by outcomes; smoke separate uncommitted samples. If pilot predicts>8h, STOP and report timings/options without changing scientific criteria. Full queue not launched in this Task regardless of pilot success.

Only existing environment; atomic checkpointing, skip validatedcomplete chunks onresume; no oversubscription; exact source snapshot to be verified beforelaunch. Runner status distinguishes computation and summaryfailure; no silent recovery or infinite retries. Need test for plot/CI zero or avoid plotting in prelaunch deliverables. Charts optional; if creating new plotting code load dataviz instructions first.

Read-only existing audit/test/primary-source comparison may be used for provenance. Do not label new simple margin as published correction; Timans/Podkopaev and old baseline variations have different nulls and are not forced into this narrow comparison. Document why mandatory baseline here is mean168 and direct calibrator; broader benchmarks remain laterstages.

## Stage1 gap-audit in parallel with preparation

NEW code/docs/project/stage1-gap-audit-2026-11-16.md: exact user's four steps and required artifacts -> existing evidence -> unresolved acceptance -> minimal action. Inspect current package tests/integration with river; do not merely repeat25old tests. Can run current test suite once (no queue or old simrepeats) if<=5min; execute longer command inbackground. Preserve teststdout/returncode in new confirmation_queue/preflight/. Distinguish own checks from independent reviewer. Identify PH exact river vs custom PH_RUN alpha1, ADWIN usinglibrary and needed integration test rather than claiming own implementation. Explicitly note mentor signoff unavailable locally and documentation/source reconciliation not yet done. Do not edit officialreports or declare stage1closed.

## Deliverables

Protocol README and code, testresults, numerical-pilot timings+feasible budget, manifest/archive preparation, and short gap audit. Return exact paths and proposed full launch command, fileschanged, H_P1/H_P2, sources preserved, unresolved blockers and explicit FULL RUN NOT STARTED. No author self-acceptance; independent prelaunch review will be separate. If implementation problem changes scope/hypothesis, ask coordinator rather than inventing a solution. Do not spawn workers or alter any other files.

## Датированное дополнение16.11.2026 — изменение условия бюджета

Точная цитата пользователя, переданная координатором: «Лимит не обязательно 8 часов, можно и больше».
Основание: dispatch `ctx_c42a0ceb4a22`, task `task_ebeb10a5dd8a`.
Она отменяет полный HARD BUDGET8h, остановку при прогнозе>8h и pass/fail по стоимости как условие
запуска или научной приёмки. Это изменение условий, а не исправление runtime deadline: его в runner
не было; terminate по8часам не требуется и не добавляется. Прогноз длительности сохраняется и
может оказаться меньше фактического времени. Макс3workers, thread1, checkpoint/resume, R/B,
гипотезы, seeds и научные критерии сохраняются. Лимит отдельного пилота20мин не меняется.
Существующий пилот с прогнозом5.71799ч не повторять при неизменной численной части; сохранить его
оригинал и явно проверить provenance. До full launch обновить manifest/source snapshot нового P;
старые E–H не изменять. FULL RUN STILL FORBIDDEN до итогового prep report, отдельного независимого
prelaunch review реализации и следующего сообщения координатора. Детали —
[budget_decision.md](../../../experiments/confirmation_queue/budget_decision.md).
