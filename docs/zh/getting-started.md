---
layout: page
title: "入门"
description: "介绍如何在 Codex 或 Claude Code 中安装 Autopilot、描述任务，以及何时需要持久任务记录。"
lang: zh
translation_key: getting-started
---

# 试试在新对话中继续任务

需要 Node.js 22.20 或更高版本。在空文件夹中运行以下命令，并选择你平时使用的智能体。

```sh
npx skills add PresentJay/autopilot-skills --skill autopilot
```

用 Codex 打开同一个文件夹，发送下面这句话。如果用 Claude Code，两条消息都以 `/autopilot` 开头，恢复时发送 `/autopilot resume`。

```text
$autopilot 在 packing.md 里写一份行李清单。先写上护照，然后暂停。等我恢复任务时，添加充电器，保留我自己写的内容。
```

自己在 `packing.md` 里加一行 `耳机`。在**同一文件夹中新开一个对话**，发送下面这句话。

```text
$autopilot resume
```

打开 `packing.md`，里面应该有护照、耳机和充电器。试自己的任务时，只要换掉第一句话里的任务即可。

## 什么时候需要保留记录

能在本次执行中完成的工作只读取技能入口并检查结果，不创建状态或日志文件，也不对整个工作目录计算哈希。持久记录用于跨会话交接、定期监控、用户明确要求记录或已有任务。始终保留已有暂停状态和用户修改。

普通任务会持续推进，直到完成验证、遇到阻碍、暂停或达到用户或宿主的执行限制。不会仅因到达检查点而停止。`run-once`仅运行一个检查点。跨轮次继续执行时，请明确请求宿主提供的native goal。定时执行是另一项能力。

对于明确的一次性任务，原生goal可能已经足够。Autopilot提供可复用的任务说明和工作记录。尚未证明速度或结果更好，请查看[比较结果与限制](../evidence.html)。
