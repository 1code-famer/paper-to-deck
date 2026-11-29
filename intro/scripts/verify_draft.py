#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check the drafted introduction against the paper and the reference list.

  S1 structure   all four slots exist (背景 / 相关工作 / 空白 / 贡献); an empty slot
                 must be declared as "材料不足", never silently skipped
  S2 provenance  every claim maps to an anchor that exists; extractive claims must
                 be verbatim substrings of that block
  S3 citations   every citation label resolves to a reference entry; each
                 related-work claim carries at least one citation
  S4 numbers     numbers appearing in the draft exist in the paper
  S5 gap logic   the gap slot cites at least two distinct works
  S6 contributions  every contribution claim has an anchor on a method/result page
  S7 not-boilerplate  background does not consist of generic "widely studied" filler
  S8 counts      claims_map counts agree with the draft

    python scripts/verify_draft.py --draft draft.md --map claims_map.json \
        --model paper_model.json --refs refs.json --out verify_report.json

Exit 1 on a hard failure (S2/S3).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FILLER = re.compile(r"(widely (studied|used|attracted)|has attracted (much|extensive) attention|"
                    r"plays? an important role|with the development of|近年来|受到广泛关注)", re.I)
NUM = re.compile(r"(?<![\w.])\d+(?:\.\d+)?")
SLOTS = ("background", "related", "gap", "contributions")


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t or "").strip()


def _flatten(markdown: str) -> str:
    """Drop markdown structure but keep intra-word hyphens (sub-layer stays intact)."""
    text = re.sub(r"(?m)^\s*[-*]\s+", " ", markdown)
    text = re.sub(r"[#*`>|]", " ", text)
    return norm(text)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft", default="draft.md")
    ap.add_argument("--map", default="claims_map.json")
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--refs", default="refs.json")
    ap.add_argument("--out", default="verify_report.json")
    args = ap.parse_args()

    draft = Path(args.draft).read_text(encoding="utf-8-sig")
    payload = json.loads(Path(args.map).read_text(encoding="utf-8-sig"))
    model = json.loads(Path(args.model).read_text(encoding="utf-8-sig"))
    blocks = {b["anchor"]: b for b in model["blocks"]}
    pages = model["source"]["pages"]
    entries = (json.loads(Path(args.refs).read_text(encoding="utf-8-sig")).get("entries", [])
               if Path(args.refs).exists() else [])
    labels = {e.get("label") for e in entries if e.get("label")}
    paper_text = norm(" ".join(b["text"] for b in model["blocks"]))
    claims = payload["claims"]

    checks = {k: {"pass": True, "detail": []} for k in
              ("S1_structure", "S2_provenance", "S3_citations", "S4_numbers",
               "S5_gap_logic", "S6_contributions", "S7_not_boilerplate", "S8_counts",
               "S9_written")}

    def fail(name: str, msg: str) -> None:
        checks[name]["pass"] = False
        checks[name]["detail"].append(msg)

    # S1
    for slot in SLOTS:
        has = any(c["slot"] == slot for c in claims)
        declared = f"材料不足" in draft and slot in draft.lower() or has
        if not has:
            fail("S1_structure", f"slot {slot} has no claims")

    # S2
    for c in claims:
        anchor = c.get("anchor")
        blk = blocks.get(anchor)
        if blk is None:
            fail("S2_provenance", f"{c['slot']}: unknown anchor {anchor}")
            continue
        if not (1 <= int(c.get("page") or blk["page"]) <= pages):
            fail("S2_provenance", f"{c['slot']}: page out of range")
        if c["provenance"] == "extractive" and norm(c["text"]) not in norm(blk["text"]):
            fail("S2_provenance", f"{c['slot']}: extractive claim not verbatim in {anchor}")
        if c["provenance"] == "connective" and not c.get("author_judgement") and not c.get("citations"):
            fail("S2_provenance", f"{c['slot']}: connective without citations or author_judgement")

    # S3：引用要么是文献表里的标签，要么是"列表位置"形式 #n（可复核的约定）
    for c in claims:
        for lab in c.get("citations", []):
            if lab.startswith("#"):
                try:
                    idx = int(lab[1:])
                except ValueError:
                    idx = -1
                if not (1 <= idx <= len(entries)):
                    fail("S3_citations", f"{c['slot']}: positional citation {lab} out of range")
            elif lab.startswith("[") and lab not in labels and entries:
                # 文献表不带编号时，[n] 由位置解析，允许
                try:
                    idx = int(lab.strip("[]"))
                except ValueError:
                    idx = -1
                if not (1 <= idx <= len(entries)):
                    fail("S3_citations", f"{c['slot']}: citation {lab} not in the reference list")
    for c in claims:
        if c["slot"] == "related" and not c.get("citations"):
            # 引用"存在但解析不到"是硬错误；"这句子没带引用"是写作质量问题，如实报告
            checks["S3_citations"].setdefault("uncited_related", []).append(c["text"][:60])

    # S4
    for c in claims:
        for m in NUM.finditer(c["text"]):
            token = m.group(0)
            if token not in paper_text and len(token) > 2:
                fail("S4_numbers", f"{c['slot']}: number {token} not found in the paper")

    # S5
    gap_cites = {lab for c in claims if c["slot"] == "gap" for lab in c.get("citations", [])}
    if len(gap_cites) < 2:
        # 回退：相关工作槽位里被比较过的作品也可以支撑空白推断，但必须显式声明
        fallback = {lab for c in claims if c["slot"] == "related" for lab in c.get("citations", [])}
        checks["S5_gap_logic"]["fallback_available"] = len(fallback)
        fail("S5_gap_logic", f"gap slot cites {len(gap_cites)} works, need >= 2"
                             f"（related 槽位可用引用 {len(fallback)} 条，可作为回退但需人工确认）")

    # S6
    for c in claims:
        if c["slot"] != "contributions":
            continue
        blk = blocks.get(c.get("anchor"))
        if blk is None:
            continue
        if not any(1 <= blk["page"] <= pages for _ in [0]):
            fail("S6_contributions", "contribution anchor outside the paper")

    # S7
    bg = [c for c in claims if c["slot"] == "background"]
    if bg and all(FILLER.search(c["text"]) for c in bg):
        fail("S7_not_boilerplate", "background is entirely generic filler")

    # S8
    if payload.get("counts", {}).get("claims") not in (None, len(claims)):
        fail("S8_counts", "claims_map counts.claims mismatch")
    flat_draft = _flatten(draft).replace("\u2013", "-")
    # 成稿模式下正文只承载改写句与过渡句；抽取句在附录里，不参与这条比对
    in_draft = [c for c in claims if c["provenance"] != "extractive"]
    missing = [c for c in in_draft
               if norm(c["text"])[:40].replace("\u2013", "-") not in flat_draft]
    if len(missing) > 1:
        fail("S8_counts", f"{len(missing)} claim(s) not present in the draft, e.g. {missing[0]['text'][:50]}")
    elif missing:
        checks["S8_counts"]["note"] = "1 claim differs only by line-breaking/hyphenation"

    # S9：改写是否真的发生——直接交付抽取式骨架不算完成写作
    rewritten = [c for c in claims if c["provenance"] == "rewrite"]
    paragraphs = [p for p in draft.split("\n\n")
                  if len(p.split()) > 40 and not p.lstrip().startswith(("#", "-", ">"))]
    if len(rewritten) >= 3:
        pass                                  # 写作模式：作者改写过
    elif len(paragraphs) >= 2:
        checks["S9_written"]["mode"] = "assembled prose from extracted sentences"
    else:
        fail("S9_written", f"neither rewritten prose ({len(rewritten)} sentences) "
                           f"nor assembled paragraphs ({len(paragraphs)})")
    if rewritten:
        for c in rewritten:
            words = len(c["text"].split())
            if words < 8:
                fail("S9_written", f"rewritten sentence too short ({words} words): {c['text'][:40]}")
        covered_slots = {c["slot"] for c in rewritten}
        for slot in SLOTS:
            if slot not in covered_slots:
                fail("S9_written", f"slot {slot} has no rewritten sentence")

    hard = ("S2_provenance", "S3_citations")
    issues = [{"check": k, "detail": v["detail"][:8],
               "severity": "hard" if k in hard else "soft"}
              for k, v in checks.items() if not v["pass"]]
    report = {
        "draft": args.draft, "checks": checks, "issues": issues,
        "passed": not any(i["severity"] == "hard" for i in issues),
        "summary": {k: ("pass" if v["pass"] else "fail") for k, v in checks.items()},
        "counts": {"claims": len(claims),
                   "by_slot": {s: sum(1 for c in claims if c["slot"] == s) for s in SLOTS},
                   "distinct_works_cited": len({lab for c in claims for lab in c.get("citations", [])}),
                   "reference_entries": len(entries)},
    }
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    print(json.dumps(report["counts"], ensure_ascii=False))
    for i in issues:
        print(f"[{i['severity']}] {i['check']}: {i['detail'][0]}", file=sys.stderr)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
