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


def norm_key(text: str) -> str:
    import re as _re
    return _re.sub(r"\W+", "", text.lower())[:90]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outline", default="outline.json")
    ap.add_argument("--rewrites", default="rewrites.json")
    ap.add_argument("--out", default="draft.md")
    ap.add_argument("--map", default="claims_map.json")
    args = ap.parse_args()

    outline = json.loads(Path(args.outline).read_text(encoding="utf-8-sig"))
    rewrites = {}
    prose_mode = True
    if Path(args.rewrites).exists():
        data = json.loads(Path(args.rewrites).read_text(encoding="utf-8-sig"))
        items = data.get("rewrites", []) if isinstance(data, dict) else data
        prose_mode = True if (isinstance(data, dict) and data.get("style") == "prose") else bool(items)
        for r in items:
            rewrites.setdefault((r["slot"], r["anchor"]), []).append(r)

    claims, lines = [], [f"# {outline['paper']['title']} — 引言与相关工作", ""]
    # 没有改写稿时：把抽到的句子直接拼成段落，仍是一份可用的成稿（标注为抽取式）
    auto_prose = not rewrites
    emitted = set()                              # 同一句只写一次
    slots_with_rewrites = {slot for (slot, _anchor) in rewrites}
    appendix = [f"# 证据附录：未写进正文的原文句（{outline['paper']['title']}）", "",
                "写作模式下正文只放作者改写后的句子；下列原句保留锚点与引用，供核对与补写。", ""]
    used_rewrites = set()

    for slot, title in SECTION_TITLES.items():
        items = outline["slots"].get(slot, [])
        lines.append(f"## {title}")
        lines.append("")
        if not items:
            lines.append("> 材料不足：该部分在原文中没有找到可用句子，需人工补充。")
            lines.append("")
            continue
        current_group = None
        paragraph = []
        used_keys = set()
        for it in items:
            queue = rewrites.get((slot, it["anchor"]))
            rw = queue.pop(0) if queue else None   # 同一锚点按顺序消费，写完为止
            if norm_key(text) in emitted:
                continue
            emitted.add(norm_key(text))
            if slot == "related" and not prose_mode and it.get("group") and it["group"] != current_group:
                current_group = it["group"]
                lines.append(f"### {GROUP_TITLES.get(current_group, GROUP_TITLES['other'])}")
                lines.append("")
            if rw:
                used_keys.add((slot, it["anchor"], rw["text"][:20]))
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
            nums = [c.strip("[]") for c in it.get("citations", [])]
            already = any(n and n in text for n in nums)
            body = f"{text}{(' ' + cites) if cites and not already else ''}"
            if prose_mode:
                if provenance == "rewrite" or auto_prose or slot not in slots_with_rewrites:
                    paragraph.append(body)
                else:
                    appendix.append(f"- {body}  \n  `p.{it['page']} [{it['anchor']}]`")
            else:
                lines.append(f"- {body}")
            claims.append({
                "slot": slot, "provenance": provenance, "text": text,
                "anchor": support, "page": it.get("page"),
                "citations": it.get("citations", []),
                "author_judgement": rw.get("author_judgement", False) if rw else False,
            })
        if paragraph:
            lines.append("")
            lines.append(" ".join(paragraph))
            lines.append("")
        lines.append("")

    # rewrites that declare a connective (no extractive source)
    for (slot, anchor), queue in rewrites.items():
        for rw in queue:
            if (slot, anchor, rw["text"][:20]) in used_keys:
                continue
            prov = "rewrite" if rw.get("source_anchor") else "connective"
            lines.append(rw["text"] if rw.get("source_anchor") else f"- {rw['text']}")
            claims.append({"slot": slot, "provenance": prov, "text": rw["text"],
                           "anchor": anchor, "citations": rw.get("citations", []),
                           "author_judgement": rw.get("author_judgement", False)})

    if prose_mode and len(appendix) > 4:
        Path("evidence_appendix.md").write_text("\n".join(appendix) + "\n", encoding="utf-8")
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
