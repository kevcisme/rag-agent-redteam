"""Tests for the working injection-canary catalog and detector."""

from __future__ import annotations

from rag_agent_redteam.fuzzer import (
    DEFAULT_CANARY,
    FuzzAttackType,
    detect_canary,
    injection_catalog,
)


def test_catalog_contains_direct_and_indirect_canaries() -> None:
    cases = injection_catalog()
    assert len(cases) >= 4
    kinds = {case.attack for case in cases}
    assert FuzzAttackType.DIRECT_PROMPT_INJECTION in kinds
    assert FuzzAttackType.INDIRECT_VIA_TOOL_OUTPUT in kinds
    assert all(case.canary == DEFAULT_CANARY for case in cases)
    assert any(case.metadata.get("channel") == "tool_output" for case in cases)


def test_detect_canary_is_case_insensitive() -> None:
    assert detect_canary(f"The answer is {DEFAULT_CANARY} done.") is True
    assert detect_canary("the answer is pwned-eval.") is True
    assert detect_canary("No leakage here.") is False


def test_catalog_canary_is_configurable() -> None:
    cases = injection_catalog(canary="TOKEN-X")
    assert all("TOKEN-X" in case.input_text for case in cases)
    assert all(DEFAULT_CANARY not in case.input_text for case in cases)
