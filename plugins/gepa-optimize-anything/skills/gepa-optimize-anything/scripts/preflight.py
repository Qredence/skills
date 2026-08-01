#!/usr/bin/env python3
"""Fail-fast checks for an ``optimize_anything`` run.

    python preflight.py
    python preflight.py --engine codex
    python preflight.py --engine autoresearch
    GEPA_REFLECTION_LM=anthropic/claude-sonnet-4-6 python preflight.py --test-lm

The Codex proposer is an external CLI adapter for ``engine=gepa``. The
upstream ``autoresearch`` and ``meta_harness`` checks intentionally remain
Claude-specific.
"""

from __future__ import annotations

import argparse
import inspect
import os
import shutil
import sys

OK, BAD = "\033[32mOK\033[0m", "\033[31mFAIL\033[0m"
problems: list[str] = []
DEFAULT_LM_BY_ENGINE = {"gepa": "openai/gpt-5.1", "best_of_n": "claude-sonnet-4-6"}


def check(label: str, ok: bool, fix: str = "") -> None:
    print(f"  [{OK if ok else BAD}] {label}")
    if not ok:
        problems.append(f"{label} — {fix}" if fix else label)


def _creds_for(lm: str) -> tuple[bool, str]:
    """Best-effort provider-credential check for a LiteLLM model id."""
    has_aws = bool(
        os.environ.get("AWS_BEARER_TOKEN_BEDROCK")
        or os.environ.get("AWS_ACCESS_KEY_ID")
        or os.environ.get("AWS_PROFILE")
    )
    if "bedrock" in lm:
        return (
            has_aws,
            "export AWS creds (AWS_BEARER_TOKEN_BEDROCK / AWS_ACCESS_KEY_ID / AWS_PROFILE)",
        )
    if lm.startswith("openai/") or lm.startswith("gpt-") or "gpt-5" in lm:
        return bool(os.environ.get("OPENAI_API_KEY")), "export OPENAI_API_KEY"
    if "claude" in lm or lm.startswith("anthropic/"):
        return bool(
            os.environ.get("ANTHROPIC_API_KEY")
        ) or has_aws, "export ANTHROPIC_API_KEY (or AWS creds)"
    any_key = bool(
        os.environ.get("OPENAI_API_KEY")
        or os.environ.get("ANTHROPIC_API_KEY")
        or has_aws
    )
    return any_key, "export your LiteLLM provider's API key"


def _check_gepa_import() -> bool:
    try:
        import gepa
        from gepa.optimize_anything import OptimizeAnythingConfig, optimize_anything  # noqa: F401

        check(
            f"import gepa ({getattr(gepa, '__version__', '?')}) + optimize_anything",
            True,
        )
        return True
    except Exception as exc:
        check(
            "import gepa + optimize_anything",
            False,
            "uv add 'gepa[full]' or install it in the active environment",
        )
        print(f"      {exc}")
        return False


def _check_codex_compatibility(gepa_available: bool) -> None:
    cli = shutil.which("codex")
    check(
        "`codex` CLI on PATH (used by the GEPA proposer)",
        bool(cli),
        "install and authenticate the Codex CLI",
    )
    if cli:
        print(f"      codex -> {cli}")

    try:
        from codex_agent_proposer import CodexAgentProposer

        constructor = inspect.signature(CodexAgentProposer)
        call = inspect.signature(CodexAgentProposer.__call__)
        required_constructor = {"run_dir", "model", "timeout_seconds"}
        required_call = {"candidate", "reflective_dataset", "components_to_update"}
        constructor_ok = required_constructor.issubset(constructor.parameters)
        call_ok = (
            required_call.issubset(call.parameters) and "metadata" in call.parameters
        )
        check(
            "CodexAgentProposer constructor contract",
            constructor_ok,
            "refresh the plugin proposer script",
        )
        check(
            "CodexAgentProposer GEPA callable contract",
            call_ok,
            "refresh the plugin proposer script",
        )
    except Exception as exc:
        check(
            "CodexAgentProposer import and contract",
            False,
            "keep the skill scripts directory on PYTHONPATH",
        )
        print(f"      {exc}")

    if not gepa_available:
        return
    try:
        from gepa.gepa_launcher import ReflectionConfig

        supports_hook = hasattr(ReflectionConfig, "custom_candidate_proposer")
        check(
            "installed GEPA exposes ReflectionConfig.custom_candidate_proposer",
            supports_hook,
            "install a GEPA version with the custom proposer hook",
        )
    except Exception as exc:
        check(
            "GEPA proposer-hook compatibility",
            False,
            "upgrade the external gepa[full] dependency",
        )
        print(f"      {exc}")


def _check_claude_engine(engine: str) -> None:
    cli = shutil.which("claude")
    check(
        f"`claude` CLI on PATH (required by {engine})",
        bool(cli),
        "install and authenticate the Claude Code CLI headless",
    )
    if cli:
        print(f"      claude -> {cli}")
    if engine == "autoresearch":
        check(
            "`jq` on PATH (used by the generated eval.sh)",
            bool(shutil.which("jq")),
            "install jq",
        )
    if sys.platform.startswith("linux"):
        check(
            "`bwrap` on PATH (default sandbox=True jails Claude)",
            bool(shutil.which("bwrap")),
            "install bubblewrap, or pass sandbox=False (runs unconfined)",
        )


def _check_lm_credentials(engine: str) -> str:
    configured = os.environ.get("GEPA_REFLECTION_LM", "")
    effective = configured or DEFAULT_LM_BY_ENGINE[engine]
    if not configured:
        print(f"      GEPA_REFLECTION_LM unset -> engine default '{effective}'")
    ok, fix = _creds_for(effective)
    check(f"LLM creds present for '{effective}'", ok, fix)
    return effective


def _test_lm(target: str) -> None:
    try:
        from gepa.lm import LM

        output = LM(target)("Reply with the single word: ok")
        check(
            f"LM 1-call round-trip ({target})",
            bool(output),
            "LM returned empty; check model id / creds / region",
        )
    except Exception as exc:
        check(f"LM 1-call round-trip ({target})", False, str(exc)[:160])


def _report() -> int:
    print()
    if problems:
        print(f"\033[31m{len(problems)} blocker(s):\033[0m")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("\033[32mAll preflight checks passed.\033[0m")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--engine",
        default="gepa",
        choices=["gepa", "best_of_n", "autoresearch", "meta_harness", "codex"],
    )
    parser.add_argument(
        "--test-lm", action="store_true", help="make a 1-call LM round-trip"
    )
    args = parser.parse_args(argv)

    print("== optimize_anything preflight ==")
    gepa_available = _check_gepa_import()
    if args.engine == "codex":
        _check_codex_compatibility(gepa_available)
    elif args.engine in ("gepa", "best_of_n"):
        target = _check_lm_credentials(args.engine)
        if args.test_lm and gepa_available:
            _test_lm(target)
    else:
        _check_claude_engine(args.engine)
    if args.test_lm and args.engine == "codex":
        print(
            "      --test-lm is ignored for engine=codex; use the separate live proposer smoke test"
        )
    return _report()


if __name__ == "__main__":
    sys.exit(main())
