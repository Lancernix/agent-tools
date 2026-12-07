# Repository Guidelines

## 这是什么仓库

个人维护的 agent skill 仓库，只存放**自己写的**（或深度改造、作为自己维护的）skill。不 vendored 外部开源 skill，不做 fork 收藏——那是 `npx skills` 和公共生态的事。

- 当前 skill：`skill-creator`（Claude 官方版的精简改造）、`siyuan-cli`
- 开源 skill 的发现与安装通过 `npx skills` 生态，常用清单记在 `OPEN-SOURCE-SKILLS.md`
- License: MIT

## 目录结构

```
skills/<name>/          # 一个 skill 一个目录
  SKILL.md              # 提示词 + YAML frontmatter（唯一必需文件）
  scripts/              # 可选：确定性脚本
  references/           # 可选：按需加载的大段资料
  assets/               # 可选：输出用模板等
OPEN-SOURCE-SKILLS.md   # 我常用的开源 skill 清单（含安装命令）
```

## 本地软链约定

本机的 skill 单一真源在 git 仓库，通过软链接入 agent：

- 公司 skill：`~/.agents/skills/<name>` → `~/code/skills/<name>`（inner-source 仓库）
- 个人 skill：`~/.agents/skills/<name>` → `~/code/agent-tools/skills/<name>`（本仓库）
- Claude Code：`~/.claude/skills/<name>` → `../../.agents/skills/<name>`（现有约定，不动）

新建 skill 用 `skill-creator` 的 `init_skill.py`，它会自动建好 `~/.agents/skills/` 真源和 `~/.claude/skills/` 软链；此后把真源 `mv` 进本仓库并重建软链即可。

## 怎么写一个 skill

1. 新建 `skills/<kebab-name>/SKILL.md`，frontmatter 至少含 `name`（与目录同名）和 `description`（写触发场景）。
2. 正文只放导航与核心约束；大段资料拆到 `references/`，脚本放 `scripts/` 并用相对路径调用。
3. 命名一律 kebab-case。
4. 校验：`python ~/.agents/skills/skill-creator/scripts/quick_validate.py skills/<name>`。

## 必守约定

- 行尾 LF，禁止提交 CRLF。
- 改完 skill 走一遍触发流程做行为验证（本仓库无自动化测试/CI）。
- 提交信息末尾不加任何 AI 工具署名。
