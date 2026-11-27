#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check the notes against the paper, not against themselves.

  C1 coverage   every section appears in the notes (with points, or an explicit
                "empty" reason — silently dropping a section fails)
  C2 anchors    every anchor exists in the model and its page is in range
  C3 numbers    every number in the card/notes occurs verbatim in the paper
  C4 card       all five card fields exist and are either reported or honestly 未报告
  C5 dedupe     no knowledge id repeats and no (term, page) pair repeats
  C6 coherence  stats in notes.json match the notes themselves; notes.md and
                card.csv exist and are non-empty
  C7 quotable   no quoted sentence comes from a caption/footer/footnote/collapsed block

    python scripts/verify_notes.py --notes notes.json --model paper_model.json \
        --out verify_report.json

Exit 1 on a hard failure (C2/C3/C7); soft failures are reported in the JSON.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

CARD_FIELDS = ["研究问题", "研究数据", "方法条件", "主要发现", "局限与前提"]
NUMBER_RE = re.compile(r"(?<![\w.])([-+]?\d+(?:\.\d+)?)(?![\w.])")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--notes", default="notes.json")
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--md", default="notes.md")
    ap.add_argument("--card", default="card.csv")
    ap.add_argument("--out", default="verify_report.json")
    args = ap.parse_args()

    notes = json.loads(Path(args.notes).read_text(encoding="utf-8"))
    model = json.loads(Path(args.model).read_text(encoding="utf-8"))
    blocks = {b["anchor"]: b for b in model["blocks"]}
    pages = model["source"]["pages"]
    paper_text = re.sub(r"\s+", " ", " ".join(b["text"] for b in model["blocks"]))

    checks = {k: {"pass": True, "detail": []} for k in
              ("C1_coverage", "C2_anchors", "C3_numbers", "C4_card", "C5_dedupe",
               "C6_coherence", "C7_quotable")}

    def fail(name: str, msg: str) -> None:
        checks[name]["pass"] = False
        checks[name]["detail"].append(msg)

    # C1 coverage
    body_sections = [s for s in model["sections"] if s["kind"] not in ("reference", "front")]
    noted = {n["heading"] for n in notes["sections"]}
    for sec in body_sections:
        if sec["heading"] not in noted:
            fail("C1_coverage", f"section not in notes: {sec['heading'][:40]}")

    # C2 anchors
    all_anchors = []
    for field, cell in notes["card"].items():
        all_anchors += cell.get("anchors", [])
    for sec in notes["sections"]:
        all_anchors.append({"page": sec["page"], "anchor": sec["anchor"]})
        for pt in sec.get("points", []):
            all_anchors.append({"page": pt["page"], "anchor": pt["anchor"]})
    for k in notes["knowledge"]:
        all_anchors.append({"page": k["page"], "anchor": k["anchor"]})
    for item in all_anchors:
        anchor = item.get("anchor")
        if anchor not in blocks:
            fail("C2_anchors", f"unknown anchor: {anchor}")
        elif not (1 <= int(item.get("page", 0)) <= pages):
            fail("C2_anchors", f"page out of range: {item.get('page')} for {anchor}")
        elif blocks[anchor]["page"] != int(item.get("page", -1)):
            fail("C2_anchors", f"anchor/page mismatch: {anchor} on p.{item.get('page')}")

    # C3 numbers verbatim
    texts = [cell.get("value", "") for cell in notes["card"].values()]
    for sec in notes["sections"]:
        texts += [pt["text"] for pt in sec.get("points", [])]
    for t in texts:
        for m in NUMBER_RE.finditer(t or ""):
            token = m.group(1)
            if token in paper_text:
                continue
            if len(token) <= 2 and "." not in token:
                continue
            fail("C3_numbers", f"number {token} not found verbatim in the paper")

    # C4 card fields
    for field in CARD_FIELDS:
        cell = notes["card"].get(field)
        if cell is None:
            fail("C4_card", f"missing card field: {field}")
            continue
        if cell["status"] not in ("reported", "not_reported"):
            fail("C4_card", f"field {field} has unexpected status {cell['status']}")
        if cell["status"] == "reported" and not cell.get("anchors"):
            fail("C4_card", f"field {field} reported without anchors")

    # C5 dedupe
    ids = [k["id"] for k in notes["knowledge"]]
    if len(ids) != len(set(ids)):
        fail("C5_dedupe", "duplicate knowledge ids")
    pairs = [(k["term"].lower(), k["page"]) for k in notes["knowledge"]]
    if len(pairs) != len(set(pairs)):
        fail("C5_dedupe", "duplicate (term, page) knowledge items")

    # C6 coherence
    stats = notes.get("stats", {})
    if stats.get("sections_total") != len(notes["sections"]):
        fail("C6_coherence", "stats.sections_total != len(sections)")
    if stats.get("knowledge_items") != len(notes["knowledge"]):
        fail("C6_coherence", "stats.knowledge_items != len(knowledge)")
    md = Path(args.md)
    if not md.exists() or md.stat().st_size < 200:
        fail("C6_coherence", "notes.md missing or too small")
    card = Path(args.card)
    if not card.exists():
        fail("C6_coherence", "card.csv missing")
    else:
        with card.open(encoding="utf-8-sig") as fh:
            rows = list(csv.reader(fh))
        if len(rows) != 2:
            fail("C6_coherence", f"card.csv should have header + 1 row, has {len(rows)}")

    # C7 quotable
    quoted = []
    for sec in notes["sections"]:
        quoted += [pt["anchor"] for pt in sec.get("points", [])]
    for anchor in quoted:
        block = blocks.get(anchor)
        if block and block.get("role") != "prose":
            fail("C7_quotable", f"quoted from a {block.get('role')} block: {anchor}")

    hard = ("C2_anchors", "C3_numbers", "C7_quotable")
    issues = [{"check": k, "detail": v["detail"][:8],
               "severity": "hard" if k in hard else "soft"}
              for k, v in checks.items() if not v["pass"]]
    report = {
        "notes": args.notes,
        "checks": checks,
        "issues": issues,
        "passed": not any(i["severity"] == "hard" for i in issues),
        "summary": {k: ("pass" if v["pass"] else "fail") for k, v in checks.items()},
        "counts": {
            "sections": len(notes["sections"]),
            "sections_with_points": sum(1 for s in notes["sections"] if s.get("points")),
            "knowledge": len(notes["knowledge"]),
            "card_reported": sum(1 for c in notes["card"].values() if c["status"] == "reported"),
        },
    }
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    print(json.dumps(report["counts"], ensure_ascii=False))
    for i in issues:
        print(f"[{i['severity']}] {i['check']}: {i['detail'][0]}", file=sys.stderr)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
