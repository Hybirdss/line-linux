<img src="assets/banner.png" alt="A cute Linux penguin with a green laptop and chat bubbles" width="100%">

# LINE Linux

[日本語](README.md) · [한국어](README.ko.md) · [简体中文](README.zh.md) · [Español](README.es.md) · **English**

Install official Windows LINE on Linux with a dedicated Wine environment and an application menu shortcut. The helper and documentation support Japanese, Korean, Simplified Chinese, Spanish and English.

**Independent, unofficial project.** Downloaded apps come from LINE’s official servers. Sign in with your own account inside LINE. Available app UI languages are controlled by official LINE settings.

## Install

Requirements: **x86_64 Linux, Wine 11+, and X11 or XWayland**. On Ubuntu/Debian, install Wine 11+ using [WineHQ’s guide](https://gitlab.winehq.org/wine/wine/-/wikis/Debian-Ubuntu) first.

```bash
git clone https://github.com/Hybirdss/line-linux.git
cd line-linux
./line-linux --lang en install
```

Run without `sudo`. The helper asks before installing missing system packages. The initial setup also downloads compatibility files directly from Microsoft and builds a small local helper. After setup, open **LINE Linux** from your application menu and complete phone or QR authentication.

If the terminal command is unavailable, use `~/.local/bin/line-linux`.

## Everyday use

```bash
line-linux                      # Open the app
line-linux update               # Update official LINE
line-linux doctor               # Check the installation
line-linux autostart on         # Launch at desktop login
line-linux autostart off        # Disable automatic startup
line-linux uninstall            # Remove launcher; preserve app data
```

Choose the helper language with `--lang ja`, `ko`, `zh`, `es`, or `en`. It detects your locale and remembers the language chosen during installation. The default README is Japanese.

Use `install --no-launch` to install without opening the app, or `install --yes` to accept package installation. Close LINE, including its tray icon, before updating. To update the helper itself, download the latest repository and run `install` again.

## Input and desktop integration

- Configure Japanese, Korean or Chinese input in your system’s Fcitx5/IBus settings first. Wine uses the X11/XIM connection, including under Wayland.
- The helper configures fonts and the Windows Qt platform for LINE. It does not replace your system input settings.
- For clipboard problems, check your desktop’s XWayland clipboard support. For missing tray icons, check your bar/panel; some panels need `xembedsniproxy` for legacy icons.
- If tiling clips the window in Hyprland, set the `line.exe` window class to floating.

## Files and troubleshooting

| Item | Default location |
| --- | --- |
| Launcher | `~/.local/bin/line-linux` |
| App, login and chat data | `~/.local/share/line-linux/wine` |
| Logs | `~/.local/state/line-linux` |
| Download cache | `~/.cache/line-linux` |

The standard XDG data/config/cache/state variables are respected; `XDG_BIN_HOME` can override the launcher directory. `uninstall` preserves the Wine data directory. Delete it yourself only if you intend to remove the app and its data completely.

Start with `line-linux doctor`. Review `install.log` for setup errors and `run.log` for launch errors. Share your distribution, Wine version and symptoms in [Issues](https://github.com/Hybirdss/line-linux/issues). Never include passwords, verification codes or chat contents.

The repository contains source code, not LINE or Microsoft binaries. Compatibility downloads have fixed hashes and apply only to the dedicated LINE Wine environment.

**Verified:** fresh installation of LINE 26.4.2.3957, repeat setup, launch to the login screen, Korean text rendering, automatic startup settings, and data preservation on launcher removal on Arch Linux / Wine 11.15 (2026-09-16). Account authentication, messaging, attachments, calls, and other distributions have not been verified. Compatibility can change with LINE or Wine updates.

[MIT License](LICENSE) covers the helper code. LINE owns its app and trademarks. [Official LINE](https://line.me/) · [WineHQ](https://www.winehq.org/download)
