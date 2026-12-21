#!/usr/bin/env python3
"""cm_apk.py — deep static analysis of an Android APK, with no external tools.

Goes inside the package and reports what is actually in there:

  * every entry, its size and its kind (dex, resources, native libs, assets, certs)
  * the binary AndroidManifest.xml — package, version, SDK levels, permissions,
    every activity/service/receiver/provider with its exported flag and intent
    filters, and the application flags that matter for security
  * classes.dex (and every classesN.dex) — class names, packages, method and
    field counts, native methods, and the API calls that usually mean trouble
  * resources.arsc and assets — printable strings, scanned for secrets and hosts
  * the signing material — v1 certs, the v2/v3 signing block, and cert details
    when openssl is available
  * a findings list: what is wrong, why it matters, and what to change

Only the Python standard library is used, and large entries are read in
bounded chunks so a 2 GB APK does not need 2 GB of RAM.

Usage
  python3 cm_apk.py app.apk                     # markdown report
  python3 cm_apk.py app.apk --json              # machine-readable
  python3 cm_apk.py app.apk --strings --limit 200
  python3 cm_apk.py app.apk --decompile         # use jadx/apktool if installed
  python3 cm_apk.py app.apk --extract-dex ./out # dump classes*.dex for other tools

Exit codes: 0 analysed, 2 not an APK / IO error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

MAX_SCAN_BYTES = 512 * 1024 * 1024          # per entry, for string extraction
CHUNK = 1 << 20

# ----------------------------------------------------------------------------
# Binary XML (AXML)
# ----------------------------------------------------------------------------

RES_STRING_POOL = 0x0001
RES_XML_START_NAMESPACE = 0x0100
RES_XML_END_NAMESPACE = 0x0101
RES_XML_START_ELEMENT = 0x0102
RES_XML_END_ELEMENT = 0x0103
RES_XML_RESOURCE_MAP = 0x0180

# Attribute names as resource ids, for manifests produced by aapt2 (where the
# name string is empty and only the resource id is present).
ATTR_IDS = {
    0x01010000: "theme", 0x01010001: "label", 0x01010002: "icon",
    0x01010003: "name", 0x01010006: "permission", 0x01010009: "protectionLevel",
    0x0101000E: "enabled", 0x0101000F: "debuggable", 0x01010010: "exported",
    0x01010011: "process", 0x01010018: "authorities", 0x0101001D: "launchMode",
    0x0101001E: "screenOrientation", 0x0101001F: "configChanges",
    0x01010024: "value", 0x01010025: "resource", 0x0101020C: "minSdkVersion",
    0x0101021B: "versionCode", 0x0101021C: "versionName",
    0x01010270: "targetSdkVersion", 0x01010271: "maxSdkVersion",
    0x01010280: "allowBackup", 0x0101028E: "required",
    0x010103A7: "parentActivityName", 0x010103F6: "grantUriPermissions",
    0x010104EC: "usesCleartextTraffic", 0x01010527: "networkSecurityConfig",
    0x01010572: "requestLegacyExternalStorage", 0x01010579: "extractNativeLibs",
    0x01010600: "usesPermissionFlags", 0x01010027: "sharedUserId",
    0x01010028: "sharedUserLabel", 0x0101002B: "taskAffinity",
    0x0101026C: "hardwareAccelerated", 0x01010281: "glEsVersion",
}

TYPE_REFERENCE = 0x01
TYPE_STRING = 0x03
TYPE_FLOAT = 0x04
TYPE_INT_DEC = 0x10
TYPE_INT_HEX = 0x11
TYPE_INT_BOOLEAN = 0x12


class AxmlError(Exception):
    pass


def _read_string_pool(buf: bytes, off: int):
    """Return the list of strings in a RES_STRING_POOL chunk at `off`."""
    (_t, header_size, size, count, _styles, flags,
     strings_start, _styles_start) = struct.unpack_from("<HHIIIIII", buf, off)
    if header_size < 28 or count > 5_000_000:
        raise AxmlError("implausible string pool header")
    utf8 = bool(flags & 0x100)
    offsets = struct.unpack_from("<%dI" % count, buf, off + header_size)
    base = off + strings_start
    out = []
    for o in offsets:
        p = base + o
        if p >= len(buf):
            out.append("")
            continue
        try:
            if utf8:
                # utf16 length (1-2 bytes), then utf8 length (1-2 bytes)
                n = buf[p]
                p += 2 if n & 0x80 else 1
                n = buf[p]
                if n & 0x80:
                    n = ((n & 0x7F) << 8) | buf[p + 1]
                    p += 2
                else:
                    p += 1
                out.append(buf[p:p + n].decode("utf-8", errors="replace"))
            else:
                n = struct.unpack_from("<H", buf, p)[0]
                p += 2
                if n & 0x8000:
                    n = ((n & 0x7FFF) << 16) | struct.unpack_from("<H", buf, p)[0]
                    p += 2
                out.append(buf[p:p + n * 2].decode("utf-16-le", errors="replace"))
        except (IndexError, struct.error):
            out.append("")
    return out


def parse_axml(buf: bytes) -> dict:
    """Parse binary AndroidManifest.xml into a nested element tree."""
    if len(buf) < 8:
        raise AxmlError("file too small")
    ftype, header_size, total = struct.unpack_from("<HHI", buf, 0)
    if ftype != 0x0003:
        raise AxmlError("not a binary XML document")
    if total > len(buf):
        raise AxmlError("declared size exceeds file size")

    strings: list[str] = []
    res_map: list[int] = []
    elements: list[dict] = []
    stack: list[dict] = []
    root = None

    off = header_size
    while off + 8 <= min(total, len(buf)):
        ctype, chsize, csize = struct.unpack_from("<HHI", buf, off)
        if csize < 8 or off + csize > len(buf):
            break
        if ctype == RES_STRING_POOL:
            strings = _read_string_pool(buf, off)
        elif ctype == RES_XML_RESOURCE_MAP:
            n = (csize - chsize) // 4
            res_map = list(struct.unpack_from("<%dI" % n, buf, off + chsize))
        elif ctype == RES_XML_START_ELEMENT:
            if chsize < 16:
                break
            _ln, _cm = struct.unpack_from("<II", buf, off + 8)
            _ns, name_idx, attr_start, attr_size, attr_count = struct.unpack_from(
                "<IIHHH", buf, off + chsize)
            attrs = {}
            for i in range(attr_count):
                a = off + chsize + attr_start + i * attr_size
                if a + 20 > len(buf):
                    break
                a_ns, a_name, a_raw = struct.unpack_from("<III", buf, a)
                _vsize, _res0, dtype, data = struct.unpack_from("<HBBI", buf, a + 12)
                attr_name = ""
                if a_name < len(res_map) and res_map[a_name]:
                    attr_name = ATTR_IDS.get(res_map[a_name], "attr_0x%08x" % res_map[a_name])
                if not attr_name and a_name < len(strings):
                    attr_name = strings[a_name]
                value = _typed_value(dtype, data, strings)
                attrs[attr_name or ("attr#%d" % i)] = value
            tag = strings[name_idx] if name_idx < len(strings) else ("tag#%d" % name_idx)
            el = {"tag": tag, "attrs": attrs, "children": []}
            if stack:
                stack[-1]["children"].append(el)
            else:
                root = el
            stack.append(el)
            elements.append(el)
        elif ctype == RES_XML_END_ELEMENT:
            if stack:
                stack.pop()
        off += csize

    return {"root": root, "elements": elements, "string_count": len(strings)}


def _typed_value(dtype: int, data: int, strings: list[str]):
    if dtype == TYPE_STRING:
        return strings[data] if data < len(strings) else ""
    if dtype == TYPE_INT_BOOLEAN:
        return bool(data)
    if dtype == TYPE_INT_HEX:
        return "0x%x" % data
    if dtype == TYPE_INT_DEC:
        return data
    if dtype == TYPE_REFERENCE:
        return "@ref/0x%08x" % data
    if dtype == TYPE_FLOAT:
        try:
            return struct.unpack("<f", struct.pack("<I", data))[0]
        except struct.error:
            return data
    return data


def parse_plain_manifest(buf: bytes) -> dict:
    """Fallback for APKs whose manifest is plain XML (test builds, some tools)."""
    import xml.etree.ElementTree as ET

    def strip(tag: str) -> str:
        return tag.rsplit("}", 1)[-1]

    def walk(node):
        attrs = {strip(k): v for k, v in node.attrib.items()}
        return {"tag": strip(node.tag), "attrs": attrs,
                "children": [walk(c) for c in list(node)]}

    root = ET.fromstring(buf.decode("utf-8", errors="replace"))
    tree = walk(root)
    flat = []

    def collect(n):
        flat.append(n)
        for c in n["children"]:
            collect(c)

    collect(tree)
    return {"root": tree, "elements": flat, "string_count": 0}


# ----------------------------------------------------------------------------
# DEX
# ----------------------------------------------------------------------------

DEX_MAGIC = b"dex\n"
ACC_PUBLIC, ACC_STATIC, ACC_NATIVE, ACC_ABSTRACT, ACC_INTERFACE = 0x1, 0x8, 0x100, 0x400, 0x200


class DexError(Exception):
    pass


def _uleb128(buf: bytes, off: int):
    result = 0
    shift = 0
    while True:
        if off >= len(buf):
            raise DexError("uleb128 past end")
        b = buf[off]
        off += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, off
        shift += 7
        if shift > 35:
            raise DexError("uleb128 too long")


def parse_dex(buf: bytes, name: str, max_classes: int = 200_000) -> dict:
    if len(buf) < 0x70 or not buf.startswith(DEX_MAGIC):
        raise DexError("not a dex file")
    (string_ids_size, string_ids_off, type_ids_size, type_ids_off,
     proto_ids_size, proto_ids_off, field_ids_size, field_ids_off,
     method_ids_size, method_ids_off, class_defs_size, class_defs_off,
     _data_size, _data_off) = struct.unpack_from("<14I", buf, 0x38)

    def sane(count, off, item):
        return 0 <= count <= 5_000_000 and 0 <= off <= max(0, len(buf) - 4) and (off + count * item) <= len(buf)

    if not sane(string_ids_size, string_ids_off, 4) or not sane(type_ids_size, type_ids_off, 4):
        raise DexError("implausible header")

    strings: list[str] = []
    for i in range(string_ids_size):
        off = struct.unpack_from("<I", buf, string_ids_off + i * 4)[0]
        try:
            n, p = _uleb128(buf, off)
            raw = buf[p:p + n]
            strings.append(raw.decode("utf-8", errors="replace"))
        except (DexError, struct.error):
            strings.append("")

    types = []
    for i in range(type_ids_size):
        idx = struct.unpack_from("<I", buf, type_ids_off + i * 4)[0]
        types.append(strings[idx] if idx < len(strings) else "")

    method_names = []
    if sane(method_ids_size, method_ids_off, 8):
        for i in range(method_ids_size):
            _c, _p, n_idx = struct.unpack_from("<HHI", buf, method_ids_off + i * 8)
            method_names.append(strings[n_idx] if n_idx < len(strings) else "")

    classes = []
    native_methods = 0
    if sane(class_defs_size, class_defs_off, 32):
        for i in range(min(class_defs_size, max_classes)):
            (class_idx, access, super_idx, _ifaces, _src, _ann,
             class_data_off, _static_values) = struct.unpack_from(
                "<8I", buf, class_defs_off + i * 32)
            cname = types[class_idx] if class_idx < len(types) else ""
            super_name = types[super_idx] if super_idx < len(types) else ""
            n_methods = 0
            if class_data_off:
                try:
                    p = class_data_off
                    sf, p = _uleb128(buf, p)
                    inf, p = _uleb128(buf, p)
                    dm, p = _uleb128(buf, p)
                    vm, p = _uleb128(buf, p)
                    n_methods = dm + vm
                    for _ in range(sf + inf):
                        _x, p = _uleb128(buf, p)
                        _y, p = _uleb128(buf, p)
                    for _ in range(dm + vm):
                        _mi, p = _uleb128(buf, p)
                        flags, p = _uleb128(buf, p)
                        _code, p = _uleb128(buf, p)
                        if flags & ACC_NATIVE:
                            native_methods += 1
                except DexError:
                    pass
            classes.append({
                "name": cname,
                "super": super_name,
                "access": access,
                "methods": n_methods,
                "interface": bool(access & ACC_INTERFACE),
                "abstract": bool(access & ACC_ABSTRACT),
            })

    return {
        "file": name,
        "size": len(buf),
        "strings": strings,
        "types": types,
        "methods": method_names,
        "classes": classes,
        "native_methods": native_methods,
        "counts": {
            "strings": string_ids_size, "types": type_ids_size,
            "protos": proto_ids_size, "fields": field_ids_size,
            "methods": method_ids_size, "classes": class_defs_size,
        },
    }


# ----------------------------------------------------------------------------
# Secrets, hosts, risky APIs
# ----------------------------------------------------------------------------

CRED_FIX = ("If it is a real credential, rotate it — deleting it from the APK does not "
            "revoke it. Then move it server-side, or into the Android Keystore.")
SECRET_PATTERNS = [
    # (label, compiled pattern, severity, fix)
    ("AWS access key id", re.compile(rb"AKIA[0-9A-Z]{16}"), "high", CRED_FIX),
    ("Google API key", re.compile(rb"AIza[0-9A-Za-z_\-]{35}"), "high", CRED_FIX),
    ("Google OAuth client id", re.compile(rb"[0-9]+-[0-9a-z]{32}\.apps\.googleusercontent\.com"), "low", CRED_FIX),
    ("Firebase URL", re.compile(rb"https://[a-z0-9\-]+\.firebaseio\.com"), "med", CRED_FIX),
    ("Private key block", re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "high",
     "A private key inside an app is public — remove it, rotate the key pair, and sign server-side."),
    ("Slack token", re.compile(rb"xox[abprs]-[0-9A-Za-z\-]{10,}"), "high", CRED_FIX),
    ("Stripe key", re.compile(rb"sk_(?:live|test)_[0-9A-Za-z]{16,}"), "high", CRED_FIX),
    ("Basic auth header", re.compile(rb"Basic [A-Za-z0-9+/=]{16,}"), "med", CRED_FIX),
    ("Bearer literal", re.compile(rb"Bearer [A-Za-z0-9\-._~+/]{20,}"), "med", CRED_FIX),
    ("Hardcoded password/secret",
     re.compile(rb'(?i)(password|passwd|pwd|secret|api_?key|token|auth)[\'"]?\s*[:=]\s*[\'"][^\'"]{6,}[\'"]'),
     "high", CRED_FIX),
    ("Cleartext URL", re.compile(rb"http://[A-Za-z0-9.\-]{4,}"), "med",
     "Serve this over HTTPS. If the host is a dev server, remove it from the release build."),
    ("IPv4 literal", re.compile(rb"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "low",
     "A hardcoded IP usually means a dev or internal host shipped in the release. Move it to config."),
    ("JDBC/DB URL", re.compile(rb"(?i)jdbc:[a-z]+://[^\s\'\"]{6,}"), "med", CRED_FIX),
]

RISKY_APIS = {
    "setJavaScriptEnabled": ("med", "WebView JavaScript enabled — only for trusted content, never with addJavascriptInterface"),
    "addJavascriptInterface": ("high", "JS bridge on a WebView — RCE on older Android if the page is not fully trusted"),
    "setAllowFileAccess": ("med", "WebView file access — can expose local files to loaded pages"),
    "setAllowUniversalAccessFromFileURLs": ("high", "file:// pages can read any origin"),
    "loadUrl": ("low", "verify every URL passed to loadUrl is not attacker-controlled"),
    "TrustAllCerts": ("high", "certificate validation disabled — the app accepts any TLS certificate"),
    "setDefaultHostnameVerifier": ("high", "hostname verification overridden — MITM is trivial"),
    "checkServerTrusted": ("med", "custom TrustManager — verify it does not accept everything"),
    "AES/ECB": ("high", "ECB mode leaks structure — use AES/GCM"),
    "DES/": ("high", "DES is broken — use AES/GCM"),
    "MD5": ("med", "MD5 is broken for security purposes"),
    "SHA1": ("med", "SHA-1 is deprecated for signatures"),
    "Runtime.exec": ("high", "shell execution from the app — command injection if any part is user-controlled"),
    "ProcessBuilder": ("med", "process execution — verify the arguments are not user-controlled"),
    "DexClassLoader": ("high", "loads code at runtime — a common malware/packer technique"),
    "PathClassLoader": ("med", "dynamic class loading — verify the source is trusted"),
    "setReadable(true": ("med", "world-readable file — any app can read it"),
    "MODE_WORLD_READABLE": ("high", "world-readable storage is removed on modern Android and unsafe"),
    "MODE_WORLD_WRITEABLE": ("high", "world-writable storage is removed on modern Android and unsafe"),
    "getExternalStorageDirectory": ("low", "external storage is readable by other apps on older Android"),
    "setWebContentsDebuggingEnabled": ("med", "WebView debugging enabled — remove from release builds"),
    "Log.d": ("low", "debug logging — check nothing sensitive is logged"),
    "System.loadLibrary": ("low", "native library — static analysis cannot see inside it"),
    "clipboard": ("low", "clipboard access — sensitive data can leak to other apps"),
}

PACKERS = [
    "libjiagu", "libmobisec", "libsgmain", "libsecexe", "libdexhelper",
    "libexec.so", "libshell", "libbaiduprotect", "libnesec", "libapktoolplus",
    "libchaosvmp", "libddog", "libnativehelper_x86",
]

DANGEROUS_PERMISSIONS = {
    "android.permission.READ_SMS", "android.permission.SEND_SMS",
    "android.permission.RECEIVE_SMS", "android.permission.READ_CALL_LOG",
    "android.permission.WRITE_CALL_LOG", "android.permission.CALL_PHONE",
    "android.permission.READ_CONTACTS", "android.permission.WRITE_CONTACTS",
    "android.permission.ACCESS_FINE_LOCATION", "android.permission.ACCESS_BACKGROUND_LOCATION",
    "android.permission.CAMERA", "android.permission.RECORD_AUDIO",
    "android.permission.READ_EXTERNAL_STORAGE", "android.permission.WRITE_EXTERNAL_STORAGE",
    "android.permission.MANAGE_EXTERNAL_STORAGE", "android.permission.REQUEST_INSTALL_PACKAGES",
    "android.permission.SYSTEM_ALERT_WINDOW", "android.permission.QUERY_ALL_PACKAGES",
    "android.permission.READ_PHONE_STATE", "android.permission.READ_PHONE_NUMBERS",
    "android.permission.BODY_SENSORS", "android.permission.ACCESS_MEDIA_LOCATION",
}


# ----------------------------------------------------------------------------
# Analysis
# ----------------------------------------------------------------------------

def entry_kind(name: str) -> str:
    low = name.lower()
    if low.endswith(".dex"):
        return "dex"
    if low == "androidmanifest.xml":
        return "manifest"
    if low == "resources.arsc":
        return "resources"
    if low.startswith("lib/") and low.endswith(".so"):
        return "native"
    if low.startswith("assets/"):
        return "asset"
    if low.startswith("res/"):
        return "resource"
    if low.startswith("meta-inf/"):
        return "signing"
    if low.endswith((".json", ".xml", ".txt", ".properties", ".yml", ".yaml")):
        return "config"
    return "other"


def read_member(zf: zipfile.ZipFile, info: zipfile.ZipInfo, cap: int = MAX_SCAN_BYTES) -> bytes:
    with zf.open(info) as fh:
        data = fh.read(cap + 1)
    return data[:cap]


def analyse(path: Path, want_strings: bool, limit: int) -> dict:
    result: dict = {
        "apk": str(path),
        "size": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest() if path.stat().st_size <= 256 * 1024 * 1024 else None,
        "entries": [],
        "by_kind": {},
        "manifest": None,
        "dex": [],
        "native_libs": [],
        "signing": {},
        "strings": [],
        "findings": [],
        "errors": [],
    }

    def finding(sev: str, title: str, detail: str, fix: str, where: str = "") -> None:
        result["findings"].append(
            {"severity": sev, "title": title, "detail": detail, "fix": fix, "where": where})

    with zipfile.ZipFile(path) as zf:
        infos = zf.infolist()
        kinds: Counter = Counter()
        for info in infos:
            kind = entry_kind(info.filename)
            kinds[kind] += 1
            result["entries"].append({
                "name": info.filename, "size": info.file_size,
                "compressed": info.compress_size, "kind": kind,
            })
        result["by_kind"] = dict(kinds)

        if not any(i.filename == "AndroidManifest.xml" for i in infos):
            result["errors"].append("no AndroidManifest.xml — this is probably not an APK")
            return result

        # ---- manifest
        man_info = next(i for i in infos if i.filename == "AndroidManifest.xml")
        raw = read_member(zf, man_info, 16 * 1024 * 1024)
        tree = None
        try:
            tree = parse_axml(raw)
        except AxmlError as exc:
            try:
                tree = parse_plain_manifest(raw)
            except Exception:
                result["errors"].append(f"manifest parse failed: {exc}")
        if tree and tree["root"]:
            result["manifest"] = summarise_manifest(tree)

        # ---- dex
        dex_infos = [i for i in infos if i.filename.endswith(".dex") and "/" not in i.filename]
        all_strings: list[str] = []
        for info in sorted(dex_infos, key=lambda i: i.filename):
            data = read_member(zf, info)
            try:
                dex = parse_dex(data, info.filename)
            except DexError as exc:
                result["errors"].append(f"{info.filename}: {exc}")
                continue
            pkgs = Counter()
            for c in dex["classes"]:
                nm = c["name"].lstrip("L").rstrip(";").replace("/", ".")
                c["name"] = nm
                pkgs[".".join(nm.split(".")[:3]) if nm.count(".") >= 2 else nm] += 1
            risky = sorted({m for m in dex["methods"] if m in RISKY_APIS})
            result["dex"].append({
                "file": dex["file"], "size": dex["size"], "counts": dex["counts"],
                "native_methods": dex["native_methods"],
                "top_packages": pkgs.most_common(25),
                "classes_sample": [c["name"] for c in dex["classes"][:40]],
                "risky_apis": risky,
            })
            for api in risky:
                sev, why = RISKY_APIS[api]
                finding(sev, f"API used: {api}", why,
                        "Confirm this is necessary and that its input is not attacker-controlled.",
                        info.filename)
            all_strings.extend(s for s in dex["strings"] if len(s) >= 6)

        # ---- resources.arsc + assets/config: printable strings
        for info in infos:
            kind = entry_kind(info.filename)
            if kind in ("resources", "asset", "config") and info.file_size <= 64 * 1024 * 1024:
                blob = read_member(zf, info, 64 * 1024 * 1024)
                all_strings.extend(_printable(blob, min_len=8))

        # ---- native libs
        abis = defaultdict(list)
        for info in infos:
            if entry_kind(info.filename) == "native":
                parts = info.filename.split("/")
                abi = parts[1] if len(parts) > 2 else "?"
                abis[abi].append({"name": parts[-1], "size": info.file_size})
                result["native_libs"].append(
                    {"name": info.filename, "abi": abi, "size": info.file_size})
        result["abis"] = {k: len(v) for k, v in abis.items()}
        seen_packers = set()
        for lib in result["native_libs"]:
            base = os.path.basename(lib["name"]).lower()
            if base in seen_packers:
                continue
            if any(p in base for p in PACKERS):
                seen_packers.add(base)
                finding("med", f"Possible packer/protector: {base}",
                        "Native libraries with these names usually mean the app is packed, "
                        "so most of the real code is not in classes.dex.",
                        "Unpack before concluding anything about the code; static dex analysis is incomplete.",
                        lib["name"])

        # ---- signing
        result["signing"] = _signing(zf, infos, path)

    # ---- secrets
    if want_strings:
        blob = ("\n".join(all_strings)).encode("utf-8", errors="replace")
        seen = set()
        for label, pattern, sev, fix_text in SECRET_PATTERNS:
            for match in pattern.finditer(blob):
                text = match.group(0).decode("utf-8", errors="replace")
                key = (label, text[:80])
                if key in seen:
                    continue
                seen.add(key)
                if len(seen) > 200:
                    break
                finding(sev, f"Possible secret: {label}",
                        f"String found in the package: {text[:120]}",
                        fix_text,
                        "dex/resources")
                result["strings"].append({"pattern": label, "match": text[:200]})
                if len(result["strings"]) >= limit:
                    break
            if len(result["strings"]) >= limit:
                break

    _app_findings(result, finding)
    return result


def _printable(blob: bytes, min_len: int = 8) -> list[str]:
    out = []
    for chunk in re.finditer(rb"[\x20-\x7e]{%d,}" % min_len, blob):
        try:
            out.append(chunk.group(0).decode("ascii"))
        except UnicodeDecodeError:
            continue
        if len(out) > 20000:
            break
    return out


def _signing(zf: zipfile.ZipFile, infos, path: Path) -> dict:
    info: dict = {"v1_certs": [], "v1_present": False, "v2_or_v3_block": False, "cert_details": []}
    for i in infos:
        low = i.filename.lower()
        if low.startswith("meta-inf/") and low.endswith((".rsa", ".dsa", ".ec")):
            info["v1_present"] = True
            info["v1_certs"].append(i.filename)
    # v2/v3 signing block magic lives in the last 64 KB before the central directory
    try:
        size = path.stat().st_size
        with open(path, "rb") as fh:
            fh.seek(max(0, size - 65536))
            tail = fh.read()
        info["v2_or_v3_block"] = b"APK Sig Block 42" in tail
    except OSError:
        pass
    # cert details via openssl, when it exists
    if info["v1_certs"] and shutil.which("openssl"):
        for cert in info["v1_certs"][:3]:
            try:
                data = zf.read(cert)
            except (KeyError, OSError):
                continue
            try:
                out = subprocess.run(
                    ["openssl", "pkcs7", "-inform", "DER", "-print_certs", "-noout", "-in", "/dev/stdin"],
                    input=data, capture_output=True, timeout=20,
                )
                if out.returncode == 0:
                    text = out.stdout.decode("utf-8", errors="replace")
                    info["cert_details"].append({"file": cert, "text": text[:2000]})
            except (subprocess.SubprocessError, OSError):
                continue
    return info


def summarise_manifest(tree: dict) -> dict:
    root = tree["root"]
    out = {
        "package": root["attrs"].get("package", ""),
        "versionCode": root["attrs"].get("versionCode", ""),
        "versionName": root["attrs"].get("versionName", ""),
        "sharedUserId": root["attrs"].get("sharedUserId", ""),
        "permissions": [], "declared_permissions": [],
        "activities": [], "services": [], "receivers": [], "providers": [],
        "application": {}, "sdk": {},
    }

    def walk(node):
        tag = node["tag"]
        a = node["attrs"]
        if tag == "uses-permission" or tag == "uses-permission-sdk-23":
            if a.get("name"):
                out["permissions"].append(a["name"])
        elif tag == "permission":
            if a.get("name"):
                out["declared_permissions"].append(
                    {"name": a["name"], "protectionLevel": a.get("protectionLevel", "")})
        elif tag == "uses-sdk":
            out["sdk"] = {"minSdkVersion": a.get("minSdkVersion", ""),
                          "targetSdkVersion": a.get("targetSdkVersion", "")}
        elif tag == "application":
            out["application"] = {k: a[k] for k in a}
        elif tag in ("activity", "activity-alias", "service", "receiver", "provider"):
            entry = {
                "type": tag, "name": a.get("name", ""),
                "exported": a.get("exported", None),
                "permission": a.get("permission", ""),
                "authorities": a.get("authorities", ""),
                "intent_filters": [],
            }
            for child in node["children"]:
                if child["tag"] == "intent-filter":
                    actions = [c["attrs"].get("name", "") for c in child["children"]
                               if c["tag"] == "action"]
                    cats = [c["attrs"].get("name", "") for c in child["children"]
                            if c["tag"] == "category"]
                    entry["intent_filters"].append({"actions": actions, "categories": cats})
            key = {"activity": "activities", "activity-alias": "activities",
                   "service": "services", "receiver": "receivers",
                   "provider": "providers"}[tag]
            out[key].append(entry)
        for child in node["children"]:
            walk(child)

    walk(root)
    return out


def _app_findings(result: dict, finding) -> None:
    man = result.get("manifest")
    if not man:
        return
    app = man.get("application", {})
    if app.get("debuggable") is True:
        finding("high", "Application is debuggable",
                "android:debuggable=\"true\" lets anyone attach a debugger to the running app, "
                "read its memory and its private files.",
                "Remove it from the release build (it normally comes from a debug manifest merge).",
                "AndroidManifest.xml")
    if app.get("allowBackup") in (True, ""):
        finding("med", "Backups allowed",
                "allowBackup defaults to true, so app data can be extracted with adb backup on "
                "devices that still permit it.",
                "Set android:allowBackup=\"false\" unless backup is a designed feature.",
                "AndroidManifest.xml")
    if app.get("usesCleartextTraffic") is True:
        finding("high", "Cleartext HTTP allowed",
                "usesCleartextTraffic=\"true\" permits unencrypted traffic to any host.",
                "Set it to false and use a network security config with explicit exceptions.",
                "AndroidManifest.xml")
    if str(app.get("networkSecurityConfig", "")).strip() == "":
        finding("low", "No network security config",
                "Without one, certificate pinning and per-domain cleartext rules cannot be expressed.",
                "Add res/xml/network_security_config.xml and reference it from the manifest.",
                "AndroidManifest.xml")
    if app.get("extractNativeLibs") is False:
        finding("low", "Native libs loaded from the APK",
                "extractNativeLibs=\"false\" is good for size; note that some packers rely on it.",
                "No action needed; recorded for completeness.", "AndroidManifest.xml")

    for kind, key in (("activity", "activities"), ("service", "services"),
                      ("receiver", "receivers"), ("provider", "providers")):
        for comp in man.get(key, []):
            exported = comp.get("exported")
            has_filter = bool(comp.get("intent_filters"))
            # An explicit exported=false is safe. An unset flag with an intent
            # filter is exported on older targets, which is the trap.
            if exported is True and not comp.get("permission"):
                sev = "high" if kind in ("provider", "receiver", "service") else "med"
                finding(sev, f"Exported {kind} without a permission: {comp['name']}",
                        "Any app on the device can start or bind this component. "
                        "For a provider this can expose data; for a receiver it can trigger logic.",
                        "Set android:exported=\"false\" unless another app must reach it, "
                        "or guard it with a signature-level permission.",
                        "AndroidManifest.xml")
            if exported is None and has_filter:
                finding("med", f"{kind} with an intent filter and no explicit exported flag: {comp['name']}",
                        "Behaviour depends on the target SDK: exported by default below API 31. "
                        "This is the classic confused-deputy bug.",
                        "Add android:exported explicitly (true only if intended).",
                        "AndroidManifest.xml")

    perms = set(man.get("permissions", []))
    dangerous = sorted(perms & DANGEROUS_PERMISSIONS)
    if dangerous:
        finding("med", f"{len(dangerous)} dangerous permission(s) requested",
                ", ".join(dangerous),
                "Request each one at the point of use, and drop any the app does not need.",
                "AndroidManifest.xml")
    if "android.permission.REQUEST_INSTALL_PACKAGES" in perms:
        finding("high", "Can install other packages",
                "REQUEST_INSTALL_PACKAGES is a common dropper/sideload path.",
                "Remove it unless the app is an app store, and gate it behind user intent.",
                "AndroidManifest.xml")
    if man.get("sharedUserId"):
        finding("med", "Uses a sharedUserId",
                "A shared user id merges the app's sandbox with another app's — deprecated and risky.",
                "Remove sharedUserId and share data through a provider or a signature permission.",
                "AndroidManifest.xml")

    sdk = man.get("sdk", {})
    target = sdk.get("targetSdkVersion")
    try:
        if isinstance(target, int) and target < 31:
            finding("med", f"targetSdkVersion is {target}",
                    "Play requires a recent target, and older targets get compatibility behaviour "
                    "that weakens exported-component and storage protections.",
                    "Raise targetSdkVersion and retest the exported components and storage paths.",
                    "AndroidManifest.xml")
    except TypeError:
        pass

    signing = result.get("signing", {})
    if signing.get("v1_present") and not signing.get("v2_or_v3_block"):
        finding("med", "Only v1 (JAR) signing",
                "v1 signing alone is weaker and is not accepted on modern Android.",
                "Sign with v2/v3 (apksigner does this by default).", "META-INF/")
    if not signing.get("v1_present") and not signing.get("v2_or_v3_block"):
        finding("high", "No signing material found",
                "The package appears unsigned or was re-packed after signing.",
                "Sign the release APK with apksigner.", "META-INF/")


# ----------------------------------------------------------------------------
# Decompile helper
# ----------------------------------------------------------------------------

def decompile(path: Path, out_dir: Path) -> list[str]:
    """Run the best available external decompiler, or explain what to install."""
    notes = []
    tools = {
        "jadx": ["jadx", "-d", str(out_dir / "jadx"), "--no-res", str(path)],
        "apktool": ["apktool", "d", "-f", "-o", str(out_dir / "apktool"), str(path)],
        "baksmali": None,
    }
    ran = False
    for name in ("jadx", "apktool"):
        exe = shutil.which(name)
        if not exe:
            continue
        cmd = tools[name]
        notes.append(f"running: {' '.join(cmd)}")
        try:
            proc = subprocess.run(cmd, capture_output=True, timeout=600)
            notes.append(f"{name} exit={proc.returncode}")
            if proc.returncode != 0:
                notes.append(proc.stderr.decode("utf-8", errors="replace")[:800])
            ran = True
        except (subprocess.SubprocessError, OSError) as exc:
            notes.append(f"{name} failed: {exc}")
    if not ran:
        notes.append("No decompiler installed. Install one of:")
        notes.append("  jadx     -> dex to readable Java   (https://github.com/skylot/jadx)")
        notes.append("  apktool  -> resources + smali      (https://apktool.org)")
        notes.append("Then re-run with --decompile. Without them, this tool still reads the")
        notes.append("manifest, the dex class/method tables, resources, strings and signing.")
    return notes


# ----------------------------------------------------------------------------
# Output
# ----------------------------------------------------------------------------

def render_md(r: dict, limit: int) -> str:
    L: list[str] = []
    add = L.append
    add(f"# APK analysis: `{os.path.basename(r['apk'])}`")
    add("")
    add(f"- size: {r['size']:,} bytes")
    if r.get("sha256"):
        add(f"- sha256: `{r['sha256']}`")
    man = r.get("manifest")
    if man:
        add(f"- package: `{man.get('package','')}`")
        add(f"- version: {man.get('versionName','')} (code {man.get('versionCode','')})")
        sdk = man.get("sdk", {})
        add(f"- sdk: min {sdk.get('minSdkVersion','?')}, target {sdk.get('targetSdkVersion','?')}")
    kinds = ", ".join(f"{k}={v}" for k, v in sorted(r.get("by_kind", {}).items()))
    add(f"- entries: {len(r['entries'])} ({kinds})")
    if r.get("abis"):
        add("- native ABIs: " + ", ".join(f"{k} ({v})" for k, v in r["abis"].items()))
    add("")

    findings = r.get("findings", [])
    order = {"high": 0, "med": 1, "low": 2}
    findings_sorted = sorted(findings, key=lambda f: order.get(f["severity"], 3))
    add(f"## Findings ({len(findings)})")
    add("")
    if not findings:
        add("_Nothing flagged by the built-in checks. That is not a clean bill of health — "
            "it means nothing matched the known patterns._")
    else:
        for f in findings_sorted[:limit]:
            add(f"### [{f['severity'].upper()}] {f['title']}")
            add("")
            add(f"**What:** {f['detail']}")
            add("")
            add(f"**Fix:** {f['fix']}")
            if f.get("where"):
                add("")
                add(f"**Where:** `{f['where']}`")
            add("")
        if len(findings) > limit:
            add(f"_{len(findings) - limit} more findings not shown (use --limit)._")
            add("")

    if man:
        add("## Components")
        add("")
        add("| Type | Name | Exported | Permission | Intent filters |")
        add("|---|---|---|---|---|")
        for key, kind in (("activities", "activity"), ("services", "service"),
                          ("receivers", "receiver"), ("providers", "provider")):
            for c in man.get(key, []):
                exp = c.get("exported")
                exp = "unset" if exp is None else ("yes" if exp else "no")
                add(f"| {kind} | `{c['name']}` | {exp} | {c.get('permission') or '-'} | "
                    f"{len(c.get('intent_filters', []))} |")
        add("")
        add("## Permissions")
        add("")
        perms = man.get("permissions", [])
        if perms:
            for p in perms:
                mark = " **(dangerous)**" if p in DANGEROUS_PERMISSIONS else ""
                add(f"- `{p}`{mark}")
        else:
            add("_none declared_")
        add("")

    if r.get("dex"):
        add("## DEX")
        add("")
        add("| File | Classes | Methods | Strings | Native methods | Size |")
        add("|---|---|---|---|---|---|")
        for d in r["dex"]:
            c = d["counts"]
            add(f"| {d['file']} | {c['classes']} | {c['methods']} | {c['strings']} | "
                f"{d['native_methods']} | {d['size']:,} |")
        add("")
        for d in r["dex"]:
            if d["top_packages"]:
                add(f"Top packages in `{d['file']}`: " +
                    ", ".join(f"{p} ({n})" for p, n in d["top_packages"][:10]))
                add("")

    if r.get("native_libs"):
        add("## Native libraries")
        add("")
        for lib in r["native_libs"][:40]:
            add(f"- `{lib['name']}` — {lib['size']:,} bytes")
        if len(r["native_libs"]) > 40:
            add(f"- … {len(r['native_libs']) - 40} more")
        add("")

    sig = r.get("signing", {})
    add("## Signing")
    add("")
    add(f"- v1 (JAR) certs: {', '.join(sig.get('v1_certs', [])) or 'none'}")
    add(f"- v2/v3 signing block: {'yes' if sig.get('v2_or_v3_block') else 'no'}")
    for cd in sig.get("cert_details", []):
        add(f"- `{cd['file']}`:")
        for line in cd["text"].strip().splitlines()[:12]:
            add(f"  - {line.strip()}")
    add("")

    if r.get("strings"):
        add("## Suspicious strings")
        add("")
        for s in r["strings"][:limit]:
            add(f"- {s['pattern']}: `{s['match'][:120]}`")
        add("")

    if r.get("errors"):
        add("## Errors")
        add("")
        for e in r["errors"]:
            add(f"- {e}")
        add("")

    add("---")
    add("_Static analysis only. Native code, packed code and server behaviour are not visible here. "
        "Treat every finding as a question to verify, not a verdict._")
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser(description="Deep static analysis of an Android APK.")
    ap.add_argument("apk")
    ap.add_argument("--json", action="store_true", help="JSON instead of markdown")
    ap.add_argument("--strings", action="store_true", default=True,
                    help="scan for secrets and hosts (default on)")
    ap.add_argument("--no-strings", dest="strings", action="store_false")
    ap.add_argument("--limit", type=int, default=40, help="max findings shown in markdown")
    ap.add_argument("--decompile", action="store_true",
                    help="run jadx/apktool if installed")
    ap.add_argument("--extract-dex", default=None, help="write classes*.dex into this directory")
    args = ap.parse_args()

    path = Path(args.apk)
    if not path.is_file():
        print(f"cm_apk: no such file: {path}", file=sys.stderr)
        return 2
    if not zipfile.is_zipfile(path):
        print(f"cm_apk: not a zip/APK: {path}", file=sys.stderr)
        return 2

    result = analyse(path, args.strings, args.limit * 5)

    if args.extract_dex:
        out = Path(args.extract_dex)
        out.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(path) as zf:
            for info in zf.infolist():
                if info.filename.endswith(".dex") and "/" not in info.filename:
                    (out / info.filename).write_bytes(zf.read(info))
        print(f"dex files written to {out}")

    if args.decompile:
        notes = decompile(path, Path("./apk_decompiled"))
        print("\n".join(notes), file=sys.stderr)

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(render_md(result, args.limit))
    return 0


if __name__ == "__main__":
    sys.exit(main())
