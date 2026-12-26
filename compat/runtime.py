#!/usr/bin/env python3
"""Prepare hash-pinned Microsoft disk files for Wine's builtin implementations."""
# SPDX-License-Identifier: MIT
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
SOURCES = json.loads((HERE / "sources.json").read_text())
MODULES = {item["name"]: item for item in SOURCES["modules"]}
MODULES["msimg32.dll"] = SOURCES["msimg32"]
# Outline fonts substituted for bitmap-only host fonts that crash LINE's Qt GDI path.
FONTS = {item["name"]: item for item in SOURCES.get("fonts", [])}
OVERRIDES = "mscoree=d;mshtml=d;winemenubuilder.exe=d;" + ",".join(name[:-4] for name in MODULES) + "=b"


def digest(path, algorithm="sha256"):
    if not path.is_file():
        return None
    with path.open("rb") as stream:
        result = hashlib.new(algorithm)
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
        return result.hexdigest()


def verify(path, expected, algorithm="sha256"):
    if path.is_symlink() or digest(path, algorithm) != expected:
        raise ValueError(f"Integrity verification failed: {path.name}")


def atomic_copy(source, destination):
    descriptor, temporary = tempfile.mkstemp(prefix=".line-linux-", dir=destination.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream, source.open("rb") as original:
            shutil.copyfileobj(original, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, 0o644)
        os.replace(temporary, destination)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def download(item, target):
    if not target.is_symlink() and digest(target) == item["sha256"]:
        return
    temporary = target.with_suffix(target.suffix + ".part")
    # curl enforces HTTPS for redirects as well as the initial request.
    try:
        subprocess.run(["curl", "--fail", "--location", "--proto", "=https", "--proto-redir", "=https",
                        "--retry", "2", "--connect-timeout", "15", "--max-time", "600",
                        "--output", str(temporary), item["url"]], check=True)
        verify(temporary, item["sha256"])
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)


def extract_font(item, runtime, cache):
    target = runtime / item["name"]
    if not target.is_symlink() and digest(target) == item["member_sha256"]:
        return
    archive = cache / item["archive"]
    download(item, archive)
    descriptor, temporary = tempfile.mkstemp(prefix=".line-linux-", dir=runtime)
    try:
        # Read one named member as a stream; nothing else from the archive touches the disk.
        with tarfile.open(archive, "r:gz") as bundle, os.fdopen(descriptor, "wb") as stream:
            member = bundle.getmember(item["member"])
            if not member.isfile():
                raise ValueError(f"Unexpected archive member: {item['member']}")
            shutil.copyfileobj(bundle.extractfile(member), stream)
            stream.flush()
            os.fsync(stream.fileno())
        verify(Path(temporary), item["member_sha256"])
        os.chmod(temporary, 0o644)
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def windows_path(path):
    return "Z:" + str(path.resolve()).replace("/", "\\")


def compile_helper(runtime):
    subprocess.run(["x86_64-w64-mingw32-gcc", "-Os", "-s", "-Wall", "-Wextra", "-municode",
                    str(HERE / "windows.c"), "-o", str(runtime / "windows.exe.part"),
                    "-lwintrust", "-lcrypt32"], check=True)
    os.replace(runtime / "windows.exe.part", runtime / "windows.exe")


def prepare(runtime, cache):
    runtime.mkdir(parents=True, exist_ok=True)
    cache.mkdir(parents=True, exist_ok=True)
    for item in SOURCES["modules"]:
        download(item, runtime / item["name"])
    for item in FONTS.values():
        extract_font(item, runtime, cache)
    compile_helper(runtime)
    dll = runtime / "msimg32.dll"
    catalog = runtime / "msimg32.cat"
    if digest(dll) == SOURCES["msimg32"]["sha256"] and digest(catalog) == SOURCES["msimg32"]["catalog_sha256"]:
        return
    package = cache / "KB4343674.msu"
    download(SOURCES["update"], package)
    # The official update is only ~2.5 MB; extraction never goes to /tmp.
    with tempfile.TemporaryDirectory(prefix="runtime-", dir=cache) as directory:
        work = Path(directory)
        download(SOURCES["msdelta"], work / "msdelta.dll")
        subprocess.run(["cabextract", "-q", "-F", "Windows6.0-KB4343674-x64.cab", "-d", str(work), str(package)], check=True)
        subprocess.run(["cabextract", "-q", "-d", str(work), str(work / "Windows6.0-KB4343674-x64.cab")], check=True)
        steps = [
            ("29", None, "gdiplus11.dll", "537a8d5329fe7deeb8f9af89e17dd2d4809a4b74", "82c2438342c8be00b3c49d2b5fdcb535ab67e22e"),
            ("30", "gdiplus11.dll", "gdiplus10.dll", "b898439fbc1028ab57c1f47103282eb2c16feeb2", "135e151979ca435b6ae4af3a62512517fc1108ee"),
            ("33", "gdiplus10.dll", "mf3216.dll", "f5fec02016393db8c1782bf7c2e0d5b70feb4c4d", "3a90df25b1df8b3a6734249b1f6df582b50829af"),
            ("35", "mf3216.dll", "msimg32.dll", "93efb98e781cf62817881b232674ccbada68971b", "4b8220070df15eeb755367793581fa41d729e4e5"),
        ]
        environment = dict(os.environ, WINEDLLOVERRIDES="msdelta=n;mscoree=d;mshtml=d;winemenubuilder.exe=d")
        for patch, basis, output, patch_hash, output_hash in steps:
            verify(work / patch, patch_hash, "sha1")
            subprocess.run(["wine", str(runtime / "windows.exe"), "delta", windows_path(work / "msdelta.dll"),
                            windows_path(work / basis) if basis else "-", windows_path(work / patch),
                            windows_path(work / output)], env=environment, check=True)
            verify(work / output, output_hash, "sha1")
        verify(work / "msimg32.dll", SOURCES["msimg32"]["sha256"])
        catalog_source = work / SOURCES["msimg32"]["catalog_name"]
        verify(catalog_source, SOURCES["msimg32"]["catalog_sha256"])
        atomic_copy(work / "msimg32.dll", dll)
        atomic_copy(catalog_source, catalog)


def check_sources(runtime):
    for name, item in MODULES.items():
        verify(runtime / name, item["sha256"])
    verify(runtime / "msimg32.cat", SOURCES["msimg32"]["catalog_sha256"])
    for name, item in FONTS.items():
        verify(runtime / name, item["member_sha256"])
    if not (runtime / "windows.exe").is_file():
        raise ValueError("Compatibility helper is missing; run line-linux install")


def apply(runtime, prefix):
    check_sources(runtime)
    system32 = prefix / "drive_c/windows/system32"
    if not system32.is_dir() or not system32.resolve().is_relative_to(prefix.resolve()):
        raise ValueError("Invalid dedicated Wine prefix")
    if (prefix / "dosdevices/z:").resolve() != Path("/"):
        raise ValueError("The dedicated Wine prefix must map Z: to /")
    for name, item in MODULES.items():
        destination = system32 / name
        if destination.is_symlink() or digest(destination) != item["sha256"]:
            atomic_copy(runtime / name, destination)
    fonts = prefix / "drive_c/windows/Fonts"
    fonts.mkdir(exist_ok=True)
    if not fonts.resolve().is_relative_to(prefix.resolve()):
        raise ValueError("Invalid dedicated Wine prefix")
    for name, item in FONTS.items():
        destination = fonts / name
        if destination.is_symlink() or digest(destination) != item["member_sha256"]:
            atomic_copy(runtime / name, destination)
    subprocess.run(["wine", str(runtime / "windows.exe"), "catalog", windows_path(runtime / "msimg32.cat"),
                    "C:\\windows\\system32\\msimg32.dll"], check=True,
                   env=dict(os.environ, WINEDLLOVERRIDES=OVERRIDES))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "apply", "check", "overrides"])
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    if args.action == "overrides":
        print(OVERRIDES)
        return
    if args.runtime is None or not args.runtime.is_absolute():
        parser.error("--runtime must be absolute")
    prefix = Path(os.environ.get("WINEPREFIX", ""))
    if not prefix.is_absolute():
        parser.error("WINEPREFIX must be explicit and absolute")
    args.runtime.mkdir(parents=True, exist_ok=True)
    with (args.runtime / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if args.action == "prepare":
            if args.cache is None or not args.cache.is_absolute():
                parser.error("--cache must be absolute")
            prepare(args.runtime, args.cache)
            check_sources(args.runtime)
        elif args.action == "apply":
            apply(args.runtime, prefix)
        else:
            check_sources(args.runtime)
            print("Microsoft runtime source hashes verified")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"LINE runtime preparation failed: {error}", file=sys.stderr)
        sys.exit(1)
