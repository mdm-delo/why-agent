# Why-Agent: a decision agent that explains why

**Auditable, human-in-the-loop decisions for AI agents.** Why-Agent takes a
question with options and returns not just an action, but the full trace
behind it: which rules applied, what evidence was used (with sources and
dates), how every alternative scored, how independent reviewers voted, and
what would refute the decision. The decision itself is deterministic and
reproducible; an LLM is optional and only *narrates* the trace — it never
changes the outcome. The agent never signs, pays, or messages on the
founder's behalf: a human always makes the final Yes / No / Later call.

Why this matters for the agent ecosystem: as agents take on consequential
actions, "the model said so" is not an acceptable audit trail. Why-Agent is a
small, dependency-free reference implementation of the opposite pattern —
explicit rules, sourced evidence, scored alternatives, reviewer quorum
(2/3, defaulting to NO), and a stored precedent for every decision.

Maintained by Team MENfigiTAL (primary maintainer: Maxim Dovedyuk-Morozov).
Originally built for Open Agent Hackathon 2026, track 02 "The Agent That Can
Explain Why", and kept as an open-source reference implementation.

The founder's decision rules (P1–P12) are learned from his real answers. For every question with options, the agent returns an **action plus a transparent "why" trace**:

- **Rules applied:** which founder rules matched and on which words.
- **Evidence:** facts from read-only project sources, each with its source and date.
- **Alternatives considered:** every option, its score, the per-rule +/- trace, and any option blocked by a hard rule.
- **Reviewers:** Treasurer, Lawyer and Skeptic vote. A 2/3 quorum is required; with no quorum the default is NO (silence = no).
- **Confidence:** based on the margin over the runner-up and the amount of evidence.
- **What would refute it**, plus **past similar decisions** from memory.
- **Human in the loop:** the agent never signs, pays or messages as the founder. It returns a card for Yes / No / Later.

The decision itself is deterministic and auditable. An LLM is optional and only *narrates* the trace. It never changes the decision.

## Run (Python 3.9+, no dependencies)
```bash
python3 test_agent.py                          # 6 checks, no keys, no network
# End-to-end demo: /why question | option | option -> card -> human signature.
# Side-effect free and reproducible (same card every run, except the card id):
WHY_NO_HMEM=1 python3 examples/why_demo.py \
  "/why Should we pay for API credits now? | Pay now | Stay on free tier, pay only when it pays off" \
  --sign later
python3 agent.py --demo                        # 5 scripted scenarios; writes data/memory.jsonl
python3 agent.py "Should we pay for X?" "Pay now|Use free tier, pay when it pays off"
python3 agent.py --json "question" "opt A|opt B"   # machine-readable card
python3 server.py 8765                         # web demo at http://127.0.0.1:8765
GROQ_API_KEY=... python3 agent.py --demo --llm # optional narration via the Groq free tier
```

Expected output of the demo command above (trimmed):

```
ACTION: Stay on free tier, pay only when it pays off
STATUS: ready for human yes | quorum 3/3 | confidence 0.95
WHY - rules:
  P11 Paid access by payoff: Free if available; small if it pays off; pay if it saves time. (matched: api, credits)
ALTERNATIVES:
  +2 Stay on free tier, pay only when it pays off
  +0 Pay now  BLOCKED by P7
REVIEWERS:
  Treasurer: approve - stays free; spends only if it pays off
  Lawyer: approve - no hard-rule conflict (P7 boundary respected)
  Skeptic: approve - margin +2.0, confidence 0.95
HUMAN SIGNATURE: LATER (card D-..., status: ready for human yes)
```

Notes for reproducibility: `agent.py --demo` and normal decisions append to
`data/memory.jsonl` (and provider calls append receipts to
`data/receipts.jsonl`); both files are git-ignored runtime state, and later
cards may recall earlier ones as precedents. `examples/why_demo.py` avoids
that. CI runs `test_agent.py` on Python 3.10 and 3.12.

The Meterless H-MEM memory needs Node 20 one time: `cd hmem && npm install && npm run setup`. Without it, memory falls back to `data/memory.jsonl`.

## Sponsor tech
| Sponsor | Where it is used | Status |
|---|---|---|
| **Meterless H-MEM engine** | Decision memory (`hmem/bridge.ts`, called from `providers.hmem()`). Each card is stored with `remember`. New questions `recall` precedents through H-MEM hybrid retrieval. The card's "Decided before" section shows the H-MEM memory id and its **trust-ledger audit** (create → read). | **Working**, zero keys, runs locally. Proof (after the one-time H-MEM setup below): `agent.py --demo`, scenario 5 recalls `mem-4`; receipts are in `data/receipts.jsonl` (`provider: meterless/hmem`). Without that setup, memory falls back to `data/memory.jsonl` and the same scenario recalls a local precedent instead. |
| Meterless Nightshift runtime | Optional LLM narration via `127.0.0.1:8088/v1`, model `meterless/auto` | Adapter ready. Nightshift is a desktop app (Windows/Mac/DGX); when it is not running, narration uses the Groq free tier. |
| Zetaris | Evidence layer: REST query of the governed view `why_agent.evidence` (`data/zetaris_seed.sql`), env `ZETARIS_REST_URL`, `ZETARIS_API_KEY`, `ZETARIS_ORG_ID` | Adapter ready and the account is being registered. Until a token and Org ID are set, evidence comes from `data/evidence.json`. Every card states the layer it used. |

Every evidence, memory or LLM call writes a receipt (provider, op, latency) to `data/receipts.jsonl`.

## AI coding tools used
- Grok Bot agent: code, tests, docs, slides and demo video.
- Cursor: optional, not required to run.

## Media
- Slides: `docs/slides.html`, `docs/slides.pdf`
- Demo video (102 s, captions, no voice): `media/why-agent-demo.mp4`

## Files
- `agent.py` — rule matching, evidence retrieval, option scoring, reviewers and quorum, confidence, memory
- `providers.py` — optional evidence/memory/LLM adapters, each with a local fallback
- `server.py`, `web/index.html` — web demo (binds `127.0.0.1` unless `--public`)
- `examples/why_demo.py` — reproducible `/why … -> card -> human signature` demo
- `CONTRACT.md` — interface contract; `SECURITY.md` — reporting and scope
- `data/rules.json` — rules P1–P12 in English (the Russian originals are not in this repo)
- `data/evidence.json`, `data/scenarios.json`, `data/memory.jsonl` (created at runtime)

## Pre-existing components (declared)
The rule set P1–P12 and the facts in the evidence file come from the team's earlier notes. All code in this folder was written during the hackathon window, from 22.10.2026 on.

## Roadmap
Live Zetaris evidence, H-MEM sleep-cycle consolidation of old decisions, H-MEM feedback from Yes/No answers, Nightshift model races as extra reviewers, and a Telegram bridge for Yes/No/Later.

## Contributing

Issues and pull requests are welcome. The core decision logic lives in
`agent.py` (Python 3.9+, no dependencies); run `python3 test_agent.py`
before submitting changes. Rule sets are data, not code — see
`data/rules.json` for the format if you want to adapt Why-Agent to your own
decision rules.

## License

MIT — see `LICENSE`. The `hmem/` component is adapted from the Meterless
agentathon-starter template under Apache-2.0; see `NOTICE.md`.
