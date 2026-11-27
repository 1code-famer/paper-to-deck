#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Turn `paper_model.json` into a slide-by-slide deck plan (`deck_plan.json`).

The plan is the reviewable contract between "what the paper says" and "what the
slides claim".  Each slide carries:

  claim      one sentence, the thing the audience should remember
  bullets    short spoken phrases (never full paper sentences)
  evidence   [{page, anchor, what, label}] — where in the paper this comes from
  notes      speaker notes that add information rather than repeat the bullets

The default narrative is question → gap → method → evidence → limits → conclusion,
which is a rewrite of the paper's own structure, not its paragraph order.  Edit the
plan by hand (or via the agent) before building; `build_deck.py` only renders it.

    python scripts/plan_deck.py --model paper_model.json --out deck_plan.json \
        --audience "实验室组会" --minutes 15 --max-slides 12
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

SENTENCE_SPLIT = re.compile(r"(?<=[.!?。！？])\s+(?=[A-Z\u4e00-\u9fff])")
SECTION_ORDER = ["intro", "related", "method", "result", "discussion", "conclusion"]
MAX_BULLET_CHARS = 95


def sentences(text: str) -> list[str]:
    flat = re.sub(r"\s+", " ", text.replace("\n", " ")).strip()
    if not flat:
        return []
    parts = SENTENCE_SPLIT.split(flat)
    return [p.strip() for p in parts if len(p.strip()) > 20]


CLAUSE_SEPS = ("; ", ", ", "，", "、", " — ", " - ", "；", "：")


def shorten(text: str, limit: int = MAX_BULLET_CHARS) -> str:
    """Cut a paper sentence down to a spoken phrase.

    Prefer a clause boundary over a hard character cut: "Here, the encoder maps …"
    reads as a phrase, while "… symbol representations(x1, …" reads as a bug.  Only
    fall back to an ellipsis when there is no boundary in the second half.
    """
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit]
    for sep in CLAUSE_SEPS:
        i = cut.rfind(sep)
        if i >= limit * 0.5:
            return cut[:i].rstrip(" ,;，；、:")
    if " " in cut[limit // 2:]:
        cut = cut[: cut.rfind(" ")]
    return cut.rstrip(" ,;，；:") + "…"


CAPTION_LIKE = re.compile(r"^\s*(Figure|Fig\.?|Table|图|表)\s*\d+", re.I)
SKIPS: list[str] = []


def pick(section: dict, block_index: dict, n: int = 3) -> list[dict]:
    """Collect up to n usable sentences from a section.

    Caption blocks and blocks whose inter-word spaces were lost in the PDF are
    skipped: a caption is not a talking point, and a word-run cannot be quoted
    on a slide without guessing where the spaces belong.
    """
    out = []
    for anchor in section["blocks"]:
        block = block_index.get(anchor)
        if not block:
            continue
        if block.get("spacing") == "collapsed":
            SKIPS.append(f"{anchor} skipped: word spacing lost in PDF")
            continue
        if CAPTION_LIKE.match(block["text"]):
            continue
        for s in sentences(block["text"]):
            out.append({"text": s, "page": block["page"], "anchor": anchor})
            if len(out) >= n:
                return out
    return out


def evidence_from(items: list[dict], what: str) -> list[dict]:
    seen, ev = set(), []
    for it in items:
        key = (it["page"], it["anchor"])
        if key in seen:
            continue
        seen.add(key)
        ev.append({"page": it["page"], "anchor": it["anchor"], "what": what})
    return ev


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--out", default="deck_plan.json")
    ap.add_argument("--audience", default="课题组组会")
    ap.add_argument("--minutes", type=int, default=15)
    ap.add_argument("--max-slides", type=int, default=12)
    args = ap.parse_args()

    model = json.loads(Path(args.model).read_text(encoding="utf-8"))
    blocks = {b["anchor"]: b for b in model["blocks"]}
    by_kind: dict[str, list[dict]] = {k: [] for k in SECTION_ORDER}
    other: list[dict] = []
    for s in model["sections"]:
        bucket = by_kind.get(s["kind"])
        if bucket is None:
            other.append(s)
        else:
            bucket.append(s)

    figures, tables = model["figures"], model["tables"]
    fig_pages = {f["page"]: f for f in figures}
    tab_pages = {t["page"]: t for t in tables}

    slides: list[dict] = []

    def add(kind: str, title: str, claim: str, bullets: list[str],
            evidence: list[dict], notes: str, visual: dict | None = None) -> None:
        slides.append({
            "n": len(slides) + 1, "kind": kind, "title": title, "claim": claim,
            "bullets": bullets, "evidence": evidence, "notes": notes, "visual": visual,
        })

    # 1 — title
    add("title", model["title"] or "论文汇报",
        model["authors"] or "", [],
        [{"page": 1, "anchor": model["blocks"][0]["anchor"] if model["blocks"] else "p01-b001",
          "what": "论文标题与作者"}],
        f"开场：这篇论文解决什么问题，为什么值得在{args.audience}讲。",
        {"figure": None})

    # 2 — question
    intro = (by_kind["intro"] or other or [])[:1]
    lead = pick(intro[0], blocks, 3) if intro else []
    if not lead and model["abstract"]:
        lead = [{"text": s, "page": 1, "anchor": model["blocks"][0]["anchor"]}
                for s in sentences(model["abstract"])[:2]]
    add("claim", "研究问题",
        shorten(lead[0]["text"], 120) if lead else "论文要解决的问题",
        [shorten(x["text"]) for x in lead[1:3]],
        evidence_from(lead, "问题陈述"),
        "这一页只立问题，不讲方法。强调论文与前人工作的差别；如果听众问「为什么不直接用现有方法」，"
        "回到下一页的缺口。")

    # 3 — gap
    gap_src = pick(by_kind["related"][0], blocks, 3) if by_kind["related"] else lead[2:4]
    if gap_src:
        add("claim", "现有做法的缺口",
            shorten(gap_src[0]["text"], 120),
            [shorten(x["text"]) for x in gap_src[1:3]],
            evidence_from(gap_src, "研究缺口"),
            "把缺口说得具体：是精度、成本还是适用范围的限制。不要在这里评价方法好坏。")

    # 4..5 — method
    for i, sec in enumerate(by_kind["method"][:2]):
        src = pick(sec, blocks, 4)
        if not src:
            continue
        fig = fig_pages.get(sec["page"])
        add("method", sec["heading"] if i else "方法总览",
            shorten(src[0]["text"], 120),
            [shorten(x["text"]) for x in src[1:4]],
            evidence_from(src, "方法描述") +
            ([{"page": fig["page"], "anchor": fig["anchor"], "what": f"示意图 {fig['label']}",
               "label": fig["label"]}] if fig else []),
            "讲清输入、关键步骤和与前法的差别。示意图仅用于说明结构，不是实验结果。",
            {"figure": fig["label"] if fig else None, "page": fig["page"] if fig else sec["page"]})

    # 6..8 — evidence
    result_sections = by_kind["result"][:3]
    for i, sec in enumerate(result_sections):
        src = pick(sec, blocks, 4)
        if not src:
            continue
        tab = tab_pages.get(sec["page"])
        fig = fig_pages.get(sec["page"]) or (figures[i] if i < len(figures) else None)
        label = (tab or fig or {}).get("label")
        ev = evidence_from(src, "结果陈述")
        if label:
            ev.append({"page": (tab or fig)["page"], "anchor": (tab or fig)["anchor"],
                       "what": f"证据 {(tab or fig)['label']}", "label": label})
        add("evidence", sec["heading"] or f"结果 {i + 1}",
            shorten(src[0]["text"], 120),
            [shorten(x["text"]) for x in src[1:4]],
            ev,
            ("数字与单位按原文照抄，不做换算；表格里没给出的量不要推断。"
             if tab else "这页的图/表编号与下一页引用保持一致，不要把示意图当数据。"),
            {"figure": label, "page": (tab or fig)["page"] if (tab or fig) else sec["page"]})

    # 9 — limits
    disc = by_kind["discussion"]
    if disc:
        src = pick(disc[0], blocks, 3)
        if src:
            add("limit", "限制与边界",
                shorten(src[0]["text"], 120),
                [shorten(x["text"]) for x in src[1:3]],
                evidence_from(src, "作者自述的限制"),
                "只讲作者自己承认的限制，不要替作者补；听众追问时说明这是论文未覆盖的范围。")

    # 10 — conclusion
    concl = by_kind["conclusion"]
    src = pick(concl[0], blocks, 3) if concl else []
    if src:
        add("conclusion", "结论与下一步",
            shorten(src[0]["text"], 120),
            [shorten(x["text"]) for x in src[1:3]],
            evidence_from(src, "结论"),
            "回到第 2 页的问题，说明它被回答到什么程度、还留下什么。")

    # budget
    for s in slides:
        if s["bullets"] or s["kind"] == "title":
            continue
        page = s["evidence"][0]["page"] if s["evidence"] else None
        s["bullets"] = [f"本页其余内容未引用：该段落在 PDF 中字间空格丢失，见原文 p.{page}"]
        s["notes"] = (s.get("notes", "") +
                      " 本页只有一句可用正文，其余段落因字间空格丢失未做引用；"
                      "被追问时直接翻原文对应页。")

    if len(slides) > args.max_slides:
        keep = slides[: args.max_slides - 1] + [slides[-1]]
        slides = keep
    for i, s in enumerate(slides, start=1):
        s["n"] = i

    plan = {
        "meta": {
            "title": model["title"], "authors": model["authors"],
            "audience": args.audience, "minutes": args.minutes,
            "per_slide_seconds": round(args.minutes * 60 / max(1, len(slides))),
            "max_slides": args.max_slides,
            "source_pages": model["source"]["pages"],
            "backend": model["source"]["backend"],
        },
        "slides": slides,
        "traceability": {
            "figures_available": [f["label"] for f in figures],
            "tables_available": [t["label"] for t in tables],
            "sections_seen": [s["heading"] for s in model["sections"]],
            "warnings": SKIPS,
        },
    }
    Path(args.out).write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"out": args.out, "slides": len(slides),
                      "kinds": [s["kind"] for s in slides]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
