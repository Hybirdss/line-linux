<img src="assets/banner.png" alt="带着绿色笔记本电脑和聊天气泡的可爱 Linux 企鹅" width="100%">

# LINE Linux

[日本語](README.md) · [한국어](README.ko.md) · **简体中文** · [Español](README.es.md) · [English](README.en.md)

通过专用 Wine 环境和应用菜单快捷方式，在 Linux 上安装官方 Windows 版 LINE。辅助工具和文档支持日语、韩语、简体中文、西班牙语和英语。

**独立的非官方项目。** 应用来自 LINE 官方服务器。请在 LINE 中使用自己的账号登录。应用界面语言由官方 LINE 设置控制。

## 安装

要求：**x86_64 Linux、Wine 11+，以及 X11 或 XWayland**。Ubuntu/Debian 用户请先按照 [WineHQ 指南](https://gitlab.winehq.org/wine/wine/-/wikis/Debian-Ubuntu)安装 Wine 11+。

```bash
git clone https://github.com/Hybirdss/line-linux.git
cd line-linux
./line-linux --lang zh install
```

请不要使用 `sudo` 运行。辅助工具会在安装缺少的系统软件包前请求确认。初次设置还会直接从 Microsoft 下载兼容文件并构建本地辅助工具。设置完成后，从应用菜单打开 **LINE Linux**，完成手机号或二维码认证。

如果终端命令不可用，请使用 `~/.local/bin/line-linux`。

## 日常使用

```bash
line-linux                      # 打开应用
line-linux update               # 更新官方 LINE
line-linux doctor               # 检查安装
line-linux autostart on         # 登录桌面时启动
line-linux autostart off        # 禁用自动启动
line-linux uninstall            # 删除启动器，保留应用数据
```

使用 `--lang ja`、`ko`、`zh`、`es` 或 `en`选择辅助工具语言。它会检测区域设置并记住安装时选择的语言。默认 README 为日语。

`install --no-launch` 可在安装后不打开应用，`install --yes` 可接受软件包安装。更新前请关闭 LINE，包括托盘图标。要更新辅助工具本身，请下载最新仓库并再次运行 `install`。

## 输入与桌面集成

- 请先在系统 Fcitx5/IBus 设置中配置日语、韩语或中文输入。Wine 在 Wayland 下也使用 X11/XIM 连接。
- 辅助工具会为 LINE 配置字体和 Windows Qt 平台，不会替换系统输入设置。
- 剪贴板问题请检查桌面的 XWayland 支持；托盘图标缺失请检查面板。部分面板需要 `xembedsniproxy` 才能显示旧式图标。
- 如果 Hyprland 平铺导致窗口被裁切，请将 `line.exe` 窗口类设为浮动。

## 文件与故障排查

| 项目 | 默认位置 |
| --- | --- |
| 启动器 | `~/.local/bin/line-linux` |
| 应用、登录和聊天数据 | `~/.local/share/line-linux/wine` |
| 日志 | `~/.local/state/line-linux` |
| 下载缓存 | `~/.cache/line-linux` |

支持标准 XDG 变量，`XDG_BIN_HOME` 可覆盖启动器目录。`uninstall` 会保留 Wine 数据目录。仅在要彻底删除应用和数据时手动删除。

请先运行 `line-linux doctor`。设置错误查看 `install.log`，启动错误查看 `run.log`。在 [Issues](https://github.com/Hybirdss/line-linux/issues) 中报告发行版、Wine 版本和症状。切勿包含密码、验证码或聊天内容。

仓库包含源代码，不包含 LINE 或 Microsoft 二进制文件。兼容文件带有固定哈希，仅适用于专用 LINE Wine 环境。

**已验证：** 在 Arch Linux / Wine 11.15（2026-09-16）上验证了 LINE 26.4.2.3957 的全新安装、重复设置、启动到登录界面、韩语显示、自动启动设置以及删除启动器时保留数据。账号认证、消息和附件收发、通话及其他发行版尚未验证。LINE 或 Wine 更新可能影响兼容性。

[MIT License](LICENSE) 适用于辅助工具代码。应用和商标归 LINE 所有。[官方 LINE](https://line.me/) · [WineHQ](https://www.winehq.org/download)
