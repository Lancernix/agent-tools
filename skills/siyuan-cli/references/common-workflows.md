# 思源笔记 CLI 经验性知识

本文件只记录 `--help` 无法获取的内部知识：表结构、类型码、行为语义、工作流链路。

## blocks 表核心字段

| 字段 | 说明 |
|------|------|
| `id` | 块 ID（主键） |
| `content` | 块文本内容 |
| `type` | 块类型码（见下方对照表） |
| `box` | 所属笔记本 ID |
| `hpath` | 人可读路径（如 `/技术笔记/架构`） |
| `path` | 内部存储路径 |
| `created` | 创建时间（YYYYMMDDHHmmss 字符串） |
| `updated` | 更新时间（YYYYMMDDHHmmss 字符串） |

## 块类型码对照

| 码 | 类型 |
|----|------|
| `d` | document 文档 |
| `h` | heading 标题 |
| `p` | paragraph 段落 |
| `l` | list 列表 |
| `i` | listItem 列表项 |
| `c` | codeBlock 代码块 |
| `t` | table 表格 |
| `b` | blockquote 引用 |
| `m` | mathBlock 数学块 |
| `s` | superBlock 超级块 |
| `e` | embedBlock 嵌入块 |

## 时间格式

思源时间字段为 `YYYYMMDDHHmmss` 字符串格式（如 `20240101120000`），直接用字符串比较即可，不要用 Unix timestamp 函数转换。

## refs 表

| 字段 | 说明 |
|------|------|
| `def_id` | 被引用的块 ID |
| `source_id` | 引用来源块 ID |

反向链接统计：`SELECT def_id, COUNT(*) FROM refs GROUP BY def_id ORDER BY COUNT(*) DESC`

## 行为语义

- `dailynote create` 是幂等的：今日日记已存在时不重复创建，返回已有日记的 ID
- `dailynote append` 在日记末尾追加，`dailynote prepend` 在日记开头插入
- 思源日记笔记本不是自动推断的，需要先从 `notebook list` 获取日记笔记本 ID

- `notebook create` 新建的笔记本默认处于未打开状态，若随后 `document create` 报「查询笔记本失败」，需要先执行 `siyuan notebook open --id <notebook-id> -w <workspace>` 打开该笔记本

## 工作流链路

以下每个链路为一行，描述命令组合思路（不是完整脚本）：

1. **搜索→读取→编辑**：`search` 拿文档 ID → `block kramdown` 读内容 → `block update` 改内容
2. **批量导入**：`import md --file <目录> --notebook <id>` → `document list` 验证结果
3. **日记追加**：`notebook list` 找日记笔记本 → `dailynote create`（幂等）→ `dailynote append`
4. **快照回滚**：`repo create --memo` 打快照 → `repo list` 查看 → `repo checkout` 回滚
5. **云同步**：`sync status` 检查 → `repo create` 打快照备份 → `sync push` 或 `sync pull`
6. **SQL 查询**：`sql "SELECT ... FROM blocks WHERE type = 'd'"`，常用过滤条件是 `type` 和 `box`
