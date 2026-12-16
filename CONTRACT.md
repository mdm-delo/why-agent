# Why-Agent interface contract

Version 0.1 — describes the interface as implemented in `agent.py` and
`server.py` today. This is the first integration contract of the mfgt /
EVOContinuum architecture: other components integrate against this
document, not against internals.

## Boundary

Why-Agent is the intellectual component. It receives a question with
options and returns a decision card with a transparent "why" trace.
It does **not** confirm authenticity of data, does not sign anything,
and does not determine the identity of the subject. A human always
makes the final Yes / No / Later call.

## Input

```json
{
  "question": "string, required",
  "options": ["string", "string"],
  "llm": false
}
```

- `options` must contain at least 2 non-empty strings.
- `llm` (optional, default `false`): request optional LLM narration of
  the trace. The decision itself is deterministic and does not depend
  on the LLM.

Entry points:

- Python: `agent.decide(question, options, use_llm=False, remember=True)`
- CLI: `python3 agent.py --json "<question>" "<option A>|<option B>"`
- HTTP demo: `POST /` on `server.py` with the JSON above;
  `GET /api/scenarios` returns the bundled demo scenarios.

## Output: decision card

```json
{
  "id": "D-<timestamp>",
  "question": "string",
  "action": "string — chosen option, or a prepare/escalate instruction",
  "status": "ready for human yes | no quorum -> default NO (silence = no)",
  "confidence": 0.0,
  "quorum": "2/3",
  "why": {
    "rules_applied": [{"id": "P7", "name": "...", "text": "...", "matched_on": ["..."]}],
    "evidence": [{"id": "E1", "fact": "...", "source": "...", "date": "..."}],
    "alternatives": [{"option": "...", "score": 0, "blocked_by": null,
                      "trace": [{"rule": "P11", "effect": "...", "because": "..."}]}],
    "reviewers": [{"agent": "Treasurer", "vote": "approve", "reason": "..."}],
    "would_refute": ["if '<fact>' is no longer true (<source>)"],
    "past_similar": [{"id": "D-...", "question": "...", "action": "...", "similarity": 0.0}],
    "narration": "optional, only when llm=true"
  },
  "layers": {"evidence_used": "...", "memory": "local-jsonl | meterless/hmem"},
  "human_in_loop": "Agent never executes money moves, signatures or messages as the founder; it returns a card for Yes/No/Later.",
  "memory": {"engine": "local-jsonl | meterless/hmem", "id": "optional"}
}
```

## Semantics

- Reviewer quorum is 2 of 3 (Treasurer, Lawyer, Skeptic). Below quorum
  the status defaults to NO: silence is not consent.
- An option blocked by a founder rule is never returned as a direct
  action; the card says `PREPARE ONLY, ask founder: ...`.
- Every evidence item carries its source and date; `would_refute`
  states what would invalidate the decision.
- With `remember=True` (default) the decision is appended to local
  memory (`data/memory.jsonl`) and, when configured, to `hmem/`.

## Errors

- HTTP: `400 {"error": "question and 2+ options required"}` when the
  question is missing or fewer than 2 options are given.
- CLI/Python: invalid input raises; callers must pass 2+ options.

## Stability

Field names above are the contract. Additive fields may appear;
renaming or removing a field is a breaking change and bumps this
contract version.
