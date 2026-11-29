#!/usr/bin/env python3
"""The capacity table, restated per 1,000 orders: contacts, catches, wasted calls, misses.

``03`` section 6 reports its result as "expected cost per 1,000 applicants" against a cost
matrix the brief fixes (12 : 1). ``04`` fixes no cost at all: it fixes a *capacity* (10 % of
orders) and asks how many negative reviews that capacity catches. So this script does not
invent a price for a call or for a lost customer. It restates the committed evaluation in the
unit ``03`` asks for -- per 1,000 orders -- and leaves the two prices as symbols:

    cost per 1,000 = contacts x C_contact + missed x C_miss

``contacts`` is fixed by the quota, so with any prices the model is cheaper than the rule by
``(rule missed - model missed) x C_miss`` per 1,000 orders -- a sign that holds whatever the prices
are, which is the only claim the brief's numbers support.

Two denominators, both already in ``model-run.json``: the labelled evaluation orders (the one
the reported recall uses) and every approved evaluation order (``capacity_all_approved``: the team
ranks before any review exists). A random pick at the same share is an *expected* value
(negatives per 1,000 x share), computed, not measured.

    python scripts/cost_per_thousand.py             # reads docs/evidence/model-run.json

Writes ``docs/evidence/cost-per-1000.txt`` (+ ``.json``) and prints the same text.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

STAGE = Path(__file__).resolve().parents[1]
MODEL_RUN = STAGE / "docs" / "evidence" / "model-run.json"
EVIDENCE = STAGE / "docs" / "evidence" / "cost-per-1000.txt"
PER = 1000


def per_thousand(row: dict[str, Any], orders: int, negatives: int) -> dict[str, Any]:
    """One capacity row (share, reviewed, caught, extra) restated per 1,000 orders."""
    if orders <= 0:
        raise ValueError("orders must be positive")
    scale = PER / orders
    missed = negatives - row["caught"]
    if missed < 0:
        raise ValueError("caught cannot exceed the negatives of the same window")
    return {
        "share": row["share"],
        "contacts": row["reviewed"] * scale,
        "caught": row["caught"] * scale,
        "wasted_contacts": row["extra"] * scale,
        "missed": missed * scale,
        "negatives": negatives * scale,
        "contacts_per_catch": (row["reviewed"] / row["caught"]) if row["caught"] else None,
        "random_expected_caught": negatives * scale * row["share"],
    }


def restate(run: dict[str, Any]) -> dict[str, Any]:
    best = run["chosen_model"]
    out: dict[str, Any] = {
        "chosen_model": best,
        "run_id": run.get("run_id"),
        "model_vs_rule_recall_delta_ci95": run.get("model_vs_rule_recall_delta_ci95"),
        "denominators": {},
    }
    sources = {"model": run["evaluation"][best], "rule": run["rule_baseline"]["evaluation"]}
    for denominator, table_key, orders_key in (
        ("labelled evaluation orders", "capacity", "labelled"),
        ("all approved evaluation orders", "capacity_all_approved", "rows"),
    ):
        block: dict[str, Any] = {}
        for name, ev in sources.items():
            negatives = ev["negatives"]
            block[name] = {
                "orders": ev[orders_key],
                "rows": [per_thousand(row, ev[orders_key], negatives) for row in ev[table_key]],
            }
        out["denominators"][denominator] = block
    return out


def render(result: dict[str, Any]) -> str:
    lines = [
        "cost per 1,000 orders -- scripts/cost_per_thousand.py",
        f"source: docs/evidence/model-run.json  run_id: {result['run_id']}  model: {result['chosen_model']}",
        "04 fixes a capacity, not prices: cost per 1,000 = contacts x C_contact + missed x C_miss,",
        "with C_contact and C_miss left as symbols (no price is given by 04, 03's 12:1 is a credit matrix).",
        "",
    ]
    for denominator, block in result["denominators"].items():
        lines.append(f"per 1,000 {denominator}:")
        lines.append(
            f"  {'who':<6}{'share':>6}{'contacts':>10}{'caught':>8}{'wasted':>8}{'missed':>8}"
            f"{'calls/catch':>12}{'random caught':>15}"
        )
        for name in ("model", "rule"):
            for row in block[name]["rows"]:
                per_catch = row["contacts_per_catch"]
                lines.append(
                    f"  {name:<6}{row['share']:>6.2f}{row['contacts']:>10.1f}{row['caught']:>8.1f}"
                    f"{row['wasted_contacts']:>8.1f}{row['missed']:>8.1f}"
                    f"{('n/a' if per_catch is None else f'{per_catch:.2f}'):>12}"
                    f"{row['random_expected_caught']:>15.1f}"
                )
        model10 = next(r for r in block["model"]["rows"] if abs(r["share"] - 0.1) < 1e-9)
        rule10 = next(r for r in block["rule"]["rows"] if abs(r["share"] - 0.1) < 1e-9)
        lines.append(
            "  at 10 %: cost(model) = {c:.1f} C_contact + {m:.1f} C_miss; cost(rule) = {rc:.1f} C_contact + "
            "{rm:.1f} C_miss; the model saves {d:.1f} C_miss per 1,000 orders".format(
                c=model10["contacts"], m=model10["missed"], rc=rule10["contacts"], rm=rule10["missed"],
                d=rule10["missed"] - model10["missed"],
            )
        )
        interval = result.get("model_vs_rule_recall_delta_ci95")
        if interval:
            negatives = model10["negatives"]
            lines.append(
                "  bootstrap 95 % interval of that saving: [{lo:.1f}, {hi:.1f}] C_miss per 1,000 "
                "(recall delta [{dlo:.4f}, {dhi:.4f}] x {n:.1f} negatives per 1,000){tail}".format(
                    lo=interval["low"] * negatives, hi=interval["high"] * negatives,
                    dlo=interval["low"], dhi=interval["high"], n=negatives,
                    tail="; it contains 0, so the saving is not established"
                    if interval["low"] <= 0 <= interval["high"] else "",
                )
            )
        lines.append("")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--model-run", type=Path, default=MODEL_RUN)
    parser.add_argument("--evidence", type=Path, default=EVIDENCE)
    args = parser.parse_args(argv)
    result = restate(json.loads(args.model_run.read_text(encoding="utf-8")))
    text = render(result)
    sys.stdout.write(text)
    args.evidence.write_text(text, encoding="utf-8")
    args.evidence.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
