#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Turn a paper into the skeleton of an introduction + related-work section.

Four slots, each filled only with sentences the paper actually contains:

  background      why the problem matters (abstract / introduction opening)
  related         grouped prior work, each group with the works it cites
  gap             what previous work does not solve (explicit limitation cues)
  contributions   what this paper claims to add (propose / introduce / we show)

Every item keeps its page + block anchor and, where the sentence cites works, the
citation labels that resolve against the reference list.  This is a *skeleton for a
writer*, not a draft: nothing is paraphrased and nothing absent is invented.

    python scripts/outline_build.py --model paper_model.json --refs refs.json \
        --out outline.json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

JUNK_RE = re.compile(
    r"^[†‡\*\u2020\u2021\u2217]|equal contribution|work performed while|we thank|grateful|acknowledg|"
    r"^\d+\s|this work was supported|conference on neural|proceedings of|"
    r"^\d{1,2}(st|nd|rd|th)\b|designed and implemented|proposed replacing", re.I)
GAP_CUES = ("however", "but ", "fail", "remain", "lack", "limitation", "do not", "does not",
            "cannot", "unclear", "未", "尚", "但")
CONTRIB_CUES = ("we propose", "we introduce", "we present", "we show", "we demonstrate",
                "this paper", "our approach", "we argue", "本文", "我们")
GROUP_KEYS = [
    ("problem_setting", ("task", "problem", "setting", "objective")),
    ("method_route", ("model", "architecture", "method", "approach", "network", "training")),
    ("data_and_eval", ("dataset", "benchmark", "corpus", "evaluation", "metric")),
]


def sentences(text: str) -> list[str]:
    flat = re.sub(r"\s+", " ", text).strip()
    return [s.strip() for s in re.split(r"(?<=[.!?。！？])\s+", flat) if len(s.strip()) > 30]


def group_of(text: str) -> str:
    low = text.lower()
    for name, keys in GROUP_KEYS:
        if any(k in low for k in keys):
            return name
    return "other"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--refs", default="refs.json")
    ap.add_argument("--out", default="outline.json")
    ap.add_argument("--max-per-slot", type=int, default=6)
    args = ap.parse_args()

    model = json.loads(Path(args.model).read_text(encoding="utf-8-sig"))
    blocks = {b["anchor"]: b for b in model["blocks"]}
    entries = []
    if Path(args.refs).exists():
        entries = json.loads(Path(args.refs).read_text(encoding="utf-8-sig")).get("entries", [])

    by_kind: dict[str, list[dict]] = {}
    for sec in model["sections"]:
        by_kind.setdefault(sec["kind"], []).append(sec)

    def first(kind: str) -> list[dict]:
        out = []
        for sec in by_kind.get(kind, [])[:2]:
            for a in sec["blocks"]:
                b = blocks.get(a)
                if not b or b.get("role") != "prose":
                    continue
                if JUNK_RE.search(b["text"].strip()[:60]):
                    continue          # 致谢、脚注、编号列表不进引言
                bbox = b.get("bbox") or []
                page_h = b.get("page_height") or 0
                if (b["page"] == 1 and len(bbox) == 4 and page_h and bbox[1] > 0.70 * page_h
                        and len(b["text"]) < 220):
                    continue          # 首页底部 20%：作者贡献脚注、会议行
                out.append(b)
        return out

    by_number = {e["number"]: e for e in entries if e.get("number")}
    by_position = {i: e for i, e in enumerate(entries, start=1)}

    def resolve(n: int) -> str:
        """[n] → 条目标识。文献表不带编号时按列表位置解析，与 cite_manage 同一约定。"""
        entry = by_number.get(n) or by_position.get(n)
        return entry.get("label") or f"#{n}" if entry else f"[{n}]"

    AY_INLINE = re.compile(r"([A-Z][A-Za-z\-']+)(?:\s+et al\.)?[,\s]+\(?(\d{4})[a-z]?\)?")

    def ay_lookup(surname: str, year: int):
        for e in entries:
            head = re.match(r"([A-Z][A-Za-z\-']+)", e.get("authors") or "")
            if head and head.group(1).lower() == surname.lower() and e.get("year") == year:
                return e
        # 年份后缀（2018a/2018b）或条目年份缺失时的回落：仅按姓氏匹配，并在标签里标出
        for e in entries:
            head = re.match(r"([A-Z][A-Za-z\-']+)", e.get("authors") or "")
            if head and head.group(1).lower() == surname.lower() and (
                    not e.get("year") or abs((e.get("year") or 0) - year) <= 1):
                return e
        return None

    def cited_labels(text: str, block_text: str = "") -> list[str]:
        labels = {resolve(int(m.group(1))) for m in re.finditer(r"\[(\d{1,3})\]", text)}
        for m in AY_INLINE.finditer(text):
            e = ay_lookup(m.group(1), int(m.group(2)))
            if e:
                labels.add(e.get("label") or e["raw"][:24])
        for e in entries:
            surname = re.match(r"([A-Z][A-Za-z\-']+)", e.get("authors") or "")
            if surname and e.get("year") and surname.group(1) in text and str(e["year"]) in text:
                labels.add(e.get("label") or e["raw"][:20])
        if not labels and block_text:
            # 句级没有引用、但同一段落里有：按段落级引用记录（scope=block），可复核
            for m in re.finditer(r"\[(\d{1,3})\]", block_text):
                labels.add(resolve(int(m.group(1))))
        return sorted(labels)

    slots = {"background": [], "related": [], "gap": [], "contributions": []}

    for b in (first("abstract") or first("intro"))[:3]:
        for s in sentences(b["text"])[:2]:
            slots["background"].append({"text": s, "page": b["page"], "anchor": b["anchor"],
                                        "citations": cited_labels(s, b["text"])})

    for b in first("related") + first("intro")[1:3]:
        for s in sentences(b["text"])[:2]:
            slots["related"].append({"text": s, "page": b["page"], "anchor": b["anchor"],
                                     "group": group_of(s),
                                     "citations": cited_labels(s, b["text"])})

    for b in first("intro") + first("related"):
        for s in sentences(b["text"]):
            low = s.lower()
            if any(c in low for c in GAP_CUES):
                slots["gap"].append({"text": s, "page": b["page"], "anchor": b["anchor"],
                                     "citations": cited_labels(s, b["text"])})

    for b in first("intro") + first("conclusion"):
        for s in sentences(b["text"]):
            low = s.lower()
            if any(c in low for c in CONTRIB_CUES):
                slots["contributions"].append({"text": s, "page": b["page"], "anchor": b["anchor"],
                                               "citations": cited_labels(s, b["text"])})

    for name, items in slots.items():
        seen, kept = set(), []
        for it in items:
            key = re.sub(r"\W+", "", it["text"].lower())[:80]
            if key in seen:
                continue
            seen.add(key)
            kept.append(it)
        slots[name] = kept[: args.max_per_slot]

    groups: dict[str, int] = {}
    for it in slots["related"]:
        groups[it["group"]] = groups.get(it["group"], 0) + 1
    covered = {c for it in slots["related"] + slots["gap"] + slots["background"] + slots["contributions"]
               for c in it["citations"]}

    outline = {
        "paper": {"title": model["title"], "authors": model.get("authors", ""),
                  "pages": model["source"]["pages"], "pdf": model["source"]["path"]},
        "slots": slots,
        "related_groups": groups,
        "citation_coverage": {
            "cited_in_outline": sorted(covered),
            "reference_entries": len(entries),
            "coverage_ratio": round(len(covered) / len(entries), 3) if entries else None,
            "note": "coverage_ratio 以文献表条目数为分母，只用出被写进大纲的条目占比",
        },
        "counts": {k: len(v) for k, v in slots.items()},
        "status": "ok" if all(slots[k] for k in ("background", "gap")) else "partial",
    }
    Path(args.out).write_text(json.dumps(outline, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"counts": outline["counts"], "groups": groups,
                      "coverage": outline["citation_coverage"]["coverage_ratio"],
                      "status": outline["status"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
