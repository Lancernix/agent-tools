---
name: siyuan
description: 在思源个人本中检索、读取、写入和核验文档与块。任何要实际调用思源工具的操作前加载，包括 memory、knowledge、project、writing 落笔，以及整理笔记、改属性、建引用、传附件。负责范围限定、命令用法、原生语法和写后核验。
---

# 思源操作

本机工具是 `siyuan` CLI（`~/.local/bin/siyuan`，符号链接到桌面端内核 `SiYuan.app/Contents/Resources/kernel/SiYuan-Kernel`，版本随桌面端升级），直接读写工作空间数据，不依赖桌面端窗口和 6806 端口。命令统一加 `-w <工作空间>`，`-f json` 输出结构化结果，`--dry-run` 只打印不修改，`--file -` 从 stdin 读 Markdown，`--data-type dom` 可按 DOM 写入（默认 markdown）。特殊语法见 [语法](references/syntax.md)，命令速查见 [命令](references/commands.md)。以下行为除标注外均在临时测试本中实测过。通用的思源 CLI 命令参考见同仓库的 `siyuan-cli` skill；本 skill 侧重个人本的范围限定、原生语法与写后核验。

**每次调用都显式带 `-w`。** 不带 `-w` 时 CLI 落到默认工作空间（配置在 `~/.config/siyuan/workspace.json`），不报错也不提示，等于静默操作了另一个空间。

## 先限定范围

本地映射保存工作空间路径、个人本 ID 和允许的子树。真实标识只放本地文件，不写进共享规范。

- 检索只用 `search "<词>" -n <个人本ID> --path /<子树文档ID> -f json`。`-n` 挡不住同一本里的 `05 Inbox`，必须叠加 `--path` 按子树排除；允许的入口是 `00 Home`、`01 Personal`、`02 Projects`、`03 Knowledge`、`04 Reading`、`99 System`，默认排除 `05 Inbox` 和整个 `Work` 本。
- `--path` 的写法有讲究：不加尾斜杠（`/ID`）才是前缀匹配，**同时包含该文档自身和它的所有子文档**；加了尾斜杠（`/ID/`）只匹配子文档、**不含父文档自身**，会把父文档里的命中漏掉。要子树全量就用不带斜杠的写法。**要传完整树路径**（`/父文档ID/子文档ID`，如 `/2026…/2026…`）：只给 `/子ID`、加 `.sy` 后缀、或写子文档标题都不认，会静默返回 0 条。
- 已知文档用 `document list --notebook <本ID>`、`outline get --id <文档ID>`、`block kramdown --id <文档ID>` 读取，天然在范围内。
- 按 id 读写任何块之前，先 `block get --id <id> -f json` 核对 `box` 等于个人本 ID；不等或块不存在就停止。**带 `box` 的读命令只有 `block get`、`document get`、`outline get`（以及 `search`/`sql` 的命中行）**——`block kramdown` / `block children` / `block dom` / `block stat` / `block breadcrumb` 的输出里没有 `box`，读完不能自证归属。`block dom` 连 `box` 字段都不存在。
- 以下路径没有范围参数，默认停用：`ref backlinks`（实测会把跨本反链带出来，从别的本的块查能带出本工作空间另一本的文档，且没有 notebook/path 参数）、`ref mentions`、`sql` 任意查询（只用于封装内查 `box`）、`tag list`（返回全工作空间标签）、`file *`（绕过块模型直接读写文件）。确需反链时在封装层按 `box` 过滤后再交给模型。
- **`search -m 2`（SQL 方法）会无视 `-n` 和 `--path`**：实测传 SQL 语句时返回全库块（一万多条，`matchedBlockCount` 上万），范围参数完全不生效。这是范围泄漏，禁用；要 SQL 语义用 `sql` 命令（同样只在封装内用）。
- **移动能跨本**：`block move --parent <别的本的块>` 会把块真移进另一个笔记本；`document move --notebook <别的本>` 同理。此类写操作前必须核对目标 `box`，确认不会把内容移出个人本。实测跨本移动会刷新目标文档的 `updated`，不可逆地留下时间戳痕迹。
- 无法确认范围就停下，说明无法查证。不先取全库再过滤。

## 读

1. 定位：先看入口文档的 `outline get --id <文档ID>` 标题树（h2 以下 `name` 为空要取 `content`，深层嵌套在 `children[]` 里），再用 `block children --id <父块ID> -f json` 取直接子块。`block get --id <块ID> -f json` 返回 `box`、`hPath`、`type`、`content`、`markdown`、`ial` 等元数据——**没有 `kramdown` 字段**。`content` 是渲染后的纯文本（引用被展开成锚文本），`markdown` 保留 `((id "锚"))` 源码。
2. 读正文用 `block kramdown --id <块ID>`：保留原生引用 `((id "锚"))` 和 IAL 行，是唯一忠实的读法。`export md` 会把引用转成脚注、丢掉嵌入块，不要当读接口。
3. 批量读正文用 `block batch-kramdown --ids a,b`（返回 `{id: kramdown}` 的映射）。**`block batch-get --ids ...` 不是读正文**：它返回的是文档级元信息（rootID、name、refCount、ial），不看块内容。
4. 检索用 `search`：`-m 0` 关键词（默认）、`-m 1` 查询语法、`-m 3` 正则。`-t` 类型过滤要用全名（`document`/`heading`/`paragraph`/`listItem`/`codeBlock`），传短码 `h`/`p` 静默返回 0 条。命中块带 `box` 与 `hPath`，`type` 是 `NodeXxx` 长名；回答时附 `hPath` 和块 id 供复查。地图没收录时按现象、同义词补搜。`-m 4` 语义检索在 embedding 未启用时**静默返回空**（`blocks: []`、不报错），空结果不代表没命中。
5. 区分「没搜到」和「没权限」：前者说未找到，后者说无法查证。
6. 读命令的失败信号不一致：`block get` / `block stat` / `document info` / `outline get` 对不存在 id 报错且退出码 1；但 **`block children`、`block kramdown`、`block breadcrumb`、`block dom` 对不存在 id 退出码是 0、输出空或 `[]`**（`attr get` 返回 `{}`）。脚本不能只看退出码，要判输出是否为空。`document search` 只搜标题、全工作空间扫（和 `search` 不同，范围参数挡不住），别拿它当检索。

## 写

写前重读目标；内容一致就零写入，不刷新时间戳（实测 `block update` 写同样内容也会刷新 `updated`，CLI 不去重；时间戳是**秒级**精度，同一秒内连写两次看起来没变，隔一两秒再写就能看到变化）。写后读回正文与相邻块，确认原引用、手改文字和相邻块的 `updated` 未变。

- 新建文档：`document create --notebook <本ID> --title <标题> [--path /<父文档ID>.sy | --parent <父文档ID>] [--markdown <md>]`，返回新文档 ID。**`--path` 和 `--parent` 二选一**，同时给报 `if any flags in the group [parent path] are set none of the others can be`；给不存在的父报 `block not found`。列子文档用 `document list --notebook <本ID> --parent <文档ID>`（或 `--path /<文档ID>.sy`），不带 `--parent` 只列顶层；`--hpath` 不可用（报 `document metadata is not ready`）。**`--markdown` 里不要再写 `# 标题`**：`--title` 已经设了文档标题，正文再带一个 H1 会在文档里多出一个标题块，造成「标题 + 正文 H1」重复。`document move --path` 填的是**父文档**，不能填自己（填自己报「无法移动到该位置」）。
- 追加：`block append --parent <容器ID> --data <md>`。`--parent` 只能是文档、超级块、列表、引用块这类容器；对段落会报 `leaf block ... cannot have children`，此时改用 `block insert --parent <容器ID> --previous <前一块ID> --data <md>` 插到它后面。插到最前用 `block prepend`，或 `block insert` **不给 `--previous`**（直接插到父块最前面）；`block insert` 同样接受 `--previous`，等价于 append 到那一块后面（同文档/跨文档都可用）。一次追加多块时只返回第一个新块的 ID。`callout` 也是容器，可以 append 子块。**`block append` 不给 `--data` 会塞一个空文本段** `<div data-type="NodeText"></div>`；`--data ""` 或空 stdin 也一样，而且那块挂到的 `parentID` 会莫名指到前一个块/标题上（`block children` 里仍列在文档下），**别用空 data 追加**。同时给 `--data` 和 `--file -` 时 `--data` 优先；`--data-type` 只接受 `markdown`/`dom`（别的值报 `--data-type must be markdown or dom`）。插到某块之前用 `block insert --next <该块ID>`（实测 `--next <id>` 插在 next 块之前，`--previous <id>` 插在 previous 块之后）。
- 局部改：`block update --id <块ID> --data <md>`。只改目标块，不重建文档。`--data-type dom` 可改用 DOM 输入。**不带 `--lock-type` 时，update 能把块类型改掉**（段落→标题、标题→段落都会成功）；加 `--lock-type` 才拦住类型变化。
- 删除：`block delete --id <块ID>`；文档用 `document remove --id <文档ID>`。人工删掉的内容不补建；对已删 id 写入会报 `tree not found`，不要重试。**删块后思源会自动在文档里补一个空段落占位**（新 id），`block children` 会看到多一个空 p——原 id 没复活，但文档不一定和删之前一模一样。超级块内的子块全删光时，超级块本身会消失，文档只剩一个空段落。
- 移动：`block move --id <块ID> --parent <容器ID> [--previous <ID>]`；文档 `document move --id <文档ID> --notebook <本ID> --path /<父文档ID>.sy`。**两者都能跨本**，移动前先核对目标 `box`。
- 改名：`document rename --id <文档ID> --title <新标题>`。
- 没有版本条件：`block update` 只有 `--lock-type`（校验块类型），没有 CAS。写前重读、写后读回，发现被改就停；不让两个进程同时写同一块。

## 属性、引用、标签

- 块属性写在块后的 IAL 行：`{: name="…" alias="…" memo="…" bookmark="…" custom-xxx="…" style="…"}`，或用 `attr set --id <块ID> --attr custom-x=v --attr icon=1f4cc`。`attr get --id <块ID> -f json` 读回。
- 原生引用写成 `((块ID "锚文本"))`。不写锚文本会退化成 `((id 'id'))`；目标不存在时不报错、原样留成文字——写后读回确认仍是引用且目标存在。锚文本里的引号（`\"`）、括号、换行都能原样保留并被识别为引用（实测 `refs` 表有记录）。
- 标签 `#标签#`、`#父/子#` 写在正文里；`tag rename`、`tag remove` 改名或删除（两者成功都返回空）。**`tag remove` 会把段落里的标签字样删掉但留下零宽空格 U+200B**，读回是 `带 \u200b 的段落`，要干净文字得自己清。
- 书签用 IAL `bookmark="…"`，或 `bookmark list`、`bookmark rename`、`bookmark remove`。
- 嵌入块 `{{块ID}}`、查询嵌入 `{{SELECT …}}`、超级块 `{{{row …}}}` / `{{{col …}}}`、调用块 `> [!NOTE]` 等见 [语法](references/syntax.md)。

## 模板、附件、导出、日记

- 模板：`template create --name <名> --file <md>`、`template search`、`template render --path <名.md> --id <块ID>` 预览、`template save-as --id <文档ID> --name <名>`（**不带扩展名**，存成 `<名>.md`，内容是文档 kramdown）、`template remove`。`template get -f json` 返回 `{content, path, revision, sourceDocID}`，**改模板要 `template update --path <名.md> --revision <rev> --data <md>`**（rev 从 get 取，改完失效）。`template render` 的模板不存在报 `open .../data/templates/<名>.md: no such file or directory`；`template search` 返回 `[{path, relativePath, content}]`（content 是模板名、不含 `.md`）。
- **模板变量用 `.action{…}`，不是 `{{…}}`**：实测 `template render` 里写 `{{now | date "2006-01-02"}}` **不求值**、原样输出；正确写法是 `.action{now | date "2006-01-02"}`，会求值成当前日期。模板文件里的 `{{…}}` 会被当成普通文字。
- 附件：`asset upload --id <文档ID> --file <路径>` 返回 `assets/<名>-<时间>-<ID>.<ext>`，再用 `![说明](assets/…)` 写进正文；上传本身不插入块。不要删或清理不属于本次的附件。
- 导出：`export md|html|docx|sy|md-zip|preview --id <文档ID>`。**输出方式分三类**：`md` / `html` / `preview` 直接把内容打印到 stdout；`md-zip` / `sy` 写到 `<工作空间>/temp/export/` 并返回文件路径；`docx` 必须带 `--output <目录>`，输出的是一个**目录**，里面才是 `标题.docx`（不是单文件）。`export data` 不接受 `--id`（整空间导出）。md 导出有损（引用变脚注、嵌入块变空行），只作交付，不作备份。
- 日记：`dailynote create --notebook <本ID>`、`dailynote append|prepend --notebook <本ID> --data <md>`，会在本下建 `daily note/YYYY/MM/YYYY-MM-DD` 层级（实测 `daily note/2026/12/2026-12-30`），是三层文档。日期文档的 IAL 带 `custom-dailynote-YYYYMMDD`；再 append 同一天返回同一个文档 ID。日记目录每天 `create` 一次即可，重复调不报错。
- 导入：`import md|sy|data`。批量导入前先确认目标本与同名文档。`import md` 单文件 → 文档名取**文件名**（不含 `.md`）；**目录**导入 → 生成一个以目录名为标题的文档，其下每个文件是一个子文档（名取文件名不含扩展名）；`--path /<父文档>.sy` 可导入为子文档（`--hpath` 报 `document metadata is not ready`，别用）。`import sy` **不接受** `export sy` 产出的 zip（报 `This is not a valid .sy.zip archive`）。`import data` 吃 `export data` 的 zip（`--dry-run` 能预览）。
- 快照与历史：`repo`（create/list/diff/checkout）在**数据仓库密钥未初始化**时报 `Please initialize the data repo key first in [Settings - Account & Sync - Data repo - Data repo key]`；`history list` 参数 `-t 0-4`（0=文档名 1=内容 2=资产 3=文档ID 4=数据库）、`--op`，没生成过历史时返回 `{pageCount:0, timestamps:[], totalCount:0}`；`sync status` 返回 `{cloudName, enabled, …}`。

## 属性视图（AV）

AV 块在 `sql` 里 `type='av'`，kramdown 读回是 `<div data-type="NodeAttributeView" data-av-id="…" data-av-type="table"></div>` 加 IAL。**CLI 现在有创建命令**：`database create --notebook <本ID> --name <名> [--view table]` 能直接建 AV（读回与前面「没有创建命令」的旧记录相反，以本条为准）。

- 新建走 CLI 或内核 HTTP API：`POST /api/block/appendBlock`，`dataType: "dom"`，内容 `<div data-type="NodeAttributeView" data-av-id="<新avID>" data-av-type="table" class="av"></div>`，`parentID` 填目标文档；随后调一次 `POST /api/av/renderAttributeView {"id":"<avID>"}` 初始化（首次不调会 `database not found`）。或在桌面端直接新建。API 通常需带 `Authorization: Token <conf.json 的 api.token>`；**但临时内核没设 `accessAuthCode` 时，不带 token 也能写**（实测 `/api/block/appendBlock`、`/api/notebook/createNotebook`、`/api/query/sql` 均 code 0）——别假设 token 是强制门槛，隔离靠工作空间。
- 视图：`database view add --av <avID> --layout table|kanban|gallery|chart`（传 `grid` 报 wrong layout type）；`database view get|update|filters-set|sorts-set|group-set|layout-set` 都要同时给 `--view <viewID>` 和 `--revision <rev>`，**revision 每次改动后失效**，要重新 `view get` 再改（否则报 `view configuration changed; read it again before updating`）。filters/sorts 实测生效（渲染行数变、排序读回正确）。
- 读：`database get --av <avID> -f json` 看字段与视图；`database keys --av <avID>` 列字段；`database render --av <avID> -f json` 取行与单元格，行 ID 在 `view.rows[].id`，值在 `view.rows[].cells[].value`。**看板视图返回的是 `groups[]`+`cards[]`，没有 `rows`**；画廊/图表视图带各自配置。注意 `database get` 的顶层 `name` 是 AV 名称，`database search <名>` 改名后**照样返回 `[]`**，按名字找不可靠。
- 字段：`database key add --av <avID> --name <名> --type text|number|select|mSelect|date|url|email|phone|checkbox|…` 返回 keyID；`database key remove --av <avID> --key <keyID>`。
- 行：`database item add --av <avID> --detached --content <文本>` 建独立行，`--block <块ID>` 绑定已有块；只返回 `ok`，itemID 要从 `database render` 取。`database items add` 可批量加行（`--av` 后带多组数据），`database item add --view <viewID>` 可指定视图。`database item update --av <avID> --key <keyID> --item <itemID> --value '<JSON>'`；`database item remove --av <avID> --ids <id1,id2>`。
- 单元格值的 JSON 按字段类型给：text `{"type":"text","text":{"content":"…"}}`，select `{"type":"select","mSelect":[{"content":"完成","color":"1"}]}`。**读回的取值键按类型不同**：text 读 `value.text.content`，select 读 `value.mSelect`（不是 `select`），block 读 `value.block.content`。
- 改名等视图属性 CLI 没有：`POST /api/transactions`，`doOperations` 里 `{"action":"setAttrViewName","id":"<avID>","avID":"<avID>","data":"<新名>"}`。**`id` 和 `avID` 必须同时给**：实测只带 `avID` 时调用返回 code 0，但读回 name 仍为空，等于没改成。
- `database search <名>` 实测改名后仍返回空，索引可能滞后，找 AV 用 `database get` 直接按 ID 读。
- `database unused` 会带出**删本后残留的 AV storage 文件**：`notebook remove` 不删 `data/storage/av/` 里的 AV 文件，要 `database clean --av <avID>` 逐个定点清理（`database unused` 全工作空间无范围参数）。`database unused` 只能作参考，别拿它当清理判断依据。

## 深链

- 块深链格式 `siyuan://blocks/<块ID>`。桌面端在 Info.plist 注册了 `siyuan` scheme，应用内复制块协议和粘贴链接都用这个格式。
- Markdown 里写 `[文字](siyuan://blocks/<块ID>)` 会原样保留，`block kramdown` 读回不变。
- 客户端收到后按块 ID 在当前打开的工作空间里找；块不属于当前工作空间时弹出「未找到 ID 为 … 的内容块」（实测）。跨工作空间的块 ID 不能互跳。

## 已知坑

- **`type` 字段有三种形态**：`block get` 返回 `NodeParagraph` / `NodeHeading` 这类节点名；`block children` 和 `sql` 返回短码 `p` / `h`。不能直接拿两种结果比较。
- `ref backlinks -f json` 末尾多一句 `N backlink(s)`，不是纯 JSON，脚本要截断。
- `-f json` 的输出形态不统一：有的返回**裸 id 字符串**（`notebook create`、`document create`、`block delete`、`notebook remove`），有的返回 `{"id": …}`（`block append/prepend/insert`），有的返回 `ok`（`attr set`、`block move`、`database item add/update/remove`），只有查询类才是纯 JSON 数组/对象。解析时按命令分别处理，别统一 `json.loads`。
- `document duplicate` 的副本会立刻出现在检索里，同一结论变多份；用完要删。
- `notebook close` 之后 `document list` 会报错（退出码 1），但 `search` 和 `block append` 不拦——**关本不是停止写入的保护**，别把它当作隔离手段。`document list` 关本后也不返回文档。
- `document get` 是文档级 `block get`（带 box/hPath/path）；`document info` 没有 box，别拿它核对归属。
- `asset stat --path` 必须给具体文件路径（如 `assets/<文件名>`），只写 `assets` 目录会报 `path is not under an assets directory`；`asset unused` 全工作空间扫、无范围参数。
- `asset create-html` 生成 html 资产并插入 iframe 块（块的 kramdown 是 `<iframe sandbox="allow-scripts" src="assets/xxx.html?iframe=true" ...>`，`type` 是 `iframe`）；`import md` 导入后文档标题取文件名。`image list` 要 `--document <文档ID>`（不是 `--id`）：返回 `{documentId, images:[{kind, path, documentId}]}`。`bazaar installed --pkg-type` 必填且是**复数值** `plugins|widgets|themes|icons|templates`（单数/`all` 报枚举错）；`skill list` 返回 `"no skills available"`；`flashcard list-review-sets`、`get-stats` 可用。
- 空目录先 `siyuan serve -w <目录>` 启动一次完成初始化，之后 CLI 可独立用。
- **`sql` 是只读的**：非 `SELECT` 报 `SQL statement is not a read-only query`（`DESCRIBE`/`PRAGMA` 都被挡，看表结构用 `sql schema`）；参数以 `--` 开头会被当成 flag（报 `unknown flag`）。`sql schema` 打印全部表结构（`blocks`/`spans`/`attributes`/`assets`/`refs`）与类型短码清单（`-f json` 也只给字符串）。`spans.type` 是空格分隔 token（`textmark strong`、`textmark block-ref`、`textmark tag`、`textmark code`…）。`sql -l N` 截断时 stderr 会提示 `use LIMIT and OFFSET to paginate`。**`sql` 的计数可能偏大**：实测同一 `root_id` 下出现过同一 `id` 重复 5 行（sort 相同），`count(*)` 494 而 `count(DISTINCT id)` 才 120，一次 `block update` 后索引重建即恢复一致（换新本各种操作都复现不出）；对块数等统计以 `block children`/`.sy` 为准，`sql` 只当参考。
- `block batch-kramdown -f json` 的字典**不含不存在的 id**（普通输出才有 `--- id ---` + `(not found)`）；`block children` 的每项只有 `id/type/content/markdown`——**没有 `subType`**（`block get` 才有；列表项会带 `subType`，段落 `block children` 返回 `[]`）；`block get` 完整字段：`box/path/hPath/id/rootID/parentID/name/alias/memo/tag/content/fcontent/markdown/folded/type/subType/refText/refs/defID/defPath/ial/children/depth/count/refCount/sort/created/updated/riffCardID/riffCard`；`document info` 是 `id/rootID/name/refCount/subFileCount/refIDs/ial/icon/attrViews`（无 box）。`block get`/`block update` 对已删块报 `tree not found`；`document rename`/`remove` 不存在报 `tree not found`。`-w` 给不存在的目录报 `Error: directory not found: <路径>`（退出码 1）。
- `--dry-run` 覆盖：`block delete/move/update`、`attr set`、`notebook create`、`document create`、`import data` 都有 `[dry-run] Would …` 且不落盘（`database create` 只打泛化 `[dry-run] Would run siyuan database create`）。`workspace list` 不受 `-w` 影响，列的是**全部已注册空间**；`workspace info` 才是当前 `-w` 空间。
- 对同一工作空间另起 `siyuan serve` 会和桌面端抢工作空间锁，桌面端会退出；测完即停，别和用户正在用的桌面端同时开。`siyuan serve` 还会改写 `~/.config/siyuan/workspace.json`（把 `-w` 的路径记进去），之后不带 `-w` 的调用就会默认落到那个空间。

## 停手条件

- 目标 `box` 不是个人本、范围无法确认、目标被人工改动或删除、引用目标不存在、写入结果不明——停下并说明，不覆盖、不重建、不重试。
- 移动类操作（`block move` / `document move`）的目标 `box` 不等于个人本时停下——它真的会把块移进别的本。
- 工具不可用或没有写权限时交付 Markdown 草稿或局部差异，注明尚未写入。
