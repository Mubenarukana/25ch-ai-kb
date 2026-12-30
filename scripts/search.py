#!/usr/bin/env python3
"""索引だけを検索して、当たりの項目の1行要約だけを返す。
AIは検索窓を使わず、これで index.json を絞ってから本文を1〜3件開く。

方式（2026-12-30、調査に基づく改修）:
- 日本語は文字バイグラムで割る（形態素解析もトライグラムも使わない）。索引側は1文字の語も持つ
- ランキングは BM25。欄の重み: 題名×3、別名×2、タグ（登録簿の表示名・別名を含む）×2、要約×1
- 検索語がタグ登録簿の別名・表示名に当たれば、正規のタグとその別名へ展開する
- 状態が deprecated の項目は既定で外す（--all で含める）。同点は確度→投票で並べる
使い方: python3 scripts/search.py 髪の毛 / python3 scripts/search.py 検証 段階"""
import json, math, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CJK = re.compile(r"[ぁ-んァ-ヶ一-龥々ー]")
CONF_RANK = {"high": 3, "medium": 2, "low": 1}

def tokenize(text, for_query=False):
    """英数字は単語ごと、CJKの並びはバイグラムに割る。
    索引側は1文字の語も入れる（1文字の検索語に応えるため）。
    検索側は、1文字の検索語だけその文字を使い、2文字以上はバイグラムだけで引く
    （先頭文字の一致だけで無関係な項目が当たるのを防ぐ）。"""
    tokens = []
    if not text:
        return tokens
    text = text.lower()
    run = []
    kind = None  # 'word' | 'cjk'
    def flush():
        nonlocal run, kind
        if not run:
            return
        s = "".join(run)
        if kind == "word":
            tokens.append(s)
        elif for_query:
            if len(s) == 1:
                tokens.append(s)
            else:
                for i in range(len(s) - 1):
                    tokens.append(s[i:i + 2])
        else:
            tokens.extend(list(s))
            for i in range(len(s) - 1):
                tokens.append(s[i:i + 2])
        run = []
    for ch in text:
        k = "cjk" if CJK.match(ch) else ("word" if ch.isalnum() else None)
        if k is None:
            flush(); kind = None; continue
        if kind is not None and k != kind:
            flush()
        kind = k
        run.append(ch)
    flush()
    return tokens

def load_tag_registry():
    """tags.yaml を読む: slug -> {label, aliases}、別名 -> slug の逆引きも作る。"""
    registry, alias_to_slug = {}, {}
    slug = None
    for line in (ROOT / "tags.yaml").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^- slug: (.+)$", line)
        if m:
            slug = m.group(1).strip()
            registry[slug] = {"label": "", "aliases": []}
            continue
        if slug:
            m = re.match(r"^  label: (.+)$", line)
            if m:
                registry[slug]["label"] = m.group(1).strip()
            m = re.match(r"^  aliases: \[(.*)\]$", line)
            if m:
                items = [a.strip() for a in m.group(1).split(",") if a.strip()]
                registry[slug]["aliases"] = items
    for s, info in registry.items():
        for name in [s, info["label"], *info["aliases"]]:
            if name:
                alias_to_slug[name.lower()] = s
    return registry, alias_to_slug

def expand_query(raw, alias_to_slug, registry):
    """検索語がタグの別名・表示名・slug に当たれば、正規タグと別名の語も足す。"""
    extra = []
    for word in raw.lower().split():
        slug = alias_to_slug.get(word)
        if slug:
            info = registry[slug]
            extra += [slug, info["label"], *info["aliases"]]
    return extra

def search(query, include_deprecated=False):
    index = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
    registry, alias_to_slug = load_tag_registry()
    entries = [e for e in index["entries"] if include_deprecated or e.get("status") != "deprecated"]
    docs = []
    for e in entries:
        tag_text = []
        for t in e.get("tags") or []:
            info = registry.get(t, {})
            tag_text += [t, info.get("label", ""), *(info.get("aliases") or [])]
        fields = [
            (e.get("title") or "", 3),
            (" ".join(e.get("aliases") or []), 2),
            (" ".join(tag_text), 2),
            (e.get("summary") or "", 1),
            ((e.get("id") or "").replace("-", " ").replace("/", " "), 1),
        ]
        counts = Counter()
        for text, weight in fields:
            for tok in tokenize(text):
                counts[tok] += weight
        docs.append((e, counts))
    if not docs:
        return []
    avg_len = sum(sum(c.values()) for _, c in docs) / len(docs)
    df = Counter()
    for _, c in docs:
        for tok in c:
            df[tok] += 1
    raw_tokens = set(tokenize(query, for_query=True))
    q_tokens = set(raw_tokens)
    for extra_text in expand_query(query, alias_to_slug, registry):
        q_tokens.update(tokenize(extra_text, for_query=True))
    if not q_tokens:
        return []
    k1, b = 1.5, 0.75
    scored = []
    for e, counts in docs:
        dl = sum(counts.values())
        score = 0.0
        for tok in q_tokens:
            tf = counts.get(tok, 0)
            if not tf:
                continue
            idf = math.log(1 + (len(docs) - df[tok] + 0.5) / (df[tok] + 0.5))
            score += idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * dl / avg_len))
        # 検索語（展開前）のバイグラムがどれだけ当たったか。半分未満は無関係として外す
        coverage = (len(raw_tokens & set(counts)) / len(raw_tokens)) if raw_tokens else 0
        if score > 0 and coverage >= 0.5:
            scored.append((score, e, coverage))
    scored.sort(key=lambda x: (-x[0], -CONF_RANK.get(x[1].get("confidence"), 0), -(x[1].get("votes") or 0)))
    return scored

def main():
    args = [a for a in sys.argv[1:] if a != "--all"]
    include_deprecated = "--all" in sys.argv
    if not args:
        print("検索語を指定してください"); sys.exit(1)
    scored = search(" ".join(args), include_deprecated)
    if not scored:
        print("見つかりませんでした。タグ登録簿（tags.yaml）の別名も確認してください。")
        return
    for score, e, coverage in scored[:5]:
        weak = " 弱い一致" if coverage < 0.6 else ""
        print(f"{e['id']} | {e['title']} | {e['summary']} | 状態:{e['status']} 確度:{e['confidence']} 投票:{e.get('votes',0)} 点数:{score:.1f}{weak}")

if __name__ == "__main__":
    main()
