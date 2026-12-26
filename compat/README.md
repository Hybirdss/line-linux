# Compatibility files

The launcher uses the official Windows LINE installer. It does not patch LINE,
change host certificates, or modify another Wine environment.

Recent LINE versions inspect the signatures of some system files. Wine's own DLL
files are not Microsoft-signed. In the dedicated LINE prefix, this helper keeps
Microsoft's unchanged files on disk for ten modules while explicitly selecting
Wine's **builtin implementations** with `WINEDLLOVERRIDES`:
`crypt32`, `winhttp`, `version`, `mfplat`, `userenv`, `dwmapi`, `dxgi`, `wtsapi32`,
`bcrypt`, and `msimg32`.

`sources.json` records the exact Microsoft HTTPS download URLs and SHA-256 hashes.
Nine files come from Microsoft's symbol server. The matching `msimg32.dll` and its
Microsoft-signed catalog come from the official KB4343674 update. The helper uses
Microsoft's MSDelta decoder to reconstruct its four-step PA30 chain and checks
every input and output against the pinned CIX hashes, then checks the final
SHA-256 hashes. The decoder is only used during installation.

`windows.c` builds locally with MinGW. It wraps two Windows APIs: `ApplyDeltaB`
for extraction and `CryptCATAdminAddCatalog` for registering the original
Microsoft catalog in the dedicated Wine prefix. It checks the catalog member
with `WinVerifyTrust` and fails on verification errors. It does not create a
certificate, import a root, or change a trust result. The catalog check uses no
online revocation request; pinned file hashes are checked on each launch.

Wine can refresh the prefix when its version changes. The launcher lets that
refresh finish before restoring the pinned files and registering the catalog.
Ordinary launches do not download or compile files. Missing or changed source
files require running `line-linux install` again.

## Emoji font

LINE's bundled Qt (6.6) loads fonts through GDI. When it picks the host's
bitmap-only `Noto Color Emoji` (CBDT, no outlines), `GetOutlineTextMetrics`
returns incomplete data and `LINE.exe` crashes in `Qt6Core.dll` (observed at
96 DPI). The prefix therefore substitutes `Noto Color Emoji` with
`Twitter Color Emoji` (`FontSubstitutes` in `line-linux`).

That font is downloaded from the
[twemoji-color-font](https://github.com/13rac1/twemoji-color-font) v15.1.0
release. The archive and the single extracted `.ttf` are both pinned by SHA-256
in `sources.json`; only that member is read from the archive. The file is copied
into the prefix's `C:\windows\Fonts` on each launch, so it is not installed for
the host desktop. Its glyphs have outlines, so emoji appear in black and white:
Qt 6.6 does not render its SVG color layers, and a COLRv0 font (Twemoji Mozilla)
was tested and showed blank glyphs because its base glyphs are empty. Some
multi-codepoint emoji may still show as boxes. Font artwork is CC-BY 4.0 and
code is MIT, as stated by its upstream.

No LINE installer, Microsoft DLL, catalog, font, or compiled helper is distributed in
this repository. Cache and runtime files are local to the user; their original
vendors retain their rights. This approach has been checked with Wine 11 on
x86_64 Linux; future LINE or Wine releases can require changes.

References: [Microsoft MSDelta](https://learn.microsoft.com/en-us/windows/win32/devnotes/msdelta),
[catalog registration](https://learn.microsoft.com/en-us/windows/win32/api/mscat/nf-mscat-cryptcatadminaddcatalog),
[Microsoft Update Catalog: KB4343674](https://www.catalog.update.microsoft.com/Search.aspx?q=KB4343674).
