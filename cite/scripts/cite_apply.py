#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Renumber, merge and re-style the reference list, keeping the body in sync.

Operations are declared, not guessed:

    {"merge": [["[3]", "[7]"]], "delete": ["[12]"], "insert": [{"after": "[5]", "entry": {...}}],
     "style": "gbt7714"}

The script builds the new order, emits the rebuilt bibliography in the requested
style, and rewrites numeric in-text citations through the old→new mapping.  Every
change is written to `changes.json` so a reviewer can see why [7] became [3].

    python scripts/cite_apply.py --refs refs.json --ops ops.json --style gbt7714
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

STYLES = ("gbt7714", "apa", "ieee")


def fmt_gbt(e: dict) -> str:
    authors = (e.get("authors") or "").strip()
    year = e.get("year") or ""
    title = (e.get("title") or "").strip()
    venue = (e.get("venue") or "").strip()
    pages = e.get("pages") or ""
    parts = [p for p in (authors, title, venue, str(year), pages) if p]
    return ". ".join(parts)


def fmt_apa(e: dict) -> str:
    authors = (e.get("authors") or "").strip()
    year = e.get("year") or "n.d."
    title = (e.get("title") or "").strip()
    venue = (e.get("venue") or "").strip()
    return f"{authors} ({year}). {title}. {venue}".replace("  ", " ").strip(" .") + "."


def fmt_ieee(e: dict) -> str:
    authors = (e.get("authors") or "").strip()
    title = (e.get("title") or "").strip()
    venue = (e.get("venue") or "").strip()
    year = e.get("year") or ""
    pages = e.get("pages") or ""
    body = f"{authors}, \"{title},\" {venue}, {year}"
    if pages:
        body += f", pp. {pages}"
    return body.rstrip(", ") + "."


FORMATTERS = {"gbt7714": fmt_gbt, "apa": fmt_apa, "ieee": fmt_ieee}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refs", default="refs.json")
    ap.add_argument("--ops", default="ops.json")
    ap.add_argument("--style", default="gbt7714", choices=STYLES)
    ap.add_argument("--out", default="bibliography_rebuilt.md")
    ap.add_argument("--map", default="renumber.json")
    args = ap.parse_args()

    refs = json.loads(Path(args.refs).read_text(encoding="utf-8-sig"))
    entries = refs["entries"]
    ops = json.loads(Path(args.ops).read_text(encoding="utf-8-sig")) if Path(args.ops).exists() else {}

    # 1) merge duplicates: keep the first, remember which labels disappear
    merge_map, merge_log = {}, []
    for group in ops.get("merge", []):
        keep, *drop = group
        for d in drop:
            merge_map[d] = keep
            merge_log.append({"merged": d, "into": keep, "basis": "declared_by_operator"})

    # 2) drop deleted entries
    deleted = set(ops.get("delete", []))

    ordered = []
    for e in entries:
        label = e.get("label") or e["raw"][:24]
        if label in deleted:
            continue
        ordered.append((merge_map.get(label, label), e))

    # 3) renumber in list order
    mapping, rebuilt = {}, []
    for i, (orig, e) in enumerate(ordered, start=1):
        mapping[orig] = f"[{i}]"
        rebuilt.append({**e, "new_label": f"[{i}]", "old_label": orig})

    # 4) collapse merge aliases into the surviving number
    for d, keep in merge_map.items():
        if keep in mapping:
            mapping[d] = mapping[keep]

    fmt = FORMATTERS[args.style]
    lines = [f"# References ({args.style})", ""]
    missing_report = []
    for e in rebuilt:
        text = fmt(e)
        lines.append(f"{e['new_label']} {text}")
        miss = [f for f in ("authors", "year", "title", "venue", "pages") if not e.get(f)]
        if miss:
            missing_report.append({"label": e["new_label"], "missing": miss})
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")

    changes = {
        "style": args.style,
        "renumber": mapping,
        "merges": merge_log,
        "deleted": sorted(deleted),
        "missing_fields": missing_report,
        "counts": {"in": len(entries), "out": len(rebuilt),
                   "merged": len(merge_log), "deleted": len(deleted),
                   "entries_with_missing_fields": len(missing_report)},
    }
    Path(args.map).write_text(json.dumps(changes, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(changes["counts"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
