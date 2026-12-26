# Security Policy

## Supported versions

Why-Agent is a small reference implementation maintained on the `main`
branch. Only the latest commit on `main` is supported.

## Reporting a vulnerability

Please report security issues privately to the maintainer,
Maxim Dovedyuk-Morozov (Team MENfigiTAL), via GitHub:
open a private security advisory on this repository
(Security → Advisories → Report a vulnerability), or contact
[@mdm-delo](https://github.com/mdm-delo).

Please do not open a public issue for an unpatched vulnerability.

## Scope and design notes

- The agent never signs, pays, or sends messages on the founder's behalf.
  It returns a decision card for a human Yes / No / Later.
- The deterministic core (`agent.py`) has no third-party dependencies and
  makes no network calls. Optional layers (LLM narration, evidence and
  memory providers in `providers.py`) are off unless configured with the
  operator's own API keys via environment variables. Never commit keys.
- `server.py` is a local demo server. It binds `127.0.0.1` by default;
  `--public` binds all interfaces for demos — do not expose it to
  untrusted networks.
- Decision memory is stored locally (`data/memory.jsonl`) or in the
  optional `hmem/` component. Treat stored questions and decisions as
  sensitive data.
