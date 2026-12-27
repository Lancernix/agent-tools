# 思源个人知识与记忆工作区

仓库 v0.3 · 通用规范 v0.4 · knowledge 修订版 · 其余四个工作流 v0.1 · siyuan 操作 skill v0.1

本目录是 [agent-tools](../README.md) 仓库里的思源个人知识库系统：通用规范、工作流 skill、初始化骨架、样例与离线测试。工作流 skill 放在仓库根目录的 [`skills/`](../skills)，本目录只保留规范、文档与测试。

**下一位 Agent 先读[设计讨论与交接](docs/DESIGN-HANDOFF.md)的第 0、8、9 节。** 此版补充了[500 条虚构资料的检索试验](docs/RETRIEVAL.md)，可以在不接触个人笔记的情况下使用。

[四轮接力与一次复测](docs/RELAY.md)｜ 一次更正看起来没错，单独检索引文时却可能取回已失效的旧结论。附修订前后两份实际差异及独立复跑方法。

**先打开 [个人首页](bootstrap/pages/home.md)，体验初始化后能怎么读。** 想看填入内容后的样子，从[虚构地图](examples/map.md)开始。两套文档彼此隔离。本目录不连接真实思源，也不会自动安装、导入或改写客户端配置。

## 给接手的 Agent

> 先读本目录 AGENTS.md 和 docs/DESIGN-HANDOFF.md 的第 0、8、9 节，再按需看 docs/BOOTSTRAP.md 与 adapters/README.md。检查现有思源工具能否先限定个人本再检索，执行离线预览和测试。本轮仅做只读盘点。请给出目标客户端的发现方式、七个入口的映射建议、冲突和最小实测步骤。不要自动改通用规范、动真实笔记或推送配置。获准在隔离副本试验后，只按 bootstrap/manifest.json 建页，完成引用核验后再试 memory 与 knowledge。

## 导航

| 任务 | 入口 |
| --- | --- |
| 理解全局行为边界 | [七项通用约定](AGENTS.md) |
| 预览或初始化文档树 | [初始化步骤](docs/BOOTSTRAP.md) · [清单](bootstrap/manifest.json) · [九类模板](bootstrap/pages/templates.md) |
| 用虚构样例看成品 | [九类对照表](docs/EXAMPLES.md) |
| 维护个人信息和知识库 | [memory](../skills/memory/SKILL.md) · [knowledge](../skills/knowledge/SKILL.md) |
| 操作思源：范围、语法、命令、核验 | [siyuan](../skills/siyuan/SKILL.md) · [siyuan-cli](../skills/siyuan-cli/SKILL.md) |
| 写作、项目概览和配置管理 | [writing](../skills/writing/SKILL.md) · [project](../skills/project/SKILL.md) · [agent-config](../skills/agent-config/SKILL.md) |
| 在客户端试用 | [适配记录](adapters/README.md) · [行为验收](tests/skills-acceptance.md) |
| 追溯原设计 | [实施方案 T0–T5](docs/IMPLEMENTATION.md) · [初期验收情境](tests/CHECKS.md) |
| 检查完成情况 | [交接与未验证项](docs/STATUS.md) |

## 本地快速检查

在 `siyuan-kb` 目录下运行，使用 Python 3.9 或更高版本。以下命令仅使用标准库，不需要思源、网络或凭据。Windows 可将 python3 换成 py -3。

```sh
python3 -B scripts/preview.py
python3 -B tests/test_bootstrap.py
python3 -B tests/siyuan-trial/check.py
python3 -B tests/test_relay.py
python3 -B tests/test_retrieval.py
```

预览只输出计划。四组离线测试分别覆盖文档结构、虚构数据的局部读写、接力验收工具与检索试题生成及判分。若想交给 Agent 验证真实检索，请把测试答案留在准备端，另开新会话。

## 使用约定

- 由客户端加载通用规范（本目录 `AGENTS.md`）及相关工作流（仓库根 `skills/`）。实施方案、样例、测试和整棵笔记树都不应随每轮会话注入。
- 本目录只保存初始化骨架。模板调整不表示需要重写使用中的个人笔记。个人标识、会话、凭据及本地差异留在仓库外。
- 目录随 agent-tools 仓库维护，提交历史见仓库。接入已有项目先检查同名文件。若要初始化私有仓库，先确认忽略项和拟提交内容。
