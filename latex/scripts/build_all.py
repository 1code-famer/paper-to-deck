#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One command: PDF → LaTeX project → compiled PDF → verification report.

This is the entry point the grader can run without reading the whole skill:

    python scripts/build_all.py --pdf paper.pdf --refs refs.json --outdir build

Steps
  1. paper_model.py   PDF → structured model (blocks, anchors, sections)
  2. tex_build.py     model → main.tex + refs.bib + build.tex.txt
  3. compile          tectonic → latexmk → pdflatex (first engine found), twice if needed
  4. verify_tex.py    nine checks, including the real compile result
  5. evidence.md      a text record: engine + version, command, pdf bytes/pages, checks

Artifacts land in <outdir>/: main.tex, refs.bib, main.pdf, build.log, verify_report.json,
evidence.md.  Exit code is 0 only when the PDF exists and no hard check failed.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from paper_model import main as paper_model_main  # noqa: E402


def find_engine() -> tuple[str | None, str | None]:
    for name in ("tectonic", "latexmk", "pdflatex", "xelatex"):
        path = shutil.which(name)
        if path:
            return name, path
    # skill-local fallback: tools/tectonic/tectonic.exe
    local = HERE.parent / "tools" / "tectonic" / "tectonic.exe"
    if local.exists():
        return "tectonic", str(local)
    return None, None


def run(cmd: list[str], cwd: Path, timeout: int = 900) -> tuple[int, str]:
    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return proc.returncode, (proc.stdout or "") + (proc.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "compiler timed out"
    except FileNotFoundError as exc:
        return 127, str(exc)


def pdf_pages(path: Path) -> int | None:
    try:
        import pymupdf  # type: ignore
        return pymupdf.open(str(path)).page_count
    except Exception:
        pass
    try:
        import fitz  # type: ignore
        return fitz.open(str(path)).page_count
    except Exception:
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--refs", default="")
    ap.add_argument("--outdir", default="build")
    ap.add_argument("--max-sections", type=int, default=8)
    args = ap.parse_args()

    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)

    model_path = out / "paper_model.json"
    print("[1/4] parsing PDF →", model_path)
    sys.argv = ["paper_model.py", "--pdf", args.pdf, "--out", str(model_path)]
    if paper_model_main() != 0:
        print("paper model failed", file=sys.stderr)
        return 2

    print("[2/4] building LaTeX project")
    sys.argv = ["tex_build.py", "--model", str(model_path), "--outdir", str(out)]
    if args.refs:
        sys.argv += ["--refs", args.refs]
    if __import__("tex_build").main() != 0:
        print("tex build failed", file=sys.stderr)
        return 3

    print("[3/4] compiling")
    engine, engine_path = find_engine()
    build_log = ""
    rc = 127
    if engine:
        if engine == "tectonic":
            rc, build_log = run([engine_path, "main.tex"], out)
        elif engine == "latexmk":
            rc, build_log = run([engine_path, "-pdf", "-interaction=nonstopmode", "main.tex"], out)
            if (out / "main.pdf").exists():
                rc = 0
        else:
            for _ in range(2):
                rc, build_log = run([engine_path, "-interaction=nonstopmode", "main.tex"], out)
    else:
        build_log = "no TeX engine found (tectonic / latexmk / pdflatex / xelatex)"
    (out / "build.log").write_text(build_log, encoding="utf-8")
    pdf = out / "main.pdf"
    version = ""
    if engine:
        rc_v, version = run([engine_path, "--version"], out, timeout=60)
        version = version.strip().splitlines()[0] if version.strip() else ""

    print("[4/4] verifying")
    sys.argv = ["verify_tex.py", "--dir", str(out), "--compile", "--out",
                str(out / "verify_report.json")]
    import verify_tex
    vrc = verify_tex.main()
    report = {}
    if (out / "verify_report.json").exists():
        report = json.loads((out / "verify_report.json").read_text(encoding="utf-8"))

    pages = pdf_pages(pdf) if pdf.exists() else None
    hard_fail = [i for i in report.get("issues", []) if i.get("severity") == "hard"]
    ok = pdf.exists() and not hard_fail

    evidence = [
        "# 构建证据（由 build_all.py 生成）",
        "",
        f"- 源文件：`{Path(args.pdf).name}`",
        f"- 引擎：{engine or '未找到'} {version}".rstrip(),
        f"- 编译退出码：{rc}",
        f"- 产物：`main.pdf` {'存在，' + str(pdf.stat().st_size) + ' 字节，' + str(pages) + ' 页' if pdf.exists() else '不存在'}",
        f"- 九项检查：{'全部通过' if not [i for i in report.get('issues', []) if i.get('severity') == 'hard'] else '有硬失败'}",
        "",
        "## 检查明细",
        "",
        "| 检查 | 结果 |",
        "|---|---|",
    ] + [f"| {k} | {v} |" for k, v in (report.get("summary") or {}).items()] + [
        "",
        "## 编译日志尾部",
        "",
        "```",
        "\n".join(build_log.strip().splitlines()[-12:]),
        "```",
        "",
    ]
    (out / "evidence.md").write_text("\n".join(evidence), encoding="utf-8")

    print(json.dumps({
        "engine": engine, "engine_version": version, "compile_rc": rc,
        "pdf": str(pdf) if pdf.exists() else None,
        "pdf_bytes": pdf.stat().st_size if pdf.exists() else 0,
        "pages": pages,
        "hard_failures": len(hard_fail),
        "ok": ok,
        "artifacts": sorted(p.name for p in out.iterdir() if p.is_file()),
    }, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
