"""Export adversarial / fuzz results as eval-rigor EvalRun documents."""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any


def to_eval_run(
    cases: Sequence[Mapping[str, Any]],
    *,
    suite: str = "rag-agent-redteam",
    git_sha: str | None = None,
    metadata: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Wrap already-serialized case dicts in the shared EvalRun schema."""
    payload: dict[str, Any] = {"suite": suite, "cases": list(cases)}
    if git_sha is not None:
        payload["git_sha"] = git_sha
    if metadata:
        payload["metadata"] = dict(metadata)
    return payload


def write_eval_run(path: Path | str, payload: Mapping[str, Any]) -> Path:
    """Write an EvalRun JSON file that eval-rigor's gate can consume."""
    path = Path(path)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


def write_eval_run_jsonl(path: Path | str, cases: Iterable[Mapping[str, Any]]) -> Path:
    """Write cases as JSONL (one EvalCase per line)."""
    path = Path(path)
    with path.open("w", encoding="utf-8") as handle:
        for case in cases:
            handle.write(json.dumps(case) + "\n")
    return path
