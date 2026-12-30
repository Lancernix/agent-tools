# 思源特殊语法

以下写法在临时测试本中逐条写入并读回验证过（多轮）。`block append/update --data` 和 `document create --markdown` 解析同一套语法；`block kramdown` 是规范形态，带 IAL 行。未列出的写法按普通 Markdown 或纯文本处理。

## 块级

| 写法 | 结果 `type` | 实测备注 |
| --- | --- | --- |
| `# 标题` … `###### 标题` | `h` | 一至六级均可 |
| 普通段落 | `p` | |
| `- 项` / `1. 项` / 嵌套缩进 | `l` + `i` | 列表块 `l`，列表项 `i`；`subtype` 为 `u`（无序）/ `o`（有序）/ `t`（待办）。**标记 `-`/`+`/`*` 都行**（各自独立成 `l` 块，不合并），读回统一归一成 `-`；有序列表 `1.` 之外 **`1)` 也认**，读回归一成 `1.`。`sql` 的 `blocks` 表没有 `indent_level` 列 |
| `- [ ] 待办` / `- [x] 待办` | `i` | 读回写成 `- {: id="…"}[ ] 待办`、`- {: id="…"}[X] 待办`（大写 X），IAL 跟在 `- ` 后面 |
| `> 引用` | `b` | 内部段落是 `p` |
| ```` ```lang ```` 围栏代码 | `c` | 语言标记保留（存在 DOM 的 `protyle-action__language` 与 `data-subtype` 里，`sql`/`block get` 的 `subtype` 为空）；```` ~~~ ```` 围栏也认；```` ```mermaid ```` 会带 `data-subtype="mermaid"`，客户端前端渲染为图，内核 DOM 只给占位节点。`abc`/`math`/`mermaid` 语言标记都只是在 `data-subtype` |
| `$$ … $$` 独立成块 | `m` | 行内 `$…$` 留在段落里；多行公式用 `\begin{aligned}` 包住照常识别 |
| GFM 表格 | `t` | 读回列对齐为 `\| --- \|` 形态；**单元格对齐（`:---:` 等）会转成单元格上的 `style="text-align:center"`**，kramdown 里看到 `\|{: style="text-align: center;"}表\|` 不要慌，是正常输出，且**每行每个单元格都带**这个 style；单元格里的 `**粗体**`、`code`、链接都能正常解析 |
| `---` | `tb` | 分隔线 |
| `<div>…</div>` 独占一块 | `html` | 行内 `<u>`、`<br>` 留在段落；`<span style="color:red">文字</span>` 会被保留成带样式的行内文本 `<span data-type="text" style="color: red;">` |
| `{{{row` … `}}}` / `{{{col` … `}}}` | `s` | 超级块；子块之间要空一行，否则合并成一个段落 |
| `> [!NOTE]`、`[!TIP]`、`[!WARNING]`、`[!IMPORTANT]`、`[!CAUTION]` | `callout` | 五种都识别；`> [!NOTE] 自定义标题` 可带标题，读回会加默认图标。**subtype 不统一大小写**：`[!note]` 原样存 `note`、`[!QUESTION]` 存 `QUESTION`、`> [!question]` 存 `question`、`[!ABSTRACT]` 存 `ABSTRACT`——**传什么大小写就存什么**，不是自动转大写；**另外还识别** `[!INFO]` `[!ABSTRACT]` `[!QUESTION]` `[!SUCCESS]` `[!FAILURE]` `[!DANGER]` `[!BUG]` `[!EXAMPLE]` `[!QUOTE]` `[!TODO]` `[!SUMMARY]` `[!HELP]` `[!HINT]` |
| `{{块ID}}` | `query_embed` | 嵌入块；**必须独占一行/独占一块**才识别，混在句子中间（`句子{{id}}`）会当普通段落文字 |
| `{{SELECT … FROM blocks …}}` | `query_embed` | 查询嵌入；同样要独占一块 |
| IAL 行 `{: name="…" alias="…" memo="…" bookmark="…" custom-x="…" style="…"}` | 作用于上一块 | 写在块后单独一行；`attr get` 可读回 |
| AV（属性视图）块 | `av` | 不能用 Markdown 语法创建；kramdown 读回为 `<div data-type="NodeAttributeView" data-av-id="…" data-av-type="table"></div>` 加 IAL，读写见 SKILL.md |

## 行内

| 写法 | 实测结果 |
| --- | --- |
| `**粗**` `*斜*` `***粗斜***` `~~删除线~~` `==高亮==` `` `代码` `` | 全部保留；**双波浪 `~~双波浪~~` 会被当成下标**，读回是 `<sub>~~双波浪~~</sub>`，要删除线只写单个 `~~` |
| `^上标^`、`~下标~` | 读回为 `<sup>…</sup>`、`<sub>…</sub>` |
| `#标签#`、`#父/子#` | 识别为标签，kramdown 用零宽字符包裹 |
| `[文字](https://…)` | 普通链接 |
| `![说明](assets/…)` | 图片；先 `asset upload` 拿路径 |
| `((块ID "锚文本"))` | 原生块引用，读回保持原样；单引号锚文本也可 |
| `((块ID))` | 读回退化成 `((块ID '块ID'))`，没有可用锚文本，不要这样写 |
| `((不存在的ID "锚"))` | 不报错，原样留成文字 |
| `[^1]` + `[^1]: 正文` | **不识别为脚注**：两者都只是普通段落里的文字（`[^1]` 不会被渲染成脚注引用），别用 |
| 行内 HTML `<u>…</u>` | 保留；`<kbd>…</kbd>`、`<details><summary>…` 也按原样保留（不转块） |

## 读回形态（kramdown 节选）

超级块：

```
{{{row
超级块第一段
{: id="20261228004356-yb6wrsu" updated="20261228004356"}

超级块第二段
{: id="20261228004356-02qcufu" updated="20261228004356"}

}}}
{: id="20261228004356-tikiahc" updated="20261228004356"}
```

调用块：

```
> [!NOTE] ✏️ 自定义标题
> 带标题的调用块。
> {: id="20261228004356-g0ue3ar" updated="20261228004356"}
>
{: id="20261228004356-dja4qhn" updated="20261228004356"}
```

带属性的段落：

```
带属性的段落
{: id="20261228004346-i0gppqj" updated="20261228004346" name="命名测试" alias="别名测试" memo="备注测试" bookmark="书签测试" custom-owner="耶耶"}
```

## 块类型码

`sql` 的 `blocks.type`：`d` 文档、`h` 标题、`p` 段落、`l` 列表、`i` 列表项、`b` 引用块、`c` 代码块、`m` 公式块、`t` 表格、`tb` 分隔线、`s` 超级块、`callout` 调用块、`query_embed` 嵌入/查询嵌入、`html` HTML 块、`av` 属性视图块。`sql schema` 还列出：`iframe`、`widget`、`video`、`audio`、`custom`、`tabs`、`tab`、`mindmap`、`mindmap_item`。

## 深链

- 块深链 `siyuan://blocks/<块ID>`，桌面端注册了 `siyuan` scheme。
- Markdown 里 `[文字](siyuan://blocks/<块ID>)` 原样保留。
- 客户端在当前工作空间内按 ID 查找；块不在当前工作空间时提示未找到。

## 模板变量

- 写法是 `.action{…}`，**不是** `{{…}}`：`句子 .action{now | date "2006-01-02"}` 在 `template render` 里求值成当前日期；`{{now | date "2006-01-02"}}` 不求值、原样输出。
- 模板文件创建：`template create --name <名> --file <md>`，渲染：`template render --path <名.md> --id <块ID>`。

## 未识别 / 按普通文字处理

`[[双中括号]]`、`%%注释%%`、`: 定义列表`、`:::tip … :::` 容器写法（`::: tip` 会被**转义成 `\:::`**，不生成容器）、`<details><summary>…</summary>` 折叠（原样当文字/文本保留）、`[链接][ref]` 引用式链接、脚注 `[^1]`——这些写法都不识别，读回都是段落里的普通文字（不生成特殊块）。`<u>`/`<kbd>` 这类行内标签则原样保留。`####### 七级标题` 也按普通段落处理。代码块里写 `**粗**` 不会被解析（`~~~markdown` 围栏同理）。

## 未验证

- AV 的看板/画廊等其他视图类型、筛选与排序设置。
- `-m 4` 语义检索（实测：embedding 未启用时静默返回空，不报错）。
