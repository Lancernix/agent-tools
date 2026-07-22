# 思源笔记 CLI 一级命令速查表

每个命令一行，给出基本调用形式。详细子命令和参数请执行 `siyuan <command> --help`。

> `$WS` 代表工作空间路径，实际使用时替换为如 `~/SiYuan`。

## 文档与笔记本

| 命令 | 基本调用形式 | 说明 |
|------|-------------|------|
| `notebook` | `siyuan notebook list -w $WS` | 笔记本管理 |
| `document` | `siyuan document create --notebook <id> -w $WS` | 文档管理 |
| `dailynote` | `siyuan dailynote create --notebook <id> -w $WS` | 日记创建和追加 |

## 内容操作

| 命令 | 基本调用形式 | 说明 |
|------|-------------|------|
| `block` | `siyuan block kramdown --id <id> -w $WS` | 内容块操作 |
| `attr` | `siyuan attr get --id <id> -w $WS` | 块属性读写 |
| `outline` | `siyuan outline get --id <doc-id> -w $WS` | 文档大纲 |

## 查询

| 命令 | 基本调用形式 | 说明 |
|------|-------------|------|
| `search` | `siyuan search "关键词" -w $WS` | 全文搜索 |
| `sql` | `siyuan sql "SELECT ..." -w $WS` | SQL 查询 |
| `ref` | `siyuan ref backlinks --id <id> -w $WS` | 反向链接 |

## 元数据与资源

| 命令 | 基本调用形式 | 说明 |
|------|-------------|------|
| `tag` | `siyuan tag list -w $WS` | 标签管理 |
| `bookmark` | `siyuan bookmark list -w $WS` | 书签管理 |
| `template` | `siyuan template search -w $WS` | 模板管理 |
| `asset` | `siyuan asset unused -w $WS` | 资源文件管理 |

## 数据管理

| 命令 | 基本调用形式 | 说明 |
|------|-------------|------|
| `repo` | `siyuan repo create --memo "备注" -w $WS` | 数据快照 |
| `history` | `siyuan history list -w $WS` | 文档历史 |
| `sync` | `siyuan sync status -w $WS` | 云同步 |
| `database` | `siyuan database search -w $WS` | 数据库管理 |

## 导入导出与系统

| 命令 | 基本调用形式 | 说明 |
|------|-------------|------|
| `export` | `siyuan export md --id <id> -w $WS` | 导出 |
| `import` | `siyuan import md --file <path> --notebook <id> -w $WS` | 导入 |
| `file` | `siyuan file list --path <path> -w $WS` | 文件操作 |
| `serve` | `siyuan serve --port 6806` | HTTP 服务 |
| `workspace` | `siyuan workspace list` | 工作空间 |
| `system` | `siyuan system current-time` | 系统时间 |
| `completion` | `siyuan completion zsh` | Shell 补全 |
| `help` | `siyuan help notebook` | 帮助 |

---

需要子命令或参数详情时，执行 `siyuan <command> --help`。
