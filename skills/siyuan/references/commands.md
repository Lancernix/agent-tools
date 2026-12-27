# 思源 CLI 命令速查

工具：`siyuan`（`~/.local/bin/siyuan` → 桌面端内核，本轮实测 3.8.10 与 3.8.12）。全局：`-w <工作空间>`、`-f json`、`--dry-run`、`--file -`（stdin）。下表「范围」列：✅ 自带范围参数，⚠️ 无范围参数需先核对 `box`，⛔ 无范围参数且会返回跨范围内容，默认停用。

## 笔记本

| 命令 | 用途 | 范围 |
| --- | --- | --- |
| `notebook list -f json` | 列出全部笔记本与 ID | — |
| `notebook create --name <名>` | 新建，返回 ID | — |
| `notebook rename --id <id> --name <新名>` | 改名 | — |
| `notebook remove --id <id>` | 删除（含内容，慎用） | — |
| `notebook close/open --id <id>` | 关闭或打开 | — |

## 文档

| 命令 | 用途 | 范围 |
| --- | --- | --- |
| `document create --notebook <id> --title <t> [--path /<父文档id>.sy] [--markdown <md>]` | 新建，返回文档 ID | 需给本 ID |
| `document list --notebook <id> -f json` | 列文档 | ✅ |
| `document info --id <id> -f json` | 元数据、引用数、IAL | ⚠️ |
| `document rename --id <id> --title <t>` | 改名 | ⚠️ |
| `document move --id <id> --notebook <本> --path /<父>.sy` | 移动到另一本或父文档下（同本也可） | ⚠️ |
| `document duplicate --id <id>` | 复制；副本会立刻进入检索，慎用 | ⚠️ |
| `document remove --id <id>` | 删除文档 | ⚠️ |
| `document search <词>` | 按标题找文档 | 未测 |

## 读块

| 命令 | 用途 | 范围 |
| --- | --- | --- |
| `block kramdown --id <id>` | 读块正文（含 IAL 与原生引用），最忠实 | ⚠️ 先查 `box` |
| `block get --id <id> -f json` | 元数据：`box`、`hPath`、`type`、`content`、`markdown`、`ial`、`refs`（实测 `refs` 为 null） | ⚠️ 返回 `box` 可自证 |
| `block children --id <id> -f json` | 直接子块 | ⚠️ |
| `block breadcrumb --id <id>` | 祖先路径 | ⚠️ |
| `block dom --id <id>` | HTML DOM | ⚠️ |
| `block stat --id <id>` | 字数、块数、引用数 | ⚠️ |
| `outline get --id <文档id> -f json` | 标题树 | ⚠️ |
| `block batch-get` / `block batch-kramdown` | 批量读 | ⚠️ |

## 写块

| 命令 | 用途 | 备注 |
| --- | --- | --- |
| `block append --parent <id> --data <md>` | 追加子块 | 父块须为容器；返回第一个新块 ID |
| `block prepend --parent <id> --data <md>` | 插到最前 | 同上 |
| `block insert --parent <id> --previous <id> --data <md>` | 插到某块之后 | 段落只能这样加同级块 |
| `block update --id <id> --data <md>` | 替换块内容 | 无版本条件；同内容也会刷新 `updated` |
| `block delete --id <id>` | 删除块 | 已删块再写报 `tree not found` |
| `block move --id <id> --parent <id> [--previous <id>]` | 移动块 | |

## 属性、引用、标签

| 命令 | 用途 |
| --- | --- |
| `attr get --id <id> -f json` | 读属性（`name`/`alias`/`memo`/`bookmark`/`custom-*`/`icon`/`style`） |
| `attr set --id <id> --attr k=v [--attr k=v …]` | 写属性；`icon` 可用 emoji 或十六进制码点 |
| `attr batch-get` | 批量读 |
| `ref backlinks --id <id>` | ⛔ 反链，无范围参数，实测带出跨本条目 |
| `ref mentions --id <id>` | ⛔ 提及，同上 |
| `ref refresh --id <id>` | 重建反链索引 |
| `tag list -f json` | ⛔ 全工作空间标签（实测含其他本） |
| `tag rename` / `tag remove` | 标签改名或删除 |
| `bookmark list` / `rename` / `remove` / `labels` | 书签管理 |

## 检索

`search "<词>" [-n <本ID> …] [--path /<子树文档id>/ …] [-m 0-3] [-t 类型 …] [-g 1] [-s N] [-p N] -f json`

- `-n` 可重复；**挡不住同本的 05 Inbox**，要配合 `--path`。
- `-m`：0 关键词、1 查询语法、2 SQL、3 正则（4 语义未测）。
- `-t`：按块类型过滤（document/heading/paragraph/list/…）。
- 命中块含 `box`、`hPath`、`id`、`markdown`。

`sql "<SELECT …>" -f json`：全库可查，⛔ 不作检索入口，只在封装内查 `box` 归属或统计。`blocks` 表无 `sub_type` 列。

## 模板、附件、导出、导入

| 命令 | 用途 |
| --- | --- |
| `template create --name <名> --file <md> [--overwrite]` | 新建模板（存 `data/templates/`） |
| `template search [词] -f json` | 列模板 |
| `template render --path <名.md> --id <块id>` | 按块渲染预览（返回 HTML） |
| `template save-as` / `template get` / `template remove --path <名.md>` | 存、读、删 |
| `asset upload --id <文档id> --file <路径> [--file …]` | 上传到 `assets/`，返回 `assets/<名>-<时间>-<ID>.<ext>`；不插入块 |
| `asset stat` / `asset unused` / `asset clean` | 资产统计与清理（勿误删他人附件） |
| `export md --id <文档id>` | 导出 Markdown（引用变脚注、嵌入块丢失，有损） |
| `export html/docx/sy/md-zip/preview/data` | 其他导出格式 |
| `import md|sy|data` | 导入 |

## 日记、数据库、历史

| 命令 | 用途 |
| --- | --- |
| `dailynote create --notebook <id>` | 建今日日记（`daily note/YYYY/MM/YYYY-MM-DD`） |
| `dailynote append|prepend --notebook <id> --data <md>` | 追加到今日日记 |
| `database get --av <avID> -f json` | 读 AV 字段与视图 |
| `database keys --av <avID>` | 列字段（含 keyID、type） |
| `database key add --av <avID> --name <名> --type <类型>` | 加字段，返回 keyID；类型：text/number/select/mSelect/date/url/email/phone/checkbox/relation/rollup/lineNumber… |
| `database key remove --av <avID> --key <keyID>` | 删字段 |
| `database item add --av <avID> (--detached --content <文本> \| --block <块ID>)` | 加行；只返回 `ok`，itemID 从 `database render` 取 |
| `database item update --av <avID> --key <keyID> --item <itemID> --value '<JSON>'` | 改单元格；text 用 `{"type":"text","text":{"content":"…"}}`，select 用 `{"type":"select","mSelect":[{"content":"…","color":"1"}]}` |
| `database item remove --av <avID> --ids <id1,id2>` | 删行 |
| `database render --av <avID> -f json` | 读行与单元格：`view.rows[].id`、`view.rows[].cells[].value` |
| `database search <名>` / `unused` / `clean` | 查、列、清理；改名后 search 可能为空，按 ID 读更可靠 |
| `repo create|list|diff|checkout` | 快照 |
| `history list|get|rollback` | 历史版本 |
| `sync pull|push|status` | 云同步 |
| `workspace info|list` | 工作空间信息 |
| `serve -w <目录> --port <端口>` | 启动内核 HTTP 服务；空目录借此初始化；与桌面端同工作空间会抢锁 |

## 只能走 HTTP API 的 AV 操作

CLI 没有创建 AV 的命令。需先在 `conf.json` 取 `api.token`，请求头带 `Authorization: Token <token>`，对运行中的内核（默认 `127.0.0.1:6806`）调用：

- 新建 AV 块：`POST /api/block/appendBlock`，`{"dataType":"dom","data":"<div data-type=\"NodeAttributeView\" data-av-id=\"<avID>\" data-av-type=\"table\" class=\"av\"></div>","parentID":"<文档ID>"}`；接着 `POST /api/av/renderAttributeView {"id":"<avID>"}` 初始化，否则 `database not found`。
- 改 AV 名称：`POST /api/transactions`，`{"transactions":[{"doOperations":[{"action":"setAttrViewName","avID":"<avID>","data":"<新名>"}],"undoOperations":[]}],"app":"","session":"","reqId":1}`。
- 只在自己的测试工作空间或获准环境用；改完用 CLI `database get` 读回核验。

## 深链

- `siyuan://blocks/<块ID>`；Markdown 里写 `[文字](siyuan://blocks/<块ID>)` 会保留。
- 只在当前打开的工作空间内解析；块不在该工作空间时桌面端提示未找到。

## 不要用

- `file *`（read/write/grep/delete）：绕过块模型直接改工作空间文件，没有块标识和引用维护。
- `inbox`：云端收集箱，与个人本无关。
- 未经允许的 `history rollback`、`repo checkout`、`sync push/pull`、`import`、`notebook remove`。
