# APK Analysis

How to open an Android package, what is inside it, and how to read what you find. The tool is `scripts/py/cm_apk.py`; this file is the judgement around it.

## What an APK actually is

A ZIP with a fixed shape. Knowing the shape tells you where to look:

| Entry | What it holds | Why you care |
|---|---|---|
| `AndroidManifest.xml` | binary XML: package, SDK levels, permissions, every component and its `exported` flag | the attack surface and the compatibility behaviour |
| `classes.dex`, `classes2.dex`, … | Dalvik bytecode: class and method tables, string pool | the code, and every literal string in it |
| `resources.arsc` | compiled resources: strings, layouts, ids | hardcoded hosts, keys, copy that reveals internals |
| `lib/<abi>/*.so` | native code, one directory per ABI | packers, hidden logic, crypto |
| `assets/` | arbitrary files the app reads | config, certificates, bundled databases, keys |
| `res/` | layouts, drawables, XML config | `network_security_config`, exported deep links |
| `META-INF/*.RSA/.SF` | v1 (JAR) signing | who signed it, and whether only v1 |
| (after the ZIP) | v2/v3 signing block | modern signing, integrity over the whole file |

## Run it

```bash
python3 scripts/py/cm_apk.py app.apk                 # markdown report
python3 scripts/py/cm_apk.py app.apk --json           # for further processing
python3 scripts/py/cm_apk.py app.apk --limit 80       # more findings
python3 scripts/py/cm_apk.py app.apk --decompile      # jadx/apktool if installed
python3 scripts/py/cm_apk.py app.apk --extract-dex ./out
```

It reads the binary manifest and every `classes*.dex` directly — no apktool, no jadx, no Java — and it streams large entries so a 2 GB package does not need 2 GB of RAM.

## Reading the findings

The tool sorts by severity and, for each finding, gives **what**, **why it matters**, **the fix** and **where**. The ones that actually matter, in order:

**1. Exported components without a permission.** Any app on the device can start them. A provider exposes data; a receiver can be triggered by a broadcast; a service can be bound. `android:exported="false"` unless another app genuinely needs it. The subtle version: no explicit flag plus an intent filter — exported by default below API 31.

**2. `debuggable="true"` in a release.** Anyone can attach a debugger, read memory and pull app-private files. It almost always comes from a debug manifest merged into the release build.

**3. Cleartext traffic allowed.** `usesCleartextTraffic="true"` or no network security config means HTTP is permitted to any host. The fix is a `network_security_config.xml` with explicit exceptions, not a global flag.

**4. Secrets in the package.** An API key in a dex string is public the moment the APK is public. Rotate first — deleting it from the build does not revoke it — then move it server-side or into the Android Keystore. A "secret" that ships in the app is a public constant, whatever the variable is called.

**5. A packer.** Names like `libjiagu`, `libmobisec`, `libsecex` mean the real dex is decrypted at runtime. Static dex analysis then tells you almost nothing: say so, and stop rather than drawing conclusions from a stub.

**6. Weak signing.** v1-only is not accepted on modern Android; no signing material at all means the package was re-packed after signing.

**7. Dangerous permissions.** Read them as a statement of intent: SMS + install-packages + accessibility on a "flashlight" app is the whole story.

**8. Risky API usage.** `addJavascriptInterface`, `TrustAllCerts`, `setDefaultHostnameVerifier`, `Runtime.exec`, `DexClassLoader`, `AES/ECB`. Each is a *question*: is the input attacker-controlled? A WebView bridge over a page that loads a remote URL is a real vulnerability; the same call on a bundled local asset is not.

## The workflow

```
1  census        what is in the package (the tool's entry table)
2  surface       manifest: permissions, exported components, SDK levels
3  code shape    dex: packages, class count, native methods, risky APIs
4  literals      strings: hosts, keys, endpoints, feature flags
5  native        .so list and ABIs — what static analysis cannot see
6  signing       who signed it, and how
7  report        findings with fixes, and an explicit "not visible here" list
```

Steps 1–6 are mechanical and the tool does them. Step 7 is the job: a report that says "these three are exploitable, these five are hygiene, and these two cannot be judged without the native code" is worth more than a list of forty warnings.

## What static analysis cannot see

Say this out loud in any report, because it bounds every conclusion:

- Code inside `lib/*.so`, and anything a packer decrypts at runtime.
- Server-side behaviour: an endpoint can be insecure no matter how clean the client is.
- Runtime permissions actually requested, and how the app behaves when denied.
- Anything behind certificate pinning or an authenticated API.
- Whether a leaked key is still live. That needs the provider's console, not the APK.

## When to go deeper

- **Decompile**: `jadx` (dex → readable Java) or `apktool` (resources + smali). Read the smali only for the specific method you care about; a full smali review does not scale.
- **Native code**: `strings lib/x.so`, `nm -D`, `objdump -d`, and Ghidra/rizin if it matters. Look for crypto constants, URLs and JNI entry points.
- **Dynamic**: an emulator plus `frida` and `mitmproxy` shows what the app actually sends. That is outside this skill's sandbox — say so, and give the user the steps.

## The review checklist

1. Is every exported component intentional, and permission-guarded where it is?
2. Is `debuggable` absent from the release?
3. Is cleartext blocked, with a network security config for the exceptions?
4. Are there secrets? Were they rotated, not just removed?
5. Is the package packed or obfuscated — and does that make the rest of the report unreliable?
6. Is it signed with v2/v3?
7. Does every finding carry a concrete fix, and does the report state what could not be checked?
