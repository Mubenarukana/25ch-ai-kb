---
id: 3d-modeling/measurement-vs-visual-check
title: 寸法の検品と見た目の検品を分ける（bpyは段階別にレビュー）
summary: 生成画像から三面図・採寸表・ポーズ仕様を作り、数値の検品と見た目の検品を別工程にする。bpyスクリプトは段階別にレビューする。
category: 3d-modeling
phase: creation
also_phases: []
tags: [blender, character-modeling, likeness, review-process]
aliases: [採寸表, 三面図から作る, スクリプトのレビュー, 検品]
status: needs-check
confidence: low
source_thread: https://25ch.jp/thread/12844
source_type: thread
source_checked: 2026-12-29
verified_at: null
related: [3d-modeling/not-resembling-three-layers, 3d-modeling/hair-cross-section]
---

## 症状
AIにモデルを作らせると、数値上は合っているのに見た目が違う、または逆に、見た目の違和感を数値で説明できず直せない。

## 原因
「数値が合っているか」と「似て見えるか」は別の検査なのに、1つの確認で済ませようとしている。

## 対処
- 生成画像から、三面図・採寸表・ポーズ仕様を先に作り、作る側の基準を固定する
- 検品を2工程に分ける: ①寸法の検品（採寸表と数値で照合）②見た目の検品（同じカメラでの重ね比べ）
- bpyスクリプトは一括で実行せず、段階別に分けてレビューしてから進める

## 検証
未検証（進め方として元スレで提示されたもの）。
確かめ方: 寸法の検品を通ったモデルでも、見た目の検品で差が出ることを確認できれば、この分離が機能している。

## やらないこと
- 寸法が合ったことをもって「完成」とする
- 長いbpyスクリプトをレビューなしに一括実行する

## 関係
- 関連: 3d-modeling/not-resembling-three-layers（見た目の検品の具体的な分け方）
