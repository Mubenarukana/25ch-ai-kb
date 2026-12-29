---
id: 3d-modeling/headless-blender-render-checks
title: GPUなしVM・ヘッドレスでのBlender確認はCycles CPUと固定カメラレンダーで
summary: EEVEEやビューポート取得はヘッドレスで落ちたり真っ黒になりやすい。確認用はCycles CPUの低サンプル＋単純な光源、検品は固定カメラのレンダーで。
category: 3d-modeling
phase: creation
also_phases: []
tags: [blender]
aliases: [スクリーンショットが真っ黒, ヘッドレス, VMでBlender, EEVEEが落ちる]
status: needs-check
confidence: low
source_thread: https://25ch.jp/thread/13125
source_type: thread
related: [3d-modeling/blockout-and-export-roundtrip, 3d-modeling/dimension-check-three-layers, 3d-modeling/mid-pose-interference-check, 3d-modeling/model-vs-render-diagnosis]
source_checked: 2026-12-29
verified_at: null
---

## 症状
GPUのないVMやヘッドレス環境でBlenderを回すと、EEVEEやWorkbenchが描画まわりで落ちる。ビューポート取得のスクリーンショットが真っ黒で返ってくる。

## 原因
ビューポート取得は画面描画に依存するため、ヘッドレスでは黒くなりやすい。レンダラー側もGPU前提の経路が使えない。

## 対処
- 確認用レンダリングはCyclesのCPUに寄せ、サンプル数は低め、ノイズ除去は切り、光はSUNのような単純な光源にする。まず形が見えるかどうかだけ取る
- 検品は「画面を撮る」でなく「固定カメラで正面・横・斜めをレンダリングして並べる」に寄せる。レンダー結果は取得方法に左右されない
- 真っ黒でも、レンダー結果とオブジェクト数・寸法の数値が合っていれば、モデル側でなく取得側の問題と切り分けられる
- きれいな絵は別工程に分け、プレビューはシルエット確認用と割り切る

## 検証
未検証（スレッド内の実践報告に基づく）。
確かめ方: 同じシーンでビューポート取得と固定カメラレンダーを比べ、後者で形が読めるか確認する。

## やらないこと
- 黒いスクリーンショットだけを見てモデル側の異常と判断する

## 関係
- 関連: 3d-modeling/blockout-and-export-roundtrip
