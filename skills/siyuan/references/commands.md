# 思源 CLI 命令速查

工具：`siyuan`（`~/.local/bin/siyuan` → 桌面端内核）。全局：`-w <工作空间>`、`-f json`、`--dry-run`、`--file -`（stdin）、`--data-type dom`（按 DOM 写）。**每次都要带 `-w`**：不带时落到 `~/.config/siyuan/workspace.json` 里的默认空间，静默不报错。`--dry-run` 所有写命令通用：返回 `[dry-run] Would …` 不落盘。下表「范围」列：✅ 自带范围参数，⚠️ 无范围参数需先核对 `box`，⛔ 无范围参数且会返回跨范围内容，默认停用。

## 笔记本

| 命令 | 用途 | 范围 |
| --- | --- | --- |
| `notebook list -f json` | 列出全部笔记本与 ID；关闭的本带 `closed:true` 仍在列表里 |
| `notebook create --name <名>` | 新建，返回 ID |
| `notebook rename --id <id> --name <新名>` | 改名；返回裸 id |
| `notebook remove --id <id>` | 删除（含内容，慎用）；本里 AV 的 storage 数据文件**不会自动删**，会留在 `data/storage/av/` 并出现在 `database unused` 里 |
| `notebook close --id <id>` | 关闭；之后 `document list --notebook` 报退出码 1「查询笔记本失败」，但 `search`/`block append` 还能用（不拦） |
| `notebook open --id <id>` | 重新打开 |

## 文档

| 命令 | 用途 | 范围 |
| --- | --- | --- |
| `document create --notebook <id> --title <t> [--path /<父文档id>.sy \| --parent <父文档id>] [--markdown <md>]` | 新建，返回文档 ID；`--markdown` 里别带 `# 标题`（会多出一个 H1 块）；**`--path` 与 `--parent` 互斥**（同时给报 `if any flags in the group [parent path] are set none of the others can be`）；不存在的父报 `block not found` | 需给本 ID |
| `document list --notebook <id> [-f json] [--parent <文档id>] [--path /<文档id>.sy]` | 列文档；默认只列**顶层**，带 `--parent`/`--path` 列**子文档**；**本被 `notebook close` 后返回退出码 1「查询笔记本失败」**；每项含 `path`/`name`/`id`/`subFileCount`，**没有 `hPath`**；`--hpath` 不可用（`document metadata is not ready`） | ✅ |
| `document info --id <id> -f json` | 字段只有 `id`/`rootID`/`name`/`refCount`/`subFileCount`/`refIDs`/`ial`/`icon`/`attrViews`（**无 `box`**） | ⚠️ |
| `document get --id <id> -f json` | 文档级 `block get`：带 `box`/`hPath`/`path`，字段同 `block get` 全量 | ⚠️ 返回 `box` 可自证 |
| `document rename --id <id> --title <t>` | 改名；返回裸 id；不存在报 `tree not found` | ⚠️ |
| `document move --id <id> --notebook <本> --path /<父>.sy` | 移动到另一本或父文档下（同本也可）；`--path` 填**父文档**，不能填自己（填自己报「无法移动到该位置」） | ⚠️ **可跨本，先核 box** |
| `document duplicate --id <id>` | 复制；副本标题带 `(Duplicated <时间>)`；副本会立刻进入检索，慎用 | ⚠️ |
| `document remove --id <id>` | 删除文档；不存在报 `tree not found` | ⚠️ |
| `document search <词>` | 按**标题**找文档（不搜正文）；返回 `title`/`hPath`/`path`/`box`；全工作空间扫，⛔ 无范围参数，命中可能跨本 | ⛔ |

## 读块

| 命令 | 用途 | 范围 |
| --- | --- | --- |
| `block kramdown --id <id>` | 读块正文（含 IAL 与原生引用），最忠实；**不存在 id 时退出码 0 且输出空** | ⚠️ 先查 `box` |
| `block get --id <id> -f json` | 元数据，完整字段：`box/path/hPath/id/rootID/parentID/name/alias/memo/tag/content/fcontent/markdown/folded/type/subType/refText/refs/defID/defPath/ial/children/depth/count/refCount/sort/created/updated/riffCardID/riffCard`（`refs` 实测为 null）。**无 `kramdown` 字段**；`content` 是渲染后纯文本，`markdown` 保留 `((id "锚"))` 源码；自带 `box` 可自证（**`outline get` 也带**） | ⚠️ 返回 `box` 可自证 |
| `block children --id <id> -f json` | 直接子块；每项只有 `id/type/content/markdown`（**没有 `subType`**，列表项才有 `subType`）；段落返回 `[]`；**不带 `box`**；不存在 id 时退出码 0 且输出空 | ⚠️ |
| `block breadcrumb --id <id>` | 祖先路径；不存在 id 退出码 0 返回 `[]` | ⚠️ |
| `block dom --id <id>` | HTML DOM；**不带 `box`**；不存在 id 退出码 0 且输出空 | ⚠️ |
| `block stat --id <id>` | 字数、块数、引用数；**不带 `box`**；不存在 id 退出码 1「document not found or empty」 | ⚠️ |
| `outline get --id <文档id> -f json` | 标题树；**带 `box`**（每个节点都有）；只给 h1 的 `name`（h2 以下的 `name` 为空，要取 `content`）；子标题在 `blocks[]`，更深的嵌套在 `children[]`；不存在 id 退出码 1 | ⚠️ 返回值含 `box` |
| `block batch-kramdown --ids a,b` | 批量读正文；`-f json` 返回 **`{id: kramdown}` 字典**，**不存在的 id 不出现在字典里**（普通输出才打 `--- id ---` + `(not found)`） | ⚠️ |
| `block batch-get --ids a,b` | 批量读**文档级元信息**（数组），不是块正文；不存在的 id 返回 `null` | ⚠️ |

## 写块

| 命令 | 用途 | 备注 |
| --- | --- | --- |
| `block append --parent <id> --data <md>` | 追加子块 | 父块须为容器（文档/列表/引述/callout/超级块…）；返回第一个新块 ID。**`--data` 可不给**：不给时塞进一个 `<div data-type="NodeText"></div>` 空文本段；`--data ""` 或空 stdin 同理，**且该块的 `parentID` 会挂到前一块/标题上**（`block children` 仍列在文档下）——别用空 data。**`--data` 和 `--file -` 同时给时 `--data` 优先**；`--file -` 单独用读 stdin。`--data-type` 只接受 `markdown`/`dom`。父块不存在报 `parent block not found` |
| `block prepend --parent <id> --data <md>` | 插到最前 | 同上 |
| `block insert --parent <id> (--previous <id> \| --next <id>) --data <md>` | `--previous` 插到该块**之后**，`--next` 插到该块**之前** | 段落只能这样加同级块；**`--previous` 可不给，不给时插到父块最前面**（等同 prepend）；`--next` 实测确实插在 next 块之前 |
| `block update --id <id> --data <md>` | 替换块内容 | 无版本条件；同内容也会刷新 `updated`；**不带 `--lock-type` 时可改块类型**（段落→标题、标题→段落），带则报 `type is locked`；`--data-type dom` 可用；对已删块报 `tree not found` |
| `block delete --id <id>` | 删除块 | 删后思源自动补一个空段落占位（新 id）；超级块子块删光时超级块本身消失；已删块再写报 `tree not found` |
| `block move --id <id> --parent <id> [--previous <id>]` | 移动块 | ⚠️ **可跨本，先核 box**；带 `--previous` 插到该块之后（同文档/跨文档都行） |

## 属性、引用、标签

| 命令 | 用途 |
| --- | --- |
| `attr get --id <id> -f json` | 读属性（`name`/`alias`/`memo`/`bookmark`/`custom-*`/`icon`/`style`）；不存在 id 返回 `{}` |
| `attr set --id <id> --attr k=v [--attr k=v …]` | 写属性；`icon` 可用 emoji 或十六进制码点；成功返回 `ok` |
| `attr batch-get --ids a,b -f json` | 批量读；返回 `{id: 属性字典}` |
| `ref backlinks --id <id> -f json` | ⛔ 反链，无范围参数，实测带出跨本条目。返回数组 + 末尾 `N backlink(s)` 文本，脚本要截断；空结果输出 `[]\n\n0 backlink(s)` |
| `ref mentions --id <id> -f json` | ⛔ 提及，同上；空结果 `[]\n\n0 mention(s)` |
| `ref refresh --id <id>` | 重建反链索引；返回 `ok` |
| `tag list -f json` | ⛔ 全工作空间标签（实测含其他本） |
| `tag rename --old <旧> --new <新>` | 标签改名；返回空（成功） |
| `tag remove --label <标签>` | 删标签；会**同时改写引用到该标签的段落文字**（标签字样从正文里消失），不可回滚；**段落里会留下零宽空格 U+200B**，返回空 |
| `bookmark list -f json` | 列出所有书签（含 blocks 数组，每条带 box） |
| `bookmark labels -f json` | 只列书签标签名数组 |
| `bookmark rename --old <旧> --new <新>` / `bookmark remove --label <标签>` | 改名 / 删书签 |

## 检索

`search "<词>" [-n <本ID> …] [--path /<子树文档id>/ …] [-m 0-3] [-t 类型 …] [-g 1] [-s N] [-p N] -f json`

- `-n` 可重复；**挡不住同本的 05 Inbox**，要配合 `--path`。
- `--path` **不带尾斜杠** `/ID` 才是前缀匹配（含父文档自身 + 所有子文档）；带尾斜杠 `/ID/` 只匹配子文档、不含父文档自身。**文档有父级时要用完整文档树路径** `/父ID/子ID`（只写 `/子ID` 匹配不到）；加 `.sy` 后缀或按标题写 `/标题` 都不认。
- `-m`：0 关键词、1 查询语法、2 SQL（⛔ **无视 `-n`/`--path` 限制，返回全库块**）、3 正则、4 语义（embedding 未启用时**静默返回空**）。
- `-t`：按块类型过滤，取值 `document heading paragraph list listItem codeBlock mathBlock table blockquote superBlock htmlBlock embedBlock databaseBlock audioBlock videoBlock iframeBlock widgetBlock callout tabs tabItem`（全名，**不是短码** `h`/`p` 传给 `-t` 会静默返回 0）。
- `-o` 排序：`0=type 1=created-asc 2=created-desc 3=updated-asc 4=updated-desc 5=content 6=relevance-asc 7=relevance-desc`。
- `-g 1` 按文档分组：**返回结构跟不分组一样**（仍是 `blocks` 数组，没有分组嵌套），`-g 0` 同默认。
- `-s`/`-p` 分页（默认 32/页、第 1 页）；`pageCount` 按 page-size 算（`-s 1 -p 2` 返回 1 条、`pageCount=3`）。
- `--subtype <h1|h2|list:u|list:o|list:t|listItem:o|…>` 按子类型过滤（`h1` 只命中 h1；传 `list:u` 等不总能过滤到段落）。`-n`、`--path`、`-t` 都可重复叠加；无效 `-n` 静默 0 条；空查询返回 `blocks: []`。
- `--asset` 资产检索：返回 `{assetContents, matchedAssetCount, pageCount}`，不是 `blocks`。
- `-m 1`（查询语法）、`-m 3`（正则）实测可用。
- `--path` 实测：父路径 `/<父ID>` 能搜到所有子文档；子文档要完整 `/<父ID>/<子ID>`（或带 `.sy`），只给 `/<子ID>` 或 `/父标题/子标题` 不行。
- 命中块含 `box`、`hPath`、`id`、`markdown`；`type` 字段是 `NodeXxx` 长名（同 `block get`），不是 `sql` 的短码。

`sql "<SELECT …>" -f json`：全库可查，⛔ 不作检索入口，只在封装内查 `box` 归属或统计。`blocks` 表无 `sub_type` 列。

- **只读保护**：非 `SELECT` 报 `SQL statement is not a read-only query`（`DESCRIBE`/`PRAGMA` 都被挡）；参数以 `--` 开头被当 flag（`unknown flag`）。
- `sql schema` 打印全部表结构：`blocks(id,parent_id,root_id,hash,box,path,hpath,name,alias,memo,tag,content,fcontent,markdown,length,type,subtype,ial,sort,created,updated)`、`spans(id,block_id,root_id,box,path,content,markdown,type,ial)`、`attributes`、`assets`，以及类型短码清单（`d,p,h,l,i,c,m,t,b,s,html,query_embed,av,iframe,widget,tb,video,audio,custom,callout,tabs,tab,mindmap,mindmap_item`）；`-f json` 也只输出字符串。
- `spans.type` 是空格分隔 token：`textmark strong` / `textmark em` / `textmark s` / `textmark mark` / `textmark code` / `textmark sup` / `textmark sub` / `textmark block-ref` / `textmark tag`。
- `-l N` 截断时 stderr 提示 `Results truncated to N rows; use LIMIT and OFFSET to paginate.`；`LIMIT` 可超过默认 100。
- **计数可能偏大**：实测同一 `root_id` 下出现同一 `id` 重复 5 行（sort 相同），`count(*)` 494 而 `count(DISTINCT id)` 120；一次 `block update` 后索引重建恢复一致；换新本各种操作都复现不出。块数统计以 `block children`/`.sy` 为准。

## 模板、附件、导出、导入

| 命令 | 用途 |
| --- | --- |
| `template create --name <名> --file <md> [--overwrite]` | 新建模板（存 `data/templates/`） |
| `template search [词] -f json` | 列模板，返回 `[{path, relativePath, content}]`（`content` 是模板名、不含 `.md`） |
| `template render --path <名.md> --id <块id>` | 按块渲染预览（返回 HTML）；模板不存在报 `open .../data/templates/<名>.md: no such file or directory` |
| `template save-as --id <文档id> --name <名>` | 把文档存成模板 `<名>.md`（**不带扩展名**），内容是该文档 kramdown（带 IAL） |
| `template get --path <名.md> -f json` | 返回 `{content, path, revision, sourceDocID}` |
| `template update --path <名.md> --revision <rev> --data <md>` | 改模板；`--revision` 必填（从 `template get -f json` 取） |
| `template remove --path <名.md>` | 删模板 |
| `asset upload --id <文档id> --file <路径> [--file …]` | 上传到 `assets/`，返回 `assets/<名>-<时间>-<ID>.<ext>`；不插入块 |
| `asset stat --path assets/<名>` | 单个资产信息：`isDir`/`modTime`/`path`/`size`；`--path` 必须给，不存在报 `no such file` |
| `asset unused -f json` | ⛔ 全工作空间未引用资产（无范围参数，`item`/`name`/`path` 三个字段）；`asset clean` 清（勿误删他人附件） |
| `asset create-html --id <文档id> --name <x.html> --html <内容>` | 把 HTML 存成资产并插入 iframe 块（`type` 为 `iframe`，kramdown 是 `<iframe sandbox="allow-scripts" src="assets/xxx.html?iframe=true" ...>`）；返回 `{assetPath, blockID}` |
| `image list --document <文档id> -f json` | 列文档内图片；返回 `{documentId, images:[{kind, path, documentId}]}`；参数是 `--document`，不是 `--id` |
| `export md --id <文档id>` | 导出 Markdown（引用变脚注、嵌入块丢失，有损）；**md/html/preview 打到 stdout** |
| `export docx --id <id> --output <路径>` | 导出 Word，**必须给 `--output`**；**无论给的是目录还是文件名，输出都变成一个目录**（如 `<output>/out.docx/`），里面才是 `<标题>.docx`，同级还放 `assets/` |
| `export sy/md-zip --id <id> [--output <文件>]` | 不给 `--output` 写到 `temp/export/<标题>.md.zip|.sy.zip` 并打印路径；给 `--output <文件>` 直接写该文件、**静默无输出** |
| `export data [--output <文件>]` | 整库备份；**不接受 `--id`**，不给 output 写 `temp/export/<空间名>-<时间戳>.zip` 并打印路径；zip 根是 `data-<时间戳>/<本ID>/...`（含 `.siyuan/indexignore`、`.sy`、assets） |
| `import md --file <路径> --notebook <id> [--path /<父>.sy]` | 导入 Markdown；文件 → 文档标题取**文件名**（不带 `.md`），文件里的 `# 标题` 会成为正文 H1；**目录** → 生成以目录名为标题的文档，其下每个文件是子文档（名取文件名不含扩展名）；`--path` 给父文档 id 导入为子文档；**`--hpath` 报 `document metadata is not ready`**；返回 `ok` |
| `import sy --file <x.sy.zip> --notebook <id>` | **不接受 `export sy` 产出的 zip**（报 `This is not a valid .sy.zip archive. If the archive was exported from [Settings], please import it from [Settings]`） |
| `import data --file <zip>` | 吃 `export data` 的 zip；`--dry-run` 能预览 |

## 日记、数据库、历史

| 命令 | 用途 |
| --- | --- |
| `dailynote create --notebook <id> -f json` | 建今日日记，返回日期文档 ID；目录 `daily note/YYYY/MM/YYYY-MM-DD`（会逐级建 `daily note`、`YYYY`、`MM` 三个中间文档，都是 `NodeDocument`）；日期文档 IAL 带 `custom-dailynote-YYYYMMDD` |
| `dailynote append|prepend --notebook <id> --data <md>` | 追加到今日日记；返回与 `create` 相同的日期文档 ID |
| `database get --av <avID> -f json` | 读 AV 字段与视图（`views[]` 带每个视图的 `id`/`name`/`type`） |
| `database create --parent <块ID> --name <名> [--layout table] [--keys '<JSON 数组>']` | **CLI 能建 AV**；返回 `{action:"create", data:{avID, blockID, database:{keys, views}, viewID}}`；`--keys` 写 `[{"name":"状态","type":"select"}]`，自动带一个「主键」block 字段 |
| `database keys --av <avID>` | 列字段（含 keyID、type） |
| `database key add --av <avID> --name <名> --type <类型>` | 加字段，返回 keyID；类型：text/number/select/mSelect/date/url/email/phone/location/mAsset/template/created/updated/checkbox/relation/rollup/lineNumber… |
| `database key remove --av <avID> --key <keyID>` | 删字段 |
| `database item add --av <avID> (--detached --content <文本> \| --block <块ID>) [--view <viewID>]` | 加行；只返回 `ok`，itemID 从 `database render` 取 |
| `database items add --av <avID> --items '<JSON 数组>'` | 批量加行（1-100 行一次事务，≤1000 单元格）；返回 `{action:"items_add", data:{id, itemIDs:[…], values:[]}}`；单行 `{"detached":true,"content":"…"}` 或 `{"blockID":"…"}` |
| `database item update --av <avID> --key <keyID> --item <itemID> --value '<JSON>'` | 改单元格；text 用 `{"type":"text","text":{"content":"…"}}`，select 用 `{"type":"select","mSelect":[{"content":"…","color":"1"}]}`；`database items update` 返回 `{action:"items_update", data:{id, itemIDs:null, values:[{itemID,keyID,value}]}}` |
| `database item remove --av <avID> --ids <id1,id2>` | 删行；返回 `ok` |
| `database items reparent --av <avID> …` | 改父行；返回 `{action:"items_reparent", data:{id}}` |
| `database sub-items set --av <avID> --view <viewID> --sub-items-enabled` | 开子项；返回 `{action:"sub_items_set", data:{id}}`；**会自动加两个 relation 字段 `Parent item`/`Sub-items`**；`display-set` 管显示（`{action:"sub_items_display_set", data:{id}}`）；relation 单元格值 `{blockIDs:[…], contents:[…]}`，number 值 `{content:7, isNotEmpty:true, format:"", formattedContent:"7"}` |
| `database render --av <avID> -f json` | 读行与单元格：`view.rows[].id`、`view.rows[].cells[].value`；**取值键按类型不同**：text→`value.text.content`、select→`value.mSelect`（不是 `select`）、block→`value.block.content` |
| `database view add --av <avID> --block <AV 块ID> --name <名> --layout <类型>` | 加视图；**支持的 layout：`table`/`kanban`/`gallery`/`chart`**（`grid` 等报 `wrong layout type`）；看板加在哪个视图上就归到那组的视图列表 |
| `database view get --av <avID> --block <块ID> --view <viewID> -f json` | 读视图配置；返回 `revision`（后续 `filters-set`/`sorts-set`/`group-set`/`layout-set` 必须带，且**改完 revision 会变，下一步要重新 get**，否则报 `view configuration changed; read it again before updating`） |
| `database view update --av <avID> --block <块ID> --view <viewID> --name <新名>` | 改视图名 |
| `database view duplicate/remove/move/field-move/visibility-set` | 复制、删、排序、字段排序、可见性 |
| `database view filters-set --filters '<JSON>' --revision <rev>` | 整树替换筛选；`[]` 清空；叶子 `{"column":"<keyID>","operator":"Contains","value":{"type":"text","text":{"content":"…"}}}` |
| `database view sorts-set --sorts '[{"column":"<keyID>","order":"DESC"}]' --revision <rev>` | 整表替换排序；`[]` 清空 |
| `database view group-set --group '<JSON>' --revision <rev>` | 替换分组 |
| `database view layout-set --layout <类型> --revision <rev>` | 改视图布局 |
| `database search <名>` / `unused` / `clean [--av <avID>]` | 查、列、清理；`unused` 列全工作空间未引用 AV（含刚删本留下的），`clean --av <avID>` 只清指定。改名后 search 可能为空，按 ID 读更可靠 |
| `system workspace [-f json]` / `system current-time` / `system version` | 工作空间信息（`-f json` 输出是带引号的整段字符串，含 `Workspace:/Version:/Container:`）/ 内核时间 ISO 8601 带时区 / 版本号 |
| `workspace info -f json` | 当前 `-w` 空间：带 `Path`/`Version`/`IsValid` |
| `workspace list -f json` | **不受 `-w` 影响**，列所有已注册空间 `[{name, path}]` |
| `bazaar installed --pkg-type <类型>` | 必填且是**复数值**：`plugins`/`widgets`/`themes`/`icons`/`templates`（单数或 `all` 报 enum 错） |
| `skill list` / `flashcard list-review-sets` / `flashcard get-stats` | 本空间 skill 列表（无则 `"no skills available"`）/ 卡包列表 / 统计；`skill status --name <名>` 需带 `--name` |
| `repo create|list|diff|checkout` | 快照；**数据仓库密钥未初始化**时报 `Please initialize the data repo key first in [Settings - Account & Sync - Data repo - Data repo key]` |
| `history list -t 0-4 [--op <op>]` / `history get` / `history rollback` | 历史版本；`-t`：0=文档名 1=内容 2=资产 3=文档ID 4=数据库；没生成过历史时返回 `{pageCount:0, timestamps:[], totalCount:0}` |
| `sync pull|push|status` | 云同步；`sync status -f json` 返回 `{cloudName, enabled, …}` |
| `serve -w <目录> --port <端口>` | 启动内核 HTTP 服务；空目录借此初始化；与桌面端同工作空间会抢锁 |

`-w` 给不存在的目录报 `Error: directory not found: <路径>`（退出码 1）。

## 只能走 HTTP API 的 AV 操作

创建 AV 优先用 `database create`（CLI 已有）。CLI 覆盖不到的改名等再走 HTTP：先在 `conf.json` 取 `api.token`，请求头带 `Authorization: Token <token>`，对运行中的内核（默认 `127.0.0.1:6806`）调用。**临时内核没设 `accessAuthCode` 时不带 token 也能写**（实测 `/api/block/appendBlock`、`/api/notebook/createNotebook`、`/api/query/sql` 均 code 0）——token 不是强制门槛，隔离靠工作空间。

- 新建 AV 块（另一种方式）：`POST /api/block/appendBlock`，`{"dataType":"dom","data":"<div data-type=\"NodeAttributeView\" data-av-id=\"<avID>\" data-av-type=\"table\" class=\"av\"></div>","parentID":"<文档ID>"}`；接着 `POST /api/av/renderAttributeView {"id":"<avID>"}` 初始化，否则 `database not found`。
- 改 AV 名称：`POST /api/transactions`，`{"transactions":[{"doOperations":[{"action":"setAttrViewName","id":"<avID>","avID":"<avID>","data":"<新名>"}],"undoOperations":[]}],"app":"","session":"","reqId":1}`。**`id` 和 `avID` 必须同时给**：只带 `avID` 返回 code 0 但 name 读回为空。
- `POST /api/av/renderAttributeView {"id":"<avID>","viewID":"<viewID>"}` 可指定视图渲染（不给 viewID 渲染当前视图）；看板视图返回 `groups[]`+`cards[]`，**没有 `rows`**；画廊/图表视图返回 `view` 里各带专属配置（`coverFrom`/`chart` 等）。
- CLI 的 `database view add --layout` 支持 table/kanban/gallery/chart；`database view get/update/filters-set/sorts-set/group-set` 管视图配置（`--revision` 每次要重新 get）。
- 只在自己的测试工作空间或获准环境用；改完用 CLI `database get` 读回核验。

## 深链

- `siyuan://blocks/<块ID>`；Markdown 里写 `[文字](siyuan://blocks/<块ID>)` 会保留。
- 只在当前打开的工作空间内解析；块不在该工作空间时桌面端提示未找到。

## 不要用

- `file *`（read/write/grep/delete）：绕过块模型直接改工作空间文件，没有块标识和引用维护。
- `inbox`：云端收集箱，与个人本无关。
- 未经允许的 `history rollback`、`repo checkout`、`sync push/pull`、`import`、`notebook remove`。
- `search -m 2`（SQL 模式）：无视 `-n`/`--path`，返回全库块，范围泄漏。
- `search -m 4`（语义）：embedding 未启用时静默返回空，别当“没命中”。
- `database clean`（不带 `--av`）：会清掉**全工作空间**所有未引用 AV（含删本残留），只准 `database clean --av <avID>` 定点清。
- `asset unused` / `asset clean` 无范围参数：返回全工作空间未引用资产，只看别清。
