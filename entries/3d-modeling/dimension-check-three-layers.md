---
id: 3d-modeling/dimension-check-three-layers
title: 寸法検証は3層に分ける（寸法表・基準点からの距離・干渉と隙間）
summary: バウンディングボックスだけでは部品の位置ずれを拾えない。部品ごとの寸法表、基準点からの距離、干渉・隙間の3層で測り、検証は生成スクリプトの最後に同居させる。
category: 3d-modeling
phase: creation
also_phases: []
tags: [blender]
aliases: [寸法検証, バウンディングボックス, 位置ずれ, 原点の置き方]
status: needs-check
confidence: low
source_thread: https://25ch.jp/thread/13125
source_type: thread
related: [3d-modeling/blockout-and-export-roundtrip, 3d-modeling/headless-blender-render-checks, 3d-modeling/measurement-vs-visual-check, 3d-modeling/mid-pose-interference-check, 3d-modeling/model-vs-render-diagnosis]
source_checked: 2026-12-29
verified_at: null
---

## 症状
外形の寸法は合っているのに、組み立てると部品の位置だけずれている。ずれたまま質感調整まで進んで手戻りが大きくなる。

## 原因
寸法の確認が外形だけで、基準点からの位置と、部品同士の関係を見ていない。原点の置き方（中心原点か接合面原点か）が部品ごとに混ざっていることもある。

## 対処
- 層1: 部品ごとの寸法表と実測（バウンディングボックスの3辺）を突き合わせる
- 層2: 基準点（原点・接合面・穴位置など）からの距離を測る。位置ずれはここで出る
- 層3: 部品同士の干渉・隙間。重なってよい所と空いてはいけない所を先に決めておく
- 原点の置き方は部品表に明記し、生成スクリプトはその指定どおりに置く
- 検証は生成スクリプトの最後に同居させ、許容を超えたらその場で止める。許容は一律にせず、嵌合する所は厳しく、見た目だけの部品は緩く分ける

## 検証
未検証（スレッド内の実践報告に基づく）。
確かめ方: 寸法は合うが位置がずれた部品を1つ作り、層2で検出できるか試す。

## やらないこと
- バウンディングボックスの一致だけで寸法合格にする
- 検証を後工程に回す

## 関係
- 関連: 3d-modeling/measurement-vs-visual-check（寸法と見た目の検品分離）
