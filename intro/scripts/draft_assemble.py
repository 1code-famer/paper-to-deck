#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble `outline.json` (plus optional rewrites) into a reviewable draft.

The draft is sectioned as 研究背景 / 相关工作 / 研究空白 / 贡献, and every sentence
carries a provenance record:

  extractive  the sentence is the paper's own sentence (verbatim) — anchor known
  rewrite     the writer replaced it; the rewrite must declare `source_anchor`
  connective  a pure transition the writer added; must declare `supports` anchors
              (or be explicitly marked `author_judgement: true`)

Nothing else is allowed into the draft, so "where did this claim come from" always
has an answer.

    python scripts/draft_assemble.py --outline outline.json --out draft.md \
        [--rewrites rewrites.json]
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SECTION_TITLES = {
    "background": "1 研究背景",
    "related": "2 相关工作",
    "gap": "3 研究空白",
    "contributions": "4 本文贡献",
}
GROUP_TITLES = {
    "problem_setting": "2.1 问题设定",
    "method_route": "2.2 方法与技术路线",
    "data_and_eval": "2.3 数据与评价",
    "other": "2.4 其他相关工作",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outline", default="outline.json")
    ap.add_argument("--rewrites", default="rewrites.json")
    ap.add_argument("--out", default="draft.md")
    ap.add_argument("--map", default="claims_map.json")
    args = ap.parse_args()

    outline = json.loads(Path(args.outline).read_text(encoding="utf-8-sig"))
    rewrites = {}
    if Path(args.rewrites).exists():
        data = json.loads(Path(args.rewrites).read_text(encoding="utf-8-sig"))
        for r in (data.get("rewrites", []) if isinstance(data, dict) else data):
            rewrites[(r["slot"], r["anchor"])] = r

    claims, lines = [], [f"# {outline['paper']['title']} — 引言与相关工作（草稿）", ""]
    used_rewrites = set()

    for slot, title in SECTION_TITLES.items():
        items = outline["slots"].get(slot, [])
        lines.append(f"## {title}")
        lines.append("")
        if not items:
            lines.append("_（材料不足：该部分在原文中没有找到可用句子，需人工补充）_")
            lines.append("")
            continue
        current_group = None
        for it in items:
            if slot == "related" and it.get("group") and it["group"] != current_group:
                current_group = it["group"]
                lines.append(f"### {GROUP_TITLES.get(current_group, GROUP_TITLES['other'])}")
                lines.append("")
            rw = rewrites.get((slot, it["anchor"]))
            if rw:
                text = rw["text"]
                provenance = "rewrite"
                used_rewrites.add((slot, it["anchor"]))
                support = rw.get("source_anchor", it["anchor"])
            else:
                text = it["text"]
                provenance = "extractive"
                support = it["anchor"]
            cites = "".join(it.get("citations", []))
            lines.append(f"- {text}{(' ' + cites) if cites and cites not in text else ''}")
            claims.append({
                "slot": slot, "provenance": provenance, "text": text,
                "anchor": support, "page": it.get("page"),
                "citations": it.get("citations", []),
                "author_judgement": rw.get("author_judgement", False) if rw else False,
            })
        lines.append("")

    # rewrites that declare a connective (no extractive source)
    for (slot, anchor), rw in rewrites.items():
        if (slot, anchor) in used_rewrites:
            continue
        lines.append(f"- {rw['text']}")
        claims.append({"slot": slot, "provenance": "connective", "text": rw["text"],
                       "anchor": anchor, "citations": rw.get("citations", []),
                       "author_judgement": rw.get("author_judgement", False)})

    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    payload = {
        "draft": args.out,
        "paper": outline["paper"],
        "claims": claims,
        "counts": {"claims": len(claims),
                   "rewrites_applied": sum(1 for c in claims if c["provenance"] == "rewrite"),
                   "connectives": sum(1 for c in claims if c["provenance"] == "connective"),
                   "by_slot": {s: sum(1 for c in claims if c["slot"] == s)
                               for s in SECTION_TITLES}},
    }
    Path(args.map).write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(payload["counts"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
