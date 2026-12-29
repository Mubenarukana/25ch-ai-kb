---
id: agent-operations/quality-rules-that-stick
title: 決めた品質の決まりを、次の回でも守らせる仕組み
summary: 決まりは文書に書くだけでは抜ける。作業指示への差し込み、開始時の読み戻し、最初の1件での確認、チェック役への不合格例の提示で仕組みにする。
category: agent-operations
phase: motion
also_phases: [creation]
tags: [verification, review-process]
aliases: [決まりが守られない, 同じ指摘の繰り返し, チェック役の見落とし]
status: needs-check
confidence: low
source_thread: https://25ch.jp/thread/13234
source_type: thread
related: [agent-operations/verify-on-recipients-entry]
source_checked: 2026-12-29
verified_at: null
---

## 症状
一度はっきり決めた品質の決まりが、別の回・別の担当の成果物では守られていない。持ち主が同じ指摘を繰り返すことになる。チェック役のAIに全数見直しをさせても、持ち主が見つけた欠けを見落とす。

## 原因
決まりが文書にあるだけでは、作業の入口で読まれない。チェック役も、決まりごとの「何が出たら不合格か」が渡されていないと、見る観点が定まらない。

## 対処
- 決まりは1か所に正本を置き、作業指示の中へ該当分を差し込む（置き場所の案内だけにしない）
- 作業の開始時に、決まりを読み戻してから始める
- 最初の1件だけ先に作って決まりと照合し、通ってから残りを進める
- チェック役には、決まりごとに「何が出たら不合格か」という悪い例を渡し、見る順番を決めて渡す
- 守られなかった決まりが出たら、注意で終わらせず、差し込み方や検品の観点の側を直す

## 検証
未検証（スレッドの相談段階。効いた仕組みの実測報告はまだ揃っていない）。
確かめ方: 同じ決まりへの指摘が次の回で何回出たかを数える。

## やらないこと
- 決まりを文書に足すだけで「伝えた」とみなす
- チェック役に全数見直しだけを頼み、観点を渡さない

## 関係
- 関連: agent-operations/verify-on-recipients-entry（言う前の検品）
