# 常用开源 skill 清单

换电脑时用这里的命令重装常用 skill。只记我实际在用的，以及确认好用、准备装的；发现新的好 skill 就追加一行。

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
| `dingtalk-*`（8 个，精简） | 钉钉官方 CLI `dws`（v1.0.71） | `dws skill setup --mode multi --target claude-code` + 精简步骤 | 只保留 aisearch / aitable / chat / contact / doc / drive / minutes / shared。其余 8 个（wiki/mail/calendar/todo/tag/aicard/event/misc）用不上，已从 `~/.agents/skills/` 移走 |
| `playwright-cli` | `microsoft/playwright-cli` | `skills` | 浏览器自动化、网页测试、Playwright 测试 |
| `playwright-component-testing` | `microsoft/playwright` | `skills` | React/Vue 组件隔离测试（story gallery 方式） |
| `playwright-trace` | `microsoft/playwright` | `skills` | 命令行检查 Playwright trace 文件 |
| `writing-for-agents` | `mattpocock/skills` | 手动装（`skills add` 克隆 GitHub 时网络失败，直接用 web_fetch 拿到原文写入） | 写给 agent 看的文档的方法论：context pointer、两种负载、completion criteria、leading words、negation。写/改 skill、AGENTS.md 时触发 |
| `shuorenhua`（说人话） | `MrGeDiao/shuorenhua` | `skills` | 中文去 AI 味首选：保事实、分场景、改完可直接发，支持只审稿不改文。**已装 2026-12-09** |
| `humanizer` | `blader/humanizer` | `skills` | 英文去 AI 味标杆（78k star）：基于维基百科 26 种 AI 写作模式，盲测 16/16 胜出，可喂写作样本匹配语气。待装（个人电脑） |
| `lieflat-less-ai-tone` | `larashero3-dotcom/lieflat-less-ai-tone` | `skills` | 中文去 AI 味语料实测派（10k star）：520 万字语料 + 100+ 指标，先出检测报告再改写复测，不凭语感乱删。待装（个人电脑） |
| `ui-taste` | `https://uizze.sh/`（用 `skills add https://uizze.sh/`） | `skills` | 个人电脑用：让 AI 生成的 UI 去 slop，9 条反模式法则 + 15+ playbook，免费核心够用，付费 MCP 只是素材补给。待装 |
| `web-design-guidelines` | `vercel-labs/agent-skills` | `skills` | 个人电脑用：Vercel 官方 Web Interface Guidelines 审查，输出 `file:line`，查无障碍/性能/排版规范，只报不改。待装 |
| `guizang-ppt-skill` | `op7418/guizang-ppt-skill` | `skills` | 单文件 HTML 横向翻页 PPT，杂志风/瑞士风两套视觉 + 演讲者模式。**已装 2026-12-16**，改为手动触发（SKILL.md 加了 `disable-model-invocation: true`）；`skills update` 会覆盖该字段，升级后须重新加 |
| `pretty-mermaid` | `imxv/Pretty-mermaid-skills` | 手动装（`skills add` 克隆失败，HTTP2 报错；改用逐文件 curl 下载 + `npm install`） | Mermaid 源码 → 精致 SVG/PNG/ASCII，15 套主题、无需浏览器。**已装 2026-12-18**，手动触发（加了 `disable-model-invocation: true`）；升级后须重新加该字段 |

## 批量重装（换电脑时）

```bash
# 钉钉 skill（官方 CLI 内嵌，非 skills）
MISE_NPM_PROVENANCE=false mise use -g 'npm:dingtalk-workspace-cli@latest'
dws skill setup --mode multi --target claude-code
# 精简：dws 的 --exclude 是 additive（不删已存在的），且 upgrade 会全量覆盖重装，
# 所以每次装/升级后手动移走用不上的 8 个（备份在 ~/.dws/skill-backups/）：
cd ~/.agents/skills
for s in wiki mail calendar todo tag aicard event misc; do
  mv "dingtalk-$s" "$(mktemp -d ~/.dws/skill-backups/XXXXXX)/dingtalk-$s" 2>/dev/null || true
done
# 剩下 8 个：aisearch aitable chat contact doc drive minutes shared

# Playwright 三件套
skills add microsoft/playwright-cli --skill playwright-cli -g -a codex -a claude-code -y
skills add microsoft/playwright --skill playwright-component-testing --skill playwright-trace -g -a codex -a claude-code -y

# writing-for-agents：手动装（skills add 克隆 GitHub 常因网络失败）
# 从 https://github.com/mattpocock/skills/tree/main/skills/productivity/writing-for-agents
# 取 SKILL.md + SKILL-MECHANICS.md 原文，放到 ~/.agents/skills/writing-for-agents/，
# 再软链到 ~/.claude/skills/writing-for-agents

# 查更新 / 一键更新（只动 skills 装的，不碰 git 仓库和 dws 托管的）
skills check -g
skills update -g -y
```

## 个人电脑候选（2026-12 调研，待装）

```bash
# 去 AI 味（shuorenhua 已装，下面两个待装）
skills add blader/humanizer -g -a codex -a claude-code -y
skills add larashero3-dotcom/lieflat-less-ai-tone -g -a codex -a claude-code -y

# UI（个人电脑用，公司项目不需要）
skills add https://uizze.sh/ --skill ui-taste -g -a codex -a claude-code -y
skills add vercel-labs/agent-skills --skill web-design-guidelines -g -a codex -a claude-code -y

# 网页 PPT（已装；重装后要手动加回 disable-model-invocation: true 才不会自动触发）
skills add op7418/guizang-ppt-skill --skill guizang-ppt-skill -g -a codex -a claude-code -y
```

## pretty-mermaid 手动安装（skills add 克隆失败时的备用方案）

`skills add imxv/pretty-mermaid-skills --skill pretty-mermaid` 在该网络下 clone 报 HTTP2 / Empty reply 失败，但 raw.githubusercontent.com 和 API 可用，逐文件下载：

```bash
DEST="$HOME/.agents/skills/pretty-mermaid"
BASE="https://raw.githubusercontent.com/imxv/Pretty-mermaid-skills/main"
mkdir -p "$DEST"
# 下载 SKILL.md、scripts/*.mjs、references/*.md、assets/example_diagrams/*.mmd、package.json 等运行必需文件
# 再装依赖（beautiful-mermaid + @resvg/resvg-js）：
cd "$DEST" && npm install --no-audit --no-fund
# 建 Claude Code 软链：
ln -sfn ../../.agents/skills/pretty-mermaid ~/.claude/skills/pretty-mermaid
# 手动触发：在 SKILL.md frontmatter 加 disable-model-invocation: true
```

## 记录约定

- 来源写 `owner/repo`，靠 `skills find <关键词>` 可查到
- 每行写清「为什么常用」，不只是功能名
- 不记录公司 skill，不记录已 fork 到自己仓库的 skill
