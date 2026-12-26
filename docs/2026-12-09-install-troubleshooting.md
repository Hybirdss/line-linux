# 2026-12-09 安裝排錯紀錄

環境：CachyOS（Linux 7.3.8），KDE Plasma，NVIDIA 顯示卡（PCI ID `10de:2d19`），fish 4.9.3，Wine 11.23，LINE 26.6.0.4004，第一次使用 Wine。

（專案 README 是用 LINE 26.4.2 / Wine 11.15 驗證的，版本比這裡舊。）

## 1. 安裝失敗：`Integrity verification failed: userenv.dll.part`

### 症狀

執行 `./line-linux install`，在「準備 Microsoft 相容性檔案」這一步失敗，`~/.local/state/line-linux/install.log` 最後一行：

```
LINE runtime preparation failed: Integrity verification failed: userenv.dll.part
```

### 原因

`compat/runtime.py` 會從 Microsoft symbol server 下載 6 個 DLL，再用 `compat/sources.json` 裡寫死的 SHA-256 檢查，不符就停止（`runtime.py` 的 `verify()`）。

Microsoft 在 2026-12-08 重新簽章了 `userenv.dll`：

| 項目 | 舊檔案（原本記錄的） | 新檔案（2026-12-08 起） |
|---|---|---|
| SHA-256 | `eb6f0d5a1565d76d80747f7fb6fde0f754968a14b90776f0bc3547a5aaf88407` | `a756dd75e8007dcf335b8d3e87d681f71834b0fa8d735ba8e3e93a3333be3938` |
| 檔案大小 | 190,264 bytes | 190,264 bytes |
| PE 索引鍵（時間戳＋映像大小） | `FFD249012e000` | `FFD249012e000`（相同） |
| 簽章憑證 | — | Microsoft Windows Production PCA 2026 RSA2048-SHA256 → Microsoft Root CA 2010 |

程式本身是同一個版本，只有 Authenticode 簽章區塊換了，所以整個檔案的 SHA-256 就變了。

### 修正（治標）

1. 自己下載並確認 hash（注意要用**大寫** `-L` 才會跟著 302 重新導向走）：

   ```bash
   curl -sSL --proto =https -o /tmp/userenv.dll \
     https://msdl.microsoft.com/download/symbols/userenv.dll/FFD249012e000/userenv.dll
   ls -l /tmp/userenv.dll      # 應為 190264 bytes
   sha256sum /tmp/userenv.dll  # 應為 a756dd75…33be3938
   ```

2. 把 `compat/sources.json` 中 `userenv.dll` 的 `sha256` 改成新值。
3. 檢查 JSON 格式：`python3 -c "import json; json.load(open('compat/sources.json')); print('JSON OK')"`
4. 重新執行 `./line-linux install`。prefix 不用刪，已經驗證過的 DLL 不會重新下載。

### 踩到的坑

- 第一次打成 `curl -sSl`（小寫 L），curl 沒有跟著 302 走，存下來的是 0 byte 的空檔案，hash 是 `e3b0c442…7852b855`（空檔案的 SHA-256）。看到這個 hash 就代表下載到的是空檔案。

### 之後可能還會發生

其他 5 個 DLL（`crypt32`、`winhttp`、`version`、`mfplat`、`dwmapi`）也可能被 Microsoft 重新簽章。錯誤訊息會變成 `Integrity verification failed: <名稱>.dll.part`，處理方式同上。

根本解法：改成比對 Authenticode hash（計算時排除簽章區塊），這樣重新簽章就不會讓 hash 改變。目前還沒有實作。

## 2. 背景知識

### `userenv.dll` 在這個專案的角色

`userenv.dll` 是 Windows 處理使用者設定檔（profile 路徑、環境變數區塊等）的系統函式庫。新版 LINE 會檢查部分系統 DLL 有沒有 Microsoft 簽章，所以這個專案把 Microsoft 原版、有簽章的 DLL 放進 prefix 的 `system32` 資料夾，讓 LINE 的檢查通過。實際執行時用 `WINEDLLOVERRIDES=...=b` 指定跑 Wine 自己的實作。詳見 `compat/README.md`。

### Wine prefix

- 不用先手動建立。`line-linux` 會 `export WINEPREFIX=~/.local/share/line-linux/wine`，安裝時執行 `wineboot --update` 自動建立。
- 和 Wine 預設的 `~/.wine` 完全分開，互不影響。
- 手動對 LINE 下 Wine 指令時，**一定要帶 `WINEPREFIX=~/.local/share/line-linux/wine`**，不然會作用到 `~/.wine`（不存在的話還會新建一個）。

### log 中的 `MESA-EGL` / `pci id ... 10de:2d19` 警告

這是 Mesa 在 NVIDIA 顯示卡上找驅動時的警告，跟安裝失敗無關，可以忽略。

## 3. 調整 LINE 介面大小（HiDPI）

Wine 預設 96 DPI（100% 縮放），不會跟著 KDE 的縮放比例走，所以介面很小。

```bash
# 1. 關掉 LINE 專用 prefix 中的所有 Wine 程式
WINEPREFIX=~/.local/share/line-linux/wine wineserver -k

# 2. 設定 DPI（筆電螢幕用 144 = 150%，外接螢幕用 96，見第 8 段）
WINEPREFIX=~/.local/share/line-linux/wine wine reg add 'HKCU\Control Panel\Desktop' /v LogPixels /t REG_DWORD /d 144 /f

# 3. 重新開啟
line-linux run
```

| KDE 縮放 | DPI 值 |
|---|---|
| 100% | 96 |
| 125% | 120 |
| 150% | 144 |
| 175% | 168 |
| 200% | 192 |

- 也可以用 `WINEPREFIX=~/.local/share/line-linux/wine winecfg` → 「顯示」分頁調整。
- 重跑 `line-linux install` 不會覆蓋這個設定。
- **換 DPI 前要先清掉 `LINE.ini` 的視窗位置，不然 LINE 可能會當掉**，見第 7 段；或直接用第 8 段的 `linedpi` 函式。
- 不建議用 KDE 的「舊版應用程式 (X11) → 由系統縮放」，畫面會模糊，而且會影響所有 X11 程式。

## 4. fish 快捷指令

fish 4.x 的 `abbr` 不會自動保存，要寫進 `~/.config/fish/config.fish`：

```fish
abbr -a line 'line-linux run'
abbr -a linekill 'WINEPREFIX=~/.local/share/line-linux/wine wineserver -k'
```

- `abbr --list`：列出名稱
- `abbr --show`：列出完整定義
- `abbr --erase <名稱>`：刪除
- 修改後執行 `source ~/.config/fish/config.fish` 或開新終端機生效。

## 5. 2026-12-10 啟動警告：`dxgi.dll` `NO_SIGNATURE`

### 症狀

LINE 啟動時跳出：

```
Security verification failed.
The following files failed security verification:
Restore binary process will be start.
File : C:\windows\system32\dxgi.dll
Reason : NO_SIGNATURE
```

### 原因

新版 LINE（26.6.0.4004）多檢查了 `dxgi.dll`（DirectX 圖形）的 Microsoft 簽章。專案原本只處理 7 個 DLL，沒有 `dxgi.dll`，所以 prefix 裡是 Wine 自己沒有簽章的版本。

### 修正

在 `compat/sources.json` 的 `modules` 裡、`dwmapi.dll` 後面加上一段（注意 `dwmapi` 那段的 `}` 後面要加逗號）：

```json
    {
      "name": "dxgi.dll",
      "url": "https://msdl.microsoft.com/download/symbols/dxgi.dll/2B62BBB2f6000/dxgi.dll",
      "sha256": "e07880217dcd6cf6d6246e1e89b526ee54d88b3c6f67061db3faf6e46a15c164"
    }
```

步驟：

```bash
linekill                                                   # 關掉 LINE
python3 -c "import json; json.load(open('compat/sources.json')); print('JSON OK')"
python3 compat/runtime.py overrides                        # 輸出中要有 dxgi
./line-linux install                                       # LINE 已安裝，只會補下載 dxgi.dll
```

成功後的覆寫設定：

```
mscoree=d;mshtml=d;winemenubuilder.exe=d;crypt32,winhttp,version,mfplat,userenv,dwmapi,dxgi,msimg32=b
```

### 為什麼加進 `sources.json` 就有用

`runtime.py` 會依照 `sources.json` 的清單自動處理每個 DLL：

1. **下載並驗證**（`install` 時）：照 `url` 下載，比對 `sha256`，存到 `~/.local/share/line-linux/runtime/`。
2. **產生覆寫設定**：清單裡每個 DLL 都會加進 `...=b`，讓 Wine 執行時用自己內建的實作。
3. **複製到 prefix**（每次啟動）：確保 `system32` 裡是 Microsoft 原版有簽章的檔案。
4. **啟動前檢查**：hash 不對就拒絕啟動。

結果是 LINE 檢查簽章時看到的是 Microsoft 的檔案，實際執行的還是 Wine 的 dxgi。

**不要只手動把檔案複製進 `system32`**：少了 `dxgi=b`，Wine 可能會直接載入 Microsoft 的 dxgi，在 Wine 裡無法運作，畫面會壞掉。Wine 更新時檔案也可能被蓋回去。

### 怎麼找到這個檔案

1. 下載 Winbindex 的資料：`https://winbindex.m417z.com/data/by_filename_compressed/dxgi.dll.json.gz`
2. 篩選 x64（`machineType` = 34404）、版本 `10.0.19041.*`，取最新的 `10.0.19041.7940`。
3. 組 symbol server 網址：`https://msdl.microsoft.com/download/symbols/<檔名>/<時間戳 8 位十六進位><映像大小十六進位>/<檔名>`，這裡是 `2B62BBB2` + `f6000`。
4. 下載後確認 SHA-256 和 Winbindex 一致（`e078…c164`，1,014,360 bytes），並確認 PE 憑證表不是空的（有內嵌簽章）。

### 為什麼選 Windows 10 的版本

- prefix 回報的是 Windows 10 22H2：

  ```bash
  WINEPREFIX=~/.local/share/line-linux/wine wine reg query \
    'HKLM\Software\Microsoft\Windows NT\CurrentVersion' /v CurrentBuild   # → 19045
  ```

- 其他 DLL 也都是 19041 系列（`msimg32` 除外），`dxgi.dll` 10.0.19041.7940 和更新後的 `userenv.dll` 是同一個修補版本。查版本的方法：

  ```bash
  cd ~/.local/share/line-linux/runtime
  for f in *.dll; do printf "%-12s " $f; strings -el $f | grep -A1 -x FileVersion | tail -1; done
  ```

- 檔案只是給 LINE 檢查簽章用，實際執行的是 Wine，所以版本不影響功能，選最一致的就好。

### 之後如果又出現

如果警告換成別的 DLL，代表新版 LINE 又多檢查了一個檔案，用同樣的方法找出 Windows 10 19041 系列的版本加進 `sources.json`。

### 還沒處理的事

- `run.log` 有 `unimplemented function msvcp140_2.dll.__std_smf_cyl_bessel_i, aborting`：LINE 的某個子程序呼叫了 Wine 還沒實作的函式。跟簽章警告無關，目前還沒發現哪個功能壞掉。
- ~~`compat/README.md` 第 8–10 行還寫著 7 個 DLL~~：已改成 8 個並加上 `dxgi`。

## 6. 其他小知識

### 跑 Wine 指令後，提示字元後面冒出 `MESA-EGL` 訊息

在 `linekill` 之後第一次跑 Wine 指令，Wine 會在背景啟動 `wineserver`、`explorer.exe` 等程式。指令本身已經結束，但背景程式初始化圖形時，Mesa 偵測 NVIDIA 顯示卡印出的警告會接在提示字元後面。這些訊息無害，按 Enter 就好。不想看到的話，可以在指令後面加 `2>/dev/null`。

## 7. 2026-12-10 DPI 改回 96 後 LINE 一啟動就當掉

### 症狀

DPI 從 144 改回 96 之後，LINE 啟動約 2 秒就當掉；改回 144 就正常。

### 查到的東西

- 當機紀錄在 `~/.local/share/line-linux/wine/drive_c/users/jeff/AppData/Local/LINE/bin/current/.sentry-native/`（`last_crash` 是時間，`.dmp` 是 crash dump）。
- 解析 dump：錯誤代碼 `C0000005`（access violation），出錯位置在 LINE 自己的 `Qt6Core.dll`，當時已載入 `dxgi`、`d3d11`、`wined3d`，也就是正在初始化圖形／主視窗。

### 原因（更正）

> 一開始以為是 `LINE.ini` 裡 144 DPI 下存的視窗位置造成的，刪掉後能開，但之後又當了，所以**這個判斷是錯的**。

真正的原因是系統的 **Noto Color Emoji** 字型：

- 它是 CBDT 格式，每個 emoji 都是點陣圖，沒有向量外框。
- Wine 會直接掃描系統字型資料夾，LINE 透過 GDI 拿到這個字型時，Wine 對沒有外框的字型回傳不完整的字型資料（`GetOutlineTextMetrics`）。
- LINE 內建的 Qt 6.6.3 照著這些資料處理字串，在 `Qt6Core.dll` 的 `QString::fromUtf16` 讀到壞的記憶體位置而當掉。
- 跟 DPI 有關，是因為不同 DPI 下需要的字型大小不同，96 DPI 時剛好會用到這個字型。

試過但沒用的方法：fontconfig 的 `rejectfont`（Wine 不透過 fontconfig 找字型）、`QT_QPA_PLATFORM=windows:fontengine=freetype`（LINE 忽略這個設定）。

另外試過的替代字型：

| 字型 | 格式 | 結果 |
|---|---|---|
| Twemoji Mozilla | COLRv0 | 不會當，但 emoji 顯示成空白或方塊（Qt 沒有走彩色字型的繪製路徑） |
| Twitter Color Emoji | SVGinOT，附黑白向量外框 | 不會當，emoji 以黑白線條顯示，少數是方塊，可以接受 |

### 修正

用 Wine 的 FontSubstitutes，讓 Wine 遇到 `Noto Color Emoji` 時改用 `Twitter Color Emoji`，並把字型放進 prefix 的 `drive_c/windows/Fonts`。這已經寫進專案：

- `compat/sources.json` 的 `fonts`：固定字型壓縮檔的下載網址和 hash。
- `compat/runtime.py`：下載、解壓、驗證後複製到 prefix。
- `line-linux` 的 `configure_wine()`：加上 `"Noto Color Emoji"="Twitter Color Emoji"` 這筆登錄值。

詳細說明見 `compat/README.md` 的「Emoji font」段落。換 DPI 時**不需要**再清 `LINE.ini` 的視窗位置。

## 8. 筆電螢幕和外接螢幕的 DPI

`kscreen-doctor -o` 查到的螢幕：

| 螢幕 | 解析度 | KDE 縮放 | 適合的 Wine DPI |
|---|---|---|---|
| 筆電（eDP-1） | 2560×1600 | 150% | 144 |
| 外接（HDMI-A-1） | 1920×1080 | 100% | 96 |

- 兩種設定在各自的螢幕上，看起來的實際大小差不多。
- **Wine 的 DPI 只有一個值，不會跟著螢幕自動切換**，換螢幕要自己改。

### DPI 和縮放比例的對照

Windows（和 Wine）以 96 DPI 為 100%，公式是 **DPI = 96 × 縮放比例**：

| 縮放比例 | DPI（十進位） | 登錄檔裡看到的值（十六進位） |
|---|---|---|
| 100% | 96 | `0x60` |
| 125% | 120 | `0x78` |
| 150% | 144 | `0x90` |
| 175% | 168 | `0xa8` |
| 200% | 192 | `0xc0` |

- `linedpi` 輸入的是十進位（例如 `linedpi 144`）。
- 用 `wine reg query` 或看 `~/.local/share/line-linux/wine/user.reg` 時，`LogPixels` 顯示的是十六進位，例如 `dword:00000090` 就是 144（150%）。
- 選跟 KDE 的縮放比例一樣的值，LINE 看起來的大小就會和其他程式一致。
- 2026-12-26 目前設定：144（150%，筆電螢幕）。

### `linedpi` 函式

加在 `~/.config/fish/config.fish`：

```fish
function linedpi --description 'Set LINE DPI (96 external / 144 laptop)'
    set -l prefix ~/.local/share/line-linux/wine
    set -l ini $prefix/drive_c/users/jeff/AppData/Local/LINE/Data/LINE.ini
    WINEPREFIX=$prefix wineserver -k
    test -f $ini; and sed -i -E '/^(window_rect_|last_all_in_one_list_width=)/d' $ini
    WINEPREFIX=$prefix wine reg add 'HKCU\Control Panel\Desktop' /v LogPixels /t REG_DWORD /d $argv[1] /f 2>/dev/null
end
```

用法：

```fish
linedpi 96     # 外接螢幕
linedpi 144    # 筆電螢幕
line
```

依序做三件事：關掉 LINE → 清掉 `LINE.ini` 的視窗位置 → 設定 DPI。

> 第 7 段更正後，清視窗位置那一行（`test -f $ini; and sed ...`）已經不需要，留著也無害。

## 9. LINE 相關 log 位置

| 位置 | 內容 |
|---|---|
| `~/.local/state/line-linux/install.log` | 最近一次 `line-linux install` 的輸出 |
| `~/.local/state/line-linux/run.log` | 這次啟動的 Wine 輸出 |
| `~/.local/state/line-linux/run.previous.log` | 上一次啟動的輸出（只保留兩次） |
| `.../AppData/Local/LINE/bin/update_log.txt` | LINE 更新程式的 log（版本、偵測到的 Windows 版本） |
| `.../AppData/Local/LINE/Data/plugin/LineCall/<版本>/steplog.log` | 通話元件的啟動步驟 |
| `.../AppData/Local/LINE/bin/current/.sentry-native/` | LINE 的當機紀錄（`last_crash`、`.dmp`） |
| `.../AppData/Local/LINE/Data/LINE.ini` | LINE 的設定，包括視窗位置 |

`...` = `~/.local/share/line-linux/wine/drive_c/users/jeff`

## 10. 2026-12-26 LINE 自動更新到 26.7 後：`WTSAPI32.dll`、`bcrypt.dll` `NO_SIGNATURE`

### 症狀

啟動時又跳出 `Security verification failed`，`File : C:\windows\system32\WTSAPI32.dll`，`Reason : NO_SIGNATURE`。加入 `wtsapi32.dll` 後，再加入 `bcrypt.dll`。

### 原因

- 這次不是 hash 失效。LINE 在 2026-12-16 自動從 26.6.0.4004 更新到 26.7.0.4043（舊版留在 `AppData/Local/LINE/bin/old/`），新版多檢查了這兩個 DLL。
- 查版本的方法：在 `LINE.exe` 裡找 `FileVersion` 字串。

### 修正

和第 5 段 `dxgi.dll` 一樣，在 `compat/sources.json` 的 `modules` 加上：

| DLL | 版本 | symbol server 路徑 | SHA-256 |
|---|---|---|---|
| `wtsapi32.dll` | 10.0.19041.5607 | `wtsapi32.dll/4ACF86BD14000/wtsapi32.dll` | `d26e962e…e8ad4c2` |
| `bcrypt.dll` | 10.0.19041.7943 | `bcrypt.dll/743E202927000/bcrypt.dll` | `4e57bed5…4f8d9bf` |

- `wtsapi32.dll` 實際下載到的 hash 和 Winbindex 記錄的不同，原因跟第 1 段一樣：Microsoft 重新簽章過。所以要以實際下載的檔案算出來的 hash 為準。
- 改完後**要從 repo 目錄執行 `./line-linux install`**，不能只打 `line-linux install`：`~/.local/bin/line-linux` 和 `~/.local/share/line-linux/helper/compat/` 是安裝時複製過去的，從 repo 執行才會更新這兩份，再下載 DLL、放進 `system32`。不會重新安裝 LINE。
- 確認：`sha256sum ~/.local/share/line-linux/wine/drive_c/windows/system32/{wtsapi32,bcrypt}.dll`。

### 有沒有一勞永逸的方法

網路上其他在 Wine 跑 LINE 的專案（[Namnarak/line-linux-helper](https://github.com/Namnarak/line-linux-helper)、[xullul/line-linux](https://github.com/xullul/line-linux)、[michaelyshung/line-desktop](https://github.com/michaelyshung/line-desktop)、[ArifBryan/line-on-linux-bottles](https://github.com/ArifBryan/line-on-linux-bottles)）大多改成：用 `osslsigncode` 和本機產生、名稱叫「Microsoft Windows」的自簽憑證，把 prefix 裡所有 DLL 都簽一次。LINE 只檢查簽署者名稱，不檢查憑證鏈，所以 LINE 再多檢查哪個 DLL 都不受影響；缺點是 Wine 升級後要重簽，而且憑證冒用 Microsoft 名稱，私鑰要妥善保管。

決定先繼續用目前「一個一個加 Microsoft 真品 DLL」的做法。LINE 之後更新又出現新的 DLL，就照這段重做一次。
