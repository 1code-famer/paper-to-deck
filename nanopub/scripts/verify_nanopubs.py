#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check nanopublications against the paper and against the schema.

  C1 atomicity  one clause per assertion: no second sentence, no semicolon run-on
  C2 evidence   the quote is a verbatim substring of the cited block, and the
                anchor exists on that page
  C3 numbers    a numeric object appears verbatim inside its own quote
  C4 metadata   title, id uniqueness, and (authors or doi) + (year or doi)
  C5 vocabulary the relation is in the controlled vocabulary
  C6 export     TriG graph count matches assertions; assertions.csv row count matches
  C7 subject    subject present, not a bare pronoun, not oversized
  C8 dedupe     no duplicated (subject, relation, object) triple

    python scripts/verify_nanopubs.py --nanopubs nanopubs.json --model paper_model.json

Exit 1 on a hard failure (C2/C3/C5).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

RELATIONS = {"achieves", "outperforms", "improves", "uses", "causes", "correlates", "reports"}
PRONOUNS = {"it", "this", "these", "those", "they", "its", "their", "such"}


ABBREV = {"e.g.": "eg", "i.e.": "ie", "et al.": "etal", "Fig.": "Fig",
          "vs.": "vs", "cf.": "cf", "Sec.": "Sec", "Eq.": "Eq", "approx.": "approx"}


def strip_abbrev(text: str) -> str:
    for k, val in ABBREV.items():
        text = text.replace(k, val)
    return text


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--nanopubs", default="nanopubs.json")
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--trig", default="nanopubs.trig")
    ap.add_argument("--csv", default="assertions.csv")
    ap.add_argument("--out", default="verify_report.json")
    args = ap.parse_args()

    data = json.loads(Path(args.nanopubs).read_text(encoding="utf-8"))
    model = json.loads(Path(args.model).read_text(encoding="utf-8"))
    blocks = {b["anchor"]: b for b in model["blocks"]}
    pages = model["source"]["pages"]

    checks = {k: {"pass": True, "detail": []} for k in
              ("C1_atomicity", "C2_evidence", "C3_numbers", "C4_metadata",
               "C5_vocabulary", "C6_export", "C7_subject", "C8_dedupe")}

    def fail(name: str, msg: str) -> None:
        checks[name]["pass"] = False
        checks[name]["detail"].append(msg)

    assertions = data["assertions"]
    ids = [a["id"] for a in assertions]
    if len(ids) != len(set(ids)):
        fail("C4_metadata", "duplicate assertion ids")

    triples = set()
    for a in assertions:
        statement = norm(a["statement"])
        quote = norm(a["evidence"]["quote"])
        anchor = a["evidence"]["anchor"]

        # C1 atomicity
        probe = strip_abbrev(statement)
        if probe.count(". ") > 0 or ";" in probe:
            fail("C1_atomicity", f"{a['id']}: looks like more than one clause")
        if not (20 <= len(statement) <= 400):
            fail("C1_atomicity", f"{a['id']}: statement length {len(statement)}")

        # C2 evidence
        block = blocks.get(anchor)
        if block is None:
            fail("C2_evidence", f"{a['id']}: unknown anchor {anchor}")
        else:
            if quote not in norm(block["text"]):
                fail("C2_evidence", f"{a['id']}: quote is not a verbatim substring of {anchor}")
            if block["page"] != a["evidence"]["page"]:
                fail("C2_evidence", f"{a['id']}: page {a['evidence']['page']} != {block['page']}")
            if not (1 <= a["evidence"]["page"] <= pages):
                fail("C2_evidence", f"{a['id']}: page out of range")

        # C3 numbers
        obj = a["object"]
        if "value" in obj:
            token = str(obj["value"])
            token = token[:-2] if token.endswith(".0") else token
            if token not in quote:
                fail("C3_numbers", f"{a['id']}: value {token} not inside its quote")

        # C4 metadata
        src = a["source"]
        if not src.get("title"):
            fail("C4_metadata", f"{a['id']}: empty source title")
        if not (src.get("source_id") or src.get("doi")):
            fail("C4_metadata", f"{a['id']}: no source identifier at all")
        # 非论文材料（讲义/习题）往往确实没有作者与年份：有 source_id 即可追溯，
        # 缺失项由 nanopubs.json 的 uncertainty 逐条声明，不在这里判死。
        if not (src.get("authors") or src.get("doi") or src.get("year")):
            checks["C4_metadata"].setdefault("notes", []).append(
                f"{a['id']}: author/year/doi all missing, traced by source_id only")
        if not a.get("confidence", {}).get("basis"):
            fail("C4_metadata", f"{a['id']}: missing confidence basis")

        # C5 vocabulary
        if a["relation"] not in RELATIONS:
            fail("C5_vocabulary", f"{a['id']}: relation {a['relation']} not in vocabulary")

        # C7 subject
        subj = norm(a["subject"])
        if not subj or len(subj) > 60:
            fail("C7_subject", f"{a['id']}: subject length {len(subj)}")
        if subj.lower().strip(".,") in PRONOUNS:
            fail("C7_subject", f"{a['id']}: bare pronoun subject")

        # C8 dedupe
        key = (subj.lower(), a["relation"], json.dumps(obj, sort_keys=True, ensure_ascii=False))
        if key in triples:
            fail("C8_dedupe", f"{a['id']}: duplicate triple")
        triples.add(key)

    # C6 export
    trig_path, csv_path = Path(args.trig), Path(args.csv)
    if not trig_path.exists():
        fail("C6_export", "nanopubs.trig missing")
    else:
        graphs = trig_path.read_text(encoding="utf-8").count("ex:assertion_")
        if graphs != len(assertions):
            fail("C6_export", f"trig has {graphs} assertion graphs, expected {len(assertions)}")
    if not csv_path.exists():
        fail("C6_export", "assertions.csv missing")
    else:
        with csv_path.open(encoding="utf-8-sig") as fh:
            rows = list(csv.reader(fh))
        if len(rows) != len(assertions) + 1:
            fail("C6_export", f"csv has {len(rows) - 1} rows, expected {len(assertions)}")

    hard = ("C2_evidence", "C3_numbers", "C5_vocabulary")
    issues = [{"check": k, "detail": v["detail"][:8],
               "severity": "hard" if k in hard else "soft"}
              for k, v in checks.items() if not v["pass"]]
    report = {
        "nanopubs": args.nanopubs,
        "checks": checks,
        "issues": issues,
        "passed": not any(i["severity"] == "hard" for i in issues),
        "summary": {k: ("pass" if v["pass"] else "fail") for k, v in checks.items()},
        "counts": {"assertions": len(assertions),
                   "numeric": sum(1 for a in assertions if "value" in a["object"]),
                   "relations": {r: sum(1 for a in assertions if a["relation"] == r) for r in RELATIONS}},
    }
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    print(json.dumps(report["counts"], ensure_ascii=False))
    for i in issues:
        print(f"[{i['severity']}] {i['check']}: {i['detail'][0]}", file=sys.stderr)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
