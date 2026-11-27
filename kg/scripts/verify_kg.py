#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check the graph against the paper and against its own schema.

  K1 node anchors   every node's surface forms carry an anchor that exists on that page
  K2 surface form   each surface form occurs verbatim in its cited block
  K3 topology       every edge endpoint exists, no self-loop, relation in vocabulary
  K4 edge evidence  the edge quote is a verbatim substring of the cited block
  K5 identity       ids are unique and contiguous; no two nodes share a normalised key
  K6 exports        graph.ttl / graph.graphml exist and contain every node and edge
  K7 queries        at least 3 queries, every referenced edge/node exists, answers non-empty
  K8 merges         every merge entry points at an existing node

    python scripts/verify_kg.py --graph graph.json --model paper_model.json \
        --queries queries.json --out verify_report.json

Exit 1 on a hard failure (K2/K4/K5).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

RELATIONS = {"uses", "evaluated_on", "outperforms", "reports_metric", "causes", "part_of"}
TYPES = {"method", "dataset", "metric", "task", "author", "result"}


def norm(text: str) -> str:
    s = re.sub(r"\s+", " ", (text or "").strip().lower())
    s = re.sub(r"[^\w\s\-\.]", "", s)
    if len(s) > 4 and s.endswith("s") and not s.endswith("ss"):
        s = s[:-1]
    return s


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--graph", default="graph.json")
    ap.add_argument("--model", default="paper_model.json")
    ap.add_argument("--queries", default="queries.json")
    ap.add_argument("--ttl", default="graph.ttl")
    ap.add_argument("--graphml", default="graph.graphml")
    ap.add_argument("--out", default="verify_report.json")
    args = ap.parse_args()

    g = json.loads(Path(args.graph).read_text(encoding="utf-8"))
    model = json.loads(Path(args.model).read_text(encoding="utf-8"))
    blocks = {b["anchor"]: b for b in model["blocks"]}
    pages = model["source"]["pages"]
    nodes = {n["id"]: n for n in g["nodes"]}
    edges = {e["id"]: e for e in g["edges"]}

    checks = {k: {"pass": True, "detail": []} for k in
              ("K1_node_anchor", "K2_surface", "K3_topology", "K4_edge_evidence",
               "K5_identity", "K6_exports", "K7_queries", "K8_merges")}

    def fail(name: str, msg: str) -> None:
        checks[name]["pass"] = False
        checks[name]["detail"].append(msg)

    for n in nodes.values():
        if n["type"] not in TYPES:
            fail("K3_topology", f"{n['id']}: unknown type {n['type']}")
        if not n.get("surface_forms"):
            fail("K1_node_anchor", f"{n['id']}: no surface form, hence no anchor")
        for sf in n.get("surface_forms", []):
            anchor = sf.get("anchor")
            page = sf.get("page")
            if anchor not in blocks:
                fail("K1_node_anchor", f"{n['id']}: unknown anchor {anchor}")
                continue
            if not (1 <= int(page or 0) <= pages) or blocks[anchor]["page"] != int(page):
                fail("K1_node_anchor", f"{n['id']}: page {page} != block page")
            if norm(sf["form"]) not in norm(blocks[anchor]["text"]):
                fail("K2_surface", f"{n['id']}: '{sf['form'][:30]}' not verbatim in {anchor}")

    for e in edges.values():
        if e["relation"] not in RELATIONS:
            fail("K3_topology", f"{e['id']}: relation {e['relation']} outside vocabulary")
        if e["source"] not in nodes or e["target"] not in nodes:
            fail("K3_topology", f"{e['id']}: dangling endpoint")
        if e["source"] == e["target"]:
            fail("K3_topology", f"{e['id']}: self-loop")
        anchor = e["evidence"]["anchor"]
        blk = blocks.get(anchor)
        if blk is None:
            fail("K4_edge_evidence", f"{e['id']}: unknown anchor {anchor}")
            continue
        if blk["page"] != e["evidence"]["page"]:
            fail("K4_edge_evidence", f"{e['id']}: page mismatch on {anchor}")
        if norm(e["evidence"]["quote"]) not in norm(blk["text"]):
            fail("K4_edge_evidence", f"{e['id']}: quote not verbatim in {anchor}")

    ids = [int(n[1:]) for n in nodes]
    if sorted(ids) != list(range(1, len(ids) + 1)):
        fail("K5_identity", "node ids are not contiguous from N0001")
    eids = [int(e[1:]) for e in edges]
    if sorted(eids) != list(range(1, len(eids) + 1)):
        fail("K5_identity", "edge ids are not contiguous from E0001")
    keys = {}
    for n in nodes.values():
        k = norm(n["label"])
        if k in keys:
            fail("K5_identity", f"{n['id']} duplicates {keys[k]} as '{n['label']}'")
        keys[k] = n["id"]

    ttl, gm = Path(args.ttl), Path(args.graphml)
    if not ttl.exists():
        fail("K6_exports", "graph.ttl missing")
    else:
        text = ttl.read_text(encoding="utf-8")
        for n in nodes:
            if f"kg:{n} " not in text:
                fail("K6_exports", f"{n} missing from ttl")
    if not gm.exists():
        fail("K6_exports", "graph.graphml missing")
    else:
        text = gm.read_text(encoding="utf-8")
        if text.count("<node ") != len(nodes) or text.count("<edge ") != len(edges):
            fail("K6_exports", "graphml node/edge counts do not match the graph")

    q = Path(args.queries)
    if not q.exists():
        fail("K7_queries", "queries.json missing")
    else:
        payload = json.loads(q.read_text(encoding="utf-8"))
        qs = payload["queries"]
        if len(qs) < 3:
            fail("K7_queries", f"only {len(qs)} queries, need >= 3")
        for item in qs:
            for a in item["answers"]:
                if "edge" in a and a["edge"] not in edges:
                    fail("K7_queries", f"{item['id']}: unknown edge {a['edge']}")
                if "node" in a and a["node"] not in nodes:
                    fail("K7_queries", f"{item['id']}: unknown node {a['node']}")
        if not any(item["answer_count"] for item in qs):
            fail("K7_queries", "no query returned any answer")

    for m in g.get("merge_log", []):
        if m.get("node") not in nodes:
            fail("K8_merges", f"merge points at unknown node {m.get('node')}")

    hard = ("K2_surface", "K4_edge_evidence", "K5_identity")
    issues = [{"check": k, "detail": v["detail"][:8],
               "severity": "hard" if k in hard else "soft"}
              for k, v in checks.items() if not v["pass"]]
    report = {
        "graph": args.graph,
        "checks": checks,
        "issues": issues,
        "passed": not any(i["severity"] == "hard" for i in issues),
        "summary": {k: ("pass" if v["pass"] else "fail") for k, v in checks.items()},
        "counts": {"nodes": len(nodes), "edges": len(edges),
                   "types": {t: sum(1 for n in nodes.values() if n["type"] == t) for t in sorted(TYPES)},
                   "relations": {r: sum(1 for e in edges.values() if e["relation"] == r)
                                 for r in sorted(RELATIONS)},
                   "merges": len(g.get("merge_log", [])), "conflicts": len(g.get("conflicts", []))},
    }
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    print(json.dumps(report["counts"], ensure_ascii=False))
    for i in issues:
        print(f"[{i['severity']}] {i['check']}: {i['detail'][0]}", file=sys.stderr)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
