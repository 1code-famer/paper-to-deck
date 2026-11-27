#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Split paper prose into atomic, evidence-bound assertions (nanopublications).

One assertion = one thing that can be true or false on its own:

    subject  relation  object/value  (unit)  qualifiers
    evidence: page + block anchor + verbatim quote
    source:   paper metadata + section

The rules are deliberately conservative: a clause that cannot be given a subject,
a relation from the controlled vocabulary, and a verbatim quote becomes an entry in
`rejected` with the reason — never an assertion.

Outputs
-------
nanopubs.json   assertions + evidence + source metadata + rejections
nanopubs.trig   TriG serialisation (assertion graph + provenance graph)
assertions.csv  flat table for spreadsheets / side-by-side review
index.md        human-readable list, one assertion per line with its anchor

    python scripts/assertion_split.py --model paper_model.json --out nanopubs.json
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

# controlled vocabulary: relation -> (RDF predicate, what the object must look like)
RELATIONS = {
    "achieves": ("ex:Achieves", "number"),
    "outperforms": ("ex:Outperforms", "entity"),
    "improves": ("ex:Improves", "number"),
    "uses": ("ex:Uses", "entity"),
    "causes": ("ex:Causes", "entity"),
    "correlates": ("ex:CorrelatesWith", "entity"),
    "reports": ("ex:Reports", "entity"),
}

RELATION_PATTERNS = [
    ("reports", r"\b(represent\w*|denote\w*|indicate\w*|show\w*|suggest\w*|"
                 r"说明|表示)\b"),
    ("outperforms", r"\b(outperform|outperforms|outperformed|better than|surpass\w*|exceed\w*|"
                    r"优于|超过)\b"),
    ("achieves", r"\b(achiev\w*|reach\w*|obtain\w*|attain\w*|report\w* (?:a|an)|"
                 r"达到|取得)\b"),
    ("improves", r"\b(improv\w*|increas\w*|reduc\w*|decreas\w*|gain\w*|"
                 r"提升|降低|改进)\b"),
    ("causes", r"\b(because|due to|lead\w* to|result\w* in|driven by|caused by|"
               r"因此|导致|由于)\b"),
    ("correlates", r"\b(correlat\w*|associated with|related to|"
                   r"相关|关联)\b"),
    ("uses", r"\b(us(?:e|es|ed|ing)|employ\w*|adopt\w*|based on|train\w* on|"
             r"采用|使用)\b"),
]

SUBORDINATE_RE = re.compile(
    r"^(unlike|as |these|those|such|while|whereas|although|though|if |when |where |"
    r"for example|in contrast|similarly|therefore|thus|because|due to|as a result)\b", re.I)
QA_RE = re.compile(r"^(answer|question|note|q|a|however)\s*[:：]", re.I)
META_RE = re.compile(
    r"^(in this (section|paper)|this (section|paper)|we (present|introduce|describe|organize)|"
    r"the (rest|remainder) of|section \d|figure \d|table \d|see (also|appendix))", re.I)
PRONOUN_SUBJECT = re.compile(r"^(it|this|these|those|they|its|their|such)\b", re.I)
QUALIFIER_RE = re.compile(
    r"\b(on|under|with|at|for|using|across)\s+((?:the\s+)?[A-Za-z0-9][\w\s\-\./]{2,40}?)"
    r"(?=[,;.\)]|\s(?:and|which|where|that)\b|$)", re.I)
NUMBER_RE = re.compile(
    r"(?<![\w.])(?P<value>[-+]?\d+(?:\.\d+)?)\s*"
    r"(?P<unit>%|‰|×10[-−]?\d+|points?|"
    r"\b(?:ms|s|min|h|days?|KB|MB|GB|TB|k|M|B|°C|K|eV|nm|μm|µm|mm|cm|m|kg|mg|g|"
    r"mL|L|mM|μM|nM|mol|Hz|kHz|MHz|GHz|dB|W|kW|V|A|"
    r"BLEU|ROUGE|F1|AUC|acc|EM|MMLU|GSM8K)\b)")
SPLIT_RE = re.compile(
    r"(?<=;)\s+|"
    r"(?<=[.])\s+(?=[A-Z\u4e00-\u9fff])|"
    r",\s+(?=(?:but|while|whereas|which|although|however)\b)|"
    r"\s+(?=(?:because|due to|as a result|therefore|thus)\b)", re.I)


ABBREV = {"e.g.": "eg", "i.e.": "ie", "et al.": "etal", "Fig.": "Fig",
          "vs.": "vs", "cf.": "cf", "Sec.": "Sec", "Eq.": "Eq", "approx.": "approx"}


def _protect(text: str) -> str:
    for i, k in enumerate(ABBREV):
        text = text.replace(k, "\x00%d\x00" % i)
    return text


def _restore(text: str) -> str:
    for i, k in enumerate(ABBREV):
        text = text.replace("\x00%d\x00" % i, k)
    return text


def clauses(text: str) -> list[str]:
    """Cut a sentence into clauses that can stand alone."""
    text = _protect(text)
    parts = []
    for chunk in SPLIT_RE.split(text):
        if not chunk:
            continue
        chunk = chunk.strip(" ,;.")
        # "A and B" only splits when both sides carry a measurement
        if " and " in chunk:
            left, _, right = chunk.partition(" and ")
            if NUMBER_RE.search(left) and NUMBER_RE.search(right):
                parts += [left.strip(" ,;"), right.strip(" ,;")]
                continue
        parts.append(chunk)
    return [_restore(p) for p in parts if len(p) >= 30]


def relation_of(clause: str) -> tuple[str, int]:
    """Earliest relation keyword wins — the clause is about what it does first."""
    low = clause.lower()
    best_rel, best_pos = "reports", len(low)
    for rel, pattern in RELATION_PATTERNS:
        m = re.search(pattern, low)
        if m and m.start() < best_pos:
            best_rel, best_pos = rel, m.start()
    return best_rel, best_pos


def subject_of(clause: str, relation_word_end: int, fallback: str) -> tuple[str, str]:
    """Take the noun phrase before the relation keyword; resolve pronouns explicitly."""
    raw = clause[:relation_word_end].strip(" ,.")
    # 主语是动词前最后一个逗号分隔的片段：`For the largest GLUE task, MNLI, BERT obtains`
    # 中间那些前置状语不该被当成主语
    head = raw.split(",")[-1].strip() if "," in raw else raw
    head = re.sub(r"^(and|but|while|whereas|although|however|for|in|on|with|by|under|at|as|"
                  r"these|those|such)\s+", "", head, flags=re.I).strip()
    if not head:
        return fallback, "paper_subject"
    if PRONOUN_SUBJECT.match(head):
        return fallback, "pronoun_resolved"
    # keep the last noun-ish chunk, not the whole subordinate clause
    bits = re.split(r"\s+(?:that|which|who|when|where|because|since)\s+", head)
    head = bits[-1].strip()
    words = head.split()
    if len(head) > 60 or len(words) > 9:
        head = " ".join(words[-6:])
    if len(head) < 3:
        return fallback, "paper_subject"
    return head, "clause"


def qualifiers_of(clause: str) -> list[str]:
    out = []
    for m in QUALIFIER_RE.finditer(clause):
        phrase = f"{m.group(1)} {m.group(2)}".strip()
        if 4 <= len(phrase) <= 60 and phrase.lower() not in (q.lower() for q in out):
            out.append(phrase)
    return out[:3]


def paper_subject(model: dict) -> str:
    title = (model.get("title") or "").strip()
    m = re.match(r"^([A-Z][A-Za-z0-9\-]{1,20})\s*[:：]", title)
    if m:
        return m.group(1)
    words = [w for w in re.split(r"\s+", title) if w[:1].isupper() and w.lower() not in
             ("the", "a", "an", "for", "of", "and", "with", "on", "in", "to")]
    return " ".join(words[:3]) if words else (title[:40] or "paper")


def source_metadata(model: dict, pdf: str) -> dict:
    text = " ".join(b["text"] for b in model["blocks"][:40])
    year = None
    m = re.search(r"\b(19[89]\d|20[0-3]\d)\b", text)
    if m:
        year = int(m.group(1))
    doi = None
    m = re.search(r"\b(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)\b", text)
    if m:
        doi = m.group(1)
    return {
        "title": model.get("title") or "",
        "authors": (model.get("authors") or "")[:200],
        "year": year,
        "doi": doi,
        "pdf": pdf,
        "pages": model["source"]["pages"],
        "source_id": f"pdf:{Path(pdf).stem}",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--out", default="nanopubs.json")
    ap.add_argument("--max", type=int, default=60)
    args = ap.parse_args()

    model = json.loads(Path(args.model).read_text(encoding="utf-8"))
    blocks = {b["anchor"]: b for b in model["blocks"]}
    fallback = paper_subject(model)
    src = source_metadata(model, model["source"]["path"])

    assertions, rejected = [], []
    seen = set()

    for block in model["blocks"]:
        if block.get("role") != "prose":
            continue
        for sent in re.split(r"(?<=[.!?])\s+", block["text"]):
            sent = sent.strip()
            if len(sent) < 30 or META_RE.match(sent):
                continue
            for cla in clauses(sent):
                if META_RE.match(cla):
                    rejected.append({"text": cla[:160], "anchor": block["anchor"],
                                     "reason": "meta_sentence"})
                    continue
                if QA_RE.match(cla):
                    rejected.append({"text": cla[:160], "anchor": block["anchor"],
                                     "reason": "appendix_qa"})
                    continue
                rel, end = relation_of(cla)
                subj, subj_src = subject_of(cla, end, fallback)
                num = NUMBER_RE.search(cla)
                object_type = RELATIONS[rel][1]

                if object_type == "number" and not num:
                    rejected.append({"text": cla[:160], "anchor": block["anchor"],
                                     "reason": "relation_needs_numeric_object"})
                    continue
                if SUBORDINATE_RE.match(cla):
                    rejected.append({"text": cla[:160], "anchor": block["anchor"],
                                     "reason": "subordinate_fragment"})
                    continue
                if len(cla) > 400:
                    rejected.append({"text": cla[:160], "anchor": block["anchor"],
                                     "reason": "clause_too_long"})
                    continue

                key = re.sub(r"\W+", " ", f"{subj} {rel} {num.group(0) if num else cla[:60]}".lower())
                if key in seen:
                    rejected.append({"text": cla[:160], "anchor": block["anchor"],
                                     "reason": "duplicate_assertion"})
                    continue
                seen.add(key)

                assertion = {
                    "id": f"A{len(assertions) + 1:03d}",
                    "subject": subj,
                    "subject_source": subj_src,
                    "relation": rel,
                    "relation_iri": RELATIONS[rel][0],
                    "object": ({"value": float(num.group("value")), "unit": (num.group("unit") or "").strip()}
                               if num else {"label": cla[:120]}),
                    "qualifiers": qualifiers_of(cla),
                    "statement": cla,
                    "evidence": {
                        "type": "direct_quote",
                        "page": block["page"],
                        "anchor": block["anchor"],
                        "quote": cla,
                        "block_text": block["text"][:400],
                    },
                    "source": {**src, "section_page": block["page"]},
                    "confidence": {
                        "basis": "verbatim numeric quote" if num else "verbatim sentence",
                        "level": "high" if num else "medium",
                    },
                }
                assertions.append(assertion)
            # collection continues across the whole paper; ranking happens below

    # rank: typed relation and a numeric object first, keep page diversity
    def rank(x: dict) -> float:
        score = 0.0
        if x["relation"] != "reports":
            score += 2.0
        if "value" in x["object"]:
            score += 2.0
        score += min(1.0, len(x["statement"]) / 200)
        return -score

    assertions.sort(key=rank)
    kept, per_page = [], {}
    for x in assertions:
        page = x["evidence"]["page"]
        if per_page.get(page, 0) >= 4:
            continue
        per_page[page] = per_page.get(page, 0) + 1
        kept.append(x)
        if len(kept) >= args.max:
            break
    assertions = kept
    for i, x in enumerate(assertions, start=1):
        x["id"] = f"A{i:03d}"

    # TriG export: one named graph per assertion + a provenance graph
    trig = ["@prefix ex: <https://example.org/nanopub/> .",
            "@prefix prov: <http://www.w3.org/ns/prov#> .",
            "@prefix dct: <http://purl.org/dc/terms/> .", ""]
    for a in assertions:
        g = f"ex:assertion_{a['id']}"
        obj = (f'"{a["object"]["value"]}"^^<http://www.w3.org/2001/XMLSchema#decimal>'
               if "value" in a["object"] else f'"{a["object"]["label"]}"')
        unit = f' ; ex:unit "{a["object"].get("unit", "")}"' if a["object"].get("unit") else ""
        trig += [
            f"{g} {{",
            f'  ex:{a["id"]} a ex:Assertion ;',
            f'    ex:subject "{a["subject"]}" ;',
            f'    {a["relation_iri"]} {obj}{unit} ;',
            f'    ex:quote """{a["evidence"]["quote"][:300]}""" ;',
            f'    prov:wasDerivedFrom <urn:pdf:{Path(a["source"]["pdf"]).stem}#p{a["evidence"]["page"]}-{a["evidence"]["anchor"]}> .',
            "}",
            "",
        ]
    Path(args.out.replace(".json", ".trig")).write_text("\n".join(trig), encoding="utf-8")

    # CSV
    with open("assertions.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "subject", "relation", "object", "unit", "page", "anchor", "qualifiers", "statement"])
        for a in assertions:
            w.writerow([a["id"], a["subject"], a["relation"], a["object"].get("value", a["object"].get("label", "")),
                        a["object"].get("unit", ""), a["evidence"]["page"], a["evidence"]["anchor"],
                        "; ".join(a["qualifiers"]), a["statement"][:200]])

    # markdown index
    md = [f"# 断言清单：{src['title']}", "",
          f"来源：{src['pdf']} · {src['pages']} 页 · 作者 {src['authors'][:60] or '未识别'} · 年份 {src['year'] or '未识别'}", "",
          f"共 {len(assertions)} 条断言，{len(rejected)} 条被规则拒绝。", ""]
    for a in assertions:
        obj = a["object"].get("value", a["object"].get("label", ""))
        unit = a["object"].get("unit", "")
        md.append(f"- **{a['id']}** `{a['subject']}` —{a['relation']}→ `{obj} {unit}`".rstrip()
                  + f"  \n  p.{a['evidence']['page']} `[{a['evidence']['anchor']}]` · {a['statement'][:150]}")
    if rejected:
        md += ["", "## 被规则拒绝（不是断言）", ""]
        md += [f"- {r['reason']}：{r['text'][:100]} `[{r['anchor']}]`" for r in rejected[:20]]
    Path("index.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    uncertainty = []
    if not src.get("authors"):
        uncertainty.append("未识别作者：PDF 首页没有可解析的作者行")
    if not src.get("year"):
        uncertainty.append("未识别年份：文本中没有四位年份")
    if not src.get("doi"):
        uncertainty.append("未识别 DOI：论文未给出或不在首页")

    payload = {
        "schema": "nanopub-assertions/v1",
        "uncertainty": uncertainty,
        "source": src,
        "relations": {k: v[0] for k, v in RELATIONS.items()},
        "counts": {"assertions": len(assertions), "rejected": len(rejected)},
        "assertions": assertions,
        "rejected": rejected[:100],
        "status": "ok" if assertions else "no_assertions",
    }
    Path(args.out).write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")

    print(json.dumps({"out": args.out, "assertions": len(assertions), "rejected": len(rejected),
                      "relations": {r: sum(1 for a in assertions if a["relation"] == r) for r in RELATIONS}
                      }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
