#!/usr/bin/env python3
"""検索の golden テスト。tests/golden_queries.json の検索語で、
期待する項目が上位2件に入るか（または何も当たらないか）を確かめる。
検索の仕組みを変えたら必ず通すこと。CI（validate）でも実行される。"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def run_query(q):
    out = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "search.py"), *q.split()],
        capture_output=True, text=True, cwd=ROOT,
    ).stdout
    ids = [line.split(" | ")[0] for line in out.splitlines() if " | " in line]
    return ids[:2]

def main():
    cases = json.loads((ROOT / "tests" / "golden_queries.json").read_text(encoding="utf-8"))
    failures = []
    for case in cases:
        ids = run_query(case["q"])
        if case.get("expect_none"):
            if ids:
                failures.append(f"{case['q']}: 何も当たらないはずが {ids} が当たった")
        else:
            if not any(e in ids for e in case["expect_any"]):
                failures.append(f"{case['q']}: 期待 {case['expect_any']} のどれも上位に入らない（結果: {ids}）")
    if failures:
        print(f"golden テスト失敗 {len(failures)}/{len(cases)}:")
        for f in failures:
            print(" -", f)
        sys.exit(1)
    print(f"golden テスト OK: {len(cases)} 件すべて通過")

if __name__ == "__main__":
    main()
