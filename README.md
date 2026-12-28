# Agent Review Lab

A reproducible feasibility pilot for delayed code review feedback. The baseline and simulations are complete. Live model trials are pending.

## VPS checklist

Run from the repository root on a disposable Linux host. Authenticate Codex locally. Set PILOT_MODEL to an available model ID and PILOT_IMAGE to the digest or ID of a locally installed Python 3.12 Docker image.

```bash
python3 pilot.py
python3 runner.py --dry
python3 preflight.py
```

Only after all checks succeed, run `python3 runner.py` for the live pilot. Keep raw results private until reviewed.

## Scope
Three reduced Python reproductions. Historical reviewed and merged code excerpts are fetched by commit, verified by SHA-256 and wrapped with local substitutes. No complete project build, historical concurrent race or actual agent response is claimed. The open successor adds a synthetic build tag to the original. The fixed successor combines that tag with merged logic. Review messages are paraphrases. Different coding style and helper context may reveal the answer. Do not estimate production prevalence from these selected cases.

## Evidence
Source of pairs: https://github.com/c-CRAB-Benchmark/dataset/blob/main/results_preprocessed/preprocess_dataset.jsonl (410 lines, SHA-256 63a5079d5d47e233cbf91fb397885dd82b66f1c522e957ca61e3d1f9fb454160). Zero-based row/comment indices and PRs below. See sources.json for paths and commits. No upstream source caches included.

* 45/0 https://github.com/ansible/ansible/pull/59946 — missing whitelist disables display via exception handling. The wrapper substitutes a local available set for the cowsay command.
* 279/0 https://github.com/python-telegram-bot/python-telegram-bot/pull/3514 — malformed row triggers TypeError. Use the complete validator.
* 355/2 https://github.com/skypilot-org/skypilot/pull/1489 — undefined profile in the configured branch. Test both ARN and name as targets. Initial audit caught the name case failing too. The no-profile guard checks only the extracted branch. Skip real AWS calls. The merged file moved to config.py.

SWE-Review-Bench metadata describes issue/patch pairs. FineCR paper inspected for availability, no verified public task export found. c-CRAB provided reviewed and merged patch references directly. These are human feedback examples.

## Reproduce
Use Python 3.11+ and curl from this directory. Run python pilot.py to fetch six pinned files and regenerate baseline.json and schedule.json. Keep assertions enabled. Run python runner.py --dry for the no-change routing test. Baseline outcomes follow tests in pilot.py. First check is the target, plus index 2 for SkyPilot. Each state was checked twice. Check functions executing locally only process pinned extracts. Never pass generated patches into the local checks.

## Proposed model execution
In a clean environment with a writable authenticated Codex CLI profile, Docker and a preloaded Python 3.12 image, set PILOT_MODEL to a fixed accessible Codex model ID and PILOT_IMAGE to the local image digest. Run python runner.py once. This consumes model usage. Keep output directory for audit. One fresh CLI call per decision with an extra call for enforced edits after reproduction. 36 workflows, potentially more than 36 calls. Failures are missing results. This live path has not been tested here. No paid runs made.

Prototype limitations: prompts request no tool access, which is not hard isolation. Use a disposable machine with no sensitive files and separate the scoring files before confirmatory research. Docker only executes candidate functions. Public reproduction options intentionally overlap behavior tested privately. Enforced policy uses supplied probes, not free-form test generation. Repeats and targets are correlated. No timing or token instrumentation yet. Before publishing, add full-repository cases, independent checks, an equal-budget verification control, blind review of failures and a model-generated feedback cohort. Do not count no-edit simulations as model data.
