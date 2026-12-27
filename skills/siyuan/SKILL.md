---
name: siyuan
description: 在思源个人本中检索、读取、写入和核验文档与块。任何要实际调用思源工具的操作前加载，包括 memory、knowledge、project、writing 落笔，以及整理笔记、改属性、建引用、传附件。负责范围限定、命令用法、原生语法和写后核验。
---

# 思源操作

本机工具是 `siyuan` CLI（`~/.local/bin/siyuan`，符号链接到桌面端内核 `SiYuan.app/Contents/Resources/kernel/SiYuan-Kernel`，版本随桌面端升级，本轮实测过 3.8.10 与 3.8.12），直接读写工作空间数据，不依赖桌面端窗口和 6806 端口。命令统一加 `-w <工作空间>`，`-f json` 输出结构化结果，`--dry-run` 只打印不修改，`--file -` 从 stdin 读 Markdown。特殊语法见 [语法](references/syntax.md)，命令速查见 [命令](references/commands.md)。以下行为除标注外均在临时测试本中实测过。通用的思源 CLI 命令参考见同仓库的 `siyuan-cli` skill；本 skill 侧重个人本的范围限定、原生语法与写后核验。

## 先限定范围

本地映射保存工作空间路径、个人本 ID 和允许的子树。真实标识只放本地文件，不写进共享规范。

- 检索只用 `search "<词>" -n <个人本ID> --path /<子树文档ID>/ -f json`。`-n` 挡不住同一本里的 `05 Inbox`，必须叠加 `--path` 按子树排除；允许的入口是 `00 Home`、`01 Personal`、`02 Projects`、`03 Knowledge`、`04 Reading`、`99 System`，默认排除 `05 Inbox` 和整个 `Work` 本。
- 已知文档用 `document list --notebook <本ID>`、`outline get --id <文档ID>`、`block kramdown --id <文档ID>` 读取，天然在范围内。
- 按 id 读写任何块之前，先 `block get --id <id> -f json` 核对 `box` 等于个人本 ID；不等或块不存在就停止。
- 以下路径没有范围参数，默认停用：`ref backlinks`（实测会把跨本反链带出来）、`ref mentions`、`sql` 任意查询（只用于封装内查 `box`）、`tag list`（返回全工作空间标签）、`file *`（绕过块模型直接读写文件）。确需反链时在封装层按 `box` 过滤后再交给模型。
- 无法确认范围就停下，说明无法查证。不先取全库再过滤。

## 读

1. 定位：先看入口文档的 `outline get --id <文档ID>` 标题树，再用 `block children --id <父块ID> -f json` 取直接子块。`block get --id <块ID> -f json` 返回 `box`、`hPath`、`type`、`content`、`markdown`、`ial` 等元数据。
2. 读正文用 `block kramdown --id <块ID>`：保留原生引用 `((id "锚"))` 和 IAL 行，是唯一忠实的读法。`export md` 会把引用转成脚注、丢掉嵌入块，不要当读接口。
3. 检索用 `search`：`-m 0` 关键词（默认）、`-m 1` 查询语法、`-m 3` 正则。命中块带 `box` 与 `hPath`；回答时附 `hPath` 和块 id 供复查。地图没收录时按现象、同义词补搜。
4. 区分「没搜到」和「没权限」：前者说未找到，后者说无法查证。

## 写

写前重读目标；内容一致就零写入，不刷新时间戳（实测 `block update` 写同样内容也会刷新 `updated`，CLI 不去重）。写后读回正文与相邻块，确认原引用、手改文字和相邻块的 `updated` 未变。

- 新建文档：`document create --notebook <本ID> --title <标题> [--path /<父文档ID>.sy] [--markdown <md>]`，返回新文档 ID。
- 追加：`block append --parent <容器ID> --data <md>`。`--parent` 只能是文档、超级块、列表、引用块这类容器；对段落会报 `leaf block ... cannot have children`，此时改用 `block insert --parent <容器ID> --previous <前一块ID> --data <md>` 插到它后面。插到最前用 `block prepend`。一次追加多块时只返回第一个新块的 ID。
- 局部改：`block update --id <块ID> --data <md>`。只改目标块，不重建文档。
- 删除：`block delete --id <块ID>`；文档用 `document remove --id <文档ID>`。人工删掉的内容不补建；对已删 id 写入会报 `tree not found`，不要重试。
- 移动：`block move --id <块ID> --parent <容器ID> [--previous <ID>]`；文档 `document move --id <文档ID> --notebook <本ID> --path /<父文档ID>.sy`。
- 改名：`document rename --id <文档ID> --title <新标题>`。
- 没有版本条件：`block update` 只有 `--lock-type`（校验块类型），没有 CAS。写前重读、写后读回，发现被改就停；不让两个进程同时写同一块。

## 属性、引用、标签

- 块属性写在块后的 IAL 行：`{: name="…" alias="…" memo="…" bookmark="…" custom-xxx="…" style="…"}`，或用 `attr set --id <块ID> --attr custom-x=v --attr icon=1f4cc`。`attr get --id <块ID> -f json` 读回。
- 原生引用写成 `((块ID "锚文本"))`。不写锚文本会退化成 `((id 'id'))`；目标不存在时不报错、原样留成文字——写后读回确认仍是引用且目标存在。
- 标签 `#标签#`、`#父/子#` 写在正文里；`tag rename`、`tag remove` 改名或删除。
- 书签用 IAL `bookmark="…"`，或 `bookmark list`、`bookmark rename`、`bookmark remove`。
- 嵌入块 `{{块ID}}`、查询嵌入 `{{SELECT …}}`、超级块 `{{{row …}}}` / `{{{col …}}}`、调用块 `> [!NOTE]` 等见 [语法](references/syntax.md)。

## 模板、附件、导出、日记

- 模板：`template create --name <名> --file <md>`、`template search`、`template render --path <名.md> --id <块ID>` 预览、`template save-as`、`template remove`。模板变量语法未验证。
- 附件：`asset upload --id <文档ID> --file <路径>` 返回 `assets/<名>-<时间>-<ID>.<ext>`，再用 `![说明](assets/…)` 写进正文；上传本身不插入块。不要删或清理不属于本次的附件。
- 导出：`export md|html|docx|sy|md-zip|preview --id <文档ID>`。md 导出有损，只作交付，不作备份。
- 日记：`dailynote create --notebook <本ID>`、`dailynote append|prepend --notebook <本ID> --data <md>`，会在本下建 `daily note/YYYY/MM/YYYY-MM-DD` 层级。
- 导入：`import md|sy|data`。批量导入前先确认目标本与同名文档。
- 快照与历史：`repo`（create/list/diff/checkout）、`history`（list/get/rollback）、`sync` 云同步。以上未实测。

## 属性视图（AV）

AV 块在 `sql` 里 `type='av'`，kramdown 读回是 `<div data-type="NodeAttributeView" data-av-id="…" data-av-type="table"></div>` 加 IAL。CLI 只能读写已有 AV，没有创建命令。

- 新建走内核 HTTP API：`POST /api/block/appendBlock`，`dataType: "dom"`，内容 `<div data-type="NodeAttributeView" data-av-id="<新avID>" data-av-type="table" class="av"></div>`，`parentID` 填目标文档；随后调一次 `POST /api/av/renderAttributeView {"id":"<avID>"}` 初始化（首次不调会 `database not found`）。或在桌面端直接新建。API 需带 `Authorization: Token <conf.json 的 api.token>`。
- 读：`database get --av <avID> -f json` 看字段与视图；`database keys --av <avID>` 列字段；`database render --av <avID> -f json` 取行与单元格，行 ID 在 `view.rows[].id`，值在 `view.rows[].cells[].value`。
- 字段：`database key add --av <avID> --name <名> --type text|number|select|mSelect|date|url|email|phone|checkbox|…` 返回 keyID；`database key remove --av <avID> --key <keyID>`。
- 行：`database item add --av <avID> --detached --content <文本>` 建独立行，`--block <块ID>` 绑定已有块；只返回 `ok`，itemID 要从 `database render` 取。`database item update --av <avID> --key <keyID> --item <itemID> --value '<JSON>'`；`database item remove --av <avID> --ids <id1,id2>`。
- 单元格值的 JSON 按字段类型给：text `{"type":"text","text":{"content":"…"}}`，select `{"type":"select","mSelect":[{"content":"完成","color":"1"}]}`。
- 改名等视图属性 CLI 没有：`POST /api/transactions`，`doOperations` 里 `{"action":"setAttrViewName","avID":"<avID>","data":"<新名>"}`。
- `database search <名>` 实测改名后仍返回空，索引可能滞后，找 AV 用 `database get` 直接按 ID 读。

## 深链

- 块深链格式 `siyuan://blocks/<块ID>`。桌面端在 Info.plist 注册了 `siyuan` scheme，应用内复制块协议和粘贴链接都用这个格式。
- Markdown 里写 `[文字](siyuan://blocks/<块ID>)` 会原样保留，`block kramdown` 读回不变。
- 客户端收到后按块 ID 在当前打开的工作空间里找；块不属于当前工作空间时弹出「未找到 ID 为 … 的内容块」（实测）。跨工作空间的块 ID 不能互跳。

## 已知坑

- `ref backlinks -f json` 末尾多一句 `N backlink(s)`，不是纯 JSON。
- `document duplicate` 的副本会立刻出现在检索里，同一结论变多份；用完要删。
- 空目录先 `siyuan serve -w <目录>` 启动一次完成初始化，之后 CLI 可独立用。
- `sql` 没有 `sub_type` 列，块类型看 `type`。
- 对同一工作空间另起 `siyuan serve` 会和桌面端抢工作空间锁，桌面端会退出；测完即停，别和用户正在用的桌面端同时开。

## 停手条件

- 目标 `box` 不是个人本、范围无法确认、目标被人工改动或删除、引用目标不存在、写入结果不明——停下并说明，不覆盖、不重建、不重试。
- 工具不可用或没有写权限时交付 Markdown 草稿或局部差异，注明尚未写入。
