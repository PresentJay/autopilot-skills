---
layout: page
title: "入门"
description: "介绍如何在 Codex 或 Claude Code 中安装 Autopilot、描述任务，以及何时需要持久任务记录。"
lang: zh
translation_key: getting-started
---

# 试试在新对话中继续任务

使用 Node.js 22.20 或更高版本，执行下面任一命令并选择智能体。仅安装到当前项目时，请在目标文件夹中执行。

**所有项目 · 推荐个人使用**

```sh
npx skills add PresentJay/autopilot-skills --skill autopilot -g
```

**仅当前项目**

```sh
npx skills add PresentJay/autopilot-skills --skill autopilot
```

## 保存并恢复任务

打开新对话，在 Codex 用 `$autopilot version` 或在 Claude Code 用 `/autopilot version` 确认版本为 2.2.0。也请在终端运行 `python3 --version`。

在已安装技能的空文件夹里，先像平时一样发送这条消息。

```text
在 packing.md 里写上护照。恢复时保留我的编辑并添加充电器。现在只写护照就停下。
```

**Codex**

```text
$autopilot save
```

**Claude Code**

```text
/autopilot save
```

在同一对话中保存。确认保存后，自己在 `packing.md` 中加上 `耳机`，然后在**同一文件夹的新对话**中恢复。

**Codex**

```text
$autopilot resume
```

**Claude Code**

```text
/autopilot resume
```

确认护照、耳机和充电器都在。恢复时会说明上次的检查结果、发生的变化和下一步。

请勿公开 `.autopilot.log/`。如果 Git 没有忽略它，请先查看本地排除方法再暂存文件。找不到记录时，请打开原来的文件夹。

完成一个任务后，可以在同一目录保存下一个任务。已完成的记录会保留，新任务会单独保存。

在自己的任务中试过之后，可以[分享成功接续的内容或卡住的步骤](https://github.com/PresentJay/autopilot-skills/issues/new?template=showcase.yml)。请只填写可以公开的信息。

## 什么时候需要保留记录

能在本次执行中完成的工作只读取技能入口并检查结果，不创建状态或日志文件，也不对整个工作目录计算哈希。持久记录用于跨会话交接、定期监控、用户明确要求记录或已有任务。始终保留已有暂停状态和用户修改。

普通任务会持续推进，直到完成验证、遇到阻碍、暂停或达到用户或宿主的执行限制。不会仅因到达检查点而停止。`run-once`仅运行一个检查点。跨轮次继续执行时，请明确请求宿主提供的native goal。定时执行是另一项能力。

对于明确的一次性任务，原生goal可能已经足够。Autopilot提供可复用的任务说明和工作记录。尚未证明速度或结果更好，请查看[比较结果与限制](../evidence.html)。
