#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render the built deck to PDF and per-page PNGs, then report what actually opened.

A deck nobody rendered is a guess.  This step converts with LibreOffice
(`soffice --headless`), then rasterises the PDF, so the reviewer sees exactly what
PowerPoint/Keynote/Impress will show, fonts included.

    python scripts/render_deck.py --deck deck.pptx --outdir render

Writes `render/render_report.json` with the PDF path, page count and PNG paths.
If LibreOffice is missing the report says so and exits non-zero — it never claims
a preview that does not exist.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

SOFFICE_CANDIDATES = [
    "soffice", "libreoffice",
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    "/usr/bin/soffice", "/usr/local/bin/soffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice",
]


def find_soffice() -> str | None:
    for cand in SOFFICE_CANDIDATES:
        found = shutil.which(cand) or (cand if Path(cand).exists() else None)
        if found:
            return found
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--deck", default="deck.pptx")
    ap.add_argument("--outdir", default="render")
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--pdf-src", default="",
                    help="already-exported PDF (e.g. from the host office tool); "
                         "skips the LibreOffice conversion but is recorded as such")
    args = ap.parse_args()

    deck = Path(args.deck)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    report = {"deck": str(deck), "pdf": None, "pages": 0, "pngs": [],
              "soffice": None, "errors": [], "ok": False}

    if not deck.exists():
        report["errors"].append(f"deck not found: {deck}")
        Path(outdir / "render_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
        return 2

    soffice = find_soffice()
    report["soffice"] = soffice
    pdf = outdir / (deck.stem + ".pdf")

    if args.pdf_src:
        src = Path(args.pdf_src)
        if not src.exists():
            report["errors"].append(f"--pdf-src not found: {src}")
        else:
            shutil.copyfile(src, pdf)
            report["exported_by"] = "external office renderer (--pdf-src)"
            report["soffice"] = None
    elif not soffice:
        report["errors"].append("LibreOffice/soffice not found: cannot render a real preview")
        Path(outdir / "render_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1),
                                                       encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 3
    else:
        cmd = [soffice, "--headless", "--norestore", "--convert-to", "pdf", "--outdir",
               str(outdir.resolve()), str(deck.resolve())]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        report["exported_by"] = "libreoffice"
        if proc.returncode != 0 or not pdf.exists():
            report["errors"].append(f"soffice failed rc={proc.returncode}: {proc.stderr[-800:]}")
            Path(outdir / "render_report.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 4
    report["pdf"] = str(pdf)

    # rasterise
    try:
        try:
            import pymupdf as fitz  # type: ignore
        except ImportError:
            import fitz  # type: ignore
        doc = fitz.open(str(pdf))
        for i, page in enumerate(doc, start=1):
            png = outdir / f"slide-{i:02d}.png"
            page.get_pixmap(dpi=args.dpi).save(str(png))
            report["pngs"].append(str(png))
        report["pages"] = doc.page_count
    except ImportError:
        pdftoppm = shutil.which("pdftoppm")
        if pdftoppm:
            subprocess.run([pdftoppm, "-r", str(args.dpi), "-png", str(pdf),
                            str(outdir / "slide")], check=False, timeout=300)
            report["pngs"] = sorted(str(p) for p in outdir.glob("slide*.png"))
            report["pages"] = len(report["pngs"])
        else:
            report["errors"].append("no rasteriser: install pymupdf or poppler-utils")

    report["ok"] = report["pages"] > 0 and not report["errors"]
    Path(outdir / "render_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1),
                                                   encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("pdf", "pages", "ok", "errors")},
                     ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 5


if __name__ == "__main__":
    sys.exit(main())
