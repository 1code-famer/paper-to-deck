#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parse a manuscript's citations and reference list, then reconcile them.

Outputs (all machine-readable, no guessing):

  refs.json      reference entries with the fields actually found, plus a
                 `missing` list per entry — absent fields stay absent
  cites.json     in-text citation sites: sentence, style (numeric / author-year),
                 label, page + block anchor, and the entry it resolves to
  issues.json    reconciliation findings: dangling citations, uncited entries,
                 duplicate entries, year mismatches, numbering gaps

    python scripts/cite_manage.py --model paper_model.json --out refs.json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ENTRY_NUM_RE = re.compile(r"^\s*\[(\d{1,3})\]")
ENTRY_AY_RE = re.compile(r"^\s*([A-Z][A-Za-z\-']+(?:,\s*[A-Z]\.)?(?:\s*(?:and|&)\s*[A-Z][A-Za-z\-']+)?)")
YEAR_RE = re.compile(r"\((?:19|20)\d{2}[a-z]?\)|(?:19|20)\d{2}[a-z]?")
DOI_RE = re.compile(r"\b(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)\b")
PAGES_RE = re.compile(r"\b(\d{1,4})\s*[–\-]\s*(\d{1,4})\b")

IN_TEXT_NUM = re.compile(r"\[(\d{1,3}(?:\s*[,\-–]\s*\d{1,3})*)\]")
IN_TEXT_AY = re.compile(r"\(([A-Z][A-Za-z\-']+(?:\s+et al\.)?(?:,|\s)(?:\s*(?:19|20)\d{2}[a-z]?))\)")
IN_TEXT_AY_LOOSE = re.compile(r"([A-Z][A-Za-z\-']+)(?:\s+et al\.)?,?\s+((?:19|20)\d{2})[a-z]?")


def norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (title or "").lower())


APASTART = re.compile(r"(?<=[.)])\s+(?=[A-Z][A-Za-z\-']+,\s+[A-Z]\.)")


def parse_entries(blocks: list[dict]) -> list[dict]:
    """Split the reference section into entries.

    Two conventions cover almost all papers: numbered lists (`[12] …`) and
    author-year lists (`Devlin, J., … (2019) …`).  Line breaks are not trusted —
    a single entry often spans several lines, and one line sometimes holds two
    entries — so the whole section is joined first and then cut on the numbering
    marker or on the ``Surname, X.`` start pattern.
    """
    text = re.sub(r"\s+", " ", " ".join(b["text"] for b in blocks)).strip()
    if not text:
        return []

    chunks: list[tuple[str, str, dict]] = []
    year_lead = sum(1 for b in blocks if re.match(r"^\s*(?:19|20)\d{2}\b", b["text"].strip()))
    if ENTRY_NUM_RE.search(text):
        # 顺序编码制：[12] … [13] …
        parts = re.split(r"(?=\[\d{1,3}\]\s)", text)
        for part in parts:
            m = ENTRY_NUM_RE.match(part)
            if not m:
                continue
            chunks.append((f"[{m.group(1)}]", part[m.end():].strip(), {"number": int(m.group(1))}))
    elif year_lead >= max(4, len(blocks) // 4):
        # 段落结构型（如 ACL）：作者占一个块，年份起另一个块 —— 按块边界切最稳
        for b in blocks:
            t = b["text"].strip()
            if not t:
                continue
            if re.match(r"^(?:19|20)\d{2}\b", t) and chunks:
                label, body, extra = chunks[-1]
                chunks[-1] = (label, (body + " " + t).strip(), extra)
            else:
                chunks.append(("", t, {}))
    elif re.search(r"(?:19|20)\d{2}\.\s", text):
        parts = re.split(r"(?<=(?:19|20)\d{2}\.)\s+(?=[A-Z])", text)
        for part in parts:
            part = part.strip()
            if len(part) >= 20:
                chunks.append(("", part, {}))
    else:
        parts = APASTART.split(text)
        for part in parts:
            part = part.strip()
            if len(part) < 20:
                continue
            chunks.append(("", part, {}))

    dedup_chunks: list[tuple[str, str, dict]] = []
    seen_numbers: dict[int, int] = {}
    for label, body, extra in chunks:
        num = extra.get("number")
        if num is not None and num in seen_numbers:
            idx = seen_numbers[num]
            l0, b0, e0 = dedup_chunks[idx]
            dedup_chunks[idx] = (l0, (b0 + " " + body).strip(), e0)
            continue
        if num is not None:
            seen_numbers[num] = len(dedup_chunks)
        dedup_chunks.append((label, body, extra))
    chunks = dedup_chunks

    entries = []
    for label, body, extra in chunks:
        body = re.sub(r"\s+", " ", body).strip()
        year_m = YEAR_RE.search(body)
        doi_m = DOI_RE.search(body)
        pages_m = PAGES_RE.search(body)
        title = ""
        quoted = re.findall(r"[“\"']([^”\"']{10,200})[”\"']", body)
        year_dot = re.search(r"(?:19|20)\d{2}\.\s+(.+?)(?:\.\s|$)", body)
        if year_dot and 10 <= len(year_dot.group(1)) <= 250:
            title = year_dot.group(1).strip()
        elif quoted:
            title = max(quoted, key=len)
        elif year_m:
            after = body[year_m.end():]
            after = re.sub(r"^[).:,;\s]+", "", after)
            title = re.split(r"(?<=\.)\s", after)[0][:160] if after else ""
        entries.append({
            "label": label,
            "number": extra.get("number"),
            "raw": body[:400],
            "doi": doi_m.group(1) if doi_m else None,
            "year": int(re.sub(r"\D", "", year_m.group(0))[:4]) if year_m else None,
            "pages": f"{pages_m.group(1)}-{pages_m.group(2)}" if pages_m else None,
            "title": title,
            "authors": (body[:year_m.start()].strip(" .,([")[:200] if year_m else body[:120]),
            "page": blocks[0]["page"] if blocks else None,
            "anchor": blocks[0]["anchor"] if blocks else None,
        })

    # 续行合并：ACL 风格里"作者. 年份. 题名."之后可能被再切一刀，
    # 若某条的作者段既无逗号也无 and，说明它其实是上一条的题名续行。
    merged: list[dict] = []
    for e in entries:
        authors = (e.get("authors") or "").strip()
        looks_like_authors = ("," in authors or " and " in authors.lower()) and len(authors) > 8
        if merged and not looks_like_authors:
            prev = merged[-1]
            prev["raw"] = (prev["raw"] + " " + e["raw"]).strip()[:600]
            prev["title"] = prev["title"] or e["title"]
            prev["doi"] = prev["doi"] or e["doi"]
            prev["pages"] = prev["pages"] or e["pages"]
            prev["year"] = prev["year"] or e["year"]
            continue
        merged.append(e)
    entries = merged

    for e in entries:
        e["missing"] = [f for f in ("authors", "year", "title", "doi", "pages") if not e.get(f)]

    # duplicate detection by DOI, then by normalised title
    by_doi, by_title = {}, {}
    for e in entries:
        if e["doi"]:
            key = e["doi"].lower()
            if key in by_doi:
                e["duplicate_of"] = by_doi[key]
            else:
                by_doi[key] = e["label"] or e["raw"][:24]
        tkey = norm_title(e["title"])[:80]
        if tkey and len(tkey) > 40:
            if tkey in by_title and "duplicate_of" not in e:
                e["duplicate_of"] = by_title[tkey]
            else:
                by_title[tkey] = e["label"] or e["raw"][:24]
    return entries


def extract_citations(blocks: list[dict], entries: list[dict]) -> list[dict]:
    by_number = {e["number"]: e for e in entries if e["number"]}
    # 有些稿件的文献表本身不带 [n]（按字母序），正文却用顺序编码：
    # 此时编号即"列表中的位置"，这是可复核的约定，而不是猜测。
    by_position = {i: e for i, e in enumerate(entries, start=1)}
    by_surname_year = {}
    for e in entries:
        surname = re.match(r"([A-Z][A-Za-z\-']+)", e["authors"] or "")
        if surname and e.get("year"):
            by_surname_year.setdefault((surname.group(1).lower(), e["year"]), e)

    sites = []
    for block in blocks:
        if block.get("role") not in ("prose", "caption"):
            continue
        for sent in re.split(r"(?<=[.!?])\s+", block["text"]):
            for m in IN_TEXT_NUM.finditer(sent):
                for piece in re.split(r"\s*[,–]\s*", m.group(1)):
                    if "-" in piece:
                        lo, _, hi = piece.partition("-")
                        try:
                            numbers = list(range(int(lo), int(hi) + 1))
                        except ValueError:
                            numbers = [int(lo)] if lo.isdigit() else []
                    else:
                        numbers = [int(piece)] if piece.isdigit() else []
                    for n in numbers:
                        entry = by_number.get(n) or by_position.get(n)
                        sites.append({
                            "sentence": sent[:200], "style": "numeric", "label": f"[{n}]",
                            "resolved": bool(entry),
                            "entry_label": entry["label"] if entry else None,
                            "page": block["page"], "anchor": block["anchor"],
                        })
            for m in IN_TEXT_AY_LOOSE.finditer(sent):
                surname, year = m.group(1), int(m.group(2))
                entry = by_surname_year.get((surname.lower(), year))
                if not entry:
                    entry = next((e for e in entries if surname.lower() in (e["authors"] or "").lower()
                                  and e.get("year") == year), None)
                if not entry:
                    entry = next((e for e in entries if surname.lower() in (e["authors"] or "").lower()
                                  and e.get("year") and abs(e["year"] - year) <= 1), None)
                sites.append({
                    "sentence": sent[:200], "style": "author-year",
                    "label": f"{surname}, {year}", "resolved": bool(entry),
                    "entry_label": (entry["label"] or entry["raw"][:24]) if entry else None,
                    "year_match": bool(entry) and entry.get("year") == year,
                    "page": block["page"], "anchor": block["anchor"],
                })
    # the same numeric label appearing twice in one sentence is one site
    dedup, seen = [], set()
    for s in sites:
        key = (s["label"], s["anchor"], s["sentence"][:60])
        if key in seen:
            continue
        seen.add(key)
        dedup.append(s)
    return dedup


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--out", default="refs.json")
    args = ap.parse_args()

    model = json.loads(Path(args.model).read_text(encoding="utf-8-sig"))
    ref_sections = [s for s in model["sections"] if s["kind"] == "reference"]
    if not ref_sections:
        payload = {"paper": model["title"], "entries": [], "citations": [], "issues": [],
                   "status": "no_reference_section"}
        Path("refs.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
        Path("cites.json").write_text(json.dumps({"citations": []}, ensure_ascii=False, indent=1),
                                      encoding="utf-8")
        Path("issues.json").write_text(json.dumps({"issues": []}, ensure_ascii=False, indent=1),
                                       encoding="utf-8")
        print(json.dumps({"status": "no_reference_section", "entries": 0, "citations": 0},
                         ensure_ascii=False, indent=2))
        return 0

    blocks_by_anchor = {b["anchor"]: b for b in model["blocks"]}
    ref_blocks = [blocks_by_anchor[a] for s in ref_sections for a in s["blocks"] if a in blocks_by_anchor]
    entries = parse_entries(ref_blocks)

    body_blocks = [b for b in model["blocks"] if b.get("role") in ("prose", "caption")]
    citations = extract_citations(body_blocks, entries)

    issues = []
    cited_labels = {c["entry_label"] for c in citations if c["resolved"]}
    for c in citations:
        if not c["resolved"]:
            issues.append({"type": "dangling_citation", "severity": "error",
                           "label": c["label"], "page": c["page"], "anchor": c["anchor"],
                           "detail": "正文引用了文献表里不存在的条目"})
        elif c["style"] == "author-year" and c.get("year_match") is False:
            issues.append({"type": "year_mismatch", "severity": "warn",
                           "label": c["label"], "anchor": c["anchor"],
                           "detail": "正文年份与文献条目年份不一致"})
    for e in entries:
        if e.get("duplicate_of"):
            issues.append({"type": "duplicate_entry", "severity": "warn",
                           "label": e["label"] or e["raw"][:24], "page": e["page"],
                           "detail": f"与 {e['duplicate_of']} 重复（DOI 或题名归一后相同）"})
        elif e["label"] and e["label"] not in cited_labels and e["number"]:
            issues.append({"type": "uncited_entry", "severity": "warn",
                           "label": e["label"], "page": e["page"],
                           "detail": "文献表有条目但正文未引用"})
        if e["missing"]:
            issues.append({"type": "missing_fields", "severity": "info",
                           "label": e["label"] or e["raw"][:24], "page": e["page"],
                           "detail": "缺字段：" + "、".join(e["missing"])})
    numbers = sorted(e["number"] for e in entries if e["number"])
    if numbers:
        gaps = [n for n in range(1, max(numbers) + 1) if n not in numbers]
        if gaps:
            issues.append({"type": "numbering_gap", "severity": "error",
                           "detail": f"编号不连续，缺 {gaps[:10]}"})

    payload = {
        "paper": model["title"], "source": model["source"]["path"],
        "style": "numeric" if any(c["style"] == "numeric" for c in citations) else
                 ("author-year" if citations else "none"),
        "entries": entries, "citations": citations, "issues": issues,
        "counts": {"entries": len(entries), "citations": len(citations),
                   "resolved": sum(1 for c in citations if c["resolved"]),
                   "issues": len(issues),
                   "by_type": {t: sum(1 for i in issues if i["type"] == t)
                               for t in sorted({i["type"] for i in issues})}},
        "status": "ok" if entries else "no_entries",
    }
    Path(args.out).write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    Path("cites.json").write_text(json.dumps({"citations": citations}, ensure_ascii=False, indent=1),
                                  encoding="utf-8")
    Path("issues.json").write_text(json.dumps({"issues": issues}, ensure_ascii=False, indent=1),
                                   encoding="utf-8")
    print(json.dumps(payload["counts"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
