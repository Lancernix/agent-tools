---
name: example-mapping
description: 把模糊需求拆成验收标准（AC）和待确认问题（V 清单）。用四色卡——规则/例子/问题——把 user story 具体化，产出 ready 判定。当需要在写方案前澄清需求、拆 AC、找 edge case、列未决问题，或审查需求文档是否可验收时使用。来源：Matt Wynne 的 Example Mapping（bsene/skills），按本地档案格式适配。
---

# Example Mapping

用 Example Mapping 把需求的验收标准具体化，产出可验收的 AC 和明确的待确认问题。讨论行为，不讨论实现。

## 四色卡

- 🟨 **Story**：需求本身，一句话说清。
- 🟦 **Rule**：验收规则 / AC，描述行为约束（做什么，不是怎么做）。
- 🟩 **Example**：具体例子，证明某条规则。必须是真实数据/具体场景，不是类别。每条规则至少一个例子。
- 🟥 **Question**：未决问题。原样记录，禁止在拆解时自行编造答案。

紧凑格式：

```text
Story: [yellow]
  Rule: [blue]
    Example: [green]
    Example: [green]
  Question / assumption: [red]
```

## 流程

1. Story 放顶部。
2. 每条验收规则 / 约束放 Story 下（蓝卡）。
3. 每条规则下挂具体例子（绿卡），含边界和失败场景。
4. 未决问题和明确假设单独记录（红卡），禁止为了推进而自造答案。
5. 发现超出需求范围的工作 → 单独拆出，不混进当前 map。

## 判定

能说清所有规则、每条都有例子、所有开放问题已解决或明确接受 → READY。否则问题保持可见，需求推迟或拆片。

时间盒：单需求 25–30 分钟。规则或问题过多 → 拆需求，不扩张 map。禁止用数量判断覆盖度。

## 输出契约（本地适配）

产出**不写四色卡文件**，直接写进需求档案：

- 蓝卡（rules + 例子）→ `HANDOFF.md` §1 的 AC 列表，每条 AC 附一个具体场景（输入 → 期望输出）。
- 红卡（questions）→ `HANDOFF.md` §4 的 V 清单，每个 V 标「阻断 / 非阻断」和归属。
  - 阻断型：影响接口签名 / 数据结构 / 口径。未清零禁止写方案。
- READY 判定 → 阻断型 V 数量是否为 0。

## 来源

基于 [bsene/skills 的 example-mapping](https://github.com/bsene/skills/tree/main/example-mapping)（Matt Wynne 方法论）。上游零更新、纯 Markdown，本地仅追加「输出契约」段对接档案格式。
