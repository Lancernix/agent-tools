# Repository Guidelines

## 这是什么仓库

个人维护的 agent skill 与思源知识库系统仓库，只存放**自己写的**（或深度改造、作为自己维护的）东西。不 vendored 外部开源 skill，不做 fork 收藏——那是 `npx skills` 和公共生态的事。

- 当前 skill：`skill-creator`（Claude 官方版的精简改造）、`siyuan-cli`、`three-amigos`、`example-mapping`，以及知识库系统的 `memory`、`knowledge`、`writing`、`project`、`agent-config`、`siyuan`
- `siyuan-kb/`：思源个人知识库系统（通用规范、初始化骨架、样例与离线测试）
- 开源 skill 的发现与安装通过 `npx skills` 生态，常用清单记在 `OPEN-SOURCE-SKILLS.md`
- License: MIT

## 目录结构

```
skills/<name>/          # 一个 skill 一个目录
  SKILL.md              # 提示词 + YAML frontmatter（唯一必需文件）
  scripts/              # 可选：确定性脚本
  references/           # 可选：按需加载的大段资料
  assets/               # 可选：输出用模板等
siyuan-kb/              # 思源个人知识库系统（非 skill）
  AGENTS.md             # 知识库系统的运行时通用规范 v0.4
  README.md             # 系统入口与导航
  docs/ bootstrap/ examples/ adapters/ scripts/ tests/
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

## 知识库系统（siyuan-kb/）

- `siyuan-kb/AGENTS.md` 是**知识库系统运行时**的通用规范（v0.4），不是本仓库的维护约定。修改它需要用户明确授权，日常提交不能顺手改。
- 系统的六个工作流 skill（`memory`、`knowledge`、`writing`、`project`、`agent-config`、`siyuan`）放在根目录 `skills/`，随系统一起演进；`siyuan-cli` 是独立的通用 CLI 参考，与它们并存。
- 离线测试在 `siyuan-kb/` 下运行：`python3 -B tests/test_bootstrap.py`、`tests/siyuan-trial/check.py`、`tests/test_relay.py`、`tests/test_retrieval.py`，以及 `python3 -B scripts/preview.py`。改系统文件或工作流 skill 后跑一遍。
- 个人笔记本 ID、工作空间路径、凭据等本地映射不入库（见 `.gitignore` 的 `.local/`、`private/`、`*.local.json`）。

## 必守约定

- 行尾 LF，禁止提交 CRLF。
- 改完 skill 走一遍触发流程做行为验证；`siyuan-kb/` 的离线测试见上（仓库其余部分无 CI）。
- 提交信息末尾不加任何 AI 工具署名。
