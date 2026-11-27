#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Turn `paper_model.json` into structured, evidence-linked reading notes.

Outputs three things from one pass:

  notes.json   machine-readable notes: paper card, per-section notes, knowledge
               items, evidence index, uncertainty ledger
  notes.md     the same content as a readable note sheet (one section = one block)
  card.csv     one row per paper, fixed columns — so several papers can be put
               side by side

Every field carries `anchors` (page + block id such as `p05-b012`) and a verbatim
`quote`, so a reviewer can jump from a note back to the sentence it came from.
Fields the paper does not report are written as `未报告` with a reason, never
invented.

    python scripts/notes_build.py --model paper_model.json --out notes.json
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

MAX_QUOTE = 220
CARD_FIELDS = ["研究问题", "研究数据", "方法条件", "主要发现", "局限与前提"]

# which section kinds feed which card field, in priority order
FIELD_SOURCES = {
    "研究问题": ["abstract", "intro"],
    "方法条件": ["method", "other"],
    "主要发现": ["result", "conclusion"],
    "研究数据": ["method", "other", "result"],
    "局限与前提": ["discussion", "conclusion"],
}

KEY_TERM_RE = re.compile(r"\b([A-Z][A-Za-z-]{2,}(?:\s+[A-Z][A-Za-z-]{2,}){0,3})\b")
NUMBER_RE = re.compile(
    r"(?<![\w.])(?P<value>[-+]?\d+(?:\.\d+)?)\s*"
    r"(?P<unit>%|‰|×10[-−]?\d+|\b(?:ms|μs|us|ns|s|min|h|days?|"
    r"KB|MB|GB|TB|k|M|K|B|°C|K|eV|nm|μm|µm|um|mm|cm|m|kg|mg|g|"
    r"mL|μL|L|mM|μM|nM|mol/L|Hz|kHz|MHz|GHz|dB|W|kW|V|A|"
    r"BLEU|ROUGE|F1|AUC|acc|EM|MMLU|GSM8K)\b)")


def sentences(text: str) -> list[str]:
    flat = re.sub(r"\s+", " ", text.replace("\n", " ")).strip()
    if not flat:
        return []
    parts = re.split(r"(?<=[.!?。！？])\s+(?=[A-Z\u4e00-\u9fff])", flat)
    return [p.strip() for p in parts if len(p.strip()) > 25]


def usable(block: dict) -> bool:
    """Only prose is quotable: captions, footers, footnotes, labels and
    word-spacing-collapsed blocks are anchors, not sentences."""
    return bool(block) and block.get("role") == "prose"


def anchor_of(block: dict) -> dict:
    return {"page": block["page"], "anchor": block["anchor"]}


def first_sentences(blocks: list[dict], anchors: list[str], limit: int = 3) -> list[dict]:
    out = []
    for anchor in anchors:
        block = blocks.get(anchor)
        if not usable(block):
            continue
        for sent in sentences(block["text"]):
            out.append({**anchor_of(block), "text": sent, "quote": sent[:MAX_QUOTE]})
            if len(out) >= limit:
                return out
    return out


FIELD_KEYWORDS = {
    "研究问题": ["we propose", "we introduce", "we present", "this paper", "aim",
                 "challenge", "problem", "however", "prior work", "limitation of",
                 "本文", "提出", "问题", "目的在于", "针对"],
    "研究数据": ["dataset", "corpus", "benchmark", "samples", "examples", "pairs",
                 "images", "data", "glue", "squad", "trained on", "collected",
                 "数据集", "样本", "语料", "实验数据"],
    "方法条件": ["batch size", "learning rate", "epoch", "optimizer", "hyperparameter",
                 "dropout", "warmup", "trained", "training steps", "parameters",
                 "we use", "we set", "architecture",
                 "采用", "设置", "参数", "条件", "其中", "取"],
    "主要发现": ["outperform", "improve", "achieve", "results show", "we find",
                 "state-of-the-art", "better than", "increase", "reduc", "gain",
                 "results", "performance", "accuracy", "f1", "surpass", "exceed",
                 "结果表明", "可知", "收敛", "成立", "得到"],
    "局限与前提": ["limitation", "future work", "however", "remains", "fail",
                   "degrade", "bias", "assume", "only", "cannot", "not clear",
                   "局限", "仅", "假设", "不能", "前提"],
}


def score_sentence(text: str, field: str) -> float:
    low = text.lower()
    hits = sum(2.0 for kw in FIELD_KEYWORDS.get(field, []) if kw in low)
    if re.search(r"\d", text):
        hits += 0.5                     # numbers usually mean a concrete condition/result
    hits += min(1.0, len(text) / 300)   # prefer a full sentence over a fragment
    return hits


def build_card(model: dict, blocks: dict) -> dict:
    """Fill the paper card from the paper's own sections, with anchors and quotes.

    Candidates are scored against per-field keywords across *all* sections of the
    preferred kinds (not just the first), so a thin section cannot starve a field.
    A field is left as 未报告 when nothing scores, and one sentence is never used
    by two fields.
    """
    sections_by_kind: dict[str, list[dict]] = {}
    for sec in model["sections"]:
        sections_by_kind.setdefault(sec["kind"], []).append(sec)

    card = {}
    used_texts: set[str] = set()
    for field, kinds in FIELD_SOURCES.items():
        candidates = []
        used_sections = []
        for kind in kinds:
            for sec in sections_by_kind.get(kind, [])[:5]:
                before = len(candidates)
                for anchor in sec["blocks"]:
                    block = blocks.get(anchor)
                    if not usable(block):
                        continue
                    for sent in sentences(block["text"]):
                        if len(sent) < 45 or sent in used_texts:
                            continue
                        candidates.append({
                            "text": sent,
                            "page": block["page"],
                            "anchor": block["anchor"],
                            "score": score_sentence(sent, field),
                            "section": sec["heading"],
                        })
                if len(candidates) > before:
                    used_sections.append(sec["heading"])
            if candidates:
                break

        strict = field in ("研究数据", "方法条件", "主要发现", "局限与前提")
        if not candidates or (strict and max(c["score"] for c in candidates) < 2):
            card[field] = {
                "value": "未报告", "anchors": [], "quote": "",
                "from_sections": used_sections, "status": "not_reported",
                "note": "没有命中该字段的关键词，宁可不写也不臆测",
            }
            continue

        candidates.sort(key=lambda c: -c["score"])
        top = candidates[:2]
        for t in top:
            used_texts.add(t["text"])
        card[field] = {
            "value": " ".join(t["text"] for t in top)[:400],
            "anchors": [{"page": t["page"], "anchor": t["anchor"]} for t in top],
            "quote": top[0]["text"][:MAX_QUOTE],
            "from_sections": used_sections[:3],
            "status": "reported",
        }
    return card


def build_section_notes(model: dict, blocks: dict) -> list[dict]:
    notes = []
    for sec in model["sections"]:
        if sec["kind"] in ("reference", "front"):
            continue
        picked = first_sentences(blocks, sec["blocks"], 3)
        if not picked:
            notes.append({
                "heading": sec["heading"], "kind": sec["kind"], "page": sec["page"],
                "anchor": sec["anchor"], "points": [], "status": "empty",
                "note": "该章节没有可引用的正文（可能只有标题，或段落字间空格丢失）",
            })
            continue
        notes.append({
            "heading": sec["heading"], "kind": sec["kind"], "page": sec["page"],
            "anchor": sec["anchor"],
            "points": [{"text": p["text"][:MAX_QUOTE], "page": p["page"], "anchor": p["anchor"]}
                       for p in picked],
            "status": "ok",
        })
    return notes


def build_knowledge(model: dict, blocks: dict) -> list[dict]:
    items, seen = [], set()

    # 1) every number with a unit: the notes' quantitative spine
    for num in model["numbers"]:
        unit = num["unit"].strip()
        if not unit:
            continue
        if not usable(blocks.get(num["anchor"])):
            continue
        key = ("metric", num["value"], unit, num["page"])
        if key in seen:
            continue
        seen.add(key)
        items.append({
            "id": f"K{len(items) + 1:03d}",
            "type": "metric",
            "term": f"{num['value']} {unit}",
            "detail": num["context"].strip()[:MAX_QUOTE],
            "page": num["page"], "anchor": num["anchor"],
        })

    # 1b) numbered equations: structural knowledge in formula-heavy material
    for eq in model.get("equations", []):
        key = ("formula", eq["label"])
        if key in seen:
            continue
        seen.add(key)
        items.append({
            "id": f"K{len(items) + 1:03d}",
            "type": "formula",
            "term": f"公式 ({eq['label']})",
            "detail": eq["text"][:MAX_QUOTE],
            "page": eq["page"], "anchor": eq["anchor"],
        })

    # 2) figure/table labels as first-class knowledge items
    for lab in model["figures"] + model["tables"]:
        key = ("float", lab["label"])
        if key in seen:
            continue
        seen.add(key)
        items.append({
            "id": f"K{len(items) + 1:03d}",
            "type": "figure" if lab in model["figures"] else "table",
            "term": lab["label"],
            "detail": lab["caption"][:MAX_QUOTE],
            "page": lab["page"], "anchor": lab["anchor"],
        })

    # 3) recurring capitalised phrases that behave like named methods/components
    counts: dict[str, list[dict]] = {}
    for block in model["blocks"]:
        if not usable(block):
            continue
        for m in KEY_TERM_RE.finditer(block["text"]):
            term = m.group(1).strip()
            if len(term) < 5 or term.endswith(("The", "This", "These", "We", "Our")):
                continue
            counts.setdefault(term.lower(), []).append(block)
    for term_lower, blocks_ in sorted(counts.items(), key=lambda kv: -len(kv[1]))[:40]:
        if len(blocks_) < 2:
            continue
        display = blocks_[0]["text"][
            max(0, blocks_[0]["text"].lower().find(term_lower)):][: len(term_lower)]
        key = ("term", term_lower)
        if key in seen:
            continue
        seen.add(key)
        items.append({
            "id": f"K{len(items) + 1:03d}",
            "type": "term",
            "term": display or term_lower,
            "detail": f"在论文中出现 {len(blocks_)} 次",
            "page": blocks_[0]["page"], "anchor": blocks_[0]["anchor"],
        })
    return items


def build_evidence(model: dict) -> list[dict]:
    index = []
    for block in model["blocks"]:
        if not usable(block):
            index.append({"page": block["page"], "anchor": block["anchor"],
                          "usable": False,
                          "reason": "word spacing lost in PDF — not quotable"})
    return index


def render_markdown(notes: dict) -> str:
    m = notes["paper"]
    lines = [f"# {m['title']}", ""]
    if m.get("authors"):
        lines.append(f"*{m['authors']}*")
    lines.append(f"\n来源：{m['source']} · 共 {m['pages']} 页 · 解析后端 {m['backend']} · 锚点格式 `pNN-bNNN`")
    lines.append("")
    lines.append("## 论文卡片")
    lines.append("")
    lines.append("| 字段 | 内容 | 原文定位 |")
    lines.append("|---|---|---|")
    for field in CARD_FIELDS:
        cell = notes["card"].get(field, {})
        loc = "、".join(f"p.{a['page']} [{a['anchor']}]" for a in cell.get("anchors", [])) or "—"
        value = (cell.get("value") or "未报告").replace("|", "\\|")
        lines.append(f"| {field} | {value[:160]} | {loc} |")
    lines.append("")
    lines.append("## 章节笔记")
    for sec in notes["sections"]:
        lines.append("")
        lines.append(f"### {sec['heading']}  ·  p.{sec['page']}")
        if sec["status"] != "ok":
            lines.append(f"> {sec['note']}")
            continue
        for pt in sec["points"]:
            lines.append(f"- {pt['text']}  \n  `p.{pt['page']} [{pt['anchor']}]`")
    lines.append("")
    lines.append("## 知识点")
    lines.append("")
    lines.append("| id | 类型 | 条目 | 说明 | 定位 |")
    lines.append("|---|---|---|---|---|")
    for k in notes["knowledge"][:80]:
        detail = (k["detail"] or "").replace("|", "\\|")
        lines.append(f"| {k['id']} | {k['type']} | {k['term']} | {detail[:80]} | p.{k['page']} [{k['anchor']}] |")
    if notes["uncertainty"]:
        lines.append("")
        lines.append("## 不确定与未报告")
        for u in notes["uncertainty"]:
            lines.append(f"- {u}")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--out", default="notes.json")
    ap.add_argument("--md", default="notes.md")
    ap.add_argument("--card", default="card.csv")
    args = ap.parse_args()

    model = json.loads(Path(args.model).read_text(encoding="utf-8"))
    blocks = {b["anchor"]: b for b in model["blocks"]}

    card = build_card(model, blocks)
    sections = build_section_notes(model, blocks)

    # 讲义、习题、无标题材料：识别不到章节时不做空笔记，而是把正文作为一个
    # 明确标注的伪章节，让笔记至少能读、能回原文。
    if not any(s.get("points") for s in sections):
        prose = [b for b in model["blocks"] if b.get("role") == "prose"][:6]
        if prose:
            sections.insert(0, {
                "heading": "全文（未识别到章节标题）",
                "kind": "body",
                "page": prose[0]["page"],
                "anchor": prose[0]["anchor"],
                "points": [{"text": b["text"][:MAX_QUOTE], "page": b["page"],
                            "anchor": b["anchor"]} for b in prose],
                "status": "ok",
                "note": "该文档没有可识别的章节标题，按正文段落给出；章节结构需人工补",
            })
    knowledge = build_knowledge(model, blocks)
    unusable = build_evidence(model)

    if all(card[f]["status"] == "not_reported" for f in CARD_FIELDS):
        prose = [b for b in model["blocks"] if b.get("role") == "prose"][:40]
        best, best_score = None, 0.0
        for b in prose:
            for sent in sentences(b["text"]):
                sc = score_sentence(sent, "研究问题")
                if sc > best_score:
                    best, best_score = (sent, b), sc
        if best and best_score >= 2:
            card["研究问题"] = {
                "value": best[0][:400],
                "anchors": [{"page": best[1]["page"], "anchor": best[1]["anchor"]}],
                "quote": best[0][:MAX_QUOTE],
                "from_sections": ["全文（未识别到章节标题）"],
                "status": "reported",
            }

    uncertainty = []
    for field, cell in card.items():
        if cell["status"] == "not_reported":
            uncertainty.append(f"卡片字段「{field}」未找到可引用正文：{cell['note']}")
    missing = [s["heading"] for s in sections if s["status"] != "ok"]
    if missing:
        uncertainty.append(f"以下章节没有可引用正文，已如实留空：{'、'.join(missing[:6])}")
    if unusable:
        uncertainty.append(f"{len(unusable)} 个文本块因 PDF 字间空格丢失未被引用（仅保留锚点）")
    if model.get("warnings"):
        uncertainty.extend(model["warnings"])

    notes = {
        "paper": {
            "title": model["title"],
            "authors": model.get("authors", ""),
            "source": model["source"]["path"],
            "pages": model["source"]["pages"],
            "backend": model["source"]["backend"],
            "reading_order": model.get("reading_order"),
        },
        "anchor_format": "pNN-bNNN = 第 NN 页第 NNN 个文本块（按分栏阅读顺序编号）",
        "card": card,
        "sections": sections,
        "knowledge": knowledge,
        "uncertainty": uncertainty,
        "stats": {
            "sections_total": len(sections),
            "sections_with_notes": sum(1 for s in sections if s["status"] == "ok"),
            "knowledge_items": len(knowledge),
            "unusable_blocks": len(unusable),
        },
        "status": "partial" if uncertainty else "ok",
    }

    Path(args.out).write_text(json.dumps(notes, ensure_ascii=False, indent=1), encoding="utf-8")
    Path(args.md).write_text(render_markdown(notes), encoding="utf-8")

    with open(args.card, "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["title", "pages"] + CARD_FIELDS + ["sections_with_notes", "knowledge_items", "status"])
        row = [model["title"], model["source"]["pages"]]
        for field in CARD_FIELDS:
            cell = card[field]
            loc = ";".join(f"p.{a['page']}[{a['anchor']}]" for a in cell["anchors"])
            row.append(f"{cell['value']} ({loc})" if cell["anchors"] else "未报告")
        row += [notes["stats"]["sections_with_notes"], notes["stats"]["knowledge_items"], notes["status"]]
        writer.writerow(row)

    print(json.dumps({"out": args.out, "md": args.md, "card": args.card, **notes["stats"],
                      "status": notes["status"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
