---
name: gepa-optimize-anything
description: Optimize scorable text artifacts—prompts, code, configs, schemas, SQL, regexes, or agent instructions—with GEPA's evaluator-driven search. Use when tuning, comparing, or automatically improving a candidate from objective metrics, execution feedback, or LLM-as-judge scores.
---

# GEPA optimize anything

Use `gepa.optimize_anything.optimize_anything` when a user wants to search over a text artifact. The artifact can be a prompt, program, configuration, schema, SQL query, regular expression, or agent instruction; the evaluator only needs to return a higher-is-better score and useful feedback.

## Workflow

1. Identify the seed candidate, what the evaluator will execute or judge, and the score ceiling if one exists.
2. Choose a mode: single-task, multi-task (`dataset`), or generalization (`dataset` plus held-out `valset`).
3. Write a feedback-rich evaluator. Return concrete failures, outputs, diffs, and partial-credit signals in `info`; the proposer can use those details, while `best_of_n` ignores them.
4. Set `max_evals` for many proposal rounds, add `stop_at_score` when appropriate, and set a wall-clock timeout for the run.
5. Run the preflight check before a long run:
   `python skills/gepa-optimize-anything/scripts/preflight.py --engine codex`
6. Use `engine="gepa"` with the Codex proposer, or `engine="best_of_n"` as a comparison baseline. The built-in `autoresearch` and `meta_harness` engines remain upstream Claude CLI engines; they are not redirected through Codex.
7. Inspect `result.best_candidate`, `result.best_score`, the evaluation log, and the run directory. Use a separate `test_set` for an unbiased final score.

## Codex proposer

For a Codex-backed GEPA proposal loop, read `references/codex.md` and use `scripts/codex_agent_proposer.py`. It implements GEPA's `custom_candidate_proposer` hook, materializes the candidate and reflective dataset on disk, and asks `codex exec` for structured `new_texts` in a read-only sandbox.

The adapter validates that every requested component is returned as a string and preserves per-proposal diagnostics. Bound the search with evaluator limits (`max_evals`) and the adapter's subprocess timeout. Codex CLI usage is recorded when the CLI emits usage events when available; no USD cost is inferred from those events.

## Install

Keep GEPA as an external dependency; do not copy its source tree into this plugin:

```bash
uv add "gepa[full]"
# or run a one-off command with:
uv run --with "gepa[full]" python your_run.py
```

The Codex proposer also requires `codex` on `PATH`. Authenticate the CLI before a live proposer run.

## References

- `references/api.md` — public API, engines, modes, budgets, result shape, and composition helpers.
- `references/writing_evaluators.md` — evaluator contract, feedback design, judges, and averaging.
- `references/gotchas.md` — reward hacking, selection bias, saturated signals, and backend prerequisites.
- `references/tracking.md` — optional W&B/MLflow tracking and run artifacts.
- `references/codex.md` — Codex proposer setup, contract, diagnostics, limits, and upstream-only engines.
