#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render `deck_plan.json` into an editable .pptx with speaker notes and evidence.

Two modes:

* **template mode** (`--template organizer.pptx`): pick the layout whose
  placeholders best match title + content, then write into *its* placeholders.
  Typography, theme colours and the footer/slide-number placeholders are inherited
  from the master — the deck can be dropped into the organiser's template without
  a re-layout pass, which is the whole point of "按模板生成".
* **spec mode** (no template): build on a blank 16:9 canvas from
  `templates/layout_spec.json`.

Everything stays editable: placeholders and text boxes, no flattened images, notes
on the notes page.  Writes `build_report.json` next to the deck.

    python scripts/build_deck.py --plan deck_plan.json --model paper_model.json \
        --out deck.pptx --spec templates/layout_spec.json \
        [--template organizer.pptx] [--pdf paper.pdf] [--figures]
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import PP_PLACEHOLDER
from pptx.util import Emu, Inches, Pt

FIG_DIR = "figures"
TITLE_TYPES = {PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE}
BODY_TYPES = {PP_PLACEHOLDER.BODY, PP_PLACEHOLDER.OBJECT}


def estimate_lines(text: str, chars_per_line: int) -> int:
    return max(1, math.ceil(len(text) / max(1, chars_per_line)))


def set_font(run, size, bold, color, font=None) -> None:
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color
    if font:
        run.font.name = font
        rpr = run._r.get_or_add_rPr()
        ea = rpr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}ea")
        if ea is None:
            ea = rpr.makeelement(
                "{http://schemas.openxmlformats.org/drawingml/2006/main}ea", {})
            rpr.append(ea)
        ea.set("typeface", font)


def add_box(slide, left, top, width, height):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    return box, tf


def ph_by_type(slide, types):
    for shape in slide.placeholders:
        try:
            if shape.placeholder_format.type in types:
                return shape
        except ValueError:
            continue
    return None


def pick_layout(prs):
    """Best layout for title + content, preferring the organiser's named layouts."""
    best, best_score = None, -1
    for layout in prs.slide_layouts:
        name = (layout.name or "").lower()
        try:
            types = {ph.placeholder_format.type for ph in layout.placeholders}
        except ValueError:
            types = set()
        score = 0
        if types & TITLE_TYPES:
            score += 2
        if types & BODY_TYPES:
            score += 2
        if PP_PLACEHOLDER.FOOTER in types:
            score += 1
        if "content" in name or "内容" in name:
            score += 2
        if "title" in name or "标题" in name:
            score += 1
        if score > best_score:
            best, best_score = layout, score
    return best, best_score


def fill_placeholder(shape, text, size=None, bold=None, color=None, font=None,
                     as_bullets=False):
    tf = shape.text_frame
    tf.word_wrap = True
    lines = list(text) if as_bullets else [text]
    first = True
    for line in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.level = 0
        run = p.add_run()
        run.text = line
        set_font(run, size, bold, color, font)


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
        return None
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
    report = {"slides": [], "dropped": [], "figures": [], "template": None,
              "warnings": [], "mode": "spec"}

    template_path = Path(args.template) if args.template else None
    template_ok = bool(template_path and template_path.exists() and template_path.suffix.lower() == ".pptx")

    if template_ok:
        prs = Presentation(str(template_path))
        layout, layout_score = pick_layout(prs)
        report["template"] = {
            "path": str(template_path),
            "layout": layout.name,
            "layout_score": layout_score,
            "layouts": [l.name for l in prs.slide_layouts],
        }
        report["mode"] = "template"
        if layout_score < 2:
            report["warnings"].append("template has no usable title/body layout; "
                                      "falling back to spec mode boxes")
            template_ok = False
    if not template_ok:
        if args.template:
            report["warnings"].append(f"template not usable: {args.template}")
        prs = Presentation()
        prs.slide_width = Inches(spec["slide_size"][0])
        prs.slide_height = Inches(spec["slide_size"][1])
        layout = prs.slide_layouts[6] if len(prs.slide_layouts) > 6 else prs.slide_layouts[-1]

    W, H = prs.slide_width, prs.slide_height
    margin = Inches(spec["margin_in"])
    content_w = W - 2 * margin
    font = spec["font"]
    body_size = spec["body_pt"]
    min_body = spec.get("min_body_pt", 16)

    for s in plan["slides"]:
        slide = prs.slides.add_slide(layout)
        top = margin

        # ---- title: template placeholder when available, else our own box ----
        title_ph = ph_by_type(slide, TITLE_TYPES) if report["mode"] == "template" else None
        if title_ph is not None:
            fill_placeholder(title_ph, s["title"][: spec["title_max_chars"]])
            title_bottom = title_ph.top + title_ph.height
            top = max(top, title_bottom + Inches(0.1))
            report["slides"].append({"n": s["n"], "title_placeholder": True})
        else:
            _, tf = add_box(slide, margin, top, content_w, Inches(0.9))
            run = tf.paragraphs[0].add_run()
            run.text = s["title"][: spec["title_max_chars"]]
            set_font(run, spec["title_pt"], True,
                     RGBColor.from_string(spec["colors"]["title"]), font)
            top += Inches(spec.get("title_height_in", 1.0))
            report["slides"].append({"n": s["n"], "title_placeholder": False})

        # ---- claim ----
        if s.get("claim"):
            _, tf = add_box(slide, margin, top, content_w, Inches(0.9))
            run = tf.paragraphs[0].add_run()
            run.text = s["claim"]
            set_font(run, spec["claim_pt"], True,
                     RGBColor.from_string(spec["colors"]["claim"]), font)
            top += Inches(spec.get("claim_height_in", 0.95))

        # ---- figure availability decides the text column width ----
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

        # ---- bullets: body placeholder in template mode ----
        bullets = list(s.get("bullets") or [])
        body_ph = ph_by_type(slide, BODY_TYPES) if report["mode"] == "template" else None
        if body_ph is not None:
            body_top = max(top, body_ph.top)
            body_h = max(Inches(0.8), H - body_top - Inches(spec.get("footer_in", 0.75)))
            body_ph.top, body_ph.left = int(body_top), int(margin)
            body_ph.width, body_ph.height = int(text_w), int(body_h)
            fill_placeholder(body_ph, bullets, as_bullets=True)
            report["slides"][-1]["body_placeholder"] = True
        else:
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
                    p.space_after = Pt(spec.get("bullet_gap_pt", 8))
                    run = p.add_run()
                    run.text = f"• {b}"
                    set_font(run, size, False,
                             RGBColor.from_string(spec["colors"]["body"]), font)
            report["slides"][-1]["body_placeholder"] = False
            report["slides"][-1]["body_pt"] = size

        # ---- figure ----
        if fig_path:
            pic = slide.shapes.add_picture(fig_path, fig_left, top, width=fig_w)
            if pic.height > H - top - Inches(spec.get("footer_in", 0.75)):
                scale = (H - top - Inches(spec.get("footer_in", 0.75))) / pic.height
                pic.width = int(pic.width * scale)
                pic.height = int(pic.height * scale)
            if cap:
                _, tf = add_box(slide, fig_left, min(top + pic.height + Inches(0.05),
                                                     H - Inches(1.0)), fig_w, Inches(0.35))
                run = tf.paragraphs[0].add_run()
                run.text = f"{cap['label']}（原文 p.{cap['page']}）"
                set_font(run, spec.get("figure_caption_pt", 10), False,
                         RGBColor.from_string(spec["colors"]["footer"]), font)

        # ---- evidence footer: template footer placeholder when present ----
        ev = s.get("evidence") or []
        ev_text = ("证据：" + "；".join(
            f"p.{e['page']} {e.get('label') or ''} [{e['anchor']}]".replace("  ", " ")
            for e in ev[:3])) if ev else "证据：无（需人工补充）"
        footer_ph = ph_by_type(slide, {PP_PLACEHOLDER.FOOTER}) if report["mode"] == "template" else None
        if footer_ph is not None:
            fill_placeholder(footer_ph, ev_text)
            report["slides"][-1]["footer_placeholder"] = True
        else:
            _, tf = add_box(slide, margin, H - Inches(spec.get("footer_in", 0.75)),
                            content_w, Inches(0.4))
            run = tf.paragraphs[0].add_run()
            run.text = ev_text
            set_font(run, spec["footer_pt"], False,
                     RGBColor.from_string(spec["colors"]["footer"]), font)
            report["slides"][-1]["footer_placeholder"] = False

        # ---- slide number ----
        num_ph = ph_by_type(slide, {PP_PLACEHOLDER.SLIDE_NUMBER}) if report["mode"] == "template" else None
        if num_ph is not None:
            fill_placeholder(num_ph, str(s["n"]))
        else:
            _, tf = add_box(slide, W - margin - Inches(1.0), H - Inches(0.55),
                            Inches(1.0), Inches(0.35))
            run = tf.paragraphs[0].add_run()
            run.text = str(s["n"])
            set_font(run, spec["footer_pt"], False,
                     RGBColor.from_string(spec["colors"]["footer"]), font)

        # ---- speaker notes ----
        notes = slide.notes_slide.notes_text_frame
        notes.text = s.get("notes") or f"本页主张：{s.get('claim', '')}"

        report["slides"][-1].update({"kind": s["kind"], "title": s["title"],
                                     "evidence": len(ev)})

    prs.save(args.out)
    report["out"] = args.out
    report["slide_count"] = len(prs.slides)
    Path("build_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1),
                                         encoding="utf-8")
    print(json.dumps({"out": args.out, "mode": report["mode"],
                      "slides": report["slide_count"],
                      "title_placeholders": sum(1 for s in report["slides"] if s.get("title_placeholder")),
                      "body_placeholders": sum(1 for s in report["slides"] if s.get("body_placeholder")),
                      "dropped": len(report["dropped"]),
                      "figures": len(report["figures"])}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
