#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble a methods + experiments section from `method_facts.json`.

Sections written: 方法（流程） / 实验设置（数据、指标、超参数） / 结果 / 可复现性检查.
Every paragraph is marked with its provenance (extractive / rewrite) and the block
anchor it came from; the reproducibility checklist reports what the paper does not
state instead of filling it in.

    python scripts/section_assemble.py --facts method_facts.json --out sections.md \
        [--rewrites rewrites.json]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--facts", default="method_facts.json")
    ap.add_argument("--rewrites", default="rewrites.json")
    ap.add_argument("--out", default="sections.md")
    ap.add_argument("--map", default="claims_map.json")
    args = ap.parse_args()

    facts = json.loads(Path(args.facts).read_text(encoding="utf-8-sig"))
    rewrites, prose_mode = {}, True
    if Path(args.rewrites).exists():
        data = json.loads(Path(args.rewrites).read_text(encoding="utf-8-sig"))
        items = data.get("rewrites", []) if isinstance(data, dict) else data
        prose_mode = True if (isinstance(data, dict) and data.get("style") == "prose") else bool(items)
        for r in items:
            rewrites.setdefault(r["anchor"], []).append(r)

    claims, md = [], [f"# {facts['paper']['title']} — 方法与实验", ""]
    auto_prose = not rewrites
    auto_steps = auto_prose or not rewrites

    def emit(slot: str, text: str, anchor: str, page, citations=None):
        queue = rewrites.get(anchor)
        rw = queue.pop(0) if queue else None
        if rw:
            text, prov = rw["text"], "rewrite"
        else:
            prov = "extractive"
        claims.append({"slot": slot, "provenance": prov, "text": text,
                       "anchor": anchor, "page": page, "citations": citations or []})
        return text

    md += ["## 1 方法", ""]
    appendix = ["# 证据附录：未写进正文的原文句", ""]
    if facts["steps"]:
        paragraph = []
        for st in facts["steps"][:10]:
            line = emit("method", st["quote"], st["anchor"], st["page"])
            if prose_mode and (claims[-1]["provenance"] == "rewrite" or auto_steps):
                paragraph.append(line)
            elif prose_mode:
                appendix.append(f"- {line}  \n  `p.{st['page']} [{st['anchor']}]`")
            else:
                md.append(f"- {line}")
        if paragraph:
            md.append("")
            md.append(" ".join(paragraph))
    else:
        md.append("_（材料不足：原文没有可抽取的方法描述）_")
    md.append("")

    md += ["## 2 实验设置", ""]
    md.append("### 2.1 数据与指标")
    md.append("")
    if facts["datasets"]:
        seen = set()
        for d in facts["datasets"]:
            if d["name"].lower() in seen:
                continue
            seen.add(d["name"].lower())
            md.append(f"- 数据集：**{d['name']}**（p.{d['page']} `{d['anchor']}`）")
    else:
        md.append("_（材料不足：未识别到数据集）_")
    md.append("")
    if facts["metrics"]:
        seen = set()
        for m in facts["metrics"]:
            k = (m["name"].lower(), m["value"])
            if k in seen:
                continue
            seen.add(k)
            val = f" = {m['value']}" if m["value"] else "（原文未给出数值）"
            md.append(f"- 指标：**{m['name']}**{val}（p.{m['page']} `{m['anchor']}`）")
    md.append("")

    md += ["### 2.2 超参数", ""]
    if facts["hyperparameters"]:
        for h in facts["hyperparameters"]:
            val = h["value"] if h["value"] else "原文未给出可解析数值"
            md.append(f"- {h['name']}：{val}（p.{h['page']} `{h['anchor']}`）")
    else:
        md.append("_（材料不足：未识别到超参数）_")
    md.append("")

    md += ["## 3 结果", ""]
    if facts["results"]:
        md.append("| 数据集 | 指标 | 数值 | 出处 |")
        md.append("|---|---|---|---|")
        for r in facts["results"]:
            md.append(f"| {r['dataset'] or '—'} | {r['metric']} | {r['value']} | "
                      f"p.{r['page']} `{r['anchor']}` |")
        for r in facts["results"][:6]:
            claims.append({"slot": "result", "provenance": "extractive", "text": r["quote"],
                           "anchor": r["anchor"], "page": r["page"], "citations": []})
    else:
        md.append("_（材料不足：正文没有可直接引用的结果数值）_")
    md.append("")

    md += ["## 4 可复现性检查", ""]
    for c in facts["reproducibility"]:
        mark = "已有" if c["stated"] else "**缺失**"
        md.append(f"- {c['item']}：{mark} — {c['why']}")
    md.append("")

    if prose_mode and len(appendix) > 3:
        Path("evidence_appendix.md").write_text("\n".join(appendix) + "\n", encoding="utf-8")
    Path(args.out).write_text("\n".join(md) + "\n", encoding="utf-8")
    payload = {"draft": args.out, "paper": facts["paper"], "claims": claims,
               "counts": {"claims": len(claims),
                          "by_slot": {s: sum(1 for c in claims if c["slot"] == s)
                                      for s in ("method", "result")},
                          "gaps": facts["counts"]["gaps"]}}
    Path(args.map).write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(payload["counts"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
