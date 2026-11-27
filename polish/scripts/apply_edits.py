#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply an edit plan to the draft and emit a reviewable ledger.

An edit is sentence-scoped, so it never drifts when earlier text changes:

    {"sentence": "S012", "type": "grammar", "rule": "R05",
     "before": "utilize", "after": "use", "reason": "学术写作多用 use"}

`before` must still occur in that sentence, otherwise the edit is rejected with
a reason instead of silently applied.  Outputs:

  polished.txt      the revised text (unchanged sentences included)
  edits.csv         one row per edit: sentence, type, rule, before, after, reason
  edits.json        the accepted plan, with rejections listed
  diff.patch        unified diff, for eyeballing what actually changed

    python scripts/apply_edits.py --input draft.txt --edits edits.json
"""

from __future__ import annotations

import argparse
import csv
import difflib
import json
from pathlib import Path

import re
import sys
sys.path.insert(0, str(Path(__file__).parent))
from lint_text import split_sentences  # shared segmentation


def tidy(sentence: str) -> str:
    """Keep sentence shape after an edit removed a leading connector.

    Deleting "As we all know," or "It is important to note that" otherwise leaves
    ", this proves …" with a stray comma and a lowercase start, which changes how
    the text segments — and segmentation is what the ledger is keyed on.
    """
    s = re.sub(r"^[\s,;:]+", "", sentence)
    s = re.sub(r"[ \t]{2,}", " ", s)
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    s = re.sub(r"([,.;:!?])(?=[A-Za-z])", r"\1 ", s)
    if s and s[0].islower():
        s = s[0].upper() + s[1:]
    return s


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="draft.txt")
    ap.add_argument("--edits", default="edits.json")
    ap.add_argument("--out", default="polished.txt")
    ap.add_argument("--ledger", default="edits.csv")
    ap.add_argument("--diff", default="diff.patch")
    ap.add_argument("--strict", action="store_true", help="fail when an edit cannot be applied")
    args = ap.parse_args()

    draft = Path(args.input).read_text(encoding="utf-8-sig")
    sentences = split_sentences(draft)
    plan = json.loads(Path(args.edits).read_text(encoding="utf-8-sig"))
    # 接受两种形态：{"edits": [...]} 或直接一个数组（手写计划更省事）
    entries = plan.get("edits", []) if isinstance(plan, dict) else plan
    by_sentence: dict[str, list[dict]] = {}
    for e in entries:
        by_sentence.setdefault(e["sentence"], []).append(e)

    accepted, rejected = [], []
    revised_sentences = []
    for idx, sent in enumerate(sentences, start=1):
        sid = f"S{idx:03d}"
        new = sent
        touched = False
        for e in by_sentence.get(sid, []):
            if e["before"] and e["before"] not in new:
                rejected.append({**e, "reason_rejected": "before-span not found in this sentence"})
                continue
            # 全词替换（英文）与普通替换都走同一路径；只替换第一次出现，保持最小编辑
            new = new.replace(e["before"], e["after"], 1) if e["before"] else new
            touched = True
            accepted.append({**e, "applied": True})
        revised_sentences.append(tidy(new) if touched else sent)

    polished = " ".join(revised_sentences)
    Path(args.out).write_text(polished + "\n", encoding="utf-8")

    with open(args.ledger, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["sentence", "type", "rule", "before", "after", "reason", "applied"])
        for e in accepted:
            w.writerow([e["sentence"], e.get("type", ""), e.get("rule", ""), e["before"],
                        e["after"], e.get("reason", ""), "yes"])
        for e in rejected:
            w.writerow([e["sentence"], e.get("type", ""), e.get("rule", ""), e["before"],
                        e["after"], e.get("reason_rejected", ""), "no"])

    diff = list(difflib.unified_diff(draft.split("\n"), polished.split("\n"),
                                     fromfile="draft", tofile="polished", lineterm="", n=1))
    Path(args.diff).write_text("\n".join(diff) + "\n", encoding="utf-8")

    result = {
        "input": args.input,
        "output": args.out,
        "sentences": len(sentences),
        "edits_accepted": len(accepted),
        "edits_rejected": len(rejected),
        "changed_sentences": sorted({e["sentence"] for e in accepted}),
        "by_type": {},
        "rejected": rejected,
    }
    for e in accepted:
        t = e.get("type", "other")
        result["by_type"][t] = result["by_type"].get(t, 0) + 1
    Path("edits.json").write_text(json.dumps({"input": args.input,
                                              "edits": accepted + rejected},
                                             ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("sentences", "edits_accepted",
                                             "edits_rejected", "by_type")},
                     ensure_ascii=False, indent=2))
    if rejected and args.strict:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

