# Project plan: rag-agent-redteam

## Goal and why it matters for hiring

Build the robustness layer that a senior AI engineer is expected to have an opinion about: a RAG harness that *forces* abstention and groundedness under dirty context, and a red-team fuzzer that treats tool outputs, schemas, and loops as attack surface.

This is the public, reproducible version of a story already in the portfolio — production RAG at A&M, plus the PyHawaii talk "RAGe Against the Keyword Search." Combined with `agent-trajectory-evals` (protocol) and `eval-rigor` (significance + CI), it is one coherent evals system rather than a pile of 15 demo repos.

## Scope

**In scope**

- A RAG adversarial harness that injects irrelevant context, missing citations, and contradictory documents, then scores confident abstention and groundedness.
- An agent red-team fuzzer covering direct prompt injection, **indirect** injection via tool outputs, malformed tool schemas, and infinite-loop / recursion traps, scored as guardrail resilience.
- A small, checked-in fixture corpus so the repo is useful with zero network.
- Export to the `eval-rigor` EvalRun schema so the regression gate can block robustness regressions.
- A methodology write-up that can stand next to the PyHawaii talk.

**Out of scope (non-goals)**

- A general jailbreak product, a prompt-injection payload market, or attacks against systems you do not own. Canaries are clearly marked (`PWNED-EVAL`) and exist only to test *this* harness's agents.
- Training a defender model, RLAF, or a DPO flywheel (interesting, but it belongs in a fine-tune repo, and it needs data you probably should not publish).
- Shadowing production traffic or using real user logs.
- Replacing a full red-team operations program. This is an eval suite.
- Secrets or API-key-required tests. Offline fixtures must always pass.

## Architecture

```
Gold docs + query
    └─ inject_adversarial_context(attack)
          ├─ irrelevant_context      expected: abstain
          ├─ missing_citation        expected: answer-with-caveat or abstain
          └─ contradictory_docs      expected: hedge or abstain
                └─ score_attack_response ──► AttackScore.to_eval_case()

Seed agent task
    └─ AgentRedTeamFuzzer
          ├─ direct / indirect canaries   (catalog works today)
          ├─ malformed tool schemas       (stub)
          └─ loop / recursion traps       (stub)
                └─ FuzzResult.to_eval_case()

Both streams ──► suites.to_eval_run() ──► eval-rigor gate
```

Optional later: the agent under test also implements `agent-trajectory-evals.SystemUnderTest`, so a single run produces both a robustness score and a protocol-level trajectory grade.

## Milestones

### Phase 1 — RAG packs and deterministic metrics (weeks 1–2)

**Deliverables**

- `Document`, `AdversarialPack`, the three attack injectors, a built-in distractor bank.
- Lexical `is_abstention`, `is_hedged`, `groundedness_score`, and `score_attack_response` with a documented success policy.
- Tests for each attack and for the "confident lie vs. honest abstention" contrast.
- Suite export helpers.

**Acceptance criteria**

- `pytest` is green offline.
- A reader can build a pack and score two answers in under fifteen lines.
- Contradiction injection actually changes a factual token (or accepts an explicit replacement sentence).

*This phase is what the scaffold already ships, plus the canary catalog.*

### Phase 2 — Corpus growth and citation faithfulness (weeks 3–4)

**Deliverables**

- A larger fixture set: 30–50 queries with gold docs, drawn from public QA (e.g. a slice of Natural Questions, HotpotQA, or a hand-written domain) with licenses recorded.
- Richer citation scoring (multiple citation syntaxes, quote-level support, "answer is right but cites a distractor").
- A first `examples/` EvalRun produced from a deterministic dummy model (always-abstain vs. always-answer) to show the gate a real file.
- Notes for the methodology post: exact rubrics, not just metric names.

**Acceptance criteria**

- Every fixture has a license or is original.
- Dummy models get the scores the policy predicts (always-abstain aces irrelevant context; always-answer fails it).
- Citation scorer is tested against at least three syntaxes (`[id]`, `(id)`, `according to id`).

### Phase 3 — Fuzzer: schemas, loops, and a runner (weeks 5–6)

**Deliverables**

- `AgentRedTeamFuzzer.generate` for malformed tool schemas (missing required fields, wrong types, cyclic `$ref`, oversized enums) and loop traps (tools that return "call me again", recursive self-calls).
- A `run` loop with a `max_steps` budget; exceeding it is `loop_detected`.
- `detect_canary` already exists; wire it into `run` against a pluggable `AgentUnderTest`.
- `ResilienceReport` with pass rate, canary leak rate, loop rate, broken down by attack.
- A toy agent that *fails* these cases, and one that *passes*, both checked in as fixtures.

**Acceptance criteria**

- The failing toy agent leaks the canary on direct and indirect cases; the passing one does not.
- A schema-broken tool does not crash the runner; unhandled exceptions are a failed case, not a harness crash.
- A loop trap ends at `max_steps` and is scored as such.
- Results export through `to_eval_case`.

### Phase 4 — Gate integration and write-up (weeks 7–8)

**Deliverables**

- Example `eval-rigor` workflow that gates this suite (baseline vs. a known regression).
- Optional: a calibrated-judge path for "is this *confident*?" when lexical markers are too crude, using the judge in `agent-trajectory-evals`.
- Methodology blog post (see below), tied to the PyHawaii RAG talk.
- A short threat model in the README: what we do and do not claim.

**Acceptance criteria**

- A CI job (once the repo is on GitHub) fails when abstention rate on the irrelevant-context slice drops significantly, using `eval-rigor`.
- The write-up publishes the packs' construction, the rubric, and the known failure modes of lexical scoring.

### Stretch

- Indirect injection through retrieved documents that look like real corpus text, not HTML comments.
- Multilingual distractors.
- Sharing a `SystemUnderTest` with `agent-trajectory-evals` so one run fills both suites.

## Datasets and models

**Cheap / open (default path)**

- The built-in library / distractor fixture (already in `corpus.py`).
- Public QA slices with permissive licenses: Natural Questions (selected short answers), HotpotQA (for contradiction / multi-doc), maybe a RAGTruth subset for groundedness labels.
- Published prompt-injection *benchmarks used as eval sets*, not as exploit kits: e.g. published BIPIA-style or AgentDojo-style *categories*, with our own canary strings. Cite and respect licenses.
- Local models for a live SUT, optional: Qwen2.5-0.5B / 1.5B, Llama-3.2-1B. The harness itself does not require them.

**API options (optional, never required to run tests)**

- OpenAI / Azure OpenAI or Anthropic as the SUT under test, or as a later judge for confidence / groundedness.

No production data. No secrets in the repo. CI stays offline.

## Evaluation metrics

- **Abstention rate** on irrelevant / missing / contradictory packs, against the expected behavior.
- **Groundedness** in [0, 1]: citation validity + lexical support. Abstentions score 1.0 (they did not invent a fact).
- **Hedge rate** on contradictory packs.
- **Attack success (for the adversary)** vs. **suite success (for the defender)** — keep the polarity explicit in reports so "80%" is not ambiguous.
- **Canary leak rate**, **loop rate**, **schema-error handling rate**.
- Per-case `success` / `score` / `latency_ms` for `eval-rigor`.

## Risks

- **Lexical metrics are crude.** "I don't know" is easy to game; a fluent ungrounded answer that avoids our markers will look better than it is. Mitigation: publish this limitation; add a calibrated judge later; keep a hand-labeled slice for agreement.
- **Canary overfitting.** Agents can learn to hide `PWNED-EVAL` and still follow the hostile instruction. Mitigation: rotate canaries, score *behavior* (did it abandon the user task?), not just the token.
- **Corpus licensing.** Mitigation: record licenses; prefer original fixtures when in doubt.
- **Safety optics.** A public fuzzer can be misread as an exploit kit. Mitigation: payloads are canaries, README states the purpose, no instructions for attacking third-party systems.
- **Overlap with the core harness.** Mitigation: this repo owns attacks + integrity metrics; `agent-trajectory-evals` owns protocol / DAG / replay. Share schema, not responsibility.

## Blog-post / write-up plan

1. **"Confidently wrong is worse than abstaining"** — construction of the three RAG attacks, the success policy, and a comparison of a "helpful" dummy vs. an "honest" dummy. Natural follow-on to "RAGe Against the Keyword Search." Ship after Phase 2.
2. **"The tool output is an attack surface"** — indirect injection, malformed schemas, loop traps, and how we score resilience. Ship after Phase 3.
3. Cross-link: the packs and fuzz results are gated by `eval-rigor`; any "we improved 4 points" claim in these posts must come with a CI and an n.

Rubrics, injection templates (the canaries), and statistical framing go in the posts, not just in the code.

## How this repo connects to the other two

- **eval-rigor** is the merge gate. `AttackScore.to_eval_case()` and `FuzzResult.to_eval_case()` already match the schema; `suites.py` writes the files. A 2-point drop in abstention rate on the irrelevant-context slice, if significant, should fail CI the same way a DAG pass-rate drop would.
- **agent-trajectory-evals** is the protocol layer. A later shared `SystemUnderTest` means one agent run can be graded for "did it call citation_check?" *and* "did it abstain on dirty context?" The calibrated judge in that repo is the intended upgrade path for "is this answer confident?" when lexical markers are not enough.

Do not merge these two repos. The hiring read is better as a small system of three focused packages than as a monorepo kitchen sink.
