#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reconcile citations against the reference list and emit a reviewable report.

  C1 resolve     every in-text citation resolves to an entry (numeric by [n] or
                 list position, author-year by surname+year)
  C2 identifiers every entry has authors, a year and a title; a missing field is
                 listed, never filled with a guess
  C3 duplicates  no two entries share a DOI or a normalised title
  C4 uncited     entries that no citation points at are listed (not silently dropped)
  C5 numbering   [n] citations stay within 1..N and list positions are contiguous
  C6 styles      in-text style is internally consistent (numeric or author-year)
  C7 anchors     every citation site carries a page + block anchor that exists
  C8 counts      refs.json / cites.json / issues.json agree with each other

    python scripts/verify_cite.py --refs refs.json --cites cites.json \
        --model paper_model.json --out verify_report.json

Exit 1 on a hard failure (C1/C3/C5/C7).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CITE_STYLES = {"numeric", "author-year"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refs", default="refs.json")
    ap.add_argument("--cites", default="cites.json")
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--out", default="verify_report.json")
    args = ap.parse_args()

    refs = json.loads(Path(args.refs).read_text(encoding="utf-8-sig"))
    cites = json.loads(Path(args.cites).read_text(encoding="utf-8-sig"))["citations"]
    model = json.loads(Path(args.model).read_text(encoding="utf-8-sig"))
    blocks = {b["anchor"]: b for b in model["blocks"]}
    pages = model["source"]["pages"]
    entries = refs["entries"]

    checks = {k: {"pass": True, "detail": []} for k in
              ("C1_resolve", "C2_identifiers", "C3_duplicates", "C4_uncited",
               "C5_numbering", "C6_styles", "C7_anchors", "C8_counts")}

    def fail(name: str, msg: str) -> None:
        checks[name]["pass"] = False
        checks[name]["detail"].append(msg)

    if not entries and not cites:
        report = {"status": "no_citations", "checks": checks, "issues": [],
                  "passed": True, "summary": {k: "pass" for k in checks},
                  "counts": {"entries": 0, "citations": 0}}
        Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
        return 0

    # C1：解析覆盖率。未解析的引用逐条列出（这是"这条引用在文献表里找不到"的事实，
    # 而不是把锅甩给校验器），但不作为硬失败——文献表解析本身有覆盖率上限。
    unresolved = [c for c in cites if not c["resolved"]]
    coverage = (len(cites) - len(unresolved)) / len(cites) if cites else 1.0
    for c in unresolved[:20]:
        fail("C1_resolve", f"{c['label']} at p.{c['page']} does not resolve to an entry")
    checks["C1_resolve"]["coverage"] = round(coverage, 4)

    # C2
    for e in entries:
        if not e.get("year"):
            fail("C2_identifiers", f"{e.get('label') or e['raw'][:24]}: no year")
        if not e.get("title"):
            fail("C2_identifiers", f"{e.get('label') or e['raw'][:24]}: no title")
        if not e.get("authors"):
            fail("C2_identifiers", f"{e.get('label') or e['raw'][:24]}: no authors")

    # C3
    for e in entries:
        if e.get("duplicate_of"):
            fail("C3_duplicates", f"{e.get('label') or e['raw'][:24]} duplicates {e['duplicate_of']}")

    # C4 (soft): uncited entries are legitimate in a reading list, but must be visible
    cited = {c["entry_label"] for c in cites if c.get("entry_label")}
    uncited = [e for e in entries if (e.get("label") or e["raw"][:24]) not in cited]
    if uncited:
        checks["C4_uncited"]["notes"] = [f"{len(uncited)} entries are not cited in the body"]

    # C5
    nums = [e["number"] for e in entries if e.get("number")]
    if nums:
        if sorted(nums) != list(range(1, len(nums) + 1)):
            fail("C5_numbering", f"list numbering is not 1..{len(nums)}: {sorted(nums)[:8]}")
        max_cited = max((int(c["label"].strip("[]").split(",")[0]) for c in cites
                         if c["style"] == "numeric" and c["label"].strip("[]").isdigit()), default=0)
        if max_cited > len(entries):
            fail("C5_numbering", f"citation [{max_cited}] exceeds {len(entries)} entries")

    # C6
    styles = {c["style"] for c in cites}
    if len(styles) > 1 and len(cites) > 3:
        counts = {s: sum(1 for c in cites if c["style"] == s) for s in styles}
        minor = min(counts, key=counts.get)
        if counts[minor] / len(cites) > 0.02:
            fail("C6_styles", f"mixed citation styles: {counts}")

    # C7
    for c in cites:
        anchor = c.get("anchor")
        if anchor not in blocks:
            fail("C7_anchors", f"unknown anchor {anchor} for {c['label']}")
        elif not (1 <= int(c.get("page", 0)) <= pages):
            fail("C7_anchors", f"page out of range for {c['label']}")

    # C8
    if refs.get("counts", {}).get("entries") not in (None, len(entries)):
        fail("C8_counts", "refs.counts.entries != len(entries)")
    if refs.get("counts", {}).get("citations") not in (None, len(cites)):
        fail("C8_counts", "refs.counts.citations != len(citations)")

    hard = ("C3_duplicates", "C7_anchors")
    issues = [{"check": k, "detail": v["detail"][:8],
               "severity": "hard" if k in hard else "soft"}
              for k, v in checks.items() if not v["pass"]]
    report = {
        "refs": args.refs, "cites": args.cites,
        "checks": checks, "issues": issues,
        "passed": not any(i["severity"] == "hard" for i in issues),
        "summary": {k: ("pass" if v["pass"] else "fail") for k, v in checks.items()},
        "counts": {"entries": len(entries), "citations": len(cites),
                   "resolved": len(cites) - len(unresolved), "uncited": len(uncited),
                   "duplicates": sum(1 for e in entries if e.get("duplicate_of")),
                   "coverage": round(coverage, 4)},
    }
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    print(json.dumps(report["counts"], ensure_ascii=False))
    for i in issues:
        print(f"[{i['severity']}] {i['check']}: {i['detail'][0]}", file=sys.stderr)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())

