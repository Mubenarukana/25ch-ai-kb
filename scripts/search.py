#!/usr/bin/env python3
"""索引だけを検索して、当たりの項目の1行要約だけを返す。
AIは検索窓を使わず、これで index.json を絞ってから本文を1〜3件開く。
使い方: python3 scripts/search.py 髪 断面"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def main():
    words = [w.lower() for w in sys.argv[1:]]
    if not words:
        print("検索語を指定してください"); sys.exit(1)
    index = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
    scored = []
    for e in index["entries"]:
        hay = {
            "title": (e.get("title") or "").lower(),
            "summary": (e.get("summary") or "").lower(),
            "tags": " ".join(e.get("tags") or []).lower(),
            "aliases": " ".join(e.get("aliases") or []).lower(),
            "id": (e.get("id") or "").lower(),
        }
        score = 0
        for w in words:
            if w in hay["title"]: score += 3
            if w in hay["aliases"]: score += 3
            if w in hay["tags"] or w in hay["id"]: score += 2
            if w in hay["summary"]: score += 2
        if score:
            scored.append((score, e))
    scored.sort(key=lambda x: (-x[0], -(x[1].get("votes") or 0)))
    if not scored:
        print("見つかりませんでした。タグ登録簿（tags.yaml）の別名も確認してください。")
        return
    for score, e in scored[:5]:
        print(f"{e['id']} | {e['title']} | {e['summary']} | 状態:{e['status']} 確度:{e['confidence']} 投票:{e.get('votes',0)}")

if __name__ == "__main__":
    main()
