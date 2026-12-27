# agent-tools

个人维护的 agent skill 与思源知识库系统仓库。只放自己写的（或深度改造、作为自己维护的）东西——开源 skill 不搬进来，通过 `npx skills` 生态安装。

## 目录

| 目录 | 内容 |
|---|---|
| `skills/` | 可安装的 agent skill，一个目录一个（见下表） |
| `siyuan-kb/` | 思源个人知识库系统：通用规范、初始化骨架、样例与离线测试，入口见 [siyuan-kb/README.md](siyuan-kb/README.md) |

## 当前 skill

| skill | 说明 |
|---|---|
| `skill-creator` | Claude 官方版的精简改造：去掉 eval/benchmark/打包流程，保留创建 skill 的核心 + 本机软链约定 |
| `siyuan-cli` | 思源笔记命令行工具（通用 CLI 参考） |
| `three-amigos` | 业务/开发/测试三视角把需求拆成验收标准，只回答 WHAT |
| `example-mapping` | 用四色卡把需求拆成 AC 与待确认问题 |
| `memory` | 思源个人本：查找、合并、纠正或遗忘个人资料与偏好 |
| `knowledge` | 思源个人本：实践文章、领域地图与双链 |
| `writing` | 第一人称随笔写作与风格提炼 |
| `project` | 项目概览与接手 |
| `agent-config` | 个人 agent 配置维护与跨客户端适配 |
| `siyuan` | 思源个人本操作：范围限定、原生语法、AV 与深链、写后核验 |

`memory`、`knowledge`、`writing`、`project`、`agent-config`、`siyuan` 属于 `siyuan-kb/` 知识库系统，随系统一起演进；其余为独立 skill。

## 本地软链

真源在本仓库，通过软链接入各 agent：

```
~/.agents/skills/<name>  →  ~/code/agent-tools/skills/<name>
~/.claude/skills/<name>  →  ../../.agents/skills/<name>
```

公司相关的 skill 不放这里，统一在 inner-source 的 `~/code/skills` 仓库。

## 开源 skill 清单

我常用的开源 skill 记录在 [OPEN-SOURCE-SKILLS.md](OPEN-SOURCE-SKILLS.md)，含来源和安装命令。换电脑时用 `npx skills add` 按表重装即可。
