#!/usr/bin/env python3
"""Reproducible end-to-end demo: /why question | option | option -> card -> human signature.

Run (from the repository root, Python 3.9+, no dependencies, no keys):

    WHY_NO_HMEM=1 python3 examples/why_demo.py \
        "/why Should we pay for API credits now? | Pay now | Stay on free tier, pay only when it pays off" \
        --sign later

Input format mirrors the Telegram door: the literal prefix ``/why``, then the
question and at least two options separated by ``|``.

The script prints the full decision card (rules, evidence, scored
alternatives, reviewer votes, what would refute it) and then records the
human's Yes / No / Later signature. Signing here only records the human
decision in the output: nothing is executed, paid, sent or signed
cryptographically by the agent. Without ``--sign`` the script asks on stdin.

The demo is side-effect free: it calls ``agent.decide(..., remember=False)``
and reads precedents from an empty memory unless ``--with-memory`` is given,
so repeated runs print the same card (except the timestamp-based card id).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import agent  # noqa: E402


def parse_why(text):
    text = text.strip()
    if not text.startswith("/why"):
        raise ValueError('input must start with "/why"')
    parts = [p.strip() for p in text[len("/why"):].split("|")]
    if len(parts) < 3 or not parts[0] or any(not p for p in parts[1:]):
        raise ValueError('expected "/why question | option | option" (2+ options)')
    return parts[0], parts[1:]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("why", help='"/why question | option | option"')
    ap.add_argument("--sign", choices=["yes", "no", "later"],
                    help="human signature; asked interactively when omitted")
    ap.add_argument("--with-memory", action="store_true",
                    help="also recall precedents from data/memory.jsonl")
    args = ap.parse_args(argv)
    if not args.with_memory:
        agent.MEM = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 ".no-memory.jsonl")  # does not exist: no precedents

    try:
        question, options = parse_why(args.why)
    except ValueError as e:
        ap.error(str(e))

    card = agent.decide(question, options, remember=False)
    print(agent.render(card))

    sign = args.sign
    if sign is None:
        sign = input("\nHuman signature — Yes / No / Later: ").strip().lower()
        if sign not in ("yes", "no", "later"):
            print("Unrecognised signature; treated as Later (silence = no).")
            sign = "later"
    print(f"\nHUMAN SIGNATURE: {sign.upper()} "
          f"(card {card['id']}, status: {card['status']})")
    print("The agent executed nothing: the signature above is the human's "
          "decision, recorded here only.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
