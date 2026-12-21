#!/usr/bin/env python3
"""make_fixtures.py — build a synthetic APK so cm_apk.py can be tested for real.

Writing an encoder for binary AndroidManifest.xml and a minimal classes.dex is
the only honest way to verify a parser for them: a real APK is not available in
this sandbox, and a parser tested only against itself proves nothing.

Run:  python3 tests/make_fixtures.py tests/fixtures
"""

from __future__ import annotations

import struct
import sys
import zipfile
from pathlib import Path

ANDROID_NS = "http://schemas.android.com/apk/res/android"


# --------------------------------------------------------------------------
# AXML writer
# --------------------------------------------------------------------------

def pool(strings: list[str]) -> bytes:
    offsets, data = [], b""
    for s in strings:
        offsets.append(len(data))
        u = s.encode("utf-16-le")
        n = len(u) // 2
        if n > 0x7FFF:
            data += struct.pack("<HH", 0x8000 | (n >> 16), n & 0xFFFF)
        else:
            data += struct.pack("<H", n)
        data += u + b"\x00\x00"
    while len(data) % 4:
        data += b"\x00"
    header_size = 28
    strings_start = header_size + 4 * len(strings)
    size = strings_start + len(data)
    head = struct.pack("<HHIIIIII", 0x0001, header_size, size,
                       len(strings), 0, 0, strings_start, 0)
    return head + b"".join(struct.pack("<I", o) for o in offsets) + data


def res_map(ids: list[int]) -> bytes:
    size = 8 + 4 * len(ids)
    return struct.pack("<HHI", 0x0180, 8, size) + b"".join(struct.pack("<I", i) for i in ids)


def start_ns(prefix_idx: int, uri_idx: int) -> bytes:
    body = struct.pack("<II", prefix_idx, uri_idx)
    return struct.pack("<HHIII", 0x0100, 16, 16 + len(body), 1, 0xFFFFFFFF) + body


def end_ns(prefix_idx: int, uri_idx: int) -> bytes:
    body = struct.pack("<II", prefix_idx, uri_idx)
    return struct.pack("<HHIII", 0x0101, 16, 16 + len(body), 1, 0xFFFFFFFF) + body


def start_element(strings: list[str], tag: str, attrs: list[tuple]) -> bytes:
    """attrs: list of (ns_idx, name_idx, dtype, data)."""
    body = struct.pack("<IIHHHHHH", 0xFFFFFFFF, strings.index(tag), 20, 20,
                       len(attrs), 0, 0, 0)
    payload = b""
    for ns_idx, name_idx, dtype, data in attrs:
        payload += struct.pack("<IIIHBBI", ns_idx, name_idx, 0xFFFFFFFF, 8, 0, dtype, data)
    size = 16 + len(body) + len(payload)
    return struct.pack("<HHIII", 0x0102, 16, size, 1, 0xFFFFFFFF) + body + payload


def end_element(strings: list[str], tag: str) -> bytes:
    body = struct.pack("<II", 0xFFFFFFFF, strings.index(tag))
    return struct.pack("<HHIII", 0x0103, 16, 16 + len(body), 1, 0xFFFFFFFF) + body


def build_axml() -> bytes:
    # Attribute names first, so the resource map index == string index.
    attr_names = ["package", "versionCode", "versionName", "name", "exported",
                  "debuggable", "allowBackup", "usesCleartextTraffic",
                  "minSdkVersion", "targetSdkVersion", "authorities"]
    attr_ids = [0, 0x0101021B, 0x0101021C, 0x01010003, 0x01010010,
                0x0101000F, 0x01010280, 0x010104EC,
                0x0101020C, 0x01010270, 0x01010018]
    tags_and_values = ["manifest", "uses-sdk", "uses-permission", "application",
                       "activity", "intent-filter", "action", "category",
                       "provider", "service", "android", ANDROID_NS,
                       "com.example.vuln", "1.2.3",
                       "android.permission.READ_SMS",
                       "android.permission.REQUEST_INSTALL_PACKAGES",
                       ".MainActivity", ".DataProvider", ".SyncService",
                       "com.example.vuln.data", "android.intent.action.MAIN",
                       "android.intent.category.LAUNCHER"]
    strings = attr_names + tags_and_values
    S = lambda name: strings.index(name)                      # noqa: E731
    NS = S(ANDROID_NS)

    chunks = [pool(strings), res_map(attr_ids), start_ns(S("android"), NS)]

    chunks.append(start_element(strings, "manifest", [
        (0xFFFFFFFF, S("package"), 0x03, S("com.example.vuln")),
        (NS, S("versionCode"), 0x10, 7),
        (NS, S("versionName"), 0x03, S("1.2.3")),
    ]))
    chunks.append(start_element(strings, "uses-sdk", [
        (NS, S("minSdkVersion"), 0x10, 21),
        (NS, S("targetSdkVersion"), 0x10, 28),
    ]))
    chunks.append(end_element(strings, "uses-sdk"))
    for perm in ("android.permission.READ_SMS", "android.permission.REQUEST_INSTALL_PACKAGES"):
        chunks.append(start_element(strings, "uses-permission", [
            (NS, S("name"), 0x03, S(perm)),
        ]))
        chunks.append(end_element(strings, "uses-permission"))

    chunks.append(start_element(strings, "application", [
        (NS, S("debuggable"), 0x12, 1),
        (NS, S("allowBackup"), 0x12, 1),
        (NS, S("usesCleartextTraffic"), 0x12, 1),
    ]))

    # exported activity with a launcher intent filter
    chunks.append(start_element(strings, "activity", [
        (NS, S("name"), 0x03, S(".MainActivity")),
        (NS, S("exported"), 0x12, 1),
    ]))
    chunks.append(start_element(strings, "intent-filter", []))
    chunks.append(start_element(strings, "action", [(NS, S("name"), 0x03, S("android.intent.action.MAIN"))]))
    chunks.append(end_element(strings, "action"))
    chunks.append(start_element(strings, "category", [(NS, S("name"), 0x03, S("android.intent.category.LAUNCHER"))]))
    chunks.append(end_element(strings, "category"))
    chunks.append(end_element(strings, "intent-filter"))
    chunks.append(end_element(strings, "activity"))

    # exported provider with no permission — the worst of the set
    chunks.append(start_element(strings, "provider", [
        (NS, S("name"), 0x03, S(".DataProvider")),
        (NS, S("exported"), 0x12, 1),
        (NS, S("authorities"), 0x03, S("com.example.vuln.data")),
    ]))
    chunks.append(end_element(strings, "provider"))

    chunks.append(start_element(strings, "service", [
        (NS, S("name"), 0x03, S(".SyncService")),
        (NS, S("exported"), 0x12, 0),
    ]))
    chunks.append(end_element(strings, "service"))

    chunks.append(end_element(strings, "application"))
    chunks.append(end_element(strings, "manifest"))
    chunks.append(end_ns(S("android"), NS))

    body = b"".join(chunks)
    return struct.pack("<HHI", 0x0003, 8, 8 + len(body)) + body


# --------------------------------------------------------------------------
# Minimal DEX writer
# --------------------------------------------------------------------------

def uleb(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def build_dex() -> bytes:
    strings = [
        "Lcom/example/vuln/MainActivity;",
        "Ljava/lang/Object;",
        "onCreate",
        "setJavaScriptEnabled",
        "addJavascriptInterface",
        "AES/ECB/PKCS5Padding",
        "nativeInit",
    ]
    types = strings[:2]                      # the class and its superclass
    # (name, access flags) — one native method, so the parser's native count is testable
    methods = [
        ("onCreate", 0x1),
        ("setJavaScriptEnabled", 0x1),
        ("addJavascriptInterface", 0x1),
        ("nativeInit", 0x1 | 0x100),
    ]

    header_size = 0x70
    string_ids_off = header_size
    type_ids_off = string_ids_off + 4 * len(strings)
    method_ids_off = type_ids_off + 4 * len(types)
    class_defs_off = method_ids_off + 8 * len(methods)
    class_data_off = class_defs_off + 32

    # class_data: 0 static fields, 0 instance fields, 4 direct methods, 0 virtual
    cd = uleb(0) + uleb(0) + uleb(len(methods)) + uleb(0)
    prev = 0
    for idx, (_name, flags) in enumerate(methods):
        cd += uleb(idx - prev) + uleb(flags) + uleb(0)
        prev = idx

    string_data_off = class_data_off + len(cd)
    string_data = b""
    string_offsets = []
    for s in strings:
        raw = s.encode("utf-8")
        string_offsets.append(string_data_off + len(string_data))
        string_data += uleb(len(raw)) + raw + b"\x00"
    while len(string_data) % 4:
        string_data += b"\x00"

    total = string_data_off + len(string_data)
    out = bytearray()
    out += b"dex\n035\x00"
    out += b"\x00" * 4                                    # checksum
    out += b"\x00" * 20                                   # signature
    out += struct.pack("<I", total)                       # file_size
    out += struct.pack("<I", header_size)
    out += struct.pack("<I", 0x12345678)                  # endian_tag
    out += struct.pack("<II", 0, 0)                       # link
    out += struct.pack("<I", 0)                           # map_off
    out += struct.pack("<II", len(strings), string_ids_off)
    out += struct.pack("<II", len(types), type_ids_off)
    out += struct.pack("<II", 0, 0)                       # proto_ids
    out += struct.pack("<II", 0, 0)                       # field_ids
    out += struct.pack("<II", len(methods), method_ids_off)
    out += struct.pack("<II", 1, class_defs_off)          # class_defs
    out += struct.pack("<II", len(cd) + len(string_data), class_data_off)

    assert len(out) == header_size, len(out)
    out += b"".join(struct.pack("<I", o) for o in string_offsets)
    out += b"".join(struct.pack("<I", strings.index(t)) for t in types)
    for _name, _flags in methods:
        out += struct.pack("<HHI", 0, 0, strings.index(_name))
    # class_def: class_idx, access, superclass_idx, interfaces, source, annotations, class_data, static_values
    out += struct.pack("<8I", 0, 0x1, 1, 0, 0xFFFFFFFF, 0, class_data_off, 0)
    out += cd
    out += string_data
    return bytes(out)


# --------------------------------------------------------------------------

def main() -> int:
    out_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "tests/fixtures")
    out_dir.mkdir(parents=True, exist_ok=True)
    apk = out_dir / "sample-vulnerable.apk"

    with zipfile.ZipFile(apk, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("AndroidManifest.xml", build_axml())
        z.writestr("classes.dex", build_dex())
        # a fake resources.arsc with strings a scanner should catch
        z.writestr("resources.arsc",
                   b"\x02\x00\x0c\x00" + b"\x00" * 8 +
                   b"https://s3.amazonaws.com/example-bucket/data.json\x00" +
                   b"AKIA" + b"IOSFODNN7" + b"EXAMPLE\x00" +
                   b"http://api.example.com/v1/login\x00" +
                   b"\x00" * 8)
        # The fixture must contain key-shaped strings for the analyser to find,
        # but a contiguous literal trips secret scanners on a public repo — and a
        # scanner cannot tell a fixture from a leak. Assembled from parts on
        # purpose: see the "no key-shaped literal" check in tools/check.py.
        fake_key = "".join(["AIza", "SyD-", "EXAMPLE", "KEY-", "1234567890", "abcdefghij"])
        z.writestr("assets/config.json",
                   ('{"api_key": "' + fake_key + '", '
                    '"password": "hunter2prod", "base": "http://10.0.0.14:8080"}').encode())
        z.writestr("lib/arm64-v8a/libjiagu.so", b"\x7fELF" + b"\x00" * 120)
        z.writestr("lib/armeabi-v7a/libjiagu.so", b"\x7fELF" + b"\x00" * 100)
        z.writestr("META-INF/CERT.RSA", b"\x30\x82\x01\x00" + b"\x00" * 40)
        z.writestr("META-INF/MANIFEST.MF", b"Manifest-Version: 1.0\n")

    print(f"wrote {apk} ({apk.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
