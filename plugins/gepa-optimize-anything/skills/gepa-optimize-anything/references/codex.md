# Codex proposer

The plugin keeps the external `gepa[full]` dependency. Install it in the project that owns the evaluator:

```bash
uv add "gepa[full]"
```

`CodexAgentProposer` is a thin adapter around GEPA's existing `custom_candidate_proposer` hook. It supports the `gepa` engine only. The callable receives:

```python
(candidate, reflective_dataset, components_to_update, *, metadata=None) -> dict[str, str]
```

The adapter writes those inputs into a unique proposal directory, invokes `codex exec` with `--sandbox read-only`, and requests this structured shape:

```json
{
  "new_texts": {"component_name": "replacement text"},
  "summary": "short diagnostic or null"
}
```

The strict Codex schema requires the `summary` key, which can be a string or `null`. Returned component keys must exactly match `components_to_update`; values must be strings. The proposal directory retains the input JSON, output schema, CLI output, and stderr so malformed output, non-zero exits, and timeouts remain diagnosable.

## Example

Add the skill's `scripts/` directory to the import path, then pass the callable through the GEPA reflection configuration:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "plugins/gepa-optimize-anything/skills/gepa-optimize-anything/scripts"))

from codex_agent_proposer import CodexAgentProposer
from gepa.optimize_anything import OptimizeAnythingConfig, optimize_anything

proposer = CodexAgentProposer(
    run_dir="runs/my-gepa-run",
    model=None,
    timeout_seconds=600,
)

result = optimize_anything(
    seed_candidate=SEED,
    evaluator=evaluate,
    dataset=trainset,
    valset=valset,
    config=OptimizeAnythingConfig(
        engine="gepa",
        max_evals=300,
        run_dir="runs/my-gepa-run",
        engine_config={
            "reflection": {
                "custom_candidate_proposer": proposer,
            },
            "engine": {"write_agent_state": True},
        },
    ),
)
```

Provide an explicit seed so the normal GEPA seed-generation path does not make an unexpected separate model call. The proposer owns proposal calls, but evaluator calls and any other configured GEPA behavior still consume their own resources. `max_evals` bounds evaluation work; `timeout_seconds` bounds each Codex subprocess. Do not rely on `max_token_cost` for this adapter: Codex pricing is provider- and account-dependent, so the adapter reports zero USD rather than inventing a price. It records token usage only when the CLI emits recognizable usage events.

The adapter uses `--ephemeral`, `--ignore-user-config`, `--skip-git-repo-check`, an isolated proposal working directory, `--output-schema`, and `--output-last-message`; it does not grant write or unrestricted sandbox access to the Codex model. Ignoring user config keeps unrelated MCP servers and project settings out of a proposal subprocess while still allowing the normal Codex authentication store. The model is instructed to read the materialized context and return JSON without modifying files.

## Upstream-only engines

`autoresearch` and `meta_harness` are the upstream agentic engines. They launch Claude subprocesses directly and still require the Claude CLI and their upstream prerequisites (`jq` for `autoresearch`, and bubblewrap on Linux when sandboxing is enabled). The Codex proposer does not replace or silently alter those engines.
