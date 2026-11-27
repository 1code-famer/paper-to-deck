#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract what a methods/experiments section must contain, with anchors.

Outputs `method_facts.json`:

  steps            imperative / "we use X" sentences that describe the pipeline
  hyperparameters  name → value + unit, each verbatim from the paper
  datasets         dataset names, with where they are named
  metrics          metric names with the values reported for them
  results          (dataset, metric, value) triples found in prose
  reproducibility  a checklist of what the paper does NOT state

Nothing is normalised away: every item keeps `page`, `anchor` and `quote`, and a
hyperparameter whose unit cannot be read stays a string instead of being guessed
into a number.

    python scripts/method_extract.py --model paper_model.json --out method_facts.json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

HP_NAMES = [
    ("batch size", r"batch\s*size"),
    ("learning rate", r"learning\s*rate"),
    ("training steps", r"(?:training\s*)?steps"),
    ("epochs", r"epochs?"),
    ("dropout", r"dropout"),
    ("warmup", r"warm-?up"),
    ("optimizer", r"optimizer|\bAdam\b|\bSGD\b|\bAdagrad\b"),
    ("parameters", r"(?:number of )?parameters"),
    ("layers", r"\bN?\s*=\s*\d+\s*(?:identical\s+)?layers|\blayers\b"),
    ("attention heads", r"(?:attention\s+)?heads"),
    ("hidden size", r"(?:hidden|model)\s+(?:size|dimension)"),
    ("beam size", r"beam\s*size"),
    ("GPUs", r"\bGPUs?\b"),
]
DATASET_WORDS = re.compile(
    r"\b(WMT\s?\d{2,4}|GLUE|SQuAD(?:\s?v?[12](?:\.\d)?)?|MNLI|QQP|QNLI|RTE|CoLA|SST-?2|"
    r"SWAG|ImageNet|CIFAR-?10|CIFAR-?100|CoNLL|BookCorpus|WikiText-?\d*|"
    r"MultiNLI|XLM|XNLI|TriviaQA|Natural\s?Questions)\b", re.I)
METRIC_WORDS = re.compile(r"\b(BLEU|F1|accuracy|AUC|exact match|EM|perplexity|ROUGE(?:-L)?|"
                          r"Pearson|Spearman|MSE|RMSE)\b", re.I)
VALUE_RE = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)\s*(%|points?|bps)?")

STEP_CUES = ("we use", "we train", "we apply", "we employ", "we fine-tune", "we pre-train",
             "we adopt", "we compute", "we set", "we add", "we feed", "we run",
             "our approach", "the model", "training", "uses", "采用", "训练", "设置")


def sentences(text: str) -> list[str]:
    flat = re.sub(r"\s+", " ", text).strip()
    return [s.strip() for s in re.split(r"(?<=[.!?。！？])\s+", flat) if len(s.strip()) > 30]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--out", default="method_facts.json")
    args = ap.parse_args()

    model = json.loads(Path(args.model).read_text(encoding="utf-8-sig"))
    blocks = {b["anchor"]: b for b in model["blocks"]}

    by_kind: dict[str, list[str]] = {}
    for sec in model["sections"]:
        by_kind.setdefault(sec["kind"], []).extend(sec["blocks"])

    def prose_blocks(kinds: list[str]) -> list[dict]:
        out = []
        for kind in kinds:
            for a in by_kind.get(kind, []):
                b = blocks.get(a)
                if b and b.get("role") == "prose":
                    out.append(b)
        return out

    method_blocks = prose_blocks(["method", "other"])
    result_blocks = prose_blocks(["result", "conclusion"])

    steps, hyper, datasets, metrics, results = [], [], [], [], []
    seen = set()

    for b in method_blocks + result_blocks:
        for s in sentences(b["text"]):
            low = s.lower()
            key = re.sub(r"\W+", "", low)[:80]
            if key in seen:
                continue
            seen.add(key)

            if any(c in low for c in STEP_CUES) and len(s) < 320:
                steps.append({"quote": s, "page": b["page"], "anchor": b["anchor"],
                              "section": "method" if b in method_blocks else "experiment"})

            for name, pattern in HP_NAMES:
                m = re.search(pattern, s, re.I)
                if not m:
                    continue
                window = s[max(0, m.start() - 40): m.end() + 80]
                v = VALUE_RE.search(window[max(0, m.end() - max(0, m.start() - 40)):]) or VALUE_RE.search(window)
                hyper.append({
                    "name": name, "value": v.group(0).strip() if v else None,
                    "verbatim": bool(v),
                    "quote": s, "page": b["page"], "anchor": b["anchor"],
                })

            for dm in DATASET_WORDS.finditer(s):
                datasets.append({"name": dm.group(1), "page": b["page"], "anchor": b["anchor"],
                                 "quote": s})
            for mm in METRIC_WORDS.finditer(s):
                vm = VALUE_RE.search(s[mm.end(): mm.end() + 40])
                metrics.append({"name": mm.group(1), "value": vm.group(0).strip() if vm else None,
                                "page": b["page"], "anchor": b["anchor"], "quote": s})
                if vm:
                    ds = DATASET_WORDS.search(s)
                    results.append({
                        "dataset": ds.group(1) if ds else None,
                        "metric": mm.group(1), "value": vm.group(0).strip(),
                        "page": b["page"], "anchor": b["anchor"], "quote": s,
                    })

    # de-duplicate hyperparameters: one row per (name, value)
    hp_seen, hp_unique = set(), []
    for h in hyper:
        k = (h["name"], h["value"])
        if k in hp_seen:
            continue
        hp_seen.add(k)
        hp_unique.append(h)

    # reproducibility checklist: what the paper never states
    checklist = []
    stated = {h["name"] for h in hp_unique if h["value"]}
    for need, why in (
        ("learning rate", "学习率缺失则无法复现训练"),
        ("batch size", "批大小影响显存与收敛"),
        ("epochs", "训练轮数缺失则无法界定预算"),
        ("optimizer", "优化器缺失则无法复现更新规则"),
        ("warmup", "warmup 策略影响早期稳定性"),
    ):
        checklist.append({"item": need, "stated": need in stated, "why": why})
    checklist.append({"item": "random seed", "stated": bool(re.search(r"\bseed\b", " ".join(
        b["text"] for b in method_blocks))), "why": "随机种子缺失则结果不可逐位复现"})
    checklist.append({"item": "code/data availability", "stated": bool(re.search(
        r"(github\.com|code is available|available at)", " ".join(b["text"] for b in method_blocks), re.I)),
        "why": "代码与数据可得性影响可复现性"})

    payload = {
        "paper": {"title": model["title"], "pages": model["source"]["pages"],
                  "pdf": model["source"]["path"]},
        "steps": steps[:40],
        "hyperparameters": hp_unique[:40],
        "datasets": datasets[:40],
        "metrics": metrics[:40],
        "results": results[:40],
        "reproducibility": checklist,
        "counts": {"steps": len(steps), "hyperparameters": len(hp_unique),
                   "datasets": len(datasets), "metrics": len(metrics), "results": len(results),
                   "gaps": sum(1 for c in checklist if not c["stated"])},
        "status": "ok" if steps and datasets else "partial",
    }
    Path(args.out).write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(payload["counts"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
