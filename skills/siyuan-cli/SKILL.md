---
name: siyuan-cli
description: 当用户请求操作思源笔记时（例如："在思源中创建笔记"、"搜索思源笔记"、"导出文档"、"查看笔记本"等），或者出现以下任何关键词时自动触发：记录到笔记、记录到思源笔记、补充到思源笔记、补充到笔记、查看思源笔记、思源批量操作、思源导入导出、思源笔记搜索。通过思源笔记官方命令行工具 SiYuan-Kernel 直接读写笔记数据。
---

# 思源笔记 CLI（SiYuan-Kernel）

通过思源笔记 3.7.0+ 内置的官方命令行工具直接操作笔记数据。

## 0. 环境与版本检测

**首次执行前必须检查；后续仅在环境变更时重复。**

```bash
command -v siyuan >/dev/null 2>&1 && siyuan -v
```

- 不可用：参考 `references/setup.md` 完成安装。
- 版本检查用 HTTP API 或 `siyuan -v`：
  - **API 可达**（默认 `http://127.0.0.1:6806`）：`curl -s http://127.0.0.1:6806/api/system/version`，解析 `data` 字段。
  - **API 不通**：说明思源未运行或监听在非默认端口，用 `siyuan -v` 确认 CLI 版本。
  - **两者都失败**：提示升级思源至 3.7.0+。

---

## 1. 全局参数

| 参数 | 用途 |
|------|------|
| `-w, --workspace <路径>` | 数据操作必需 |
| `-f, --format <格式>` | `table`（默认）/ `json`（脚本自动化一律用） |
| `--dry-run` | 预演，不实际执行 |
| `--help` | 查看子命令参数 |

参数不确定时执行 `siyuan <command> --help`。

---

## 2. 工作流指导

- 读多写少：`search` + `sql` 定位，再用 `block` / `document` 操作。
- 批量/自动化任务：用 `-f json`。
- 危险操作：先 `--dry-run`。
- 完整命令速查见 `references/cli-command-reference.md`；常见组合行为见 `references/common-workflows.md`。

---

## 3. 注意事项

1. **写操作前预演**：create/update/delete/move 若不确定，先用 `--dry-run`。
2. **JSON 与工作空间**：脚本一律加 `-f json`；工作空间路径通过 `siyuan workspace list` 获取或询问用户，不硬编码。
3. **批量与超长**：`sql`/`search` 先 `COUNT(*)` 或小样确认量，再分页；超长内容可拆分多块写入。
4. **思源无需运行**：CLI 直接操作数据层，GUI 是否运行不影响写入；未运行时，数据下次启动自动索引。

---

## 4. 错误处理

### 4.1 通用原则

- 失败时优先看**退出码**和 **stderr**；`-f json` 下业务失败可能仍返回 `0`。
- 脚本自动化统一加 `2>&1`。
- 不确定时：`siyuan <command> --help`。

### 4.2 错误场景

| 错误 | 典型信号 | 恢复动作 |
|------|---------|---------|
| 未知命令/参数 | `unknown command` / `unknown flag` | `siyuan <command> --help` |
| 工作空间无效 | `directory not found` / `not a valid workspace` | `siyuan workspace list` |
| 文档/块不存在 | `tree not found` 或 JSON `[]` | `siyuan search <关键词>` 重新定位 |
| 笔记本 ID 不存在 | `查询笔记本失败` | `siyuan notebook list` |
| 必填参数缺失 | `--xxx is required` | 补全后重试 |
| 输出过大 | stdout 过大/超时 | 分页、加 `LIMIT` |
| 任何不确定 | — | `--dry-run` 预演 |

### 4.3 用户提示话术

统一原则：遇到不确定、缺失或风险操作时，说明情况并给出下一步命令。

- 工作空间问题：当前工作空间路径似乎无效，请确认路径，或执行 `siyuan workspace list` 查看可用工作区。
- ID 不存在：无法找到该块/文档，建议先执行 `siyuan search <关键词>` 重新定位。
- 参数不确定：我先执行 `siyuan <command> --help` 确认参数后再继续。
- 批量过大：本次结果较大，我将分页查询，每次只取 N 条。
