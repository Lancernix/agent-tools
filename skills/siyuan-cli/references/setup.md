# 思源笔记 CLI 安装与配置

本文件仅在首次使用思源 CLI skill 且 siyuan 命令不可用时阅读。安装完成后后续使用无需加载本文件。

## 1. 检测 CLI 二进制

思源笔记 CLI 的实际文件名为 `SiYuan-Kernel`，需通过 alias 或软链接暴露为 `siyuan` 命令。

各平台标准路径：

- macOS：`/Applications/SiYuan.app/Contents/Resources/kernel/SiYuan-Kernel`
- Windows：`C:\Program Files\SiYuan\resources\kernel\SiYuan-Kernel.exe`
- Linux：`/usr/share/siyuan/resources/kernel/SiYuan-Kernel` 或 `~/SiYuan/resources/kernel/`

快速检测（以 macOS 为例）：

```bash
test -x "/Applications/SiYuan.app/Contents/Resources/kernel/SiYuan-Kernel" && echo "found" || echo "not found"
```

非 macOS 替换上面的路径即可。若检测不到，请先确认思源笔记已安装并找到实际路径。

## 2. 自动设置 alias（推荐）

将 `siyuan` alias 加入当前用户的 shell 配置。脚本会自动识别 shell 类型：

- zsh → `~/.zshrc`
- bash → `~/.bashrc`
- 其他 → `~/.profile`

写入逻辑：

```bash
KERNEL="/Applications/SiYuan.app/Contents/Resources/kernel/SiYuan-Kernel"
ALIAS_LINE="alias siyuan='$KERNEL'"

for rc in ~/.zshrc ~/.bashrc ~/.profile; do
  [ -f "$rc" ] || continue
  if ! grep -qF "$ALIAS_LINE" "$rc"; then
    printf '\n%s\n' "$ALIAS_LINE" >> "$rc"
  fi
done
```

Windows 请使用 PowerShell profile 设置 alias，或直接使用完整路径调用。

## 3. 手动设置 alias

```bash
alias siyuan='/Applications/SiYuan.app/Contents/Resources/kernel/SiYuan-Kernel'
source ~/.zshrc   # zsh 用户
```

非 macOS 请把路径替换为对应平台的 `SiYuan-Kernel` 路径，并 `source` 对应配置文件。
---

## 非标准路径处理

如果上述标准路径都不存在，按以下顺序排查：
### 自动查找
```bash
# macOS
mdfind SiYuan-Kernel 2>/dev/null || find /Applications -name SiYuan-Kernel -type f 2>/dev/null
# Linux
find /usr /opt /home /root -name SiYuan-Kernel -type f 2>/dev/null
# Windows（PowerShell）
Get-ChildItem -Path "C:\Program Files","C:\Program Files (x86)" -Recurse -Filter SiYuan-Kernel.exe -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName
```
### 通过思源 GUI 反推
思源 GUI 的工作空间路径可通过以下方式获取后反推：
- macOS/Linux：`ls ~/SiYuan/` 或查看思源设置中的工作空间路径
- 若工作空间在 `~/SiYuan/`，则 CLI 二进制通常在 `~/SiYuan/resources/kernel/SiYuan-Kernel`
> **Snap/Flatpak 安装**：沙盒路径无法直接用 `find` 查找，需特殊处理。
### 兜底：用户提供路径
若自动查找失败，提示用户：
```
请手动提供 SiYuan-Kernel 的完整路径，例如：
- macOS: /Applications/SiYuan.app/Contents/Resources/kernel/SiYuan-Kernel
- Windows: C:\Program Files\SiYuan\resources\kernel\SiYuan-Kernel.exe
- Linux: /usr/share/siyuan/resources/kernel/SiYuan-Kernel
```
获取用户路径后，验证是否存在：
```bash
ls -l "<用户提供的路径>"
```
若存在，可直接使用完整路径调用，或引导用户设置 alias。
