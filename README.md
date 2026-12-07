# agent-tools

个人维护的 agent skill 仓库。只放自己写的（或深度改造、作为自己维护的）skill——开源 skill 不搬进来，通过 `npx skills` 生态安装。

## 当前 skill

| skill | 说明 |
|---|---|
| `skill-creator` | Claude 官方版的精简改造：去掉 eval/benchmark/打包流程，保留创建 skill 的核心 + 本机软链约定 |
| `siyuan-cli` | 思源笔记命令行工具 |

## 本地软链

真源在本仓库，通过软链接入各 agent：

```
~/.agents/skills/<name>  →  ~/code/agent-tools/skills/<name>
~/.claude/skills/<name>  →  ../../.agents/skills/<name>
```

公司相关的 skill 不放这里，统一在 inner-source 的 `~/code/skills` 仓库。

## 开源 skill 清单

我常用的开源 skill 记录在 [OPEN-SOURCE-SKILLS.md](OPEN-SOURCE-SKILLS.md)，含来源和安装命令。换电脑时用 `npx skills add` 按表重装即可。
