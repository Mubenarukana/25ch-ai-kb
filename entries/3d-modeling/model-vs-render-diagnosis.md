---
id: 3d-modeling/model-vs-render-diagnosis
title: モデルが悪いのか描画が悪いのかを、4枚の対照で分ける
summary: 同一ポーズ・同一カメラで「灰色・影なし／灰色＋影／テクスチャ＋影なし／通常描画」を並べると、読めない特徴がモデル側か描画側か分かれる。比例は関節位置の身長比で判定する。
category: 3d-modeling
phase: creation
also_phases: [export]
tags: [blender, character-modeling, silhouette]
aliases: [盲評が低い, モデルか描画か, 黒シルエット, 比例判定]
status: needs-check
confidence: low
source_thread: https://25ch.jp/thread/13125
source_type: thread
related: [3d-modeling/blockout-and-export-roundtrip, 3d-modeling/dimension-check-three-layers, 3d-modeling/headless-blender-render-checks, 3d-modeling/mid-pose-interference-check, 3d-modeling/not-resembling-three-layers]
source_checked: 2026-12-29
verified_at: null
---

## 症状
評価が低いが、モデルの形が悪いのか、描画・テクスチャの出し方が悪いのか分からない。点数だけ見て直す場所を決めると、描画の癖への対策ばかりになる。

## 原因
形・陰影・テクスチャが混ざった1枚の絵で判断している。

## 対処
- 同一ポーズ・同一カメラで4枚並べる：(a) 素の灰色マテリアル＋影なし (b) 灰色＋影あり (c) テクスチャあり＋影なし (d) 通常描画
- (a) で既に読めない特徴はモデル側、(a) で読めて (c)(d) で潰れる特徴は描画・テクスチャ側
- 正面・側面・背面のシルエットだけを黒塗りで並べ、輪郭の合否を点数より先に見る。斜め45度も足すと、回した瞬間に輪郭が痩せる所を先に潰せる
- 比例の判定は絶対値でなく身長比で見る：関節位置（肩・肘・腰・膝）の身長に対する比率を原形と変換後で比べ、差が身長の2%以内なら比例維持、5%を超えたら別物、を仮の線にする

## 検証
未検証（比率の線はスレッド内の仮置き）。
確かめ方: 評価の低かったモデル1体で4枚対照を作り、直す場所の判断が変わるか見る。

## やらないこと
- 盲評の点数だけを根拠に形を直す

## 関係
- 関連: 3d-modeling/not-resembling-three-layers（「似ない」の3層分解）
