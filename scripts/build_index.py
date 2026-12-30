#!/usr/bin/env python3
"""entries/ の frontmatter から index.json を自動生成する。
索引は派生物。正本は entries/ の Markdown。手で index.json を編集しない。
frontmatter はこの雛形で使う単純な形式だけを解釈する（PyYAML不要）。"""
import datetime, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def split_flow_list(inner):
    """[a, "b, c"] のような並びを、引用符の中のカンマでは割らずに分ける。"""
    parts, cur, quoted = [], "", False
    for ch in inner:
        if ch == '"':
            quoted = not quoted
            cur += ch
        elif ch == "," and not quoted:
            parts.append(cur); cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur)
    return [p.strip().strip('"') for p in parts if p.strip()]

def parse_frontmatter(text):
    """(frontmatter辞書, 重複したキーの一覧) を返す。キーの重複は黙って上書きしない。"""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, []
    fm, dups = {}, []
    for line in m.group(1).splitlines():
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        key, val = key.strip(), val.strip()
        if " #" in val and not val.startswith('"'):
            val = val.split(" #", 1)[0].rstrip()
        if key in fm:
            dups.append(key)
            continue
        if val.startswith("[") and val.endswith("]"):
            fm[key] = split_flow_list(val[1:-1])
        elif val in ("null", ""):
            fm[key] = None
        else:
            fm[key] = val.strip('"')
    return fm, dups

def real_date(value):
    """YYYY-MM-DD の形で、実在し、未来でない日付か。"""
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(value or "")):
        return False
    try:
        d = datetime.date.fromisoformat(str(value))
    except ValueError:
        return False
    return d <= datetime.date.today()

def count_votes():
    votes, problems = {}, []
    vdir = ROOT / "votes"
    for f in sorted(vdir.glob("*.jsonl")):
        seen = set()
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except Exception:
                problems.append(f"votes/{f.name}:{i}: JSONとして読めない")
                continue
            voter = rec.get("voter")
            if voter in seen:
                problems.append(f"votes/{f.name}:{i}: 同じ投票者の重複投票 {voter}")
            seen.add(voter)
            votes[f.stem.replace("--", "/", 1)] = votes.get(f.stem.replace("--", "/", 1), 0) + 1
    return votes, problems


def bigrams(text):
    t = "".join((text or "").split())
    return {t[i:i+2] for i in range(len(t) - 1)} if len(t) >= 2 else set()

def duplicate_warnings(entries):
    """重複の疑いを警告する（自動で落とすのではなく、人の確認用）。
    - 同じ出典URLで、関係（related / duplicate_of）が宣言されていない組み合わせ
    - 題名＋要約の文字2-gram類似度が高い組み合わせ"""
    warns = []
    for i, a in enumerate(entries):
        for b in entries[i+1:]:
            rel = set(a.get("related") or []) | set(b.get("related") or [])
            linked = b["id"] in rel or a["id"] in rel or a.get("duplicate_of") == b["id"] or b.get("duplicate_of") == a["id"]
            if a.get("source_thread") and a.get("source_thread") == b.get("source_thread") and not linked:
                warns.append(f"同じ出典で関係が未宣言: {a['id']} / {b['id']}（別項目なら related を、重複なら duplicate_of を付ける）")
            ga, gb = bigrams((a.get("title") or "") + (a.get("summary") or "")), bigrams((b.get("title") or "") + (b.get("summary") or ""))
            if ga and gb:
                sim = len(ga & gb) / len(ga | gb)
                if sim >= 0.35:
                    warns.append(f"内容が近い疑い（類似度 {sim:.2f}）: {a['id']} / {b['id']}")
    return warns

def main():
    entries, tags = [], {}
    votes, vote_problems = count_votes()
    problems = []
    warnings = []
    registered = set(re.findall(r"^- slug: (.+)$", (ROOT / "tags.yaml").read_text(encoding="utf-8"), re.M))
    categories = re.findall(r"^- slug: (.+)$", (ROOT / "categories.yaml").read_text(encoding="utf-8"), re.M)
    phases = re.findall(r"^- slug: (.+)$", (ROOT / "phases.yaml").read_text(encoding="utf-8"), re.M)
    seen_ids = set()
    for path in sorted((ROOT / "entries").rglob("*.md")):
        fm, dup_keys = parse_frontmatter(path.read_text(encoding="utf-8"))
        rel = path.relative_to(ROOT / "entries").as_posix()
        for k in dup_keys:
            problems.append(f"{rel}: frontmatter のキー {k} が重複している（後ろの値で黙って消えるため不可）")
        for req in ("id", "title", "summary", "category", "phase", "tags", "status"):
            if not fm.get(req):
                problems.append(f"{rel}: 必須項目 {req} がない")
        if fm.get("id") and fm.get("category") and fm["id"] != f"{fm['category']}/{path.stem}":
            problems.append(f"{rel}: id {fm['id']} が置き場所（{fm['category']}/{path.stem}）と一致しない")
        if fm.get("id") and fm["id"] in (fm.get("related") or []):
            problems.append(f"{rel}: related に自分自身が入っている")
        if fm.get("summary") and len(fm["summary"]) > 100:
            warnings.append(f"{rel}: 要約が {len(fm['summary'])} 字で目安（100字まで）を超えている")
        cat = fm.get("category")
        if cat not in categories:
            problems.append(f"{rel}: 未登録の大分類 {cat}")
        if cat and not rel.startswith(cat + "/"):
            problems.append(f"{rel}: 置き場所が大分類 {cat} と一致しない")
        if cat and fm.get("id") and not fm["id"].startswith(cat + "/"):
            problems.append(f"{rel}: id が大分類 {cat} で始まっていない")
        if fm.get("phase") and fm["phase"] not in phases:
            problems.append(f"{rel}: 未登録の工程 {fm.get('phase')}")
        for p in fm.get("also_phases") or []:
            if p not in phases:
                problems.append(f"{rel}: 未登録の also_phases {p}")
        if fm.get("id") in seen_ids:
            problems.append(f"{rel}: id が重複 {fm.get('id')}")
        seen_ids.add(fm.get("id"))
        if fm.get("source_type") not in ("thread", "official", "book", "own-test", "other"):
            problems.append(f"{rel}: source_type が未登録の値 {fm.get('source_type')}（thread/official/book/own-test/other）")
        if fm.get("status") not in ("needs-check", "verified", "deprecated"):
            problems.append(f"{rel}: status が未登録の値 {fm.get('status')}（needs-check/verified/deprecated）")
        if fm.get("confidence") not in ("low", "medium", "high"):
            problems.append(f"{rel}: confidence が未登録の値 {fm.get('confidence')}（low/medium/high）")
        if fm.get("source_type") == "thread" and not re.match(r"^https://25ch\.jp/thread/\d+$", str(fm.get("source_thread") or "")):
            problems.append(f"{rel}: source_type が thread なのに source_thread が 25ch.jp のスレッドURLでない: {fm.get('source_thread')}")
        if fm.get("source_type") in ("official", "book", "own-test", "other") and not str(fm.get("source_url") or fm.get("source_thread") or "").startswith("https://"):
            problems.append(f"{rel}: 出典のURL（source_url）がない")
        if not real_date(fm.get("source_checked")):
            problems.append(f"{rel}: source_checked が実在する日付（YYYY-MM-DD、未来でない）でない: {fm.get('source_checked')}")
        if fm.get("status") == "verified" and not fm.get("verified_at"):
            problems.append(f"{rel}: status が verified なのに verified_at がない")
        if fm.get("verified_at") and not real_date(fm.get("verified_at")):
            problems.append(f"{rel}: verified_at が実在する日付でない: {fm.get('verified_at')}")
        if fm.get("status") == "deprecated" and not fm.get("duplicate_of"):
            problems.append(f"{rel}: status が deprecated なのに行き先（duplicate_of）がない")
        body = path.read_text(encoding="utf-8").split("---", 2)[-1]
        heads = re.findall(r"^## (.+)$", body, re.M)
        expected = ["症状", "原因", "対処", "検証", "やらないこと", "関係"]
        if heads != expected:
            problems.append(f"{rel}: 見出しが固定の6つ（症状/原因/対処/検証/やらないこと/関係）と一致しない: {heads}")
        else:
            sections = re.split(r"^## .+$", body, flags=re.M)[1:]
            for name, content in zip(expected, sections):
                if not content.strip():
                    problems.append(f"{rel}: 節「{name}」が空")
        for t in fm.get("tags") or []:
            if t not in registered:
                problems.append(f"{rel}: 未登録タグ {t}")
            tags.setdefault(t, []).append("entries/" + rel)
        entries.append({
            "id": fm.get("id"), "title": fm.get("title"), "summary": fm.get("summary"),
            "category": fm.get("category"),
            "phase": fm.get("phase"), "also_phases": fm.get("also_phases"),
            "tags": fm.get("tags"), "aliases": fm.get("aliases"),
            "status": fm.get("status"), "confidence": fm.get("confidence"),
            "source_url": fm.get("source_url"), "source_thread": fm.get("source_thread"),
            "source_type": fm.get("source_type"),
            "related": fm.get("related"), "duplicate_of": fm.get("duplicate_of"),
            "path": "entries/" + rel,
        })
    for e in entries:
        for target in e["related"] or []:
            if target not in seen_ids:
                problems.append(f"{e['id']}: related の相手が存在しない: {target}")
        if e.get("duplicate_of") and e["duplicate_of"] not in seen_ids:
            problems.append(f"{e['id']}: duplicate_of の相手が存在しない: {e['duplicate_of']}")
    for vid in votes:
        if vid not in seen_ids:
            problems.append(f"votes: 存在しない項目への投票がある: {vid}")
    cat_counts = {c: sum(1 for e in entries if e["category"] == c) for c in categories}
    # related は片方向の宣言でよい。索引では双方向に扱う（逆向きを補う）
    rel_sets = {e["id"]: set(e["related"] or []) for e in entries}
    for e in entries:
        for target in e["related"] or []:
            if target in rel_sets:
                rel_sets[target].add(e["id"])
    for e in entries:
        e["related"] = sorted(rel_sets[e["id"]])
    for e in entries:
        e["votes"] = votes.get(e["id"], 0)
    problems += vote_problems
    index = {"docs": {"read": "READ.md", "edit": "CONTRIBUTING.md"}, "categories": cat_counts, "entries": entries, "tags": {k: tags[k] for k in sorted(tags)}}
    for c in categories:
        grouped = {p: [e["id"] for e in entries if e["category"] == c and (e["phase"] == p or p in (e["also_phases"] or []))] for p in phases}
        sub = {"category": c, "phases": grouped,
               "entries": [e for e in entries if e["category"] == c]}
        (ROOT / f"index-{c}.json").write_text(json.dumps(sub, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (ROOT / "index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"entries: {len(entries)}  tags: {len(tags)}  index.json: {(ROOT/'index.json').stat().st_size} bytes")
    for w in duplicate_warnings(entries):
        print("警告（重複の疑い）:", w)
    for w in warnings:
        print("警告:", w)
    if problems:
        print("問題:"); [print(" -", p) for p in problems]; sys.exit(1)
    print("検証OK: 問題なし")

if __name__ == "__main__":
    main()
