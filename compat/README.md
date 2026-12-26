# Compatibility files

The launcher uses the official Windows LINE installer. It does not patch LINE,
change host certificates, or modify another Wine environment.

Recent LINE versions inspect the signatures of some system files. Wine's own DLL
files are not Microsoft-signed. In the dedicated LINE prefix, this helper keeps
Microsoft's unchanged files on disk for eight modules while explicitly selecting
Wine's **builtin implementations** with `WINEDLLOVERRIDES`:
`crypt32`, `winhttp`, `version`, `mfplat`, `userenv`, `dwmapi`, `dxgi`, and `msimg32`.

`sources.json` records the exact Microsoft HTTPS download URLs and SHA-256 hashes.
Seven files come from Microsoft's symbol server. The matching `msimg32.dll` and its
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

No LINE installer, Microsoft DLL, catalog, or compiled helper is distributed in
this repository. Cache and runtime files are local to the user; their original
vendors retain their rights. This approach has been checked with Wine 11 on
x86_64 Linux; future LINE or Wine releases can require changes.

References: [Microsoft MSDelta](https://learn.microsoft.com/en-us/windows/win32/devnotes/msdelta),
[catalog registration](https://learn.microsoft.com/en-us/windows/win32/api/mscat/nf-mscat-cryptcatadminaddcatalog),
[Microsoft Update Catalog: KB4343674](https://www.catalog.update.microsoft.com/Search.aspx?q=KB4343674).
