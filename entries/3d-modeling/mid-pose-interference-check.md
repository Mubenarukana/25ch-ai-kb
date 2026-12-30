---
id: 3d-modeling/mid-pose-interference-check
title: 途中姿勢の干渉は、接近する区間だけ細かく刻んで見る
summary: 完成姿勢だけでなく途中姿勢のめり込みを見る。まず0/50/100で当たりを付け、部品同士が近づく区間だけ刻みを細かくし、最小距離を角度と一緒に記録する。
category: 3d-modeling
phase: creation
also_phases: [motion]
tags: [blender, character-modeling]
aliases: [めり込み, 干渉チェック, 途中姿勢, ピボット, 食い込む, 突き抜け]
status: needs-check
confidence: low
source_thread: https://25ch.jp/thread/13125
source_type: thread
related: [3d-modeling/blockout-and-export-roundtrip, 3d-modeling/dimension-check-three-layers, 3d-modeling/headless-blender-render-checks, 3d-modeling/model-vs-render-diagnosis]
source_checked: 2026-12-29
verified_at: null
---

## 症状
完成姿勢では通るのに、曲げる途中で部品同士がめり込む。後から外板を削っても直らない。

## 原因
見た目を盛る前に、ピボットと親子関係と可動範囲が固定されていない。静止画の確認だけでは途中の破綻が出ない。

## 対処
- 見た目を盛る前に、箱モデルでピボットと親子関係を固定し、座標・左右・回転軸・可動範囲を表で固定する
- 干渉の確認は一律に細かく刻まない。まず0/50/100の3点（または可動域を15〜20度刻み）で当たりを付け、部品同士の距離が一番近づく区間だけ5度刻み程度まで寄せる
- 接近ペアごとに最小距離を角度とセットで記録する。次に形を直した時「直った／悪化した」が角度単位で言える
- 固定カメラでは奥行き方向のめり込みが隠れるので、接近ペアだけ真横と真上も足す
- 行きと帰りで同じ角度を比べ、往復で残る姿だけを合格にする

## 検証
未検証（スレッド内の実践報告に基づく）。
確かめ方: 接近ペアの最小距離の記録が、形を直す前後でどう変わったか比べる。

## やらないこと
- 全角度を細かく撮って枚数だけ増やす（見る側が疲れて見落とす）

## 関係
- 関連: 3d-modeling/blockout-and-export-roundtrip
