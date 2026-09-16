<img src="assets/banner.png" alt="緑色のノートパソコンと吹き出しを持つかわいいLinuxペンギン" width="100%">

# LINE Linux

**日本語** · [한국어](README.ko.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [English](README.en.md)

専用Wine環境とアプリケーションメニューのショートカットを使って、Linuxに公式Windows版LINEをインストールします。ヘルパーとドキュメントは日本語、韓国語、簡体字中国語、スペイン語、英語に対応しています。

**独立した非公式プロジェクトです。** ダウンロードするアプリはLINE公式サーバーから取得します。LINE内では自分のアカウントでログインしてください。アプリUIで利用できる言語は公式LINEの設定で管理されます。

## インストール

必要環境: **x86_64 Linux、Wine 11以降、X11またはXWayland**。Ubuntu/Debianでは先に[WineHQのガイド](https://gitlab.winehq.org/wine/wine/-/wikis/Debian-Ubuntu)に従ってWine 11以降をインストールしてください。

```bash
git clone https://github.com/Hybirdss/line-linux.git
cd line-linux
./line-linux --lang ja install
```

`sudo`を使わずに実行してください。ヘルパーは不足しているシステムパッケージのインストール前に確認を求めます。初回セットアップではMicrosoftから互換ファイルを直接ダウンロードし、小さなローカルヘルパーも作成します。完了後、アプリケーションメニューから**LINE Linux**を開き、電話番号またはQRで認証してください。

ターミナルコマンドが使えない場合は`~/.local/bin/line-linux`を使用してください。

## 日常の使い方

```bash
line-linux                      # アプリを開く
line-linux update               # 公式LINEを更新
line-linux doctor               # インストールを確認
line-linux autostart on         # デスクトップログイン時に起動
line-linux autostart off        # 自動起動を無効化
line-linux uninstall            # ランチャーを削除し、アプリデータを保持
```

`--lang ja`、`ko`、`zh`、`es`、`en`でヘルパーの言語を選べます。ロケールを検出し、インストール時に選んだ言語を記憶します。デフォルトのREADMEは日本語です。

`install --no-launch`はアプリを開かずにインストールし、`install --yes`はパッケージインストールを承認します。更新前にトレイアイコンも含めてLINEを終了してください。ヘルパー自体を更新するには、最新リポジトリをダウンロードして`install`を再実行します。

## 入力とデスクトップ統合

- Fcitx5/IBusの設定で日本語、韓国語、中国語入力を先に設定してください。WineはWayland上でもX11/XIM接続を使います。
- ヘルパーはLINE用のフォントとWindows Qtプラットフォームを設定します。システムの入力設定は変更しません。
- クリップボードの問題はデスクトップのXWayland対応を確認してください。トレイアイコンがない場合はバー/パネルを確認してください。一部のパネルでは旧式アイコンに`xembedsniproxy`が必要です。
- Hyprlandでタイル配置によりウィンドウが切れる場合は、`line.exe`のウィンドウクラスをフローティングに設定してください。

## ファイルとトラブルシューティング

| 項目 | デフォルトの場所 |
| --- | --- |
| ランチャー | `~/.local/bin/line-linux` |
| アプリ、ログイン、チャットデータ | `~/.local/share/line-linux/wine` |
| ログ | `~/.local/state/line-linux` |
| ダウンロードキャッシュ | `~/.cache/line-linux` |

標準のXDGデータ/設定/キャッシュ/状態変数に対応し、`XDG_BIN_HOME`でランチャーディレクトリを変更できます。`uninstall`はWineデータディレクトリを保持します。アプリとデータを完全に削除する場合のみ、自分で削除してください。

まず`line-linux doctor`を実行してください。セットアップエラーは`install.log`、起動エラーは`run.log`で確認できます。[Issues](https://github.com/Hybirdss/line-linux/issues)でディストリビューション、Wineのバージョン、症状を報告してください。パスワード、認証コード、チャット内容は絶対に含めないでください。

このリポジトリにあるのはソースコードであり、LINEやMicrosoftのバイナリではありません。互換性ファイルには固定ハッシュがあり、専用LINE Wine環境にのみ適用されます。

**確認済み:** Arch Linux / Wine 11.15（2026-09-16）でLINE 26.4.2.3957の新規インストール、再セットアップ、ログイン画面の起動、韓国語の表示、自動起動の設定、ランチャー削除時のデータ保持を確認しました。アカウント認証、メッセージ・添付ファイルの送受信、通話、他のディストリビューションは未検証です。LINEやWineの更新により互換性が変わる場合があります。

[MIT License](LICENSE)はヘルパーコードを対象とします。アプリと商標はLINEが所有します。[公式LINE](https://line.me/) · [WineHQ](https://www.winehq.org/download)
