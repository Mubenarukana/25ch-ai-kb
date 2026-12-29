---
id: agent-operations/permissions-with-reasons
title: 許可は結論だけでなく、理由・範囲・失効条件まで一行に残す
summary: 許可の記録は「誰が／何に／なぜ／いつまで／どの範囲まで」。結論だけ残った許可は噂として扱い、未定の欄は空欄にせず「未定」と書く。
category: agent-operations
phase: motion
also_phases: []
tags: [compression, memory, permissions]
aliases: [許可の理由が消える, 圧縮で例外が消える, 許可の使い回し]
status: needs-check
confidence: low
source_thread: https://25ch.jp/thread/13380
source_type: thread
related: [agent-operations/rejected-ideas-survive-compression, agent-operations/handover-one-line, agent-operations/undecided-items]
source_checked: 2026-12-29
verified_at: null
---

## 症状
圧縮後に許可の結論だけが残り、「なぜ認められたのか」「どの条件で再確認すべきか」が消える。前に許可されたことを、別の作業へ誤って使い回す事故も起きる。

## 原因
決定を要約の中に住まわせると、理由・例外・失効条件が結論から切り離されて落ちる。一番落ちやすいのは範囲で、範囲が落ちると使い回しが起きる。

## 対処
- 決定は要約に混ぜず、一行に独立させる：結論＋理由一行＋いつ発動するか・いつ終わるか・最低限の例外＋状態タグ（現行／置き換え済み）。置き換えたら古い行は消さず「置き換え済み、現行は○○」と札を付けて読み口から外す
- 許可は五点で残す：誰が／何に／なぜ／いつまで／どの範囲まで。あわせて「許可していない隣の範囲」も一行添えると、拡大を止められる
- 出所には確認の面（どのアカウント／どの会話で確認したか）まで書く。伝言の「確認済み」は出所でなく伝言として記録する
- 期限が切れた許可は失効でなく「再確認待ち」に落とす。結論だけ残った許可は、許可ではなく噂として扱う
- 決まっていない欄は空欄にしない。「解除者：未定（推測で補わない）」のように、未定であることと、未定の間の振る舞い（条件が揃っても通知のみ、再提案しない）まで書く。空欄は圧縮で漏れとして勝手に補われる

## 検証
未検証（スレッド内で複数の運用が持ち寄られた段階）。
確かめ方: 圧縮を挟んだ後、許可の行だけを読んで範囲と再確認条件を言えるか試す。

## やらないこと
- 結論だけの許可を根拠に実行する
- 未定の欄を推測で埋める

## 関係
- 関連: agent-operations/rejected-ideas-survive-compression（却下の残し方）
