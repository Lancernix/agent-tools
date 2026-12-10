---
name: three-amigos
description: 用业务/开发/测试三视角把需求拆成基于例子的验收标准，并明确开放问题的归属。当需求即将进入开发、AC 有争议或缺失、评审阶段反复暴露需求误解时使用。本 skill 只发现 WHAT（要做什么），禁止用来设计 HOW（怎么做）。来源：Sahil-SS9/agent-personas 的 three-amigos-workshop，按本地档案格式适配。
---

# Three Amigos

三视角协作，把需求变成基于例子的验收标准。只回答 WHAT，不回答 HOW。

## 三视角

- **业务**（PO/BA）：带来问题、业务规则、用户目标。
- **开发**：带来可行性、约束、设计影响。
- **测试**：带来 edge case、可测性。

## 流程

1. 业务方用具体例子讲 PROBLEM——谁需要、为什么、之后能做什么（不是方案界面）。
2. 协作推导 AC，形式是**例子**：真实输入/输出对，覆盖正常路径、edge case、失败模式。
3. 时间盒：单需求 15–30 分钟。超时 → 需求太大，拆片后重开。
4. 产出必须写下来：达成一致的例子、带归属的开放问题、DoD 检查。未写下的共识不算数。

## 停止条件

- 禁止在没有写下的、基于例子的 AC 的情况下结束。
- 禁止用本 skill 设计方案——它发现 WHAT，不是 HOW。
- AC 持续无法达成一致 → 上报产品经理作为发现缺口，禁止在会上强行共识。

## 输出契约（本地适配）

与 `example-mapping` 配合：本 skill 提供三视角校验，产出同样写进 `HANDOFF.md` §1（AC + 场景）和 §4（V 清单 + 归属），不单独建文件。

## 来源

基于 [Sahil-SS9/agent-personas 的 three-amigos-workshop](https://github.com/Sahil-SS9/agent-personas/blob/main/skills/three-amigos-workshop/SKILL.md)（MIT）。上游零更新、纯 Markdown，本地仅追加输出契约。
