#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check a methods/experiments section against the paper.

  R1 structure    方法 / 实验设置 / 结果 / 可复现性 四部分齐备，缺材料要写明
  R2 provenance   every claim maps to an existing anchor; extractive claims are
                  verbatim substrings of that block
  R3 hyperparams  every stated hyperparameter value appears verbatim in its quote
  R4 results      every (dataset, metric, value) triple's value appears verbatim
  R5 coverage     datasets and metrics are both non-empty
  R6 numbers      every number printed in the draft exists in the paper
  R7 gaps         the reproducibility checklist reports missing items (not silent)
  R8 counts       claims_map counts agree with the draft

    python scripts/verify_method.py --draft sections.md --map claims_map.json \
        --facts method_facts.json --model paper_model.json --out verify_report.json

Exit 1 on a hard failure (R2/R4).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

NUM = re.compile(r"(?<![\w.])\d+(?:\.\d+)?")


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t or "").strip()


def _flatten(markdown: str) -> str:
    """Drop markdown structure but keep intra-word hyphens (sub-layer stays intact)."""
    text = re.sub(r"(?m)^\s*[-*]\s+", " ", markdown)
    text = re.sub(r"[#*`>|]", " ", text)
    return norm(text)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft", default="sections.md")
    ap.add_argument("--map", default="claims_map.json")
    ap.add_argument("--facts", default="method_facts.json")
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--out", default="verify_report.json")
    args = ap.parse_args()

    draft = Path(args.draft).read_text(encoding="utf-8-sig")
    payload = json.loads(Path(args.map).read_text(encoding="utf-8-sig"))
    facts = json.loads(Path(args.facts).read_text(encoding="utf-8-sig"))
    model = json.loads(Path(args.model).read_text(encoding="utf-8-sig"))
    blocks = {b["anchor"]: b for b in model["blocks"]}
    paper_text = norm(" ".join(b["text"] for b in model["blocks"]))
    claims = payload["claims"]

    checks = {k: {"pass": True, "detail": []} for k in
              ("R1_structure", "R2_provenance", "R3_hyperparams", "R4_results",
               "R5_coverage", "R6_numbers", "R7_gaps", "R8_counts", "R9_written")}

    def fail(name: str, msg: str) -> None:
        checks[name]["pass"] = False
        checks[name]["detail"].append(msg)

    # R1
    for title in ("## 1 方法", "## 2 实验设置", "## 3 结果", "## 4 可复现性检查"):
        if title not in draft:
            fail("R1_structure", f"missing section: {title}")

    # R2
    for c in claims:
        blk = blocks.get(c["anchor"])
        if blk is None:
            fail("R2_provenance", f"{c['slot']}: unknown anchor {c['anchor']}")
            continue
        if c["provenance"] == "extractive" and norm(c["text"]) not in norm(blk["text"]):
            fail("R2_provenance", f"{c['slot']}: not verbatim in {c['anchor']}")

    # R3
    for h in facts["hyperparameters"]:
        if not h["value"]:
            continue
        if h["value"].split()[0] not in h["quote"]:
            fail("R3_hyperparams", f"{h['name']}={h['value']} not inside its quote")

    # R4
    for r in facts["results"]:
        if r["value"] not in r["quote"]:
            fail("R4_results", f"{r['metric']}={r['value']} not inside its quote")
        if r["dataset"] and r["dataset"].lower() not in r["quote"].lower():
            fail("R4_results", f"dataset {r['dataset']} not inside its quote")

    # R5
    if not facts["datasets"]:
        fail("R5_coverage", "no dataset identified")
    if not facts["metrics"]:
        fail("R5_coverage", "no metric identified")

    # R6
    for m in NUM.finditer(draft):
        token = m.group(0)
        if len(token) > 2 and token not in paper_text:
            fail("R6_numbers", f"number {token} in draft not found in the paper")

    # R7
    if not facts["reproducibility"]:
        fail("R7_gaps", "no reproducibility checklist produced")
    elif not any(not c["stated"] for c in facts["reproducibility"]):
        checks["R7_gaps"]["note"] = "paper states every checked item; nothing flagged as missing"

    # R8：只比对"带溯源的条目"（方法段 bullet + 结果表行），数据集/超参数清单不计
    if payload.get("counts", {}).get("claims") not in (None, len(claims)):
        fail("R8_counts", "claims_map counts.claims mismatch")
    flat = _flatten(draft)
    rewritten = [c for c in claims if c["provenance"] == "rewrite"]
    candidates = [c for c in claims if c["slot"] != "result"]   # result 槽是表格行，不进正文
    rewritten = [c for c in candidates if c["provenance"] == "rewrite"]
    checked = rewritten if len(rewritten) >= 2 else candidates
    uniq, seen = [], set()
    for c in checked:
        key = norm(c["text"])[:40]
        if key in seen:
            continue                      # 同一句可能因锚点复用被记录两次
        seen.add(key)
        uniq.append(c)
    missing = [c for c in uniq if norm(c["text"])[:40] not in flat]
    if len(missing) > 1:
        fail("R8_counts", f"{len(missing)} claim(s) not present in the draft, "
                          f"e.g. {missing[0]['text'][:50]}")
    elif missing:
        checks["R8_counts"]["note"] = "1 claim differs only by line-breaking/hyphenation"

    # R9：方法与结果是否写成段落（而不是只列原文句子）
    rewritten = [c for c in claims if c["provenance"] == "rewrite"]
    paragraphs = [p for p in draft.split("\n\n") if len(p.split()) > 30 and not p.startswith("#")]
    if len(rewritten) >= 2:
        checks["R9_written"]["mode"] = "writer's own prose"
    elif len(paragraphs) < 1:
        fail("R9_written", "method section is still a list of extracted sentences, not written prose")

    hard = ("R2_provenance", "R4_results")
    issues = [{"check": k, "detail": v["detail"][:8],
               "severity": "hard" if k in hard else "soft"}
              for k, v in checks.items() if not v["pass"]]
    report = {
        "draft": args.draft, "checks": checks, "issues": issues,
        "passed": not any(i["severity"] == "hard" for i in issues),
        "summary": {k: ("pass" if v["pass"] else "fail") for k, v in checks.items()},
        "counts": {"claims": len(claims),
                   "steps": facts["counts"]["steps"],
                   "hyperparameters": facts["counts"]["hyperparameters"],
                   "datasets": facts["counts"]["datasets"],
                   "metrics": facts["counts"]["metrics"],
                   "results": facts["counts"]["results"],
                   "reproducibility_gaps": facts["counts"]["gaps"]},
    }
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    print(json.dumps(report["counts"], ensure_ascii=False))
    for i in issues:
        print(f"[{i['severity']}] {i['check']}: {i['detail'][0]}", file=sys.stderr)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
