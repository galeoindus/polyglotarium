# PowerShell

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Object pipeline plus imperative scripting. .NET types underneath, dynamically typed at the surface through `PSObject`; `[int]`, `[string]`, `[datetime]` casts and `[Parameter()]` attributes reintroduce static checking where it pays |
| Runtime or VM | The .NET runtime — .NET (CoreCLR) for PowerShell 7+, .NET Framework 4.x for Windows PowerShell 5.1. Interpreted statement by statement, no compile step |
| Package and build tool | PowerShellGet / PSResourceGet (`Install-PSResource`, `Publish-PSResource`) against the PowerShell Gallery; a module ships as a folder or a `.nupkg`. No build tool |
| Test runner | Pester 5 (`Invoke-Pester`) |
| Linter | PSScriptAnalyzer (`Invoke-ScriptAnalyzer`) |
| Formatter | `Invoke-Formatter`, from PSScriptAnalyzer |
| Debugger | `Set-PSBreakpoint`, `Wait-Debugger`, `Get-PSCallStack`, or the VS Code PowerShell extension |
| Profiler | None built in — `Measure-Command` per stage, plus `Trace-Command` for pipeline and binding cost |
| Release cadence | PowerShell 7.x ships roughly yearly (7.0 Mar 2020, 7.2 Nov 2021 LTS, 7.3 Nov 2022, 7.4 Nov 2023 LTS, 7.5 Jan 2025); check the current release. Windows PowerShell 5.1 is frozen and will never gain features |
| Support window | LTS releases get three years of support; stable (non-LTS) releases get roughly a year and a half. 5.1 lives as long as the Windows version it ships with |
| Where it is used | Windows and Azure administration: Active Directory, Exchange, Intune, Hyper-V, M365, Azure Resource Manager, plus CI on Windows and Linux agents and a lot of build glue nobody calls a program |
| Editions | `pwsh` (7.x, cross-platform, `PSEdition` = Core) and `powershell.exe` (5.1, Windows only, Desktop). A 7-only operator such as `??` is a parse error on 5.1 |

## Snapshot

PowerShell is a shell where the pipeline carries objects, not text: each cmdlet receives a typed .NET object and emits one, so `Where-Object` filters properties and `Select-Object` projects them rather than parsing columns out of strings. Under the surface everything is a .NET object wrapped in `PSObject`, which is what makes `Get-Member` the single most useful diagnostic in the language.

The type system is dynamic at the language level. Variables are untyped by default and expand to `$null` when unset — unless `Set-StrictMode` says otherwise. You reintroduce static checking exactly where it pays: parameter attributes on function boundaries, `[ValidateSet]`/`[ValidateRange]`/`[ValidatePattern]` at binding time, and `[OutputType()]` as documentation that PSScriptAnalyzer can check.

Memory is managed by the CLR; there is no manual lifetime management and no destructor to forget. The practical cost model is object allocation and cmdlet dispatch, not memory. A pipeline stage costs a dispatch per item, which is why `Where-Object` over 100 000 objects is slower than the `.Where{}` intrinsic method and much slower than filtering at the source.

Concurrency spans jobs, runspaces and `ForEach-Object -Parallel` (7.0+), each with its own runspace and its own variable scope. `$using:` exists precisely because state does not cross that boundary by default — and `Start-Job` crosses a process boundary, so everything it returns is serialised, which is why it feels slow and loses type identity.

Two editions matter more than any other fact. `pwsh` 7.x runs on .NET and works on Linux and macOS; `powershell.exe` 5.1 runs on .NET Framework, ships with Windows, and is the only thing present on a stock server. Anything you write for both is a lowest-common-denominator exercise, and `#Requires -Version 7.0` is how you refuse the argument up front.

## History and versions

| Version | Released | What it matters for |
|---|---|---|
| 2.0 | 2009 | Shipped with Windows 7. No `class`, no `using`, no `Invoke-RestMethod`. Still found on old servers |
| 5.0 | 2016 | Classes, enums, `class`-based DSC resources, `PSEdition` |
| 5.1 | 2017 | The last Windows PowerShell. `PSEdition` = Desktop, .NET Framework 4.x, no new features ever |
| 6.x | 2018–19 | The cross-platform rewrite on .NET Core. Renamed from "PowerShell Core", shipped `pwsh`. 6.x is out of support |
| 7.0 | Mar 2020 | `ForEach-Object -Parallel`, ternary `? :`, `??`, `??=`, `&&`/`\|\|`, `Get-Error`, `-AsHashtable` |
| 7.1 | Nov 2020 | `?.` null-conditional, `Get-MarkdownOption`, `-Shuffle` on `Get-Random` |
| 7.2 | Nov 2021 | LTS. `$PSStyle`, `Approve-Json` cmdlets, better `Get-Error` rendering |
| 7.3 | Nov 2022 | `$PSNativeCommandUseErrorActionPreference` (experimental), `-Clean` on `Get-Item` |
| 7.4 | Nov 2023 | LTS. PSResourceGet bundled, `$PSNativeCommandUseErrorActionPreference` stable, `-ProgressAction` |
| 7.5 | Jan 2025 | `ConvertFrom-Json -DateKind`, `New-PSSession` fixes, web cmdlet updates. Check the release notes for the current stable |

The 5.1/7.x split in practice:

- **Operators.** `??`, `??=`, `?.`, `? :`, `&&`, `||`, `-Parallel` and `-AsHashtable` are 7-only (some 6+). On 5.1 they are parse errors, not runtime failures, so the whole script fails to load.
- **Modules.** A module that works on both must not use `using namespace` (5.0+ is fine) or classes with `hidden` members across editions. Declare `CompatiblePSEditions` in the manifest and test both.
- **Default encoding.** `Out-File` and `>` on 5.1 write UTF-16LE with a BOM; on 7+ the default is UTF-8 without a BOM. A file written by one and read by the other looks like garbage or a leading `\uFEFF`.
- **Remoting.** 5.1 is WinRM only. 7+ adds SSH remoting (`New-PSSession -HostName`) and can talk to both.
- **`Get-Error`** does not exist on 5.1, so an error-handling helper that formats with it must fall back to `$Error[0] | Format-List * -Force`.

## Language tour

**Everything is an object.** `Get-ChildItem` returns `System.IO.FileInfo` and `System.IO.DirectoryInfo`, `Get-Process` returns `System.Diagnostics.Process`, `Get-Content` returns strings. `Get-Member` on the result tells you the real type and every property and method, which is faster than guessing and faster than reading the docs.

```powershell
PS> (Get-Item .).GetType().FullName
System.IO.DirectoryInfo
PS> Get-Item . | Get-Member -MemberType Property | Select-Object -First 4 Name, Definition
```

**Output is a stream of objects, not a return value.** A function can emit from several statements and the caller receives all of them concatenated; `return` just stops the function. A `[List[object]]` returned from a function arrives as one object unless you pipe it, and an empty result is `$null` rather than an empty array unless you wrap with `@()`.

**Assignment, interpolation, quoting.** Single quotes are literal; double quotes interpolate `$var` and `$(expression)`. `"$obj.Prop"` renders the object then the literal text `.Prop` — you need `"$($obj.Prop)"`. A here-string `@" ... "@` must have the closing `"@` at column zero.

**Comparison is left-associative over collections.** `$array -eq 'x'` returns the *matching elements*, not a boolean, which is why `if ($array -eq 'x')` is a truthiness test on the result and why `$null -eq $x` is the correct null test. `-contains` and `-in` are the membership operators, `-like`/`-match` are wildcard and regex, and `-ceq`/`-cne`/`-cmatch` force case sensitivity.

**Scope.** Variables are scoped to the script, function or global scope, and a child scope reads its parent's variables but does not write them unless you use `$script:` or `$global:`. `Set-StrictMode -Version Latest` turns an unset variable into an error instead of `$null`, and a missing property into an error instead of nothing.

**Type accelerators and casts.** `[int]`, `[string]`, `[datetime]`, `[pscustomobject]`, `[hashtable]`, `[pscredential]`, `[regex]`, `[xml]`, `[ordered]`. A cast that fails throws; `[int]::TryParse($s, [ref]$n)` returns a boolean instead.

## Project structure

```text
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

Three more that bite: `FunctionsToExport = '*'` in the manifest exports every helper the moment you dot-source it, and the fix is an explicit array; a `RequiredModules` entry that is not installed makes `Import-Module` fail with a message about a missing module rather than your function; and a `Private/` folder that is dot-sourced *after* `Export-ModuleMember` exports nothing at all.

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
Install-PSResource Pester -Scope CurrentUser       # PSResourceGet: bundled from 7.4

# run, test, lint, format, publish
pwsh -NoProfile -File ./build.ps1                  # -NoProfile so a user profile cannot change behaviour
Invoke-Pester -Path ./tests -Output Detailed       # Pester 5; -CI for machine-readable output
Invoke-ScriptAnalyzer -Path . -Recurse -Severity Warning, Error
Invoke-Formatter -ScriptDefinition (Get-Content ./Public/Get-Widget.ps1 -Raw)
Publish-PSResource -Path ./MyModule -Repository PSGallery   # or Publish-Module on older stacks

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

`-EnableExit` on `Invoke-ScriptAnalyzer` is what makes lint failures fail the build; without it the findings print and the script continues to publish. `-PassThru` on `Invoke-Pester` is what gives you `FailedCount`; the object is `$r.Result` = `Passed`/`Failed`, with `$r.Tests`, `$r.Failed` and `$r.SkippedCount` alongside.

PSScriptAnalyzer rules that matter in review: `PSAvoidUsingWriteHost`, `PSAvoidUsingInvokeExpression`, `PSUseApprovedVerbs`, `PSUseShouldProcessForStateChangingFunctions`, `PSPossibleIncorrectComparisonWithNull`, `PSUseDeclaredVarsMoreThanAssignments`, `PSUseCompatibleSyntax`, `PSAvoidUsingPositionalParameters`, `PSUseSingularNouns`, `PSAvoidGlobalVars`, `PSAvoidUsingEmptyCatchBlock`, `PSUseOutputTypeCorrectly`. A suppression is `[Diagnostics.CodeAnalysis.SuppressMessageAttribute('PSAvoidUsingWriteHost', '', Justification = 'progress output only')]` above the function, and a suppression without a justification is a finding in itself.

## Approved verbs and parameter design

`Get-Verb` lists the approved verbs — around a hundred, grouped into Common, Communications, Data, Diagnostic, Lifecycle, Other and Security. `Get-`, `Set-`, `New-`, `Remove-`, `Test-`, `Invoke-`, `Import-`, `Export-`, `Start-`, `Stop-`, `Get-Verb` itself is the authority. `Get-Command -Verb Get` only finds your function if you complied, tab completion over `Get-*` only works if the noun is singular and the verb is approved, and `PSUseApprovedVerbs` is the rule that tells you.

Nouns are singular PascalCase and specific: `Get-WidgetConfig`, not `Get-WidgetConfigs`, not `Get-WC`. A function that returns a count is `Get-WidgetCount`, not `Count-Widgets`.

```powershell
function Get-Widget {
    [CmdletBinding()]
    [OutputType([pscustomobject])]
    param(
        [Parameter(Mandatory, ValueFromPipelineByPropertyName, Position = 0)]
        [ValidateNotNullOrEmpty()]
        [string]$Name,

        [ValidateSet('Dev', 'Staging', 'Prod')]
        [string]$Environment = 'Dev',

        [ValidateRange(1, 500)]
        [int]$Limit = 50
    )

    process {
        Write-Verbose "Looking up $Name in $Environment"
        [pscustomobject]@{
            Name        = $Name
            Environment = $Environment
            Limit       = $Limit
        }
    }
}
```

Why each piece earns its place: `Mandatory` makes the binder prompt or fail before your code runs; `ValueFromPipelineByPropertyName` lets `Import-Csv | Get-Widget` bind a `Name` column with no `ForEach-Object`; `Position = 0` keeps `Get-Widget foo` working; `ValidateSet` produces a tab-completable list and a binding-time error; the default value is applied at binding, so the body never sees `$null`. `process { }` runs once per pipeline item — a `begin`/`process`/`end` function is the only kind that streams, and a plain `param` + body function buffers everything the pipeline gives it into one array.

## Idioms that matter

- Start every script with `#Requires -Version 7.0`, `Set-StrictMode -Version Latest`, and `$ErrorActionPreference = 'Stop'`; without them an unset variable expands to `$null`, a bad property access returns nothing, and a failed cmdlet prints red text and keeps going.
- Put `$null` on the left of every comparison — `if ($null -eq $x)` — because when `$x` is an array, `$x -eq $null` filters the array for null elements instead of comparing.
- Use approved verbs and `[CmdletBinding()]`; `Get-Verb` lists them and `Get-Command -Verb` only finds your functions if you comply.
- Type and validate parameters. Validation runs at binding time, before your code executes, so invalid input never reaches the body.
- Emit objects with `Write-Output` or a bare expression, one object per item; `Write-Host` writes to the host and cannot be captured, redirected or tested, and a function that returns formatted strings cannot be re-piped.
- Treat every cmdlet in a `try` as potentially non-terminating: add `-ErrorAction Stop` or `catch` never fires. `-ErrorVariable errs` inspects an expected error without changing control flow.
- Use `-Filter` at the provider level before `Where-Object`: `Get-ChildItem -Filter *.log` is filtered by the filesystem, while `Where-Object` enumerates everything and then discards it.
- Build paths with `Join-Path` and anchor them to `$PSScriptRoot` (or `$PSCommandPath`), never to `$PWD` or a bare relative name — a scheduled task or a CI step starts in a different directory than your terminal.
- Splat long parameter sets (`$params = @{ Path = $path; Recurse = $true; ErrorAction = 'Stop' }; Get-ChildItem @params`) and set defaults once with `$PSDefaultParameterValues['*:ErrorAction'] = 'Stop'` rather than repeating the argument twenty times.
- Interpolate only simple variables inside `"..."`; use `"$($obj.Prop)"` for a property or an expression.
- Add `[CmdletBinding(SupportsShouldProcess)]` and gate mutations on `$PSCmdlet.ShouldProcess($target)` so `-WhatIf` and `-Confirm` work for free.
- Prefer `[pscustomobject]@{ Name = $n; Size = $s }` to `New-Object PSObject -Property @{}`, and accumulate in `[System.Collections.Generic.List[object]]` or a `foreach` statement, because `+=` copies the whole array on every iteration.
- Check `$LASTEXITCODE` after every native executable, or set `$PSNativeCommandUseErrorActionPreference = $true` (7.3 experimental, stable in 7.4) so a non-zero exit becomes a terminating error like a cmdlet failure.
- Use `-Encoding utf8NoBOM` explicitly on every file write. On 5.1 the default is UTF-16LE, and a consumer that expects UTF-8 will see NUL bytes between the characters.

## Common tasks, with code

A complete script: enumerate, filter at the source, transform into a typed object, and fail loudly.

```powershell
#Requires -Version 7.0
[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)]
    [ValidateScript({ Test-Path -LiteralPath $_ -PathType Container })]
    [string]$Root,

    [ValidateRange(1, 30)]
    [int]$Days = 7
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$cutoff = (Get-Date).AddDays(-$Days)
$report = [System.Collections.Generic.List[object]]::new()

Get-ChildItem -LiteralPath $Root -File -Filter *.log -Recurse -ErrorAction Stop |
    Where-Object LastWriteTime -LT $cutoff |
    ForEach-Object {
        $report.Add([pscustomobject]@{
            Path    = $_.FullName
            MB      = [math]::Round($_.Length / 1MB, 2)
            AgeDays = [int]((Get-Date) - $_.LastWriteTime).TotalDays
        })
    }

if ($report.Count -eq 0) {
    Write-Verbose "Nothing older than $Days days under $Root"
    return
}

$report | Sort-Object MB -Descending | Format-Table -AutoSize

if ($PSCmdlet.ShouldProcess($Root, "Archive $($report.Count) log file(s)")) {
    $dest = Join-Path $Root ("archive-{0:yyyyMMdd}.zip" -f (Get-Date))
    Compress-Archive -Path $report.Path -DestinationPath $dest -Force
    Write-Information "Wrote $dest" -InformationAction Continue
}
```

Four details worth copying: `-LiteralPath` everywhere, because a path with `[` or `]` is a wildcard to `-Path` and silently matches nothing; `Where-Object LastWriteTime -LT $cutoff` in property form, which avoids a script block per item; the `List[object]` instead of `$report += `; and `ShouldProcess` so `-WhatIf` works without you writing any of it.

**Calling a REST API with pagination**, the shape that shows up most often:

```powershell
function Get-WidgetPage {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$BaseUri,
        [hashtable]$Headers = @{ Accept = 'application/json' },
        [int]$PageSize = 100
    )

    $page = 1
    do {
        $uri = '{0}?page={1}&size={2}' -f $BaseUri, $page, $PageSize
        $resp = Invoke-RestMethod -Uri $uri -Headers $Headers -Method Get `
            -TimeoutSec 30 -ErrorAction Stop

        foreach ($item in $resp.items) { $item }

        $page++
    } while ($resp.items.Count -eq $PageSize)
}
```

`Invoke-RestMethod` deserialises JSON into `PSCustomObject` automatically, which means a JSON object's keys are properties, not hashtable keys — index it with `.name`, or convert with `-AsHashtable` (6.0+) when you need dictionary semantics. `-TimeoutSec` is the only timeout that exists; the default is infinite, which is how a script hangs overnight.

## Testing and CI

Pester 5 runs each file twice: a **discovery** pass that evaluates `Describe`/`Context` blocks to find tests, and a **run** pass that executes them. Variables assigned outside `BeforeAll` during discovery are not available at run time — the single most common Pester 5 mistake, and the reason a test that worked on Pester 4 now sees `$null`.

```powershell
# tests/Get-Widget.Tests.ps1
BeforeAll {
    Import-Module "$PSScriptRoot/../MyModule/MyModule.psd1" -Force
}

Describe 'Get-Widget' {
    Context 'with a valid name' {
        It 'returns one object per id' {
            $result = Get-Widget -Name 'alpha'
            $result | Should -HaveCount 1
            $result.Name | Should -Be 'alpha'
        }

        It 'defaults the environment to Dev' {
            (Get-Widget -Name 'alpha').Environment | Should -Be 'Dev'
        }
    }

    Context 'with an invalid name' {
        It 'fails at binding time' {
            { Get-Widget -Name '' } | Should -Throw
        }
    }
}
```

`Should -Throw` takes a script block, not a call — `{ ... }` braces, or it evaluates immediately and the assertion never runs. `-HaveCount` on an array is what catches the "function returned one object instead of a list" bug, which is why `@()` around the call is sometimes needed to make the count assertion honest.

```powershell
# CI entry point, works on Windows and Linux agents
pwsh -NoProfile -NonInteractive -Command {
    Install-Module Pester, PSScriptAnalyzer -Scope CurrentUser -Force
    $r = Invoke-Pester -Path ./tests -PassThru -Output Normal -CI
    if ($r.FailedCount -gt 0) { exit 1 }
}
```

`-NonInteractive` makes a mandatory parameter prompt fail instead of hanging the agent. `-NoProfile` removes the agent's profile from the equation, and a CI job that passes only with a profile loaded is a job that will fail on the next image. Run the matrix on both `pwsh` and, if you claim 5.1 support, `powershell.exe` on a Windows runner — a `#Requires -Version 7.0` script will fail loudly there, which is the point.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Non-terminating error ignored | script "succeeds" with missing output; CI green on a real failure | `$ErrorActionPreference = 'Stop'`, plus `-ErrorAction Stop` on risky cmdlets |
| `$null` on the right of a comparison against an array | `$x -eq $null` returns the array's null elements instead of a boolean | `$null -eq $x` |
| `+=` on an array inside a loop | O(n²) runtime; a 10 000-item loop takes minutes | `[System.Collections.Generic.List[object]]::new()` with `.Add()`, or a `foreach` statement |
| `Write-Host` inside a reusable function | output not capturable, not redirectable, untestable | `Write-Output`, `Write-Verbose`, `Write-Information` |
| `Format-Table` or `Format-List` mid-pipeline | downstream cmdlets get formatting objects, not data; properties vanish | format only at the very end, or use `Select-Object` for the shape |
| Unquoted path containing spaces | the path is split into multiple arguments | quote it, or pass it as `-Path $p` |
| Property access under `Set-StrictMode` on a possibly-null object | `Property 'x' cannot be found on this object` | test `if ($null -ne $obj)` first, or `$obj?.Prop` on 7+ |
| `"$obj.Property"` in a string or path | the literal text `.Property` appears in the result | `"$($obj.Property)"` |
| Native executable failure not raising an error | `$LASTEXITCODE` is non-zero but the script continues | check `$LASTEXITCODE`, or set `$PSNativeCommandUseErrorActionPreference = $true` |
| `Get-ChildItem -Recurse` over a huge or networked tree | minutes of runtime, memory growth | `-Filter`, `-Depth`, `-File`, or `robocopy`/`fd` for bulk work |
| `Remove-Item -Recurse -Force` on a computed path | the wrong tree is deleted, irreversibly | `-WhatIf` first, validate with `Test-Path` and a resolved prefix check |
| `Import-Module` without `-Force` during development | the old version stays loaded and your edit has no effect | `Import-Module ./MyModule.psd1 -Force` |
| Mixed editions | a 7-only operator or `??` fails on 5.1 | declare `#Requires -Version` and test on both if 5.1 is in scope |
| Encoding on redirect or `Out-File` | UTF-16 or a BOM breaks the consumer | `-Encoding utf8NoBOM` (7+) or `utf8` with the BOM documented |
| `$PSDefaultParameterValues` leaking between scripts | a dot-sourced script silently changes a global default for the caller | scope it in the script, or use explicit parameters in anything shared |

## Debugging

Attach a real debugger rather than adding print statements: the VS Code PowerShell extension gives breakpoints, stepping, variable inspection and a console, against both 5.1 and 7+. Headless, use the cmdlet breakpoints:

```powershell
Set-PSBreakpoint -Script ./build.ps1 -Line 42            # break at a line
Set-PSBreakpoint -Command 'Invoke-RestMethod'            # break whenever a command runs
Set-PSBreakpoint -Variable env -Mode Write               # break when a variable is written
Wait-Debugger                                           # drop into the debugger at this point
Debug-Job -Name BuildJob                                 # step into a running job
Get-Error                                                # 7+: full error record, nested exceptions expanded
$Error[0] | Format-List * -Force                          # 5.1: same, including InnerException and stack
Trace-Command -Name ParameterBinding -PSHost -Expression { Get-ChildItem -Path . }
Get-PSCallStack                                          # where am I, and how did I get here
```

An error record has three layers worth reading separately: `Exception.Message` (the human sentence), `Exception.InnerException` (the real cause — often a .NET type conversion or access denial), and `InvocationInfo.PositionMessage` plus `ScriptStackTrace` (where in your script, and the call chain). If `CategoryInfo` says `NotSpecified` with a `FullyQualifiedErrorId` pointing at a parameter binder, the problem is argument binding, not your logic.

In a pipeline the stack trace names the cmdlet that threw, not the statement that called it, so read `InvocationInfo.ScriptLineNumber` for the call site and `ScriptStackTrace` for the chain. If both point at the same line, the failure is inside that one cmdlet's binding, not in your control flow.

The three tells that identify the usual culprit: output that is empty rather than wrong (a `$null` from an unset variable or a swallowed non-terminating error); a `Cannot bind argument to parameter` naming a parameter you did pass (a `$null` value or a type mismatch at the call site); and a script that behaves differently from a scheduled task or CI (execution policy, 32-bit vs 64-bit, `-NoProfile`, or the working directory rather than `$PSScriptRoot`).

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `... cannot be loaded because running scripts is disabled on this system` | execution policy blocks `.ps1` files | run with `pwsh -ExecutionPolicy Bypass -File`, or set policy per scope; never as a security control |
| `The term 'x' is not recognized as a name of a cmdlet, function, script file, or operable program` | not on `PATH`, module not imported, or a typo | `Get-Command x`, `Import-Module`, check `$env:PATH` |
| `Cannot bind argument to parameter 'Path' because it is null` | the argument evaluated to `$null` | inspect the caller; guard with `[Parameter(Mandatory)]` |
| `Cannot convert value "abc" to type "System.Int32"` | a string reached a typed parameter or cast | validate before casting; `[int]::TryParse`, or `[ValidatePattern]` |
| `A parameter cannot be found that matches parameter name 'X'` | the installed version has no such parameter | `Get-Command -Syntax`, check the module version |
| `The property 'x' cannot be found on this object` | `Set-StrictMode` and a wrong or absent property | `Get-Member` on the real object; `$obj?.x` |
| `You cannot call a method on a null-valued expression` | the object was `$null` before `.Method()` | test for `$null`, use `?.` and `??` on 7+ |
| `Cannot index into a null array` | indexing a variable that was never assigned | initialise to `@()`, check length before `[0]` |
| `Exception calling "X" with "1" argument(s)` | a .NET method threw; the real cause is the inner exception | `$Error[0].Exception.InnerException` |
| `Parameter name 'F' is ambiguous. Possible matches include: -Filter -Force` | a partial parameter name matches more than one | type enough of the name to be unique |
| `A positional parameter cannot be found that accepts argument 'x'` | too many positional arguments, or a missing parameter name | name the parameters |
| `Cannot find path '...' because it does not exist` | `-LiteralPath` on a missing file, or a relative path from the wrong directory | `Test-Path` first, and anchor with `$PSScriptRoot` |
| `The argument "..." is not recognized as the name of a script file` | `-File` given a directory, or a quoting problem in the call | pass the full `.ps1` path and quote it |

## Performance

Cost is per-object pipeline overhead and repeated provider or network calls, not raw CPU. Each `ForEach-Object`, `Where-Object` and `Sort-Object` stage dispatches per item, so a five-stage pipeline over 100 000 objects spends most of its time in cmdlet binding. Measure with `Measure-Command` around each stage — not around the whole script — before changing anything, and use `Trace-Command` when you need to see parameter binding cost.

1. Filter at the source: `-Filter` on the provider, a server-side query (`Get-ADUser -Filter`, `Get-MgUser -Filter`), or a `-Query` parameter, instead of pulling everything and filtering in the pipeline.
2. Bound the enumeration: `-Depth`, `-File`, `-Recurse` only where needed, and `Select-Object -First n` to stop early.
3. Replace `+=` accumulation with `List[object]` or a `foreach` statement over an in-memory collection.
4. Batch remote calls: one `Invoke-Command` with many targets, or a bulk API call, rather than one round trip per item.
5. Use `ForEach-Object -Parallel -ThrottleLimit 8` (7+) for I/O-bound work, remembering `$using:` for input and that output is unordered.
6. Drop to .NET for hot loops — `[System.IO.File]::ReadAllLines()`, `[regex]::Matches()` — because the method call skips cmdlet binding entirely.

The optimisation that wastes time: replacing `ForEach-Object` with a `foreach` statement, or shaving `Where-Object` into `.Where{}`, in a script whose runtime is one `Get-ChildItem -Recurse` over a network share or one API call per item. The pipeline overhead is real but small; the enumeration or round trip is what actually costs.

## Execution policy and security

Execution policy is a safety guard against accidentally double-clicking a script, not a security boundary. `-ExecutionPolicy Bypass` defeats it, `-EncodedCommand` defeats it, and every real attacker knows both. Its legitimate job is to stop an unsigned script from a download directory running by accident on a managed desktop.

| Policy | Effect |
|---|---|
| `Restricted` | No scripts at all. The Windows client default |
| `AllSigned` | Every script and module must be signed by a trusted publisher |
| `RemoteSigned` | Local scripts run; downloaded ones must be signed (the Windows server default) |
| `Unrestricted` | Everything runs, with a prompt for downloaded files |
| `Bypass` | Nothing is blocked and nothing is prompted. For automation only |
| `Undefined` | No policy at this scope; inherit from the parent scope |

Scopes are checked in order `MachinePolicy`, `UserPolicy`, `Process`, `CurrentUser`, `LocalMachine`, and the first one defined wins — which is why a GPO-set `AllSigned` beats anything you do in a session. Set `CurrentUser` rather than `LocalMachine` when you must change it, and never ship a script that changes the machine policy to run itself.

Real controls, in order of value:

- **AppLocker or WDAC** allow-lists what can execute at all, which is the actual boundary. Code signing plus `AllSigned` is the cheap version of the same idea.
- **`Invoke-Expression` on untrusted input** — `iex $response`, or `iex (iwr $url)` in an installer — is arbitrary code execution with your privileges. Never `iex` remote or parameterised content; parse the data and act on typed values.
- **Credentials.** `ConvertFrom-SecureString` without `-Key` is DPAPI-bound to that user and machine, so the file is unreadable anywhere else; with `-Key` you must store the key too, and either way the ciphertext ends up in a repo. Use `SecretManagement` (`Get-Secret`/`Set-Secret` with a vault) or `Get-Credential` for interactive input. A password passed as a plain `-Password` string lands in `PSReadLine` history, transcripts and CI logs.
- **Script block logging and transcription.** Without them there is no forensic record of what ran. Enable by policy and centralise the logs.
- **Remoting.** `Enter-PSSession` to arbitrary hosts with full admin credentials spreads a compromise laterally. Use JEA endpoints, `-ConfigurationName` and separate admin accounts.
- **`Remove-Item`/`Set-Acl` on user-supplied paths.** A crafted path or a junction redirects a destructive operation. Gate with `SupportsShouldProcess`, test with `-WhatIf`, and check the resolved path against a known prefix with `[System.IO.Path]::GetFullPath()`.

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

- [PowerShell documentation](https://learn.microsoft.com/en-us/powershell/)
- [What's new in PowerShell](https://learn.microsoft.com/en-us/powershell/scripting/whats-new/overview)
- [PowerShell support lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle)
- [Approved verbs for PowerShell commands](https://learn.microsoft.com/en-us/powershell/scripting/developer/cmdlet/approved-verbs-for-windows-powershell-commands)
- [about_Execution_Policies](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies)
- [PSScriptAnalyzer rules](https://learn.microsoft.com/en-us/powershell/utility-modules/psscriptanalyzer/overview)
- [Pester documentation](https://pester.dev/docs/quick-start)
- [PowerShell Gallery](https://www.powershellgallery.com/)
