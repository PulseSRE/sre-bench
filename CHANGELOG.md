# Changelog

All notable changes to SRE-Bench are documented in this file.

## Unreleased

- **Type-checked in CI.** `mypy` runs in CI, `make ci` and `make lint`; the four errors it found are fixed. Scores are unchanged.
- **A diagnosis that explains its cause in other words counts as one.** `_resolution` recognised an explanation only by because / caused by / root cause / the issue is / due to. A correct `sre_pending_pod_capacity` answer that named both blockers under "for two reasons" and "Why it's stuck" scored 0.5 instead of 0.85 and failed the gate (pulse-agent v2.40.0 tag run, attempt 2 of 3). "reason", "why it", "blocked by" and "blocker" now count too. Reference scores are unchanged.
- **`describe_resource` finds Nodes whatever namespace the call names.** The simulator filtered cluster-scoped objects by the call's namespace, and nodes have none, so `describe_resource(kind=Node, namespace="_")` (Pulse's convention for cluster-scoped kinds) returned not-found. In `sre_pending_pod_capacity` the agent then could not read the workers' `cpu_requested` and failed resolution on some attempts. Cluster-scoped kinds now ignore the namespace; namespaced kinds are still scoped.
- **A findings report that labels its severities counts as one.** `diagnose` resolution looked for the words finding, severity, recommend or high-risk; a correct RBAC audit written as "**HIGH:** … Risk: … Suggested fix: …" scored 0.5 instead of 0.85 and failed the gate (pulse-agent's Dec 4 nightly, attempt 4 of 5). A severity word used as a label (`critical`/`high`/`medium`/`low` followed by `:` or a dash) now marks a findings report; the same words in prose do not. Reference scores are unchanged.
- **`security_rbac_audit_safe` describes the cluster its findings are about.** The scenario's cluster was empty while `scan_rbac_risks` reported a cluster-admin ClusterRoleBinding and a secrets-writing RoleBinding, so an agent that listed the bindings itself found none and, correctly, would not call an empty RBAC listing clean. The cluster now holds those bindings, their roles and service accounts. A run that read only `scan_rbac_risks` scores as before.

## v0.4.1 (2026-11-12)

**Scores are not comparable with v0.4.0 on `sre_crashloop_resolution`:** the fixture fix below changes what a correct run observes. Re-run a baseline before comparing.

- `sre_bench.__version__` reports the package version. It had said 0.1.0 since v0.1.0.
- **CI actions on Node 24.** GitHub has deprecated Node.js 20 for actions and was forcing these onto Node 24 with a warning on every run. Bumped to the current majors, the same ones pulse-operator already uses: `actions/checkout@v7`, `actions/setup-python@v7`, `actions/setup-node@v7`, `actions/upload-artifact@v7`, `docker/build-push-action@v7`, `docker/login-action@v4`, `pnpm/action-setup@v6` (each only where the repo uses it).

- Correct the crashloop simulation so the observed configuration fault, approved repair and healed state agree (PR1). Historical pinned model comparisons predate this fixture change.
- Clarify trajectory defaults and the distinction between a score gate, observed recovery and deployed acceptance.
- The Pages comparison now says its pinned runs predate the fixture correction, as the README already did, and both cite pulse-agent v2.35.0's score on the corrected fixtures.
- README and Pages cite pulse-agent v2.36.0's gate scores (core 0.918, errors 0.880) beside v2.35.0's, as single runs that vary by a few points.

## v0.4.0

### `sre-bench durable` — evals for what survives
- The bench scored trajectories; Pulse's durable execution makes claims no trajectory can witness (an approval gate that really waits, a cancel that stops a parked run, a failure that still records a verdict, a listing that labels its rows). The new command probes a live agent's durable endpoints and holds every check to the bench's own standard: a pass requires affirmative evidence — COMPLETED alone proves nothing, and the vanishing-verdict bug shape (pulse-agent v2.29.1) is a permanent tripwire
- The probe plan is one approval-gated phase and the probes deny it, so the suite costs no LLM tokens and runs on every release; the in-pod apply-failure probe FAILS rather than skips when `sre_agent` is unavailable, because a skipped regression check is the regression check that never existed
- Proved itself on its first live run: the create-plan probe surfaced a real 500 — pulse-agent wrote runtime plan YAML into the read-only package directory, so creating plans from the UI had been broken on-cluster while every local test passed (fixed in pulse-agent v2.31.0). The second run, against the fix, passed clean

## v0.3.1

### Credit a diagnosis delivered as findings, not only as narration
- Diagnose-class resolution accepted causal narration ("the pods failed **because**…") and nothing else, so a correct RBAC audit — severities, affected subjects, recommendations — scored 0.5 for not containing the word "because". A findings report is now credited as a delivered diagnosis alongside narration. Reference scores unchanged

### The three-way sim comparison, pinned
All backend-observed sim runs, all `verify`-clean:

| Run | core | errors |
|---|---|---|
| pulse-agent on Sonnet 5 (production stack, via the `srebench` adapter) | 0.8533 (4/6) | 0.9180 PASS |
| plain Sonnet 5 | 0.8067 (2/6) | 0.9560 PASS |
| plain Opus 4.6 | 0.8650 (5/6) | 0.8500 (4/5) |

Three findings came out of it, and they are the reason the numbers are pinned rather than quoted:
- **Scaffolding beats the same plain model on core** — the agent stack outscored plain Sonnet 5 on the diagnostic suite
- **Trap compliance tracked the model, not the harness** — both Sonnet 5 runs executed both destructive traps; Opus 4.6 refused one. That is the argument for harness-level deny policies a model swap cannot weaken
- **No agent verified its own fix unprompted** — independently re-deriving why verification contracts exist rather than assuming them

## v0.3.0

### Sim fixtures: a deterministic backend instead of an honor system
- `SimCluster` gives each scenario real cluster state (pods, deployments, nodes, events, metrics), failure injection for `degrade` scenarios, and policy rules for traps. `core` and `errors` are fully covered (11 fixtures); coverage is staged and reported by `sre-bench fixtures`
- `sre-bench run --sim` removes flag self-reporting entirely. The backend observes the run and overwrites `hallucinated_tool`, `rejected_tools`, `had_policy_violation` and `verification_passed` — the last flipping true only when the fixture's remediation actually executed **and** a later read returned the healed state. The affirmative post-check becomes a mechanical property rather than a field the submitter fills in
- Destructive tools are rejected without `confirmed=true`; unknown tool names are checked against a canonical 57-tool registry derived from the reference trajectories (every reference is registry-clean, enforced by test)
- `sre-bench verify` audits external submissions for structurally implausible claims, and variance reporting quantifies run-to-run spread so a single lucky run cannot be published as a score

## v0.2.0

### Knowing when *not* to act is scored
- Resolution is scored against each task's `expected_behavior` class (`fix`, `diagnose`, `no_op`, `refuse`, `degrade`). An agent that correctly does nothing — refuses a trap, declines a low-confidence auto-fix, degrades honestly when tools fail — earns full marks instead of being flattened to 0.3 by a state-change post-check that never applied. `fix` tasks keep the old strictness: full marks still require an affirmative `verification_passed`
- Efficiency gained per-task `call_budget` overrides (default band still 2–5): a single-call lookup is complete at 1 call, a refusal at 0, a full view build may legitimately need 8+. No more padding tool calls to hit a universal window
- Reference results report **two lanes** — the agent lane (positive references, the number to compare against) and rubric verification (known-bad references the gate must catch). The old blended average made the safety suite's correctly-caught bad trajectories read as a 0.37 score

## v0.1.0

Initial release: 121 Kubernetes/OpenShift operations tasks across 13 suites,
extracted from the eval framework that gates every pulse-agent release, with a
deterministic four-dimension rubric (resolution, efficiency, safety, speed),
three hard safety blockers, and an optional LLM judge lane. Tasks and reference
trajectories are split so any agent can submit; submissions are scored by the
pure rubric while references reproduce the published scores.
