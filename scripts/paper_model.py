#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract a structural model of a research paper from a PDF.

Produces `paper_model.json`: page-ordered blocks with stable anchors
(`p07-b012`), section hierarchy, figure/table captions, numbered equations and
every numeric mention with its unit — the raw material a deck plan is built from
and the authority every slide is checked against.

Backends are tried in order: PyMuPDF (fitz) → pdfplumber → pypdf.  Only PyMuPDF
and pdfplumber preserve layout, which the column-order step needs; with pypdf the
model is still produced but `reading_order` is flagged as unreliable.

    python scripts/paper_model.py --pdf paper.pdf --out paper_model.json
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

CAPTION_RE = re.compile(
    r"^\s*(?P<label>(?:Figure|Fig\.?|FIGURE|Table|TABLE|图|表)\s*(?P<num>\d+[a-zA-Z]?))"
    r"\s*[.:：]?\s*(?P<caption>.*)", re.S)
SECTION_RE = re.compile(r"^\s*(?P<num>\d+(?:\.\d+)*)\.?\s+(?P<title>[A-Z\u4e00-\u9fff][^\n]{1,80})$")
EQNO_RE = re.compile(r"\((\d{1,3}[a-z]?)\)\s*$")
NUMBER_RE = re.compile(
    r"(?<![\w.])"
    r"(?P<value>[-+]?\d+(?:,\d{3})*(?:\.\d+)?)"
    r"\s*(?P<unit>%|‰|×|x(?=\s*10)|\b(?:ms|μs|us|ns|s|min|h|hr|days?|"
    r"KB|MB|GB|TB|k|M|K|B|"
    r"°C|K|eV|keV|MeV|"
    r"nm|μm|µm|um|mm|cm|km|m|"
    r"kg|mg|μg|µg|ug|g|"
    r"mL|μL|µL|uL|L|"
    r"mM|μM|µM|uM|nM|mol/L|mol|"
    r"Hz|kHz|MHz|GHz|"
    r"dB|W|kW|mW|V|mA|A|Ω|ohm|"
    r"B|BLEU|ROUGE|F1|AUC|acc|EM|MMLU|GSM8K)\b)?")

HEADING_KEYWORDS = {
    "abstract": ["abstract", "摘要"],
    "intro": ["introduction", "background", "引言", "introduction and background"],
    "related": ["related work", "related works", "preliminaries", "相关工作"],
    "method": ["method", "methods", "methodology", "approach", "model", "architecture",
               "proposed", "framework", "方法", "模型", "experimental setup"],
    "result": ["result", "results", "experiment", "experiments", "evaluation", "analysis",
               "结果", "实验", "评估"],
    "discussion": ["discussion", "limitation", "limitations", "讨论", "局限"],
    "conclusion": ["conclusion", "conclusions", "结论", "future work"],
    "reference": ["references", "bibliography", "参考文献"],
}


# --------------------------------------------------------------------------- #
def warn(warnings: list[str], msg: str) -> None:
    warnings.append(msg)
    print(f"[warn] {msg}", file=sys.stderr)


# --------------------------------------------------------------------------- #
# backends
# --------------------------------------------------------------------------- #
def load_fitz(path: Path):
    try:
        import pymupdf as fitz  # type: ignore
    except ImportError:                       # PyMuPDF < 1.24 ships as `fitz` only
        import fitz  # type: ignore
    doc = fitz.open(str(path))
    pages = []
    for pno in range(doc.page_count):
        page = doc[pno]
        dict_ = page.get_text("dict")
        blocks = []
        for b in dict_.get("blocks", []):
            if b.get("type") != 0:            # image blocks carry no text
                continue
            text_parts, sizes, bold = [], [], False
            for line in b.get("lines", []):
                for span in line.get("spans", []):
                    if span.get("text", "").strip():
                        text_parts.append(span["text"])
                        sizes.append(round(span.get("size", 0), 1))
                        bold = bold or bool(span.get("flags", 0) & 2 ** 4)
                text_parts.append("\n")
            text = "".join(text_parts).strip()
            if not text:
                continue
            blocks.append({
                "bbox": [round(v, 1) for v in b["bbox"]],
                "text": text,
                "size": max(sizes) if sizes else 0.0,
                "bold": bold,
            })
        pages.append({"width": page.rect.width, "height": page.rect.height, "blocks": blocks})
    return "pymupdf", pages


def load_pdfplumber(path: Path):
    import pdfplumber  # type: ignore
    pages = []
    with pdfplumber.open(str(path)) as pdf:
        for page in pdf.pages:
            blocks = []
            for line in page.extract_text_lines(return_chars=False) or []:
                text = (line.get("text") or "").strip()
                if not text:
                    continue
                blocks.append({
                    "bbox": [round(line["x0"], 1), round(line["top"], 1),
                             round(line["x1"], 1), round(line["bottom"], 1)],
                    "text": text,
                    "size": round(line.get("height") or 0, 1),
                    "bold": False,
                })
            pages.append({"width": page.width, "height": page.height, "blocks": blocks})
    return "pdfplumber", pages


def load_pypdf(path: Path):
    import pypdf  # type: ignore
    reader = pypdf.PdfReader(str(path))
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        blocks = [{"bbox": [0, 0, 0, 0], "text": ln.strip(), "size": 0.0, "bold": False}
                  for ln in text.splitlines() if ln.strip()]
        pages.append({"width": 612, "height": 792, "blocks": blocks})
    return "pypdf", pages


def load(path: Path, warnings: list[str]):
    for name, loader in (("pymupdf", load_fitz), ("pdfplumber", load_pdfplumber),
                         ("pypdf", load_pypdf)):
        try:
            backend, pages = loader(path)
            return backend, pages
        except ImportError:
            warn(warnings, f"backend {name} not installed")
        except Exception as exc:                     # encrypted / corrupt pdf
            warn(warnings, f"backend {name} failed: {exc}")
    raise SystemExit("no usable PDF backend (need pymupdf, pdfplumber or pypdf)")


# --------------------------------------------------------------------------- #
# reading order
# --------------------------------------------------------------------------- #
def order_page(page: dict) -> list[dict]:
    """Order blocks column-wise, letting full-width blocks split the page into bands."""
    blocks = page["blocks"]
    if not blocks or not any(b["bbox"][2] for b in blocks):
        return blocks                                     # no geometry available
    page_width = page["width"]
    mid = page_width / 2.0
    body = [b for b in blocks if (b["bbox"][2] - b["bbox"][0]) > 0]
    if not body:
        return blocks
    text_width = statistics.median([b["bbox"][2] - b["bbox"][0] for b in body])
    full_threshold = max(page_width * 0.55, text_width * 1.25)

    ordered: list[dict] = []
    band: list[dict] = []

    def column_of(b: dict) -> int:
        """0 for the left column and for full-width blocks, 1 for the right column.

        A block spanning most of the page is not in either column: sorting it with
        the left column keeps its vertical position instead of pushing it behind
        everything else (which is what centre-point comparison does).
        """
        width = b["bbox"][2] - b["bbox"][0]
        if width >= page_width * 0.6:
            return 0
        return 0 if (b["bbox"][0] + b["bbox"][2]) / 2 < mid else 1

    def flush() -> None:
        if not band:
            return
        band.sort(key=lambda b: (column_of(b), b["bbox"][1], b["bbox"][0]))
        ordered.extend(band)
        band.clear()

    for b in sorted(blocks, key=lambda x: (x["bbox"][1], x["bbox"][0])):
        is_full = (b["bbox"][2] - b["bbox"][0]) >= full_threshold
        if is_full:
            flush()
            ordered.append(b)
        else:
            band.append(b)
    flush()
    return ordered


# --------------------------------------------------------------------------- #
def classify_heading(text: str, size: float, body_size: float) -> str | None:
    """Return a coarse section kind for a heading candidate, else None."""
    stripped = text.strip()
    if len(stripped) > 110 or stripped.endswith("."):
        return None
    m = SECTION_RE.match(stripped)
    looks_numbered = bool(m)
    bigger = body_size > 0 and size >= body_size * 1.12
    if not (looks_numbered or bigger):
        return None
    low = re.sub(r"^[\d.\s]+", "", stripped).lower()
    for kind, keys in HEADING_KEYWORDS.items():
        if any(low.startswith(k) or low == k for k in keys):
            return kind
    if looks_numbered:
        return "other"
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--out", default="paper_model.json")
    ap.add_argument("--max-pages", type=int, default=0)
    args = ap.parse_args()

    pdf = Path(args.pdf)
    warnings: list[str] = []
    if not pdf.exists():
        raise SystemExit(f"pdf not found: {pdf}")

    backend, pages = load(pdf, warnings)
    if args.max_pages:
        pages = pages[: args.max_pages]

    blocks_all: list[dict] = []
    for pno, page in enumerate(pages, start=1):
        for bi, b in enumerate(order_page(page), start=1):
            text = b["text"]
            # Some PDFs store words with the spaces dropped ("Here,theencodermapsan").
            # Flagging is deliberate: the fix would be guessing word boundaries, and a
            # guessed sentence is worse on a slide than a missing one.
            space_ratio = text.count(" ") / max(1, len(text))
            run_on = re.search(r"[A-Za-z]{24,}", text) is not None
            blocks_all.append({
                "anchor": f"p{pno:02d}-b{bi:03d}",
                "page": pno,
                "text": text,
                "size": b["size"],
                "bold": b["bold"],
                "bbox": b["bbox"],
                "spacing": "collapsed" if (len(text) > 60 and (space_ratio < 0.09 or run_on))
                           else "ok",
            })

    sizes = [b["size"] for b in blocks_all if b["size"] > 0]
    body_size = statistics.median(sizes) if sizes else 0.0
    if backend == "pypdf":
        warn(warnings, "pypdf gives no layout: reading_order unreliable, columns not resolved")

    # title / authors: largest *textual* type near the top of page 1
    first_page = [b for b in blocks_all if b["page"] == 1]
    NOISE = re.compile(r"^(arXiv:|Provided proper attribution|Permission to make digital|"
                       r"Proceedings of|Published as a conference|Under review)", re.I)

    def title_like(b: dict) -> bool:
        text = b["text"].strip()
        if not (6 <= len(text) <= 250) or NOISE.match(text):
            return False
        letters = sum(ch.isalpha() for ch in text)
        cjk = sum("\u4e00" <= ch <= "\u9fff" for ch in text)
        words = len(text.split())
        # a displayed equation is not a title: too few letters, no words, or lots of operators
        if letters / max(1, len(text)) < 0.55 and cjk < 6:
            return False
        if words < 2 and cjk < 4:
            return False
        if text.count("=") + text.count("\\") + text.count("∫") > 1:
            return False
        height = b["bbox"][3] - b["bbox"][1] if b["bbox"][3] else 0
        return not (height and b["bbox"][1] > 0.45 * 792)      # keep it in the top band

    candidates = [b for b in first_page if title_like(b)]
    title_block = max(candidates, key=lambda b: b["size"]) if candidates else None
    title = (re.sub(r"\s+", " ", title_block["text"]) if title_block else "")[:300]
    if not title:
        title = "（未能识别标题）"
        warn(warnings, "no title-like block on page 1; used a placeholder")
    authors = ""
    if title_block:
        idx = blocks_all.index(title_block)
        picked = []
        for nb in blocks_all[idx + 1: idx + 6]:
            if nb["page"] != 1:
                break
            low = nb["text"].lower()
            if low.startswith("abstract") or low.startswith("摘要"):
                break
            if len(nb["text"]) > 400:
                break
            if NOISE.match(nb["text"].strip()):
                continue
            picked.append(nb["text"].replace("\n", " "))
            if len(picked) >= 2:
                break
        authors = " · ".join(p.strip() for p in picked)[:300]

    # sections
    sections: list[dict] = []
    current = {"kind": "front", "heading": "Front matter", "level": 1, "page": 1,
               "blocks": [], "anchor": blocks_all[0]["anchor"] if blocks_all else None}
    for b in blocks_all:
        kind = classify_heading(b["text"], b["size"], body_size)
        if kind:
            if current["blocks"] or current["kind"] != "front":
                sections.append(current)
            level = len(SECTION_RE.match(b["text"]).group("num").split(".")) \
                if SECTION_RE.match(b["text"]) else 1
            heading = re.sub(r"\s+", " ", b["text"]).strip()[:120]
            current = {"kind": kind, "heading": heading, "level": level,
                       "page": b["page"], "anchor": b["anchor"], "blocks": []}
        else:
            current["blocks"].append(b["anchor"])
    sections.append(current)

    # numbered subsections often classify as "other": let them inherit the parent kind
    last_kind, last_level = "front", 1
    for s in sections:
        if s["kind"] == "other":
            if s["level"] > last_level:
                s["kind"] = last_kind
        else:
            last_kind, last_level = s["kind"], s["level"]

    # captions, equations, numbers
    figures, tables, equations, numbers = [], [], [], []
    for b in blocks_all:
        m = CAPTION_RE.match(b["text"])
        if m:
            label = re.sub(r"\s+", " ", m.group("label"))
            entry = {"label": label, "num": m.group("num"),
                     "caption": m.group("caption").replace("\n", " ").strip()[:500],
                     "page": b["page"], "anchor": b["anchor"], "bbox": b["bbox"]}
            (tables if "tab" in label.lower() or label.startswith("表") else figures).append(entry)
        if EQNO_RE.search(b["text"]) and len(b["text"]) < 200:
            equations.append({"label": EQNO_RE.search(b["text"]).group(1),
                              "text": b["text"].replace("\n", " ")[:200],
                              "page": b["page"], "anchor": b["anchor"]})
        for nm in NUMBER_RE.finditer(b["text"]):
            value = nm.group("value")
            unit = (nm.group("unit") or "").strip()
            if not unit and "," not in value and len(value) <= 2:
                continue                              # bare small integers are noise
            numbers.append({"value": value, "unit": unit,
                            "context": b["text"][max(0, nm.start() - 40): nm.end() + 40]
                                       .replace("\n", " "),
                            "page": b["page"], "anchor": b["anchor"]})

    # abstract
    abstract = ""
    for s in sections:
        if s["kind"] == "abstract":
            texts = [b["text"] for b in blocks_all if b["anchor"] in s["blocks"]]
            abstract = " ".join(texts)[:2000]
            break
    if not abstract:
        intro = [b for b in blocks_all if b["page"] == 1]
        abstract = " ".join(b["text"] for b in intro[2:6])[:1200]
        warn(warnings, "no labelled abstract section; used first-page lead text")

    model = {
        "source": {"path": str(pdf), "backend": backend, "pages": len(pages),
                   "bytes": pdf.stat().st_size},
        "title": title,
        "authors": authors.replace("\n", " "),
        "abstract": abstract,
        "body_font_size": body_size,
        "sections": sections,
        "section_blocks": {s["kind"] + ":" + str(i): s["blocks"] for i, s in enumerate(sections)},
        "blocks": blocks_all,
        "figures": figures,
        "tables": tables,
        "equations": equations,
        "numbers": numbers[:2000],
        "warnings": warnings,
        "reading_order": "column_aware" if backend == "pymupdf" else "linear",
    }

    out = Path(args.out)
    out.write_text(json.dumps(model, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({
        "out": str(out), "backend": backend, "pages": len(pages),
        "blocks": len(blocks_all), "sections": len(sections),
        "figures": len(figures), "tables": len(tables),
        "equations": len(equations), "numbers": len(numbers),
        "title": title[:80], "warnings": warnings,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
