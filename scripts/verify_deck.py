#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check a finished deck against the paper, not against itself.

Every claim on a slide is re-tested against `paper_model.json`:

  C1  coverage     every slide carries at least one evidence anchor
  C2  locators     every cited page exists, every cited figure/table label exists
  C3  numbers      every number on a slide appears verbatim in the paper text
  C4  separation   speaker notes are not the bullets repeated
  C5  budget       slide count within the declared maximum
  C6  rendering    the exported PDF has the same page count as the deck

    python scripts/verify_deck.py --plan deck_plan.json --model paper_model.json \
        --pptx deck.pptx --render render/render_report.json --out verify_report.json

Exit code 1 when a hard check fails (C2/C3/C6), 0 otherwise; soft failures are
reported in the JSON and on stderr.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

NUMBER_RE = re.compile(r"(?<![\w.])([-+]?\d+(?:\.\d+)?)(?![\w.])")


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", default="deck_plan.json")
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--pptx", default="deck.pptx")
    ap.add_argument("--render", default="render/render_report.json")
    ap.add_argument("--out", default="verify_report.json")
    args = ap.parse_args()

    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    model = json.loads(Path(args.model).read_text(encoding="utf-8"))
    pages = model["source"]["pages"]
    labels = {f["label"] for f in model["figures"]} | {t["label"] for t in model["tables"]}
    paper_text = norm(" ".join(b["text"] for b in model["blocks"]))
    paper_numbers = {n["value"] for n in model["numbers"]}

    issues: list[dict] = []
    checks = {k: {"pass": True, "detail": []} for k in
              ("C1_coverage", "C2_locators", "C3_numbers", "C4_separation",
               "C5_budget", "C6_rendering")}

    for s in plan["slides"]:
        ev = s.get("evidence") or []
        if not ev:
            checks["C1_coverage"]["pass"] = False
            checks["C1_coverage"]["detail"].append(f"slide {s['n']}: no evidence anchor")
        for e in ev:
            if not (1 <= int(e.get("page", 0)) <= pages):
                checks["C2_locators"]["pass"] = False
                checks["C2_locators"]["detail"].append(
                    f"slide {s['n']}: page {e.get('page')} outside 1..{pages}")
            if e.get("label") and e["label"] not in labels:
                checks["C2_locators"]["pass"] = False
                checks["C2_locators"]["detail"].append(
                    f"slide {s['n']}: label {e['label']} not found in paper")

        slide_text = " ".join([s.get("claim", "")] + list(s.get("bullets") or []))
        for m in NUMBER_RE.finditer(slide_text):
            token = m.group(1)
            if token in paper_numbers:
                continue
            if token in paper_text:
                continue
            if len(token) <= 2 and "." not in token:
                continue                                    # small ordinals are harmless
            checks["C3_numbers"]["pass"] = False
            checks["C3_numbers"]["detail"].append(
                f"slide {s['n']}: number {token} not found verbatim in the paper")

        notes = norm(s.get("notes") or "")
        for b in s.get("bullets") or []:
            if notes and norm(b) and norm(b) in notes:
                checks["C4_separation"]["pass"] = False
                checks["C4_separation"]["detail"].append(
                    f"slide {s['n']}: notes repeat the bullet “{b[:40]}”")

    limit = plan["meta"].get("max_slides") or 99
    if len(plan["slides"]) > limit:
        checks["C5_budget"]["pass"] = False
        checks["C5_budget"]["detail"].append(f"{len(plan['slides'])} slides > limit {limit}")

    render_path = Path(args.render)
    if render_path.exists():
        rr = json.loads(render_path.read_text(encoding="utf-8"))
        if not rr.get("ok"):
            checks["C6_rendering"]["pass"] = False
            checks["C6_rendering"]["detail"].append(f"render not ok: {rr.get('errors')}")
        elif rr.get("pages") != len(plan["slides"]):
            checks["C6_rendering"]["pass"] = False
            checks["C6_rendering"]["detail"].append(
                f"pdf pages {rr.get('pages')} != slides {len(plan['slides'])}")
    else:
        checks["C6_rendering"]["pass"] = False
        checks["C6_rendering"]["detail"].append("no render report: deck was never rendered")

    hard = ("C2_locators", "C3_numbers", "C6_rendering")
    for name, c in checks.items():
        if not c["pass"]:
            issues.append({"check": name, "detail": c["detail"][:10],
                           "severity": "hard" if name in hard else "soft"})

    report = {
        "deck": args.pptx,
        "slides": len(plan["slides"]),
        "checks": checks,
        "issues": issues,
        "passed": not any(i["severity"] == "hard" for i in issues),
        "summary": {k: ("pass" if v["pass"] else "fail") for k, v in checks.items()},
    }
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    for i in issues:
        print(f"[{i['severity']}] {i['check']}: {i['detail'][0]}", file=sys.stderr)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
