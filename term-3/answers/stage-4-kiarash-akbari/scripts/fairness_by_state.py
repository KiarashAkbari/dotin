#!/usr/bin/env python3
"""Recall@10% and flag rate per customer state, read from the scores the model step stored.

``03`` section 8 asks whether the metrics hold across subgroups; the model card
(``docs/model_card.md``) answers it for ``customer_state``. This script does not train
anything. It reads one run of ``capstone.order_score`` (the evaluation window the chain's
``model`` step wrote), the label from ``capstone.v_order_label`` and the state from
``olist.customers``, and applies the *same* selection the reported number uses:

* only labelled orders take part (``capstone.system.evaluate`` ranks the labelled rows);
* rows are put in ``order_id`` order first, so ties break the way the reported run broke them;
* the 10 % quota is taken once over the whole evaluation window, never per state -- the team
  follows up the top of one list, so a state's flag rate is an outcome, not a quota.

Per state it reports labelled orders, negatives, flagged orders, caught negatives, flag rate,
recall at the share, and a Wilson 95 % interval on that recall. A state with fewer negatives
than ``--min-negatives`` is marked ``not interpretable``: its recall is printed, but an
interval that wide says nothing a reader should act on. The overall row is recomputed from the
same rows, so a reader can check it against ``model_metrics.json`` / ``model-run.json``.

    python scripts/fairness_by_state.py                       # latest run in capstone.model_run
    python scripts/fairness_by_state.py --run-id run-2026...  # one named run

Writes ``docs/evidence/fairness-by-state.txt`` (+ ``.json``) and prints the same text. The URI is
never printed.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Iterable, Sequence

STAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STAGE / "src"))

EVIDENCE = STAGE / "docs" / "evidence" / "fairness-by-state.txt"
#: below this many negatives in a state, its recall is printed but marked not interpretable.
#: A judgement, not a value from the brief: at a recall near 0.22, 30 negatives already give a
#: Wilson interval roughly 0.3 wide (see the table's own interval column).
DEFAULT_MIN_NEGATIVES = 30
Z95 = 1.959963984540054

ROWS_SQL = """
SELECT s.order_id, c.customer_state, l.is_negative, s.score
FROM capstone.order_score AS s
JOIN capstone.v_order_label AS l USING (order_id)
JOIN olist.orders AS o USING (order_id)
JOIN olist.customers AS c ON c.customer_id = o.customer_id
WHERE s.run_id = %s AND s.window_name = 'eval'
"""
LATEST_RUN_SQL = "SELECT run_id, model, boundary FROM capstone.model_run ORDER BY created_at DESC LIMIT 1"
NAMED_RUN_SQL = "SELECT run_id, model, boundary FROM capstone.model_run WHERE run_id = %s"


def wilson(successes: int, trials: int, z: float = Z95) -> tuple[float, float] | None:
    """Wilson score interval for a proportion; ``None`` when there are no trials."""
    if trials <= 0:
        return None
    if not 0 <= successes <= trials:
        raise ValueError(f"successes must be between 0 and {trials}, got {successes}")
    p = successes / trials
    denominator = 1 + z * z / trials
    centre = (p + z * z / (2 * trials)) / denominator
    half = z * math.sqrt(p * (1 - p) / trials + z * z / (4 * trials * trials)) / denominator
    return max(0.0, centre - half), min(1.0, centre + half)


def select_flags(rows: Sequence[tuple[str, str, bool | None, float]], share: float) -> list[dict]:
    """Labelled rows in ``order_id`` order, each with ``flagged`` set by the global quota.

    Mirrors ``capstone.system.evaluate``: unlabelled rows leave first, the rest are sorted by
    ``order_id`` (stable), and ``capstone.capacity.rank_then_select`` picks the top ``share``.
    """
    from capstone.capacity import rank_then_select

    labelled = [row for row in rows if row[2] is not None]
    labelled.sort(key=lambda row: row[0])
    chosen = set(rank_then_select([float(row[3]) for row in labelled], share)) if labelled else set()
    return [
        {"order_id": row[0], "state": row[1], "negative": bool(row[2]), "flagged": index in chosen}
        for index, row in enumerate(labelled)
    ]


def summarise(group: Iterable[dict], *, min_negatives: int) -> dict[str, Any]:
    group = list(group)
    labelled = len(group)
    negatives = sum(1 for row in group if row["negative"])
    flagged = sum(1 for row in group if row["flagged"])
    caught = sum(1 for row in group if row["negative"] and row["flagged"])
    interval = wilson(caught, negatives)
    return {
        "labelled": labelled,
        "negatives": negatives,
        "negative_rate": negatives / labelled if labelled else None,
        "flagged": flagged,
        "flag_rate": flagged / labelled if labelled else None,
        "caught": caught,
        "recall": caught / negatives if negatives else None,
        "recall_ci95": list(interval) if interval else None,
        "interpretable": negatives >= min_negatives,
    }


def breakdown(
    rows: Sequence[tuple[str, str, bool | None, float]],
    share: float,
    *,
    min_negatives: int = DEFAULT_MIN_NEGATIVES,
) -> dict[str, Any]:
    """Overall and per-state numbers; states sorted by labelled orders, largest first."""
    if min_negatives < 1:
        raise ValueError("min_negatives must be at least 1")
    flagged = select_flags(rows, share)
    states: dict[str, list[dict]] = {}
    for row in flagged:
        states.setdefault(row["state"] or "(missing)", []).append(row)
    per_state = [
        {"state": state, **summarise(group, min_negatives=min_negatives)}
        for state, group in states.items()
    ]
    per_state.sort(key=lambda row: (-row["labelled"], row["state"]))
    return {
        "share": share,
        "min_negatives": min_negatives,
        "overall": summarise(flagged, min_negatives=min_negatives),
        "states": per_state,
    }


def _fmt(value: float | None, digits: int = 4) -> str:
    return "n/a" if value is None else f"{value:.{digits}f}"


def render(result: dict[str, Any], header: Sequence[str] = ()) -> str:
    overall = result["overall"]
    lines = list(header)
    lines += [
        f"share: {result['share']}  (one global quota over the labelled evaluation orders)",
        f"min negatives to interpret a state: {result['min_negatives']}",
        "",
        "overall: labelled={labelled} negatives={negatives} flagged={flagged} caught={caught} "
        "flag_rate={fr} recall={rc} ci95=[{lo}, {hi}]".format(
            fr=_fmt(overall["flag_rate"]),
            rc=_fmt(overall["recall"]),
            lo=_fmt((overall["recall_ci95"] or [None, None])[0]),
            hi=_fmt((overall["recall_ci95"] or [None, None])[1]),
            **overall,
        ),
        "",
        f"{'state':<6}{'labelled':>9}{'neg':>6}{'neg_rate':>9}{'flagged':>8}{'flag_rate':>10}"
        f"{'caught':>7}{'recall':>8}  {'ci95':<17}verdict",
    ]
    for row in result["states"]:
        ci = row["recall_ci95"]
        ci_text = "n/a" if ci is None else f"[{ci[0]:.3f}, {ci[1]:.3f}]"
        verdict = "ok" if row["interpretable"] else "not interpretable (too few negatives)"
        lines.append(
            f"{row['state']:<6}{row['labelled']:>9}{row['negatives']:>6}{_fmt(row['negative_rate'], 3):>9}"
            f"{row['flagged']:>8}{_fmt(row['flag_rate'], 3):>10}{row['caught']:>7}"
            f"{_fmt(row['recall'], 3):>8}  {ci_text:<17}{verdict}"
        )
    readable = [row for row in result["states"] if row["interpretable"]]
    lines += [
        "",
        f"interpretable states: {len(readable)} of {len(result['states'])}; "
        f"they hold {sum(r['negatives'] for r in readable)} of {overall['negatives']} negatives",
    ]
    return "\n".join(lines) + "\n"


def fetch(uri: str, run_id: str | None) -> tuple[dict[str, Any], list[tuple]]:
    from capstone.features import connect

    connection = connect(uri, purpose="read the stored evaluation scores")
    try:
        cursor = connection.cursor()
        if run_id:
            cursor.execute(NAMED_RUN_SQL, (run_id,))
        else:
            cursor.execute(LATEST_RUN_SQL)
        found = cursor.fetchone()
        if not found:
            raise SystemExit("no model run in capstone.model_run: run the chain's model step first")
        run = {"run_id": found[0], "model": found[1], "boundary": str(found[2])}
        cursor.execute(ROWS_SQL, (run["run_id"],))
        rows = [(r[0], r[1], None if r[2] is None else bool(r[2]), float(r[3])) for r in cursor.fetchall()]
        cursor.execute("SHOW server_version")
        run["server_version"] = cursor.fetchone()[0]
    finally:
        connection.close()
    return run, rows


def main(argv: Sequence[str] | None = None) -> int:
    from capstone.config import load_config
    from capstone.features import database_uri

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", type=Path, default=STAGE / "config" / "capstone.default.toml")
    parser.add_argument("--run-id", default=None)
    parser.add_argument("--min-negatives", type=int, default=DEFAULT_MIN_NEGATIVES)
    parser.add_argument("--evidence", type=Path, default=EVIDENCE)
    parser.add_argument("--machine", default="unspecified", help="where this ran, for the header")
    args = parser.parse_args(argv)

    config = load_config(args.config)
    uri = database_uri(config, purpose="read the stored evaluation scores")
    run, rows = fetch(uri, args.run_id)
    result = breakdown(rows, float(config.capacity.share), min_negatives=args.min_negatives)
    header = [
        "fairness by customer_state -- scripts/fairness_by_state.py",
        f"run_id: {run['run_id']}  model: {run['model']}  boundary: {run['boundary']}",
        f"server: PostgreSQL {run['server_version']}  machine: {args.machine}",
        "rows: capstone.order_score (window eval) x capstone.v_order_label x olist.customers",
        "",
    ]
    text = render(result, header)
    sys.stdout.write(text)
    args.evidence.write_text(text, encoding="utf-8")
    args.evidence.with_suffix(".json").write_text(
        json.dumps({**run, **result}, indent=2) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
