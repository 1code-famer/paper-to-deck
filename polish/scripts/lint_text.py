#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lint academic prose and propose rule-backed minimal edits.

Two outputs from one pass:

  findings.json         every issue found, with the sentence id, the offending
                        span, the rule id and why it matters
  suggested_edits.json  the *safe* subset that can be fixed mechanically
                        (redundant phrasing, double spaces, Chinglish connectives).
                        Style-level rewriting is deliberately not automated — the
                        agent adds those to `edits.json` and must give a reason.

Rules are keyed `R01`… so the edit ledger and the style guide stay in sync.

    python scripts/lint_text.py --input draft.txt --out findings.json \
        --edits suggested_edits.json [--glossary glossary.json]
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\u4e00-\u9fff])")
ABBREV = ["e.g.", "i.e.", "et al.", "Fig.", "Eq.", "vs.", "cf.", "Sec.", "approx.", "No."]

# rule id -> (regex, replacement or None, severity, reason, category)
RULES: dict[str, tuple[str, str | None, str, str, str]] = {
    "R01": (r"\bin order to\b", "to", "warn", "冗余不定式标记，学术写作中直接用 to", "concision"),
    "R02": (r"\bdue to the fact that\b", "because", "error", "冗长连词，替换为 because", "concision"),
    "R03": (r"\b(?:a|an) (?:large|great) (?:number|deal) of\b", "many", "warn", "数量表达啰嗦", "concision"),
    "R04": (r"\bit is (?:important|worth) (?:to note|noting) that\b", "", "warn", "空转开头，删除后句子更直接", "concision"),
    "R05": (r"\butilize\b", "use", "warn", "utilize 在学术文本中通常不如 use", "word_choice"),
    "R05b": (r"\butilizes\b", "uses", "warn", "utilize 在学术文本中通常不如 use", "word_choice"),
    "R05c": (r"\butilized\b", "used", "warn", "utilize 在学术文本中通常不如 use", "word_choice"),
    "R05d": (r"\butilizing\b", "using", "warn", "utilize 在学术文本中通常不如 use", "word_choice"),
    "R06": (r"\b(?:a lot of|lots of)\b", "many", "error", "口语化量词", "register"),
    "R07": (r"\b(?:don't|doesn't|didn't|can't|won't|isn't|aren't|it's)\b", None,
            "error", "缩写形式不符合学术语域，应展开", "register"),
    "R08": (r"\b(?:very|really|quite|pretty) (?=\w+ed\b|\w+able\b)", None,
            "warn", "程度副词弱化学术语气，多数可删", "register"),
    "R09": (r"\bobviously\b|\bof course\b|\bclearly\b", None,
            "warn", "断言性副词未经证据支持", "hedging"),
    "R10": (r"\bproves?\b", "indicates", "warn",
            "prove 强度过高；除非形式证明，否则用 indicates/suggests", "hedging"),
    "R11": (r"\balways\b|\bnever\b|\ball\b(?= \w+ (?:are|were|is|was))", None,
            "warn", "绝对量词容易与数据不一致，需核对", "hedging"),
    "R12": (r"\b(?:With the development of|With the rapid development of)\b",
            None, "warn", "中式开头套语；改法取决于具体动因，需改写整句", "chinglish"),
    "R13": (r"\bplay(?:s|ed)? an? (?:important|key|critical) role in\b",
            None, "warn", "宣传化表述；替换需同时调整主谓一致，需人工改写", "chinglish"),
    "R14": (r"\bmore and more\b", None, "error",
            "直译腔；increasingly 需重排语序，需人工改写", "chinglish"),
    "R15": (r"\baccording to (?:the )?(?:author|paper|literature)\b", None, "warn",
            "指代不明，应给出具体引用", "citation"),
    "R16": (r"\bthe (?:research|study) (?:shows?|finds?)\b", None,
            "warn", "主语过泛，应写明谁做了什么", "clarity"),
    "R17": (r"[ \t]{2,}", " ", "error", "多余空格", "format"),
    "R18": (r"\s+([,.;:!?])", r"\1", "error", "标点前多余空格", "format"),
    "R19": (r"([,.;:!?])(?=[A-Za-z\u4e00-\u9fff])", r"\1 ", "error", "标点后缺空格", "format"),
    "R20": (r"\b(?:in spite of the fact that)\b", "although", "warn", "冗长连词", "concision"),
    "R21": (r"\b(?:based on the fact that)\b", "because", "warn", "冗长连词", "concision"),
    "R22": (r"\b(?:it can be seen that)\b", "", "warn", "空转句式", "concision"),
    "R23": (r"\b(?:as we all know)\b", "", "error", "口语化套语，学术文本不应出现", "register"),
    "R24": (r"\b(?:firstly|secondly|thirdly)\b", None, "warn",
            "英文学术写作多用 first/second 或更具体的连接", "register"),
    "R25": (r"\b(\w+) of (\w+) of (\w+)\b", None, "warn", "连续名词化结构，考虑改为动词", "nominalization"),
}

HEDGES = {"may", "might", "could", "possibly", "likely", "suggest", "suggests", "suggested",
          "appear", "appears", "indicate", "indicates", "tend", "tends", "seem", "seems",
          "approximately", "about", "around", "relatively", "partly", "somewhat"}
BOOSTERS = {"prove", "proves", "proved", "demonstrate", "demonstrates", "establish",
            "establishes", "clearly", "obviously", "undoubtedly", "always", "never"}
NEGATIONS = {"not", "no", "none", "never", "neither", "nor", "cannot", "can't", "doesn't", "don't"}


def protect(text: str) -> tuple[str, dict[str, str]]:
    store = {}
    for i, ab in enumerate(ABBREV):
        token = f"\x00{i}\x00"
        while ab in text:
            store[token] = ab
            text = text.replace(ab, token, 1)
    return text, store


def restore(text: str, store: dict[str, str]) -> str:
    for token, ab in store.items():
        text = text.replace(token, ab)
    return text


def split_sentences(text: str) -> list[str]:
    protected, store = protect(text)
    parts = SENT_SPLIT.split(protected)
    return [restore(p.strip(), store) for p in parts if p.strip()]


def tokens_of(text: str, vocab: set[str]) -> list[str]:
    return [w for w in re.findall(r"[A-Za-z][A-Za-z\-']+", text.lower()) if w in vocab]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="draft.txt")
    ap.add_argument("--out", default="findings.json")
    ap.add_argument("--edits", default="suggested_edits.json")
    ap.add_argument("--glossary", default="", help="JSON: [{term, canonical, variants:[...]}]")
    args = ap.parse_args()

    text = Path(args.input).read_text(encoding="utf-8-sig")
    sentences = split_sentences(text)

    findings, edits = [], []
    for idx, sent in enumerate(sentences, start=1):
        sid = f"S{idx:03d}"
        for rule, (pattern, repl, severity, reason, category) in RULES.items():
            for m in re.finditer(pattern, sent, flags=re.I if rule not in ("R17",) else 0):
                span = m.group(0)
                if not span.strip():
                    continue
                findings.append({
                    "sentence": sid, "rule": rule, "category": category,
                    "severity": severity, "span": span, "reason": reason,
                    "snippet": sent[:180],
                })
                if repl is not None and severity in ("error", "warn") and rule not in ("R08", "R11"):
                    edits.append({
                        "sentence": sid, "rule": rule, "type": category,
                        "before": span, "after": re.sub(pattern, repl, span, flags=re.I),
                        "reason": reason, "auto": True,
                    })
        # sentence-level metrics used by the verifier
        findings.append({
            "sentence": sid, "rule": "M01", "category": "metrics", "severity": "info",
            "span": "", "reason": "sentence metrics",
            "metrics": {
                "words": len(sent.split()),
                "hedges": tokens_of(sent, HEDGES),
                "boosters": tokens_of(sent, BOOSTERS),
                "negations": tokens_of(sent, NEGATIONS),
            },
            "snippet": sent[:180],
        })

    # glossary consistency
    glossary = json.loads(Path(args.glossary).read_text(encoding="utf-8-sig")) if args.glossary and Path(args.glossary).exists() else []
    for idx, sent in enumerate(sentences, start=1):
        sid = f"S{idx:03d}"
        for entry in glossary:
            canon = entry["canonical"]
            # 大小写漂移：同一个词以不同大小写出现，也算不一致
            for m in re.finditer(rf"\b{re.escape(canon)}\b", sent, flags=re.I):
                if m.group(0) != canon:
                    findings.append({
                        "sentence": sid, "rule": "G01", "category": "terminology",
                        "severity": "error", "span": m.group(0),
                        "reason": f"术语大小写不统一：应为「{canon}」", "snippet": sent[:180],
                    })
                    edits.append({
                        "sentence": sid, "rule": "G01", "type": "terminology",
                        "before": m.group(0), "after": canon,
                        "reason": f"术语表规定统一为「{canon}」", "auto": True,
                    })
            # 同义变体（全称/缩写/拼写变体）
            for variant in entry.get("variants", []):
                if variant.lower() == canon.lower():
                    continue
                if re.search(rf"\b{re.escape(variant)}\b", sent, flags=re.I):
                    findings.append({
                        "sentence": sid, "rule": "G01", "category": "terminology",
                        "severity": "error", "span": variant,
                        "reason": f"术语不统一：应为「{canon}」", "snippet": sent[:180],
                    })
                    edits.append({
                        "sentence": sid, "rule": "G01", "type": "terminology",
                        "before": variant, "after": canon,
                        "reason": f"术语表规定统一为「{canon}」", "auto": True,
                    })

    payload = {
        "input": args.input,
        "sentences": [{"id": f"S{i:03d}", "text": s} for i, s in enumerate(sentences, start=1)],
        "counts": {
            "sentences": len(sentences),
            "findings": len([f for f in findings if f["rule"].startswith(("R", "G"))]),
            "auto_fixable": len(edits),
            "by_severity": {sev: sum(1 for f in findings if f["severity"] == sev)
                            for sev in ("error", "warn", "info")},
        },
        "findings": findings,
    }
    Path(args.out).write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    Path(args.edits).write_text(json.dumps({"input": args.input, "edits": edits},
                                          ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(payload["counts"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
