# APK Analysis

How to open an Android package, what is inside it, and how to read what you find. The tool is `scripts/py/cm_apk.py`; this file is the judgement around it. Everything here is static analysis of a file on disk: no device, no emulator, no network.

The reason this needs its own playbook rather than "just unzip it": the interesting parts of an APK are binary. The manifest is a compiled AXML document, the resources are a compiled table, the code is Dalvik bytecode, and the signature is not in the ZIP at all. `unzip` and `grep` will show you the filenames and then stop being useful.

## What an APK actually is

A ZIP with a fixed shape. Knowing the shape tells you where to look:

| Entry | What it holds | Why you care |
|---|---|---|
| `AndroidManifest.xml` | binary XML (AXML): package, SDK levels, permissions, every component and its `exported` flag | the attack surface and the compatibility behaviour |
| `classes.dex`, `classes2.dex`, … | Dalvik bytecode: class and method tables, string pool | the code, and every literal string in it |
| `resources.arsc` | compiled resource table: strings, layouts, ids, per-locale variants | hardcoded hosts, keys, copy that reveals internals |
| `lib/<abi>/*.so` | native code, one directory per ABI (`arm64-v8a`, `armeabi-v7a`, `x86`, `x86_64`) | packers, hidden logic, crypto, JNI entry points |
| `assets/` | arbitrary files the app reads at runtime | config, certificates, bundled databases, keys, JS bundles |
| `res/` | layouts, drawables, XML config (`network_security_config.xml`, deep-link filters) | transport policy, exported deep links |
| `META-INF/*.RSA`, `*.SF`, `*.MF` | v1 (JAR) signing | who signed it, and whether only v1 |
| `META-INF/`, `*.version`, `stamp-cert-sha256` | source-stamp metadata | which build system produced it (Play App Signing adds these) |
| (after the ZIP) | v2/v3/v4 signing block | modern signing, integrity over the whole file |

Two facts about the shape that change how you read it:

- **The signing block is not a ZIP entry.** v2 and later signatures live in the "APK Signing Block", a structure spliced in between the last entry's data and the ZIP central directory. `unzip -l app.apk` cannot see it, and `unzip -t` will pass on a package whose signature is invalid. Only `apksigner verify` reads it.
- **`resources.arsc` must be stored uncompressed** for packages targeting API 30 and above, and the entries must be 4-byte aligned (`zipalign`). Play rejects packages that get this wrong. So a compressed `resources.arsc` is itself a signal: the package was re-zipped by hand, or built by an old or non-standard toolchain.

## The zip, byte by byte

The layout, from the start of the file:

```text
+--------------------------------+
| ZIP local file header + data   |  entries, in the order the packager wrote them
|   AndroidManifest.xml          |
|   classes.dex                  |
|   res/...                      |
|   ...                          |
+--------------------------------+
| APK Signing Block              |  optional; v2/v3/v4 signatures, padding
+--------------------------------+
| ZIP central directory          |  file names, offsets, CRC32, sizes
+--------------------------------+
| End of central directory (EOCD)|
+--------------------------------+
```

This matters for three practical reasons:

1. **A modification after signing is detectable but not necessarily visible.** The v2 signature covers everything before the signing block, plus the central directory, plus the EOCD. Changing a byte in `classes.dex` invalidates it. Repacking with `zip` produces a package whose v1 signature may still verify per-entry while the v2 signature is gone or broken.
2. **Trailing data after the EOCD** is ignored by Android's installer but shipped anyway. An appended blob is a classic place to hide a payload or a second package. Check `zipinfo -v` for the reported EOCD offset versus the actual file size.
3. **ZIP64 and large packages.** A 2 GB APK uses ZIP64 records; naive parsers that assume 32-bit offsets mis-read it. The script handles this; hand-rolled Python `zipfile` code usually does not.

```bash
unzip -l app.apk | head -30          # entry list with sizes, no extraction
zipinfo -v app.apk | head -40        # offsets, compression method, EOCD details
ls -l app.apk; stat -c %s app.apk    # compare with the EOCD-reported size
```

## Run it

```bash
python3 scripts/py/cm_apk.py app.apk                 # markdown report
python3 scripts/py/cm_apk.py app.apk --json           # for further processing
python3 scripts/py/cm_apk.py app.apk --limit 80       # more findings
python3 scripts/py/cm_apk.py app.apk --decompile      # jadx/apktool if installed
python3 scripts/py/cm_apk.py app.apk --extract-dex ./out
```

It reads the binary manifest and every `classes*.dex` directly — no apktool, no jadx, no Java — and it streams large entries so a 2 GB package does not need 2 GB of RAM. That matters more than it sounds: the common alternative, `apktool d`, decompiles everything to disk and takes minutes and several gigabytes on a large app.

When the tool is not available or you need a second opinion, these are the standard ones:

| Command | What it does | Output shape |
|---|---|---|
| `aapt2 dump badging app.apk` | package name, versionCode, targetSdk, permissions, launchable activity | key-value lines, one fact per line |
| `aapt2 dump xmltree --file AndroidManifest.xml app.apk` | the manifest as a readable element tree | indented `E:`/`A:` lines |
| `apkanalyzer manifest print app.apk` | same, from the command-line tools | XML text |
| `apksigner verify --print-certs -v app.apk` | signature schemes present, certificate DN, digests | `Verified using v1 scheme: false` style lines |
| `jadx -d out app.apk` | dex to Java source | a directory tree of `.java` files |
| `apktool d app.apk -o out` | resources plus smali | readable `AndroidManifest.xml`, `res/`, `smali*/` |
| `dexdump -f classes.dex` | dex header, string and method tables | tabular dump |

## Reading the findings

The tool sorts by severity and, for each finding, gives **what**, **why it matters**, **the fix** and **where**. The ones that actually matter, in order:

**1. Exported components without a permission.** Any app on the device can start them. A `ContentProvider` exposes data (`content://` URI reachable by anyone with the path), a `BroadcastReceiver` can be triggered by a broadcast from any app, a `Service` can be bound by anyone, an `Activity` can be launched with arbitrary extras. `android:exported="false"` unless another app genuinely needs it, and where it does, guard it with a signature-level `android:permission`.

The subtle version, and the one that catches people: a component with an `<intent-filter>` and no explicit `android:exported` is exported by default on every API level. Since Android 12 (API 31), the build fails if such a component omits the flag — so on a package built for API 31+ the attribute is always present and the defect becomes a plain `android:exported="true"` you can grep for. On older packages, the absence is the defect.

**2. `debuggable="true"` in a release.** Anyone with `adb` can attach a debugger, read process memory, and pull app-private files with `run-as <pkg>`. It almost always comes from a debug manifest variant merged into the release build, or a `debuggable true` line left in `build.gradle`. Fix: `buildTypes { release { debuggable false } }`, and assert it in CI with a check on the built artefact.

**3. Cleartext traffic allowed.** `usesCleartextTraffic="true"`, or no network security config on an app targeting below API 28 (where cleartext was permitted by default). The fix is a `network_security_config.xml` with explicit per-domain exceptions, not a global flag:

```xml
<network-security-config>
  <base-config cleartextTrafficPermitted="false"/>
  <domain-config cleartextTrafficPermitted="true">
    <domain includeSubdomains="false">legacy.internal.example</domain>
  </domain-config>
</network-security-config>
```

A pinned certificate goes in the same file, and its presence is a finding in itself: pinning means your proxy will not see the traffic, which bounds the rest of your analysis.

**4. Secrets in the package.** An API key in a dex string is public the moment the APK is public. Rotate first — deleting it from the build does not revoke it, and an APK on a third-party mirror keeps working forever. Then move it server-side, or into the Android Keystore where the app needs to sign something. A "secret" that ships in the app is a public constant, whatever the variable is called. The same applies to a Firebase server key, a Maps key without package restrictions, and a signing keystore accidentally placed in `assets/`.

**5. A packer.** Names like `libjiagu`, `libjiagu_a64`, `libmobisec`, `libsecex`, `libDexHelper`, `libshell`, `libnesec` mean the real dex is encrypted and decrypted at runtime. Static dex analysis then tells you almost nothing: say so, and stop rather than drawing conclusions from a stub. A related tell is a dex with a very small class count and a huge `assets/` blob.

**6. Weak signing.** v1-only is not accepted for apps targeting API 30+ on Android 11 and later. No signing material at all means the package was re-packed after signing, which is what a repackaged malware build looks like. Also check the certificate: a debug certificate (`CN=Android Debug`) in a release is a defect, and a certificate with a 30-year validity issued by a free signing service tells you it was not built by the publisher's own pipeline.

**7. Dangerous permissions.** Read them as a statement of intent. SMS + `REQUEST_INSTALL_PACKAGES` + `BIND_ACCESSIBILITY_SERVICE` on a "flashlight" app is the whole story. Two specifics: `SYSTEM_ALERT_WINDOW` (draw over other apps) plus accessibility is the standard overlay-attack pair; `READ_SMS` plus `RECEIVE_SMS` on a non-messaging app is the standard OTP-interception pair. Also check `QUERY_ALL_PACKAGES`, which is a reconnaissance permission, and any permission with a custom name in someone else's namespace — that is a signature-level permission the app defines for its own components.

**8. Risky API usage.** `addJavascriptInterface`, `TrustAllCerts`, `setDefaultHostnameVerifier`, `Runtime.exec`, `DexClassLoader`, `PathClassLoader` with an external path, `AES/ECB`, `AES` with a hardcoded key, `MODE_WORLD_READABLE` on a file, `setWebContentsDebuggingEnabled(true)`. Each is a *question*, not a verdict: is the input attacker-controlled? A WebView bridge over a page that loads a remote URL is a real vulnerability; the same call on a bundled local asset is not. `DexClassLoader` loading from `getExternalFilesDir` is a live code-loading path; the same call loading from the APK's own assets is not.

## Signing: what the schemes prove and do not prove

| Scheme | Introduced | Covers | What it proves |
|---|---|---|---|
| v1 (JAR) | Android 1.0 | each entry's digest in `MANIFEST.MF`, signed in `CERT.SF` | the entries it names are unmodified; says nothing about entries added later or about the ZIP structure |
| v2 | Android 7.0 (API 24) | the whole file except the signing block itself | the file as a whole is unmodified |
| v3 | Android 9 (API 28) | as v2, plus key rotation history | the same, and supports changing the signing key without breaking updates |
| v4 | Android 11 (API 30) | a separate `.idsig` file alongside | incremental install integrity; not part of the APK |

```bash
apksigner verify --verbose --print-certs app.apk
# Verified using v1 scheme (JAR signing): false
# Verified using v2 scheme (APK Signature Scheme v2): true
# Verified using v3 scheme (APK Signature Scheme v3): true
# Signer #1 certificate DN: CN=Example Ltd, O=Example, C=IN
# Signer #1 certificate SHA-256 digest: 3f2a...
```

What signing does not prove: that the publisher is trustworthy, that the code is safe, or that the APK is the one on Play. It proves only that the bytes match a certificate. Compare the certificate digest against a known-good build before concluding anything about authenticity — and note that most production apps are signed by Google Play App Signing, so the certificate is Google's, not the developer's, and the developer's key never appears in the file.

## The manifest fields that matter

| Attribute | Values to look for | Reading |
|---|---|---|
| `package` | reverse-DNS name | identity; a name that mimics a popular app with a typo is a red flag |
| `android:versionCode` / `versionName` | integers / display string | compare against the store listing; a mismatch means a sideloaded or repacked build |
| `uses-sdk android:minSdkVersion` | 21, 23, 24, 26, 28, 29, 30, 31, 33, 34, 35, 36 | below 23 means runtime permissions are not enforced on those devices; below 24 means v1 signing is enough |
| `uses-sdk android:targetSdkVersion` | as above | the compatibility contract; a low value disables platform hardening (cleartext blocking, exported defaults, scoped storage) |
| `application android:debuggable` | `true` | see finding 2 |
| `application android:allowBackup` | `true` (the default) | `adb backup` can extract app data on devices that still honour it |
| `application android:usesCleartextTraffic` | `true` | see finding 3 |
| `application android:networkSecurityConfig` | resource path | read the file; absence is itself a finding below API 28 |
| `application android:name` | e.g. `androidx.multidex.MultiDexApplication`, a packer's `StubApp` | the packer tell, before you look at `lib/` |
| `activity android:exported` + `<intent-filter>` | `true` with a `BROWSABLE`/`VIEW` filter | a deep-link entry point reachable from a browser |
| `provider android:grantUriPermissions` | `true` | a `FileProvider` misconfiguration leaks files |
| `uses-permission` with `maxSdkVersion` | e.g. `READ_EXTERNAL_STORAGE` `maxSdkVersion="32"` | the app targets new storage rules; good sign |
| `application android:extractNativeLibs` | `false` | native libs loaded from the APK; affects your ability to swap a `.so` |

## The workflow

```text
1  census        what is in the package (the tool's entry table)
2  surface       manifest: permissions, exported components, SDK levels
3  code shape    dex: packages, class count, native methods, risky APIs
4  literals      strings: hosts, keys, endpoints, feature flags
5  native        .so list and ABIs — what static analysis cannot see
6  signing       who signed it, and how
7  report        findings with fixes, and an explicit "not visible here" list
```

Steps 1–6 are mechanical and the tool does them. Step 7 is the job: a report that says "these three are exploitable, these five are hygiene, and these two cannot be judged without the native code" is worth more than a list of forty warnings. A forty-item list gets skimmed; a three-item list gets fixed.

Order matters for one reason: a packer found at step 5 retroactively invalidates step 3 and part of step 4. If you suspect packing early — from `lib/` names or `application android:name` — say so before writing conclusions about the dex.

## A worked example

A 28 MB APK from a file-sharing site, claimed to be a regional wallet app.

```text
1  census    28 MB; classes.dex 1.1 MB, classes2.dex 900 KB, resources.arsc 2.4 MB,
             lib/arm64-v8a/{libapp.so 9 MB, libjiagu.so 4 MB}, assets/ 3 MB
```

The `libjiagu` name is the packer tell. Two consequences: the 2 MB of dex is a stub, and the `libapp.so` is where the real logic is.

```text
2  surface   package com.example.wallet; versionCode 41; minSdk 21; targetSdk 30
             debuggable=false; allowBackup=true; usesCleartextTraffic=true
             permissions: INTERNET, READ_SMS, RECEIVE_SMS, SYSTEM_ALERT_WINDOW,
                          REQUEST_INSTALL_PACKAGES, BIND_ACCESSIBILITY_SERVICE
             activities: MainActivity (exported=false), PayActivity (exported=true,
                          filter: VIEW https://wallet.example/pay)
```

Three findings already: cleartext permitted, an exported deep-link activity that handles a payment URL, and the SMS + overlay + install-packages permission triad on a wallet. The triad is the pattern of an overlay/OTP-stealer, and it is not a hygiene issue.

```text
3  code shape  214 classes (consistent with a stub), 31 native methods
               strings include "https://api.wallet.example/v2", "http://203.0.113.44/gate",
               "AES/ECB/PKCS5Padding", "loadLibrary"
```

The `http://` host with a raw IP next to a legitimate HTTPS API is the strongest signal in the package. Note it as an exfiltration candidate, not a proven one: you cannot see which code path calls it.

```text
4  literals  no API keys, no keystore in assets/, one Firebase URL
5  native    libjiagu (packer), libapp.so for arm64 and armeabi-v7a; no x86
6  signing   v2 and v3 present; certificate CN=Android Debug, O=Android, valid 1 year
```

A debug certificate on a distributed package is conclusive: this is not the publisher's release build.

The report writes itself: the cleartext host with a raw IP plus a debug certificate plus the permission triad means "do not install; this is either a repack or a debug build that leaked". Everything in the dex beyond the stub strings is out of reach, and the report says so.

## What static analysis cannot see

Say this out loud in any report, because it bounds every conclusion:

- Code inside `lib/*.so`, and anything a packer decrypts at runtime.
- Server-side behaviour: an endpoint can be insecure no matter how clean the client is, and a client cannot be judged on what it does not control.
- Runtime permissions actually requested, and how the app behaves when denied.
- Anything behind certificate pinning or an authenticated API.
- Whether a leaked key is still live. That needs the provider's console, not the APK.
- Whether a string is used at all. A hardcoded `http://` host may be dead code from a 2016 migration; report it as a question with a location.
- Dynamic code loaded from the network (`DexClassLoader` over HTTP, WebView `loadUrl` of a remote script) — you can see the loader, not the payload.

## When to go deeper

- **Decompile**: `jadx` (dex to readable Java) or `apktool` (resources plus smali). Read the smali only for the specific method you care about; a full smali review does not scale — a mid-size app is 100k+ lines of it. Find the method with `rg -n 'method.*PayActivity' out/smali*` and read outward from there.
- **Native code**: `strings lib/arm64-v8a/libapp.so | rg -i 'https?://|api|token'`, `nm -D libapp.so` for exported JNI symbols (`Java_com_example_...`), `objdump -d --section=.text` or Ghidra/rizin if it matters. Look for crypto constants (S-boxes, `AES` round constants), URLs, and the JNI entry points that the stub dex calls.
- **Dynamic**: an emulator plus `frida` and `mitmproxy` shows what the app actually sends. That is outside this skill's sandbox — say so, and give the user the steps: an AVD with a writable system image, `frida-server` pushed as root, the proxy CA installed as a system certificate, and a `frida -U -f <pkg>` hook on the OkHttp client.
- **Repacking for comparison**: build a second APK from a known-good source, then diff the two entry lists and string sets. `apkid` and `diffoscope` do a useful version of this.

## The review checklist

1. Is every exported component intentional, and permission-guarded where it is?
2. Is `debuggable` absent from the release?
3. Is cleartext blocked, with a network security config for the exceptions?
4. Are there secrets? Were they rotated, not just removed?
5. Is the package packed or obfuscated — and does that make the rest of the report unreliable?
6. Is it signed with v2/v3, and by the expected certificate?
7. Does `targetSdkVersion` match the store listing and a current value?
8. Are the dangerous permissions consistent with what the app claims to do?
9. Does every finding carry a concrete fix, and does the report state what could not be checked?

## What to record

For each package, keep a short record next to the report. It is what makes a second analysis comparable and what makes a re-analysis after an update cheap.

- **Hashes**: `sha256sum app.apk`, plus the `versionCode` and `versionName`. Without a hash, "the APK I looked at" is not identifiable.
- **The tool and its version**, so findings can be reproduced. `cm_apk.py --json` output is the machine-readable form; keep it.
- **Certificate SHA-256 digest**, so the next build can be compared in one line.
- **Every string-based finding with its location** (dex index, class or asset path), because "a URL appears somewhere" is not actionable.
- **The explicit not-checked list**, from the section above. This is the part reviewers forget and the part that prevents over-claiming.
- **Verdict and confidence**: install / do not install / needs dynamic analysis, and why. One sentence.

## When to stop

Stop and write up when any of these is true:

- A packer is present and the interesting logic is in native code you cannot or will not reverse. Further dex reading produces noise, not findings.
- You have enough to answer the question that was asked. "Is this safe to install" needs one conclusive finding, not forty.
- The next step requires a device or the network (dynamic analysis, checking whether a key is live). Name the step and hand it over.
- You are about to draw a conclusion from a string with no code path attached. That is a guess dressed as a finding; report it as a question instead.
