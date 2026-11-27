#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run real queries over the graph and show the evidence behind each answer.

Four queries are always run — they are the ones a reader actually asks:

  Q1 which datasets/tasks was a given method evaluated on?
  Q2 what values were reported for a metric (and do they disagree?)
  Q3 which methods does this one outperform?
  Q4 which relations cannot be determined (indirect evidence / dangling nodes)?

Every answer carries the edge id and the page + anchor + quote it rests on, so a
claim can be re-checked by hand.  Answers that need material the paper does not
contain are reported as 无法确定, not guessed.

    python scripts/kg_query.py --graph graph.json --out queries.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

QUERY_SPECS = [
    ("Q1", "评估覆盖", "某个方法在哪些数据集/任务上被评估过？"),
    ("Q2", "指标取值", "该指标上报了哪些数值，来源分别是哪里？"),
    ("Q3", "比较关系", "这个方法优于哪些对象？"),
    ("Q4", "证据强度", "哪些关系证据不足或悬空，不能当作结论？"),
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--graph", default="graph.json")
    ap.add_argument("--out", default="queries.json")
    ap.add_argument("--md", default="queries.md")
    args = ap.parse_args()

    g = json.loads(Path(args.graph).read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in g["nodes"]}
    edges = g["edges"]

    def label(nid: str) -> str:
        return nodes.get(nid, {}).get("label", nid)

    by_rel: dict[str, list[dict]] = {}
    for e in edges:
        by_rel.setdefault(e["relation"], []).append(e)

    results = []

    # Q1
    q1 = []
    for e in by_rel.get("evaluated_on", []):
        q1.append({
            "method": label(e["source"]), "dataset_or_task": label(e["target"]),
            "edge": e["id"], "strength": e["evidence_strength"],
            "evidence": f"p.{e['evidence']['page']} [{e['evidence']['anchor']}]",
            "quote": e["evidence"]["quote"][:160],
        })
    results.append({"id": "Q1", **{k: v for k, v in QUERY_SPECS[0][1:] and
                                   {"name": QUERY_SPECS[0][1], "question": QUERY_SPECS[0][2]}.items()},
                    "answer_count": len(q1), "answers": q1[:20],
                    "status": "ok" if q1 else "no_answer"})

    # Q2
    q2 = []
    for e in by_rel.get("reports_metric", []):
        q2.append({
            "method": label(e["source"]), "metric": label(e["target"]),
            "value": e.get("value"), "edge": e["id"],
            "evidence": f"p.{e['evidence']['page']} [{e['evidence']['anchor']}]",
            "quote": e["evidence"]["quote"][:160],
        })
    results.append({"id": "Q2", "name": QUERY_SPECS[1][1], "question": QUERY_SPECS[1][2],
                    "answer_count": len(q2), "answers": q2[:20],
                    "conflicts": g.get("conflicts", []),
                    "status": "ok" if q2 else "no_answer"})

    # Q3
    q3 = []
    for e in by_rel.get("outperforms", []):
        q3.append({"method": label(e["source"]), "outperforms": label(e["target"]),
                   "edge": e["id"],
                   "evidence": f"p.{e['evidence']['page']} [{e['evidence']['anchor']}]",
                   "quote": e["evidence"]["quote"][:160]})
    results.append({"id": "Q3", "name": QUERY_SPECS[2][1], "question": QUERY_SPECS[2][2],
                    "answer_count": len(q3), "answers": q3[:20],
                    "status": "ok" if q3 else "no_answer"})

    # Q4
    weak = [e for e in edges if e["evidence_strength"] != "direct"]
    dangling = [n for n in nodes.values()
                if not any(e["source"] == n["id"] or e["target"] == n["id"] for e in edges)]
    q4 = [{"edge": e["id"], "relation": e["relation"], "why": "证据为间接推断（indirect）",
           "evidence": f"p.{e['evidence']['page']} [{e['evidence']['anchor']}]"} for e in weak[:20]]
    q4 += [{"node": n["id"], "label": n["label"], "why": "孤立节点，没有任何边"} for n in dangling[:20]]
    results.append({"id": "Q4", "name": QUERY_SPECS[3][1], "question": QUERY_SPECS[3][2],
                    "answer_count": len(q4), "answers": q4[:20],
                    "status": "ok" if q4 else "no_finding"})

    payload = {
        "schema": "paper-kg-queries/v1",
        "graph": args.graph,
        "paper": g.get("paper", {}),
        "queries": results,
        "summary": {r["id"]: {"count": r["answer_count"], "status": r["status"]} for r in results},
    }
    Path(args.out).write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")

    md = [f"# 图谱查询结果：{g.get('paper', {}).get('title', '')[:80]}", "",
          f"图：{len(nodes)} 个节点 / {len(edges)} 条边 · 合并记录 {len(g.get('merge_log', []))} 条 · "
          f"冲突 {len(g.get('conflicts', []))} 条", ""]
    for r in results:
        md.append(f"## {r['id']} {r['name']}（{r['answer_count']} 条）")
        md.append("")
        md.append(f"> {r['question']}")
        md.append("")
        if not r["answers"]:
            md.append("_无法确定：本文没有给出可引用的证据。_")
            md.append("")
            continue
        for a in r["answers"]:
            if "method" in a:
                if "dataset_or_task" in a:
                    md.append(f"- **{a['method']}** 在 **{a['dataset_or_task']}** 上评估过 "
                              f"（{a['strength']}）· {a['evidence']}")
                elif "outperforms" in a:
                    md.append(f"- **{a['method']}** 优于 **{a['outperforms']}** · {a['evidence']}")
                else:
                    md.append(f"- **{a['method']}** 的 **{a['metric']}** = {a['value']} · {a['evidence']}")
            elif "edge" in a:
                md.append(f"- 边 {a['edge']}（{a['relation']}）：{a['why']} · {a['evidence']}")
            else:
                md.append(f"- 节点 {a['node']}「{a['label']}」：{a['why']}")
            if a.get("quote"):
                md.append(f"  - 原文：{a['quote']}")
        md.append("")
    Path(args.md).write_text("\n".join(md) + "\n", encoding="utf-8")

    print(json.dumps(payload["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
