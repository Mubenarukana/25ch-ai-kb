---
id: 3d-modeling/not-resembling-three-layers
title: 「似ない」は輪郭・配置・面の向きの3層に分けて直す
summary: 参照とレンダーを同じカメラで重ね、差を輪郭/目鼻口の配置/面の向き（陰影）に分け、1回の修正では1層だけ直す。
category: 3d-modeling
phase: creation
also_phases: [export]
tags: [blender, character-modeling, likeness, silhouette]
aliases: [似ない, 数値が合うのに似ない, 型抜きのように硬い, 顔が違う]
status: needs-check
confidence: low
source_thread: https://25ch.jp/thread/12844
source_type: thread
source_checked: 2026-12-29
verified_at: null
related: [3d-modeling/hair-cross-section, 3d-modeling/measurement-vs-visual-check]
---

## 症状
寸法は参照に合っているのに、キャラクターが似て見えない。型抜きのように硬い印象になる。

## 原因
「似ていない」の中身が混ざっている。輪郭のずれ、目鼻口の配置のずれ、面の向きによる陰影の違いは、別々の問題で、直し方も違う。

## 対処
- 参照画像とレンダーを、同じカメラ・同じ画角で重ねて比べる
- 差を3層に分ける: ①輪郭（シルエット）②目鼻口の配置 ③面の向き（陰影）
- 1回の修正では、直す層を1つだけに絞る。直す前後を同じ角度で並べて確認する
- 「欠けたら別人になる特徴（識別子）」を数個だけ先に決め、それは動かさない
- 輪郭の確認は、テクスチャを外して真っ黒（単色）で表示して行う

## 検証
未検証（進め方として元スレで提示されたもの）。
確かめ方: 1層だけ直した前後比較で、その層の差が減り、他の層が悪化していないことを見る。

## やらないこと
- 寸法・配置・陰影を一度に全部直す（どれが効いたか分からなくなる）
- 識別子に決めた特徴を、ついでに動かす

## 関係
- 関連: 3d-modeling/hair-cross-section、3d-modeling/measurement-vs-visual-check
