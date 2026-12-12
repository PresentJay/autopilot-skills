---
layout: page
title: "はじめに"
description: "Codex・Claude CodeにAutopilotを導入し、作業を依頼する方法と記録が必要な場合を説明します。"
lang: ja
translation_key: getting-started
---

# 新しいチャットで作業を再開する

Node.js 22.20 以降でどちらか一方を実行し、エージェントを選びます。プロジェクト用のコマンドは対象フォルダーで実行します。

**全プロジェクトで使う · 個人向け**

```sh
npx skills add PresentJay/autopilot-skills --skill autopilot -g
```

**このプロジェクトのみ**

```sh
npx skills add PresentJay/autopilot-skills --skill autopilot
```

## 作業を保存して再開する

新しいチャットで Codex は `$autopilot version`、Claude Code は `/autopilot version` を使い、2.1.0 か確認します。ターミナルで `python3 --version` も確認してください。

スキルを使える空のフォルダーで、まず通常のチャットに次のように依頼します。

```text
packing.md にパスポートを書いて。再開したら私の編集を残して充電器を追加して。今はパスポートだけ書いて止めて。
```

**Codex**

```text
$autopilot save
```

**Claude Code**

```text
/autopilot save
```

同じチャットで保存します。保存後に自分で `packing.md` に `イヤホン` を加え、**同じフォルダーの新しいチャット**で再開します。

**Codex**

```text
$autopilot resume
```

**Claude Code**

```text
/autopilot resume
```

パスポート、イヤホン、充電器が残っているか確認します。再開時に前回の結果、変更点、次の作業を表示します。

記録は `.autopilot.log/` に保存されます。Git の対象なら、ステージする前にローカルの除外方法を確認してください。記録がなければ元のフォルダーを開きます。

作業を終えたら、同じフォルダーで次の作業も保存できます。完了した記録は残し、新しい記録は別に保存します。

自分の作業で試したら、[引き継げたことや止まった箇所を共有してください](https://github.com/PresentJay/autopilot-skills/issues/new?template=showcase.yml)。公開できる内容だけを書いてください。

## 作業を記録するタイミング

今回の実行で完了できる作業はスキル本体だけを読み、成果を確認します。状態・ログファイルや作業フォルダー全体のハッシュ一覧は作りません。永続記録は次のセッションへの引き継ぎ、定期監視、明示的な記録依頼、既存ミッションに使います。既存の一時停止状態とユーザーの編集は常に保護します。

通常のミッションは、完了の確認、障害、一時停止、ユーザーまたはホストの実行上限まで続けます。チェックポイントだけを理由に停止しません。`run-once`は1回に限定します。ターンをまたぐ実行には、対応するホストのnative goalを明示的に依頼してください。予約実行は別の機能です。

明確な単発タスクでは標準のgoalで十分な場合があります。Autopilotは再利用できるミッション定義と作業記録を追加します。速度や成果の優位性は未確認です。[比較結果と制約](../evidence.html)を確認してください。
