#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate a rewrites.json skeleton from outline.json.

The writer only fills `text`; `source_anchor` and `citations` are pre-filled from
the outline so every sentence keeps its provenance.  Empty `text` entries are
rejected by verify_draft (S2/S9), which is the point: a stub is not a draft.

    python scripts/rewrite_stub.py --outline outline.json --out rewrites.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

SECTION_HINT = {
    "background": "交代领域约束与具体问题（不要写“近年来受到广泛关注”）",
    "related": "按问题/方法/数据分组比较，指出各自取舍",
    "gap": "从被引工作的共同限制或冲突结论推出空白，必须带引用",
    "contributions": "每条贡献对应一处方法/实验证据，不写绝对化表述",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outline", default="outline.json")
    ap.add_argument("--out", default="rewrites.json")
    ap.add_argument("--prose", action="store_true", default=True)
    args = ap.parse_args()

    outline = json.loads(Path(args.outline).read_text(encoding="utf-8-sig"))
    entries = []
    for slot, items in outline["slots"].items():
        for it in items:
            entries.append({
                "slot": slot,
                "anchor": it["anchor"],
                "source_anchor": it["anchor"],
                "citations": it.get("citations", []),
                "text": "",
                "hint": SECTION_HINT.get(slot, ""),
                "author_judgement": False,
            })
    payload = {"style": "prose", "rewrites": entries}
    Path(args.out).write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"out": args.out, "slots": len(entries),
                      "to_fill": sum(1 for e in entries if not e["text"])},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
