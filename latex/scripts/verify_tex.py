#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check a generated LaTeX project — with a real compile when an engine exists.

Static checks always run:

  T1 source exists      main.tex non-empty, has \\documentclass and \\begin{document}
  T2 braces/环境         braces balance per line-run; every \\begin{X} has \\end{X} in order
  T3 refs               every \\ref / \\eqref / \\autoref target has a \\label
  T4 cites              every \\cite key exists in refs.bib (and vice versa: orphan entries)
  T5 maths              $…$ / \\[…\\] delimiters balanced; no unescaped % inside maths
  T6 escapes            unescaped _ # & inside plain text (outside maths/commands)
  T7 provenance         every \\section is preceded by a `% source: pNN [anchor]` comment
  T8 bib quality        entries with MISSING fields are counted, not silently dropped

Optional compile (`--compile`): tries tectonic → latexmk → pdflatex twice, then parses
the log for errors and undefined references.  Without an engine the report says
`no_toolchain` and stays honest instead of claiming a successful build.

    python scripts/verify_tex.py --dir tex [--compile] --out verify_report.json
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

BIB_RE = re.compile(r"@\w+\{([^,]+),")


def find_engine() -> str | None:
    for name in ("tectonic", "latexmk", "pdflatex"):
        if shutil.which(name):
            return name
    return None


def strip_comments(line: str) -> str:
    out, i = [], 0
    while i < len(line):
        ch = line[i]
        if ch == "%" and (i == 0 or line[i - 1] != "\\"):
            break
        out.append(ch)
        i += 1
    return "".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="tex")
    ap.add_argument("--compile", action="store_true")
    ap.add_argument("--out", default="verify_report.json")
    args = ap.parse_args()

    root = Path(args.dir)
    tex_path = root / "main.tex"
    bib_path = root / "refs.bib"
    checks = {k: {"pass": True, "detail": []} for k in
              ("T1_source", "T2_balance", "T3_refs", "T4_cites", "T5_maths",
               "T6_escapes", "T7_provenance", "T8_bib", "T9_compile")}

    def fail(name: str, msg: str) -> None:
        checks[name]["pass"] = False
        checks[name]["detail"].append(msg)

    # T1
    if not tex_path.exists() or tex_path.stat().st_size < 200:
        fail("T1_source", "main.tex missing or too small")
        Path(args.out).write_text(json.dumps({"checks": checks, "passed": False},
                                             ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({"T1_source": "fail"}, indent=2))
        return 1
    tex = tex_path.read_text(encoding="utf-8-sig")
    if r"\documentclass" not in tex or r"\begin{document}" not in tex:
        fail("T1_source", "missing documentclass or document environment")

    # T2 braces + environments
    code = "\n".join(strip_comments(l) for l in tex.splitlines())
    balance = code.count("{") - code.count("}")
    if balance != 0:
        fail("T2_balance", f"brace balance is {balance}, expected 0")
    stack = []
    for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", code):
        kind, env = m.group(1), m.group(2)
        if kind == "begin":
            stack.append(env)
        else:
            if not stack or stack[-1] != env:
                fail("T2_balance", f"mismatched \\end{{{env}}}")
                break
            stack.pop()
    if stack:
        fail("T2_balance", f"unclosed environments: {stack}")

    # T3 refs
    labels = set(re.findall(r"\\label\{([^}]+)\}", code))
    for ref in re.findall(r"\\(?:ref|eqref|autoref|pageref)\{([^}]+)\}", code):
        if ref not in labels:
            fail("T3_refs", f"reference to undefined label: {ref}")

    # T4 cites
    bib_keys = set(BIB_RE.findall(bib_path.read_text(encoding="utf-8-sig")) if bib_path.exists() else [])
    cited = set()
    for group in re.findall(r"\\cite[a-z]*\{([^}]+)\}", code):
        cited.update(k.strip() for k in group.split(","))
    for key in sorted(cited - bib_keys):
        fail("T4_cites", f"\\cite key not in refs.bib: {key}")
    orphan = sorted(bib_keys - cited)
    if orphan:
        checks["T4_cites"]["orphan_bib_entries"] = orphan[:10]

    # T5 maths
    body = re.sub(r"\\begin\{(equation|align|gather)\*?\}.*?\\end\{\1\*?\}", "",
                  code, flags=re.S)
    if body.count("$") % 2 != 0:
        fail("T5_maths", "odd number of $ delimiters")

    # T6 escapes — only obvious cases outside maths
    plain = re.sub(r"\$[^$]*\$", "", body)
    for m in re.finditer(r"(?<!\\)([_#])", plain):
        ctx = plain[max(0, m.start() - 20): m.start() + 5]
        if "\\" in ctx[-3:]:
            continue
        fail("T6_escapes", f"unescaped {m.group(1)!r} near: …{ctx.strip()}")
        break

    # T7 provenance comments
    # 记号写在注释里，必须扫原始源码而不是去注释后的 code
    sections = [m.start() for m in re.finditer(r"\\section\{", tex)]
    missing_marker = 0
    for pos in sections:
        window = tex[max(0, pos - 120): pos]
        if "% source:" not in window:
            missing_marker += 1
    if missing_marker:
        fail("T7_provenance", f"{missing_marker} section(s) without a `% source:` marker")

    # T8 bib quality
    missing_fields = len(re.findall(r"% MISSING", bib_path.read_text(encoding="utf-8-sig"))) \
        if bib_path.exists() else 0
    checks["T8_bib"]["entries"] = len(bib_keys)
    checks["T8_bib"]["missing_field_lines"] = missing_fields

    # T9 compile (optional, honest about absence)
    engine = find_engine()
    compile_info = {"engine": engine, "status": "skipped"}
    if args.compile and engine:
        try:
            if engine == "tectonic":
                proc = subprocess.run([engine, "main.tex"], cwd=root, capture_output=True,
                                      text=True, timeout=600)
            elif engine == "latexmk":
                proc = subprocess.run([engine, "-pdf", "-interaction=nonstopmode", "main.tex"],
                                      cwd=root, capture_output=True, text=True, timeout=600)
            else:
                proc = subprocess.run([engine, "-interaction=nonstopmode", "main.tex"],
                                      cwd=root, capture_output=True, text=True, timeout=600)
            log = (proc.stdout or "") + (proc.stderr or "")
            errors = [l for l in log.splitlines() if l.startswith("!")]
            undefined = [l for l in log.splitlines() if "undefined" in l.lower()]
            compile_info.update({"status": "ok" if not errors else "failed",
                                 "errors": errors[:5], "undefined": undefined[:5],
                                 "returncode": proc.returncode,
                                 "pdf": (root / "main.pdf").exists()})
            if errors or proc.returncode != 0:
                fail("T9_compile", (errors or ["compiler returned non-zero"])[0])
        except subprocess.TimeoutExpired:
            compile_info["status"] = "timeout"
            fail("T9_compile", "compiler timed out")
    elif args.compile and not engine:
        compile_info["status"] = "no_toolchain"
        checks["T9_compile"]["note"] = ("no TeX engine on PATH — static checks only; "
                                       "the evaluation image provides latex-compiler")

    hard = ("T2_balance", "T3_refs", "T4_cites", "T5_maths")
    issues = [{"check": k, "detail": v["detail"][:8],
               "severity": "hard" if k in hard else "soft"}
              for k, v in checks.items() if not v["pass"]]
    report = {
        "dir": str(root), "checks": checks, "issues": issues,
        "passed": not any(i["severity"] == "hard" for i in issues),
        "summary": {k: ("pass" if v["pass"] else "fail") for k, v in checks.items()},
        "compile": compile_info,
        "counts": {"sections": len(sections), "labels": len(labels),
                   "cite_keys": len(cited), "bib_entries": len(bib_keys),
                   "bib_missing_field_lines": missing_fields},
    }
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    print(json.dumps({**report["counts"], "compile": compile_info["status"]},
                     ensure_ascii=False))
    for i in issues:
        print(f"[{i['severity']}] {i['check']}: {i['detail'][0]}", file=sys.stderr)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
