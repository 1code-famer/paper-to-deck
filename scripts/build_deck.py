#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render `deck_plan.json` into an editable .pptx with speaker notes and evidence.

Every text frame is a real, editable shape (or a template placeholder when a
template is supplied); nothing is flattened to an image.  Each slide carries an
evidence line naming the paper page, the figure/table label and the block anchor,
so a reviewer can jump back into the paper.

    python scripts/build_deck.py --plan deck_plan.json --out deck.pptx \
        --spec templates/layout_spec.json [--template organizer.pptx] [--pdf paper.pdf]

Writes `build_report.json` next to the deck: capacity decisions, dropped text,
figure crops taken, and placeholder/layout choices.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

FIG_DIR = "figures"


def estimate_lines(text: str, chars_per_line: int) -> int:
    return max(1, math.ceil(len(text) / max(1, chars_per_line)))


def set_font(run, size: float, bold: bool, color: RGBColor, font: str) -> None:
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}ea")
    if ea is None:
        ea = rpr.makeelement("{http://schemas.openxmlformats.org/drawingml/2006/main}ea", {})
        rpr.append(ea)
    ea.set("typeface", font)


def add_box(slide, left, top, width, height):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    return box, tf


def crop_figure(pdf_path: str, page_no: int, caption_bbox, out_png: Path, dpi: int = 200):
    """Crop the band directly above a caption — the conventional figure region."""
    try:
        try:
            import pymupdf as fitz  # type: ignore
        except ImportError:
            import fitz  # type: ignore
    except ImportError:
        return None
    doc = fitz.open(pdf_path)
    page = doc[page_no - 1]
    x0, y0, x1, y1 = caption_bbox
    band_top = max(0, y0 - page.rect.height * 0.42)
    if (y0 - band_top) < page.rect.height * 0.12:
        return None                                  # not enough space above: likely inline text
    rect = fitz.Rect(x0, band_top, x1, y0 - 2)
    pix = page.get_pixmap(clip=rect, dpi=dpi)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    pix.save(str(out_png))
    return str(out_png)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", default="deck_plan.json")
    ap.add_argument("--out", default="deck.pptx")
    ap.add_argument("--spec", default="templates/layout_spec.json")
    ap.add_argument("--template", default="")
    ap.add_argument("--pdf", default="")
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--figures", action="store_true", help="crop figure regions from the PDF")
    args = ap.parse_args()

    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    captions: list[dict] = []
    if Path(args.model).exists():
        model = json.loads(Path(args.model).read_text(encoding="utf-8"))
        captions = model.get("figures", []) + model.get("tables", [])
    report = {"slides": [], "dropped": [], "figures": [], "template": None, "warnings": []}

    if args.template and Path(args.template).exists():
        prs = Presentation(args.template)
        report["template"] = {"path": args.template, "layouts": [l.name for l in prs.slide_masters[0].slide_layouts]}
    else:
        prs = Presentation()
        prs.slide_width = Inches(spec["slide_size"][0])
        prs.slide_height = Inches(spec["slide_size"][1])
        if args.template:
            report["warnings"].append(f"template not found: {args.template}")

    W, H = prs.slide_width, prs.slide_height
    margin = Inches(spec["margin_in"])
    content_w = W - 2 * margin
    font = spec["font"]
    body_size = spec["body_pt"]
    min_body = spec.get("min_body_pt", 16)

    # a blank layout keeps geometry predictable; templates contribute their master/theme
    blank = prs.slide_layouts[6] if len(prs.slide_layouts) > 6 else prs.slide_layouts[-1]

    for s in plan["slides"]:
        slide = prs.slides.add_slide(blank)
        top = margin
        # title
        _, tf = add_box(slide, margin, top, content_w, Inches(0.9))
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = s["title"][: spec["title_max_chars"]]
        set_font(run, spec["title_pt"], True, RGBColor.from_string(spec["colors"]["title"]), font)
        top += Inches(spec.get("title_height_in", 1.0))

        # claim
        if s.get("claim"):
            _, tf = add_box(slide, margin, top, content_w, Inches(0.9))
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = s["claim"]
            set_font(run, spec["claim_pt"], True, RGBColor.from_string(spec["colors"]["claim"]), font)
            top += Inches(spec.get("claim_height_in", 0.95))

        # figure first: its presence decides how wide the text column may be
        visual = s.get("visual") or {}
        fig_path = None
        cap = None
        if args.figures and args.pdf and visual.get("figure") and captions:
            cap = next((f for f in captions if f["label"] == visual["figure"]), None)
            if cap and cap.get("bbox"):
                fig_png = Path(FIG_DIR) / f"slide{s['n']:02d}.png"
                fig_path = crop_figure(args.pdf, cap["page"], cap["bbox"], fig_png)
                if fig_path:
                    report["figures"].append({"slide": s["n"], "path": fig_path,
                                              "label": visual["figure"], "page": cap["page"]})
                else:
                    report["warnings"].append(
                        f"slide {s['n']}: no confident figure region above {cap['label']}")
        text_w = int(content_w * 0.55) if fig_path else content_w
        fig_left = margin + text_w + Inches(0.25)
        fig_w = content_w - text_w - Inches(0.25)

        # bullets
        bullets = list(s.get("bullets") or [])
        avail_h = H - top - Inches(spec.get("footer_in", 0.75))
        size = body_size
        while bullets:
            cpl = max(12, int(text_w / Emu(Inches(size / 72 * 0.95))))
            need = sum(estimate_lines(b, cpl) for b in bullets) * size * 1.35 / 72
            if need * 914400 <= avail_h or size <= min_body:
                break
            size -= 2
        cpl = max(12, int(text_w / Emu(Inches(size / 72 * 0.95))))
        capacity = max(1, int(avail_h / 914400 / (size * 1.35 / 72)))
        kept, used = [], 0
        for b in bullets:
            need = estimate_lines(b, cpl)
            if used + need > capacity:
                report["dropped"].append({"slide": s["n"], "text": b, "reason": "overflow"})
                continue
            kept.append(b)
            used += need
        if kept:
            _, tf = add_box(slide, margin, top, text_w, avail_h)
            tf.word_wrap = True
            for i, b in enumerate(kept):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                p.level = 0
                p.space_after = Pt(spec.get("bullet_gap_pt", 8))
                run = p.add_run()
                run.text = f"• {b}"
                set_font(run, size, False, RGBColor.from_string(spec["colors"]["body"]), font)

        # figure picture (region already decided above)
        if fig_path:
            pic = slide.shapes.add_picture(fig_path, fig_left, top, width=fig_w)
            if pic.height > avail_h:
                scale = avail_h / pic.height
                pic.width = int(pic.width * scale)
                pic.height = avail_h
            if cap:
                _, tf = add_box(slide, fig_left, min(top + pic.height + Inches(0.05),
                                                     H - Inches(1.0)),
                                fig_w, Inches(0.35))
                p = tf.paragraphs[0]
                run = p.add_run()
                run.text = f"{cap['label']}（原文 p.{cap['page']}）"
                set_font(run, spec.get("figure_caption_pt", 10), False,
                         RGBColor.from_string(spec["colors"]["footer"]), font)

        # evidence footer
        ev = s.get("evidence") or []
        ev_text = "证据：" + "；".join(
            f"p.{e['page']} {e.get('label') or ''} [{e['anchor']}]".replace("  ", " ")
            for e in ev[:3]) if ev else "证据：无（需人工补充）"
        _, tf = add_box(slide, margin, H - Inches(spec.get("footer_in", 0.75)), content_w,
                        Inches(0.4))
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = ev_text
        set_font(run, spec["footer_pt"], False, RGBColor.from_string(spec["colors"]["footer"]), font)

        # page number
        _, tf = add_box(slide, W - margin - Inches(1.0), H - Inches(0.55), Inches(1.0), Inches(0.35))
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT
        run = p.add_run()
        run.text = str(s["n"])
        set_font(run, spec["footer_pt"], False, RGBColor.from_string(spec["colors"]["footer"]), font)

        # speaker notes
        notes = slide.notes_slide.notes_text_frame
        notes.text = s.get("notes") or f"本页主张：{s.get('claim', '')}"

        report["slides"].append({
            "n": s["n"], "kind": s["kind"], "title": s["title"],
            "bullets_kept": len(kept), "bullets_dropped": len(bullets) - len(kept),
            "body_pt": size, "evidence": len(ev),
        })

    prs.save(args.out)
    report["out"] = args.out
    report["slide_count"] = len(prs.slides)
    Path("build_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1),
                                         encoding="utf-8")
    print(json.dumps({"out": args.out, "slides": report["slide_count"],
                      "dropped": len(report["dropped"]),
                      "figures": len(report["figures"])}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
