#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check that polishing changed the language and nothing else.

  V1 numbers     every numeric token (and its multiset) survives verbatim
  V2 citations   [12] / (Author, 2019) / \\cite{...} survive verbatim
  V3 units       % °C mmol/L … survive verbatim
  V4 float refs  "Fig. 3" / "Table 2" / "Eq. (1)" survive and still point at the same object
  V5 hedging     a sentence may not gain certainty: boosters added = 0, hedges lost = 0
  V6 negation    negation count per sentence unchanged
  V7 ledger      every changed sentence carries ≥1 edit record with a reason; no silent rewrite
  V8 structure   sentence count unchanged; no sentence grew beyond 2× its original length
  V9 glossary    canonical terms present, listed variants absent

    python scripts/verify_polish.py --draft draft.txt --polished polished.txt \
        --ledger edits.csv --out verify_report.json [--glossary glossary.json]

Exit 1 on a hard failure (V1/V2/V4/V5/V6).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lint_text import split_sentences, HEDGES, BOOSTERS, NEGATIONS, tokens_of  # noqa: E402

NUMBER_RE = re.compile(r"(?<![\w.])\d+(?:\.\d+)?")
CITE_RE = re.compile(r"\[\d+(?:[,\-–]\s?\d+)*\]|\([A-Z][A-Za-z\-]+(?:\s+(?:et al\.|and\s+[A-Z][A-Za-z\-]+))?,?\s*\d{4}[a-z]?\)|\\cite\{[^}]+\}|\\ref\{[^}]+\}")
UNIT_RE = re.compile(r"(?<=\d)\s?(?:%|‰|°C|°|mmol/L|mol/L|μmol/L|µmol/L|mg/L|μg/L|µg/L|mg|g|kg|mL|μL|µL|L|nm|μm|µm|mm|cm|km|s|ms|min|h|Hz|kHz|MHz|GHz|eV|keV|MPa|kPa|Pa|K)")
FLOAT_RE = re.compile(r"\b(Fig(?:ure)?\.?|Table|Eq(?:uation)?\.?|Section|Sec\.?)\s*\(?(\d+[a-z]?)\)?")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft", default="draft.txt")
    ap.add_argument("--polished", default="polished.txt")
    ap.add_argument("--ledger", default="edits.csv")
    ap.add_argument("--glossary", default="")
    ap.add_argument("--out", default="verify_report.json")
    args = ap.parse_args()

    draft_text = Path(args.draft).read_text(encoding="utf-8-sig")
    polished_text = Path(args.polished).read_text(encoding="utf-8-sig")
    draft_sents = split_sentences(draft_text)
    polished_sents = split_sentences(polished_text)

    checks = {k: {"pass": True, "detail": []} for k in
              ("V1_numbers", "V2_citations", "V3_units", "V4_float_refs",
               "V5_hedging", "V6_negation", "V7_ledger", "V8_structure", "V9_glossary")}

    def fail(name: str, msg: str) -> None:
        checks[name]["pass"] = False
        checks[name]["detail"].append(msg)

    def multiset(text: str, pattern: re.Pattern) -> Counter:
        return Counter(m.group(0).replace(" ", "") for m in pattern.finditer(text))

    for name, pattern in (("V1_numbers", NUMBER_RE), ("V2_citations", CITE_RE),
                          ("V3_units", UNIT_RE)):
        a, b = multiset(draft_text, pattern), multiset(polished_text, pattern)
        if a != b:
            missing = {k: a[k] - b.get(k, 0) for k in a if a[k] > b.get(k, 0)}
            added = {k: b[k] - a.get(k, 0) for k in b if b[k] > a.get(k, 0)}
            fail(name, f"multiset differs; missing={missing or '-'} added={added or '-'}")

    # V4 float references: the pair (kind, number) must survive as a multiset
    a = Counter((m.group(1).rstrip("."), m.group(2)) for m in FLOAT_RE.finditer(draft_text))
    b = Counter((m.group(1).rstrip("."), m.group(2)) for m in FLOAT_RE.finditer(polished_text))
    if a != b:
        fail("V4_float_refs", f"float references changed: {dict(a)} -> {dict(b)}")

    # per-sentence certainty / negation
    if len(draft_sents) != len(polished_sents):
        fail("V8_structure", f"sentence count {len(draft_sents)} -> {len(polished_sents)}")
    else:
        for i, (d, p) in enumerate(zip(draft_sents, polished_sents), start=1):
            dh, ph = tokens_of(d, HEDGES), tokens_of(p, HEDGES)
            db, pb = tokens_of(d, BOOSTERS), tokens_of(p, BOOSTERS)
            if len(pb) > len(db):
                fail("V5_hedging", f"S{i:03d}: certainty increased ({db} -> {pb})")
            if len(ph) < len(dh):
                fail("V5_hedging", f"S{i:03d}: hedges dropped ({dh} -> {ph})")
            dn, pn = tokens_of(d, NEGATIONS), tokens_of(p, NEGATIONS)
            if len(dn) != len(pn):
                fail("V6_negation", f"S{i:03d}: negation count {len(dn)} -> {len(pn)}")
            if len(p.split()) > 2 * max(6, len(d.split())):
                fail("V8_structure", f"S{i:03d}: sentence grew {len(d.split())} -> {len(p.split())} words")

    # V7 ledger coverage
    ledger_path = Path(args.ledger)
    rows = []
    if ledger_path.exists():
        with ledger_path.open(encoding="utf-8-sig") as fh:
            rows = [r for r in csv.DictReader(fh)]
    changed = {f"S{i:03d}" for i, (d, p) in enumerate(zip(draft_sents, polished_sents), start=1)
               if d.strip() != p.strip()}
    covered = {r["sentence"] for r in rows if r.get("applied") == "yes"}
    silent = sorted(changed - covered)
    if silent:
        fail("V7_ledger", f"sentences changed without an edit record: {silent[:6]}")
    for r in rows:
        if r.get("applied") == "yes" and not (r.get("reason") or "").strip():
            fail("V7_ledger", f"{r['sentence']}: edit without a reason ({r.get('rule')})")

    # V9 glossary
    glossary = (json.loads(Path(args.glossary).read_text(encoding="utf-8-sig"))
                if args.glossary and Path(args.glossary).exists() else [])
    for entry in glossary:
        canon = entry["canonical"]
        variants = entry.get("variants", [])
        # 术语表是跨稿通用的：本篇原稿里根本没出现这条术语时，不做要求
        appears = bool(re.search(rf"\b{re.escape(canon)}\b", draft_text, flags=re.I)) or any(
            re.search(rf"\b{re.escape(v)}\b", draft_text, flags=re.I) for v in variants)
        if not appears:
            continue
        if canon.lower() not in polished_text.lower():
            fail("V9_glossary", f"canonical term missing after polish: {canon}")
        for variant in variants:
            if variant.lower() == canon.lower():
                continue
            if re.search(rf"\b{re.escape(variant)}\b", polished_text, flags=re.I):
                fail("V9_glossary", f"variant still present: {variant} (should be {canon})")

    hard = ("V1_numbers", "V2_citations", "V4_float_refs", "V5_hedging", "V6_negation")
    issues = [{"check": k, "detail": v["detail"][:8],
               "severity": "hard" if k in hard else "soft"}
              for k, v in checks.items() if not v["pass"]]

    wc_d, wc_p = len(draft_text.split()), len(polished_text.split())
    report = {
        "draft": args.draft, "polished": args.polished,
        "checks": checks, "issues": issues,
        "passed": not any(i["severity"] == "hard" for i in issues),
        "summary": {k: ("pass" if v["pass"] else "fail") for k, v in checks.items()},
        "counts": {
            "sentences": len(polished_sents),
            "words_draft": wc_d, "words_polished": wc_p,
            "edits_applied": sum(1 for r in rows if r.get("applied") == "yes"),
            "sentences_changed": len(changed),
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
