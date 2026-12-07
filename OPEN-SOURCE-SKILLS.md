# 常用开源 skill 清单

换电脑时用这里的命令重装常用 skill。只记我实际在用的；发现新的好 skill 就追加一行。

安装统一走 `npx skills`，目标 agent 指定 `codex + claude-code`——前者让 skill 落到 `~/.agents/skills/`，后者让 CLI 自动建 `~/.claude/skills/` 软链：

```bash
npx skills add <来源> --skill <skill名> -g -a codex -a claude-code -y
```

公司 skill 不放这里，它们在 inner-source 的 `~/code/skills` 仓库。

## 清单

| skill | 来源 | 用途 |
|---|---|---|
| `playwright-cli` | `microsoft/playwright-cli` | 浏览器自动化、网页测试、Playwright 测试 |
| `playwright-component-testing` | `microsoft/playwright` | React/Vue 组件隔离测试（story gallery 方式） |
| `playwright-trace` | `microsoft/playwright` | 命令行检查 Playwright trace 文件 |

## 批量重装（换电脑时）

```bash
# Playwright 三件套
npx skills add microsoft/playwright-cli --skill playwright-cli -g -a codex -a claude-code -y
npx skills add microsoft/playwright --skill playwright-component-testing --skill playwright-trace -g -a codex -a claude-code -y

# 查更新 / 一键更新（只动 CLI 装的 skill，不碰 git 仓库里的）
npx skills check -g
npx skills update -g -y
```

## 记录约定

- 来源写 `owner/repo`，靠 `npx skills find <关键词>` 可查到
- 每行写清「为什么常用」，不只是功能名
- 不记录公司 skill，不记录已 fork 到自己仓库的 skill
