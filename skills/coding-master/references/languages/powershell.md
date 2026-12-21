# PowerShell

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Object pipeline plus imperative scripting; .NET types underneath, dynamically typed at the surface via `PSObject` |
| Runtime or VM | The .NET runtime — .NET (Core CLR) for PowerShell 7+, .NET Framework 4.x for Windows PowerShell 5.1 |
| Package and build tool | PowerShellGet / PSResourceGet (`Install-PSResource`, `Publish-PSResource`); a module ships as a folder or a `.nupkg` |
| Test runner | Pester 5 (`Invoke-Pester`) |
| Linter | PSScriptAnalyzer (`Invoke-ScriptAnalyzer`) |
| Formatter | `Invoke-Formatter` (from PSScriptAnalyzer) |
| Debugger | `Set-PSBreakpoint`, `Wait-Debugger`, or the VS Code PowerShell extension |
| Profiler | None built in — `Measure-Command` per stage, plus `Trace-Command` for pipeline cost |

## Snapshot

PowerShell is a shell where the pipeline carries objects, not text: each cmdlet receives a typed .NET object and emits one, so `Where-Object` filters properties and `Select-Object` projects them rather than parsing columns out of strings. Under the surface everything is a .NET object wrapped in `PSObject`, and the type system is dynamic at the language level — `[int]`, `[string]`, `[datetime]` casts, `[Parameter()]` attributes, and `[ValidateSet()]` are how you reintroduce static checking where it pays. Memory is managed by the CLR garbage collector, and there is no manual lifetime management; the practical cost model is object allocation and cmdlet dispatch, not memory. Concurrency spans jobs, runspaces, and `ForEach-Object -Parallel` (7+), each with its own runspace and its own variable scope — `$using:` exists precisely because state does not cross that boundary by default. It is built by nothing and run by `pwsh` (or `powershell.exe` on 5.1), interpreted statement by statement. Today it is the automation language of Windows and Azure: Active Directory, Exchange, Intune, Hyper-V, M365, and CI on both Windows and Linux agents.

## Project structure

```
MyModule/
  MyModule.psd1              -- manifest: version, GUID, exported functions, required modules
  MyModule.psm1              -- root module; dot-sources Public/ and Private/, exports explicitly
  Public/
    Get-Widget.ps1           -- one exported function per file, approved verb
    Set-Widget.ps1
  Private/
    Invoke-WidgetApi.ps1     -- internal helpers, never exported
  tests/
    Get-Widget.Tests.ps1     -- must match *.Tests.ps1 or Pester will not discover it
  build.ps1                  -- bump version, test, analyse, publish
  .github/workflows/ci.yml   -- pwsh -NoProfile -File ./build.ps1
```

Beginners write one 2000-line `.psm1` with no manifest, so there is no version, no declared dependency, and no way to publish or roll back. Functions are named with unapproved verbs (`Make-Widget`, `Do-Stuff`), which breaks discoverability through `Get-Command -Verb`. Tests are saved as `test-getwidget.ps1`, and Pester silently runs zero tests, which reads as a green build.

## Toolchain

```powershell
# create a module skeleton
$name = 'MyModule'
New-Item -ItemType Directory -Path $name, "$name/Public", "$name/Private", "$name/tests"
New-ModuleManifest -Path "$name/$name.psd1" -RootModule "$name.psm1" `
  -ModuleVersion '0.1.0' -Author 'team' -Description 'Widget management' `
  -FunctionsToExport @('Get-Widget', 'Set-Widget')
Test-ModuleManifest -Path "$name/$name.psd1"

# tooling (current user, no admin needed)
Install-Module Pester -Scope CurrentUser -Force -MinimumVersion 5.0
Install-Module PSScriptAnalyzer -Scope CurrentUser -Force
Install-PSResource Pester -Scope CurrentUser       # PSResourceGet: bundled from 7.4, installable on 7.2+
Get-Module -ListAvailable Pester, PSScriptAnalyzer | Select-Object Name, Version
```

```powershell
# run, test, lint, format, publish
pwsh -NoProfile -File ./build.ps1                  # -NoProfile so a user profile cannot change behaviour
Invoke-Pester -Path ./tests -Output Detailed       # Pester 5; -CI for machine-readable output
Invoke-ScriptAnalyzer -Path . -Recurse -Severity Warning, Error
Invoke-Formatter -ScriptDefinition (Get-Content ./Public/Get-Widget.ps1 -Raw)
Publish-PSResource -Path ./MyModule -Repository PSGallery   # or Publish-Module on older stacks

# a minimal Pester test, in tests/Get-Widget.Tests.ps1
#   BeforeAll { . $PSScriptRoot/../MyModule.psm1 }
#   Describe 'Get-Widget' { It 'returns one object per id' { (Get-Widget -Id 1).Count | Should -Be 1 } }
Invoke-Pester -Path ./tests/Get-Widget.Tests.ps1 -Output Detailed

# inspect and debug
Get-Help Get-ChildItem -Examples -Full
Get-Command -Module MyModule; Get-Command -Verb Get -Noun '*Widget*'
Get-Member -InputObject (Get-Item .)              # the real shape of the object, not a guess
Set-PSBreakpoint -Script ./build.ps1 -Line 42
$PSVersionTable.PSVersion
```

```powershell
# build.ps1 — the same entry point locally and in CI
[CmdletBinding()] param([switch]$Publish)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$m = Test-ModuleManifest -Path "$PSScriptRoot/MyModule/MyModule.psd1"
Invoke-ScriptAnalyzer -Path $PSScriptRoot -Recurse -EnableExit -Severity Warning, Error
$r = Invoke-Pester -Path "$PSScriptRoot/tests" -PassThru -Output Normal
if ($r.FailedCount -gt 0) { throw "$($r.FailedCount) test(s) failed" }
if ($Publish) { Publish-PSResource -Path "$PSScriptRoot/MyModule" -Repository PSGallery }
```

## Idioms that matter

- Start every script with `#Requires -Version 7.0`, `Set-StrictMode -Version Latest`, and `$ErrorActionPreference = 'Stop'`; without them an unset variable expands to `$null`, a bad property access returns nothing, and a failed cmdlet prints red text and keeps going.
- Put `$null` on the left of every comparison — `if ($null -eq $x)` — because when `$x` is an array, `$x -eq $null` filters the array for null elements instead of comparing.
- Use approved verbs (`Get-`, `Set-`, `New-`, `Remove-`, `Test-`, `Invoke-`) and `[CmdletBinding()]`; `Get-Verb` lists them, and `Get-Command -Verb` only finds your functions if you comply.
- Type and validate parameters: `[Parameter(Mandatory)][ValidateSet('Dev','Prod')][string]$Environment`, plus `[ValidatePattern]` and `[ValidateRange]`. Validation runs at binding time, before your code executes, so invalid input never reaches the body.
- Emit objects with `Write-Output` or a bare expression, and return one object per item so the caller can shape it; `Write-Host` writes to the host and cannot be captured, redirected, or tested, and a function that returns formatted strings cannot be re-piped.
- Treat every cmdlet in a `try` as potentially non-terminating: add `-ErrorAction Stop` or `catch` never fires. Use `-ErrorVariable errs` to inspect an expected error without changing control flow, and remember a `throw` in a helper unwinds to the nearest `catch`, not to the caller's error stream.
- Use `-Filter` at the provider level before `Where-Object`: `Get-ChildItem -Filter *.log` is filtered by the filesystem, while `Where-Object` enumerates everything and then discards it in the pipeline.
- Build paths with `Join-Path` and anchor them to `$PSScriptRoot` (or `$PSCommandPath`), never to `$PWD` or a bare relative name — a scheduled task or a CI step starts in a different directory than your terminal.
- Splat long parameter sets (`$params = @{ Path = $path; Recurse = $true; ErrorAction = 'Stop' }; Get-ChildItem @params`) and set defaults once with `$PSDefaultParameterValues['*:ErrorAction'] = 'Stop'` rather than repeating the same argument in twenty calls.
- Interpolate only simple variables inside `"..."`; use `"$($obj.Prop)"` for a property or an expression, because `"$obj.Prop"` renders the object and then the literal text `.Prop`.
- Add `[CmdletBinding(SupportsShouldProcess)]` and gate mutations on `$PSCmdlet.ShouldProcess($target)` so `-WhatIf` and `-Confirm` work for free.
- Prefer `[pscustomobject]@{ Name = $n; Size = $s }` to `New-Object PSObject -Property @{}` — same result, faster, and readable in a diff — and accumulate in a `[System.Collections.Generic.List[object]]` or a `foreach` statement, because `+=` copies the whole array on every iteration.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Non-terminating error ignored | script "succeeds" with missing output; CI green on a real failure | `$ErrorActionPreference = 'Stop'`, plus `-ErrorAction Stop` on risky cmdlets |
| `$null` on the right of a comparison against an array | `$x -eq $null` returns the array's null elements instead of a boolean, so `if` behaves unpredictably | `$null -eq $x` |
| `+=` on an array inside a loop | O(n²) runtime; a 10 000-item loop takes minutes | `[System.Collections.Generic.List[object]]::new()` with `.Add()`, or a `foreach` statement |
| `Write-Host` inside a reusable function | output not capturable, not redirectable, untestable | `Write-Output`, `Write-Verbose`, `Write-Information` |
| `Format-Table` or `Format-List` mid-pipeline | downstream cmdlets get formatting objects, not data; properties vanish | format only at the very end, or use `Select-Object` for the shape |
| Unquoted path containing spaces | the path is split into multiple arguments | quote it, or pass it as `-Path $p` |
| Property access under `Set-StrictMode` on a possibly-null object | `Property 'x' cannot be found on this object` | test `if ($null -ne $obj)` first, or `$obj?.Prop` on 7+ |
| `"$obj.Property"` in a string or path | the literal text `.Property` appears in the result | `"$($obj.Property)"` |
| Native executable failure not raising an error | `$LASTEXITCODE` is non-zero but the script continues | check `$LASTEXITCODE`, or set `$PSNativeCommandUseErrorActionPreference = $true` on 7.3+ |
| `Get-ChildItem -Recurse` over a huge or networked tree | minutes of runtime, memory growth | `-Filter`, `-Depth`, `-File`, or `robocopy`/`fd` for bulk work |
| `Remove-Item -Recurse -Force` on a computed path | the wrong tree is deleted, irreversibly | `-WhatIf` first, validate with `Test-Path` and a prefix check |
| Case-insensitive assumptions | works on Windows, breaks against case-sensitive Linux or a SQL collation | compare explicitly with `-ceq`/`-cne` where it matters |
| `Import-Module` without `-Force` during development | the old version stays loaded and your edit has no effect | `Import-Module ./MyModule.psd1 -Force` |
| Mixed editions | a 7-only operator or `??` fails on 5.1 | declare `#Requires -Version` and test on both if 5.1 is in scope |
| Encoding on redirect or `Out-File` | UTF-16 or a BOM breaks the consumer | `-Encoding utf8NoBOM` (7+) or `utf8` with the BOM documented |
| `$args` or `$input` used instead of parameters | the wrong data reaches the function and nothing validates | named, typed parameters |
| `$PSDefaultParameterValues` leaking between scripts | a dot-sourced script silently changes a global default for the caller | scope it in the script, or use explicit parameters in anything shared |
| `Get-Content` on a large file into a variable | the whole file in memory, slow and often unnecessary | stream with `-ReadCount`, or `Select-String -Path` |

## Debugging

Attach a real debugger rather than adding print statements: the VS Code PowerShell extension gives breakpoints, stepping, variable inspection, and a console, against both 5.1 and 7+. Headless, use the cmdlet breakpoints:

```powershell
Set-PSBreakpoint -Script ./build.ps1 -Line 42            # break at a line
Set-PSBreakpoint -Command 'Invoke-RestMethod'            # break whenever a command runs
Wait-Debugger                                           # drop into the debugger at this point
Debug-Job -Name BuildJob                                 # step into a running job
Get-Error                                                # 7+: the full error record, nested exceptions expanded
$Error[0] | Format-List * -Force                          # 5.1: same, including InnerException and stack
Trace-Command -Name ParameterBinding -PSHost -Expression { Get-ChildItem -Path . }
Get-PSCallStack                                          # where am I, and how did I get here
```

An error record in PowerShell has three layers worth reading separately: `Exception.Message` (the human sentence), `Exception.InnerException` (the real cause — often a .NET type conversion or access denial), and `InvocationInfo.PositionMessage` plus `ScriptStackTrace` (where in your script, and the call chain, in the pipeline-aware form). If `CategoryInfo` says `NotSpecified` with `FullyQualifiedErrorId` pointing at a parameter binder, the problem is argument binding, not your logic.

In a pipeline, the stack trace names the cmdlet that threw, not the statement that called it, so read `InvocationInfo.ScriptLineNumber` for the call site and `ScriptStackTrace` for the chain. If both point at the same line, the failure is inside that one cmdlet's binding, not in your control flow.

The three tells that identify the usual culprit: output that is empty rather than wrong (a `$null` from an unset variable or a swallowed non-terminating error); a `Cannot bind argument to parameter` naming a parameter you did pass (a `$null` value or a type mismatch at the call site); and a script that behaves differently when run from a scheduled task or CI (execution policy, 32-bit vs 64-bit, `-NoProfile`, or the working directory rather than `$PSScriptRoot`).

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `... cannot be loaded because running scripts is disabled on this system` | execution policy blocks `.ps1` files | run with `pwsh -ExecutionPolicy Bypass -File`, or set policy per scope; never as a security control |
| `The term 'x' is not recognized as a name of a cmdlet, function, script file, or operable program` | not on `PATH`, module not imported, or a typo | `Get-Command x`, `Import-Module`, check `$env:PATH` |
| `Cannot bind argument to parameter 'Path' because it is null` | the argument evaluated to `$null` | inspect the caller; guard with `[Parameter(Mandatory)]` |
| `Cannot convert value "abc" to type "System.Int32"` | a string reached a typed parameter or cast | validate before casting; `[int]::TryParse`, or `[ValidatePattern]` |
| `A parameter cannot be found that matches parameter name 'X'` | the installed version has no such parameter | `Get-Command -Syntax`, check the module version |
| `Access to the path '...' is denied` | ACL, an open handle, or a protected system path | check the identity running the script; close handles; elevate only if required |
| `The property 'x' cannot be found on this object` | `Set-StrictMode` and a wrong or absent property | `Get-Member` on the real object; `$obj?.x` |
| `You cannot call a method on a null-valued expression` | the object was `$null` before `.Method()` | test for `$null`, use `?.` and `??` on 7+ |
| `Cannot index into a null array` | indexing a variable that was never assigned | initialise to `@()`, check length before `[0]` |
| `Duplicate keys 'x' are not allowed in hash literals` | the same key appears twice in one `@{}` | remove the duplicate; assign with `$h[$k] = $v` when the key is dynamic |
| `Exception calling "X" with "1" argument(s)` | a .NET method threw; the real cause is the inner exception | `$Error[0].Exception.InnerException` |
| `The pipeline has been stopped` | `Select-Object -First` or a `break` upstream terminated the pipeline | expected; suppress with `-ErrorAction SilentlyContinue` only when intended |
| `Parameter name 'F' is ambiguous. Possible matches include: -Filter -Force` | a partial parameter name matches more than one | type enough of the name to be unique |
| `A positional parameter cannot be found that accepts argument 'x'` | too many positional arguments, or a missing parameter name | name the parameters |

## Performance

Cost is per-object pipeline overhead and repeated provider or network calls, not raw CPU. Each `ForEach-Object`, `Where-Object`, and `Sort-Object` stage dispatches per item, so a five-stage pipeline over 100 000 objects spends most of its time in cmdlet binding. Measure with `Measure-Command` around each stage — not around the whole script — before changing anything, and use `Trace-Command` when you need to see parameter binding cost.

1. Filter at the source: `-Filter` on the provider, a server-side query (`Get-ADUser -Filter`, `Get-MgUser -Filter`), or a `-Query` parameter, instead of pulling everything and filtering in the pipeline.
2. Bound the enumeration: `-Depth`, `-File`, `-Recurse` only where needed, and `Select-Object -First n` to stop early.
3. Replace `+=` accumulation with `List[object]` or a `foreach` statement over an in-memory collection.
4. Batch remote calls: one `Invoke-Command` with many targets, or a bulk API call, rather than one round trip per item.
5. Use `ForEach-Object -Parallel -ThrottleLimit 8` (7+) for I/O-bound work, remembering `$using:` for input and that output is unordered.
6. Drop to .NET for hot loops — `[System.IO.File]::ReadAllLines()`, `[regex]::Matches()` — because the method call skips cmdlet binding entirely.
7. Move formatting out of the pipeline (`Format-Table` last, or not at all in scripts) so downstream stages get objects.
8. Precompile the regex and reuse the object (`[regex]::new($pattern)`) instead of `-match` in a tight loop with a literal pattern.

The optimisation that wastes time: replacing `ForEach-Object` with a `foreach` statement, or shaving `Where-Object` into `.Where{}`, in a script whose runtime is one `Get-ChildItem -Recurse` over a network share or one API call per item. The pipeline overhead is real but small; the enumeration or round trip is what actually costs.

## Security

- **`Invoke-Expression` on untrusted input** — `iex $response`, or `iex (iwr $url)` in an installer, is arbitrary code execution with your privileges. Fix: never `iex` remote or parameterised content; parse the data and act on typed values.
- **Treating execution policy as a security boundary** — it is a safety guard against accidental double-clicks and is trivially bypassed by `-ExecutionPolicy Bypass`. Fix: rely on AppLocker/WDAC, code signing, and least privilege; sign your scripts.
- **Credentials stored with `ConvertFrom-SecureString`** — without `-Key` it is Windows-only and DPAPI-bound to that user and machine, so the file is unreadable elsewhere; with `-Key` you must store the key too, and either way the ciphertext ends up in a repo. Fix: `SecretManagement` (`Get-Secret`/`Set-Secret`) or a managed vault; `Get-Credential` for interactive input.
- **Secrets in script parameters or command history** — a password as a `-Password` string lands in `PSReadLine` history, transcripts, and CI logs. Fix: `[pscredential]`/`SecureString` from stdin or a vault, and never echo the value in `Write-Verbose`.
- **Script block and module logging disabled** — without it there is no forensic record of what ran. Fix: enable Script Block Logging and transcription by policy, and centralise the logs.
- **Unconstrained remoting** — `Enter-PSSession` to arbitrary hosts with full admin credentials spreads a compromise laterally. Fix: JEA endpoints, constrained endpoints, `-ConfigurationName`, and separate admin accounts.
- **`Invoke-WebRequest` without TLS validation or certificate pinning** — `-SkipCertificateCheck` copied into production code disables the check entirely. Fix: keep validation on, fix the trust chain, and scope any bypass to a throwaway session.
- **`Remove-Item`/`Set-Acl` on user-supplied paths** — a crafted path or a junction redirects a destructive operation. Fix: `SupportsShouldProcess` with `-WhatIf` testing, `Test-Path` plus a resolved-prefix check, and never build a path by concatenation.

## Review checklist

1. Does the script declare `#Requires -Version`, `Set-StrictMode -Version Latest`, and `$ErrorActionPreference = 'Stop'`?
2. Is `$null` on the left of every null comparison, and is every possibly-null property access guarded (`?.`, `??`, or an explicit test)?
3. Are parameters typed and validated (`[Parameter(Mandatory)]`, `[ValidateSet]`, `[ValidatePattern]`), and do exported functions use approved verbs with `[CmdletBinding()]`?
4. Is there no `Write-Host` in anything reusable, and no `Format-*` before the end of a pipeline?
5. Are destructive cmdlets gated by `ShouldProcess`, tested with `-WhatIf`, and validated against a resolved path prefix?
6. Is `$LASTEXITCODE` checked after every native executable, or is `$PSNativeCommandUseErrorActionPreference` set?
7. Is `Invoke-ScriptAnalyzer` clean at Warning and above, with every suppression justified?
8. Do Pester tests cover the failure paths, and are the files named `*.Tests.ps1` so they are actually discovered?
9. Are paths built with `Join-Path` and anchored to `$PSScriptRoot`, and is encoding specified on every file write?
10. Is any secret read from a vault or credential prompt rather than stored, and is nothing secret written to verbose output or history?
11. Is the module manifest consistent — version bumped, `FunctionsToExport` explicit (not `*`), `RequiredModules` declared?
12. Does it run under `pwsh -NoProfile` from a different working directory, and on the oldest edition you claim to support?

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://learn.microsoft.com/en-us/powershell/](https://learn.microsoft.com/en-us/powershell/)
