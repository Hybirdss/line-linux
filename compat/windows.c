/* SPDX-License-Identifier: MIT
 * Small wrappers around Microsoft's unchanged MSDelta and catalog APIs.
 */
#ifndef UNICODE
#define UNICODE
#endif
#define _UNICODE
#include <windows.h>
#include <mscat.h>
#include <wintrust.h>
#include <softpub.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { void *start; SIZE_T size; BOOL editable; } DeltaInput;
typedef struct { void *start; SIZE_T size; } DeltaOutput;
typedef BOOL (WINAPI *ApplyDelta)(ULONGLONG, DeltaInput, DeltaInput, DeltaOutput *);
typedef BOOL (WINAPI *FreeDelta)(void *);

static DeltaInput read_file(const wchar_t *path) {
    DeltaInput result = {0};
    if (!wcscmp(path, L"-")) return result;
    FILE *file = _wfopen(path, L"rb");
    if (!file || fseek(file, 0, SEEK_END)) exit(2);
    long length = ftell(file);
    if (length <= 0 || length > 32 * 1024 * 1024) exit(2);
    result.size = (SIZE_T)length;
    rewind(file);
    result.start = malloc(result.size);
    if (!result.start || fread(result.start, 1, result.size, file) != result.size) exit(2);
    fclose(file);
    return result;
}

static int delta(wchar_t **args) {
    HMODULE library = LoadLibraryW(args[0]);
    if (!library) return 3;
    ApplyDelta apply = (ApplyDelta)(void *)GetProcAddress(library, "ApplyDeltaB");
    FreeDelta release = (FreeDelta)(void *)GetProcAddress(library, "DeltaFree");
    if (!apply || !release) return 3;
    DeltaInput source = read_file(args[1]), patch = read_file(args[2]);
    DeltaOutput output = {0};
    if (!apply(0, source, patch, &output)) return 4;
    FILE *file = _wfopen(args[3], L"wb");
    if (!file || fwrite(output.start, 1, output.size, file) != output.size) return 5;
    if (fclose(file)) return 5;
    release(output.start);
    free(source.start);
    free(patch.start);
    FreeLibrary(library);
    return 0;
}

static int catalog(wchar_t *catalog_path, const wchar_t *member_path) {
    HCATADMIN admin = NULL;
    HCATINFO added = NULL, match = NULL;
    HANDLE file = INVALID_HANDLE_VALUE;
    int status = 6;
    if (!CryptCATAdminAcquireContext(&admin, NULL, 0)) goto cleanup;
    added = CryptCATAdminAddCatalog(admin, catalog_path, L"line-linux-msimg32.cat", 0);
    if (!added) goto cleanup;
    file = CreateFileW(member_path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
    if (file == INVALID_HANDLE_VALUE) goto cleanup;
    DWORD count = 0;
    BYTE hash[128];
    if (!CryptCATAdminCalcHashFromFileHandle(file, &count, NULL, 0) || count > sizeof(hash)) goto cleanup;
    if (!CryptCATAdminCalcHashFromFileHandle(file, &count, hash, 0)) goto cleanup;
    match = CryptCATAdminEnumCatalogFromHash(admin, hash, count, 0, NULL);
    if (!match) goto cleanup;
    CATALOG_INFO info = {0};
    info.cbStruct = sizeof(info);
    if (!CryptCATCatalogInfoFromContext(match, &info, 0)) goto cleanup;
    WCHAR tag[257] = {0};
    for (DWORD i = 0; i < count; i++) swprintf(tag + 2*i, 3, L"%02X", hash[i]);
    WINTRUST_CATALOG_INFO ci = {0};
    ci.cbStruct = sizeof(ci);
    ci.pcwszCatalogFilePath = info.wszCatalogFile;
    ci.pcwszMemberTag = tag;
    ci.pcwszMemberFilePath = member_path;
    ci.hMemberFile = file;
    ci.pbCalculatedFileHash = hash;
    ci.cbCalculatedFileHash = count;
    ci.hCatAdmin = admin;
    WINTRUST_DATA wd = {0};
    wd.cbStruct = sizeof(wd);
    wd.dwUIChoice = WTD_UI_NONE;
    wd.fdwRevocationChecks = WTD_REVOKE_NONE;
    wd.dwUnionChoice = WTD_CHOICE_CATALOG;
    wd.pCatalog = &ci;
    wd.dwStateAction = WTD_STATEACTION_VERIFY;
    wd.dwProvFlags = WTD_REVOCATION_CHECK_NONE;
    GUID action = WINTRUST_ACTION_GENERIC_VERIFY_V2;
    LONG result = WinVerifyTrust(NULL, &action, &wd);
    fprintf(stderr, "Microsoft catalog member verification: 0x%08lx\n", (unsigned long)result);
    wd.dwStateAction = WTD_STATEACTION_CLOSE;
    WinVerifyTrust(NULL, &action, &wd);
    status = result == 0 ? 0 : 7;
cleanup:
    if (file != INVALID_HANDLE_VALUE) CloseHandle(file);
    if (match) CryptCATAdminReleaseCatalogContext(admin, match, 0);
    if (added) CryptCATAdminReleaseCatalogContext(admin, added, 0);
    if (admin) CryptCATAdminReleaseContext(admin, 0);
    return status;
}

int wmain(int argc, wchar_t **argv) {
    if (argc == 6 && !wcscmp(argv[1], L"delta")) return delta(argv + 2);
    if (argc == 4 && !wcscmp(argv[1], L"catalog")) return catalog(argv[2], argv[3]);
    fprintf(stderr, "Usage: windows.exe delta DLL SOURCE PATCH OUTPUT | catalog CATALOG MEMBER\n");
    return 1;
}
