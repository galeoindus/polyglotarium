# PowerShell

## Snapshot
Object-based shell on .NET, cmdlets pass objects (not text), pipelines are lazy, `$null` propagates quietly, comparison operators are word-based (`-eq`, `-match`). Two editions matter: Windows PowerShell 5.1 (built in) and PowerShell 7+ (cross-platform). Check `$PSVersionTable`.

## Layout and commands
```powershell
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
```
```powershell
Get-Help Get-ChildItem -Full
Get-Command *service*                 # discover cmdlets
Get-Member                            # inspect the real object shape
Invoke-ScriptAnalyzer -Path . -Recurse
Invoke-Pester -Path ./tests
Get-ChildItem -Recurse -Filter *.log | Select-String "ERROR"
Measure-Command { ./script.ps1 }
Set-PSDebug -Trace 1                  # trace
```

## Idioms that matter
- `Set-StrictMode -Version Latest` and `$ErrorActionPreference='Stop'` at the top of any script — without them, errors are printed and execution continues.
- Use approved verbs in function names (`Get-`, `Set-`, `New-`, `Remove-`) and `[CmdletBinding()]`.
- `-Filter` over `-Include` for speed; `Where-Object` for logic.
- `$null` on the left of a comparison: `if ($null -eq $x)` — with arrays on the left, `$x -eq $null` filters instead of comparing.
- Parameter types and `[ValidateSet]`/`[ValidatePattern]` on script parameters.
- `[string]::IsNullOrWhiteSpace($x)` for text checks.
- Splatting for long parameter lists: `$p = @{Path=...; Recurse=$true}; Get-ChildItem @p`.
- `try/catch/finally` for terminating errors; `-ErrorAction Stop` to promote a non-terminating error.
- `Join-Path` instead of string concatenation for paths.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Non-terminating error ignored | script "succeeds" with no output | `$ErrorActionPreference='Stop'` |
| `$null` comparison with an array | filters instead of compares | `$null -eq $x` |
| Unquoted path with spaces | wrong argument | quote, or use `-Path` |
| `+=` on an array in a loop | O(n²) | `List[object]`, or a pipeline |
| `Write-Host` in a function | output not capturable, no pipeline | `Write-Output`/`Write-Verbose` |
| `Get-ChildItem -Recurse` on a huge tree | very slow, memory | `-Filter`, `-Depth`, or `robocopy` |
| Execution policy block | "running scripts is disabled" | `-ExecutionPolicy Bypass` for the session (not machine-wide) |
| `$args`/`$input` misuse | wrong data reaches the function | named parameters |
| String interpolation with `$obj.Property` in a path | parses unexpectedly | `$($obj.Property)` |
| Encoding on output redirect | BOM/UTF-16 surprises | `Out-File -Encoding utf8` |
| `Remove-Item -Recurse -Force $path` unguarded | deletes the wrong tree | `-WhatIf` first, and validate the path |
| Case-insensitivity assumptions | works on Windows, breaks elsewhere | be explicit where it matters |

## Debugging
`Set-PSDebug -Trace 1` for line tracing; `Wait-Debugger`/`Debug-Runspace` for breakpoints; VS Code PowerShell extension for a real debugger. `$Error[0] | Format-List * -Force` for the full error record including the inner exception. `Get-Member` on the actual object beats guessing property names. `-WhatIf`/`-Confirm` on every destructive cmdlet before running it for real.

## Error decoder
`running scripts is disabled on this system` → execution policy. `The term 'x' is not recognized` → not on PATH, or a module not imported (`Import-Module`). `Cannot bind argument to parameter` → type or null mismatch. `Access is denied` → permissions or an open handle. Full table: `../core/error-message-decoder.md`.

## Review checklist
1. `Set-StrictMode` and `$ErrorActionPreference='Stop'` present.
2. `$null` on the left of every null comparison.
3. Destructive cmdlets validated and `-WhatIf` tested.
4. No `Write-Host` in reusable functions; use the output stream.
5. Typed, validated parameters.
6. `Invoke-ScriptAnalyzer` clean; Pester tests for the risky paths.
7. Paths built with `Join-Path`; encoding specified on file writes.
8. No secrets in the script or in command history (`Get-Credential`/a vault instead).
