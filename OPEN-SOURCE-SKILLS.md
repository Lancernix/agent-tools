# 常用开源 skill 清单

换电脑时用这里的命令重装常用 skill。只记我实际在用的；发现新的好 skill 就追加一行。

`skills` CLI 用 mise 全局安装（`MISE_NPM_PROVENANCE=false mise use -g 'npm:skills@latest'`），命令直接用 `skills`，不要每次 `npx`。

安装分两种：

- **有原生安装器的**（如钉钉 dws）：走官方安装器，不用 `skills`
- **其余**：走 `skills`，指定 `codex + claude-code`——前者让 skill 落到 `~/.agents/skills/`，后者让 CLI 自动建 `~/.claude/skills/` 软链

```bash
skills add <来源> --skill <skill名> -g -a codex -a claude-code -y
```

公司 skill 不放这里，它们在 inner-source 的 `~/code/skills` 仓库。

## 清单

| skill | 来源 | 安装方式 | 用途 |
|---|---|---|---|
| `dingtalk-*`（16 个） | 钉钉官方 CLI `dws`（v1.0.66+） | `dws skill setup --mode multi --target claude-code` | 钉钉全产品操作：文档、群聊、日历、通讯录、AI 表格、审批等。官方 skill 内嵌在 CLI 里，`dws upgrade` 时自动更新。显式指定 target 避免 dws 再创建无关 agent 目录 |
| `playwright-cli` | `microsoft/playwright-cli` | `skills` | 浏览器自动化、网页测试、Playwright 测试 |
| `playwright-component-testing` | `microsoft/playwright` | `skills` | React/Vue 组件隔离测试（story gallery 方式） |
| `playwright-trace` | `microsoft/playwright` | `skills` | 命令行检查 Playwright trace 文件 |

## 批量重装（换电脑时）

```bash
# 钉钉 skill（官方 CLI 内嵌，非 skills）
dws upgrade
dws skill setup --mode multi --target claude-code

# Playwright 三件套
skills add microsoft/playwright-cli --skill playwright-cli -g -a codex -a claude-code -y
skills add microsoft/playwright --skill playwright-component-testing --skill playwright-trace -g -a codex -a claude-code -y

# 查更新 / 一键更新（只动 skills 装的，不碰 git 仓库和 dws 托管的）
skills check -g
skills update -g -y
```

## 记录约定

- 来源写 `owner/repo`，靠 `skills find <关键词>` 可查到
- 每行写清「为什么常用」，不只是功能名
- 不记录公司 skill，不记录已 fork 到自己仓库的 skill
