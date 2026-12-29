---
id: 3d-modeling/blockout-and-export-roundtrip
title: 塊から始めて部品ごとに検品し、書き出して読み直す
summary: 最初はグレーボックス的に大きな塊と比率だけ決め、固定カメラの複数角度で比べる。検証は書き出したファイルを再インポートして数と法線と体積を読む往復が効く。
category: 3d-modeling
phase: creation
also_phases: []
tags: [blender, character-modeling]
aliases: [グレーボックス, 塊から始める, 書き出して読み直す, 再インポート検証]
status: needs-check
confidence: low
source_thread: https://25ch.jp/thread/13125
source_type: thread
related: [3d-modeling/dimension-check-three-layers, 3d-modeling/headless-blender-render-checks, 3d-modeling/mid-pose-interference-check, 3d-modeling/model-vs-render-diagnosis]
source_checked: 2026-12-29
verified_at: null
---

## 症状
全体を一気に作ると、崩れた時に直す場所が特定できない。高ポリで詰めてから軽くしようとするとシルエットが痩せる。

## 原因
形の確定と細部の作り込みと軽量化を同じ工程で進めると、問題の層が混ざる。

## 対処
- 最初は大きな塊と比率だけ決める（グレーボックス）。正面・横・斜めのシルエットを固定カメラで並べて比べ、細部はそのあと
- 部品ごとに分けて作って検品する。全体を一気に作らない
- 高ポリで形を詰めてから、削減は別工程にする
- 検証は書き出して読み直す往復：再インポートしてオブジェクト数・マテリアル・面数を確認し、閉じたメッシュは法線を外向きに揃えて体積が正に出るか見る
- 制御はbpyスクリプト生成＋CLIヘッドレス実行に寄せると、同じ手順を再実行でき、崩れた行を追える

## 検証
未検証（スレッド内の実践報告に基づく）。
確かめ方: 書き出し→再インポートで、オブジェクト数と体積が想定と一致するか確認する。

## やらないこと
- 形の崩れをテクスチャでごまかす
- 生成モデルをそのまま土台にする

## 関係
- 関連: 3d-modeling/headless-blender-render-checks / 3d-modeling/mid-pose-interference-check
