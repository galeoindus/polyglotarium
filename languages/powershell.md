# PowerShell

**एक नज़र में (हिंदी):** Windows का आधुनिक शेल — कमांड नहीं, ऑब्जेक्ट चलते हैं। Windows और Azure ऑटोमेशन की भाषा।

| | |
|---|---|
| पहला रिलीज़ | 2006 (PowerShell Core 6 in 2018, cross-platform) — Jeffrey Snover, Microsoft |
| Paradigm | Imperative plus pipeline over .NET objects; cmdlet-based |
| Typing | Dynamic with optional strong typing and classes |
| Memory | Managed by .NET garbage collection |
| File extension | `.ps1, .psm1, .psd1` |
| Current version | PowerShell 7.5–7.6 (2025–26) |
| TIOBE, Dec 2026 | not ranked |

## 1. What it is and where it is used

PowerShell is a shell and scripting language built on .NET. Unlike Unix shells, its pipeline passes structured objects rather than text, so you filter and sort by property instead of parsing strings. It is the standard automation tool for Windows, Active Directory, Exchange and Azure.

**Used for:** Windows administration, Active Directory and Exchange automation, Azure and Microsoft 365 management, CI tasks, endpoint configuration (DSC).

## 2. Syntax foundations

```powershell
$gst = 0.18

$orders = @(
  [pscustomobject]@{ Id = 'A1'; Amount = 1000; Status = 'paid' },
  [pscustomobject]@{ Id = 'A2'; Amount = 500;  Status = 'cancelled' }
)

$total = ($orders | Where-Object Status -ne 'cancelled' | Measure-Object Amount -Sum).Sum * (1 + $gst)

'{0:N2}' -f $total
```

Verb-Noun cmdlets (`Get-Process`, `Where-Object`) are the naming convention. Variables start with `$`. Objects flow through the pipeline, so `Where-Object`, `Select-Object` and `Sort-Object` replace grep and awk.

## 3. Syntax highlighting — this language's tokens

How PowerShell source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in PowerShell | Colour |
|---|---|---|
| Keyword | `function, param, begin, class` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, foreach, throw` | #C586C0 mauve / #C678DD purple |
| String | `'cancelled'` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `Measure-Object` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `[pscustomobject]` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `$total` | #9CDCFE light blue / #E06C75 red |
| Operator | `-ne` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Cmdlet names (Verb-Noun) get function colour, which makes pipelines visually obvious. `$` variables and `[type]` casts are the other dominant tokens.

## 4. Strengths

- Object pipelines remove most text parsing.
- Deep Windows and Microsoft 365 integration.
- Cross-platform since PowerShell 7.
- Full .NET library access from a script.
- Good error handling with `try`/`catch` and `$ErrorActionPreference`.

## 5. Weaknesses and traps

- Verbose syntax and long cmdlet names.
- Confusing comparison operators (`-eq`, `-ne`, `-gt`).
- Slow start-up and execution for heavy loops.
- Mostly a Microsoft-world tool.
- Older Windows PowerShell 5.1 vs PowerShell 7 differences cause bugs.

## 6. Common mistakes

- Comparing with `==` instead of `-eq`.
- Not setting `$ErrorActionPreference = 'Stop'` and missing failures.
- Using `Write-Host` for data instead of `Write-Output`.
- Assuming the pipeline returns a single object when it can return an array.
- Hard-coding credentials instead of using managed identities or a vault.

## 7. Best practices in 2026

- Use approved verbs and comment-based help for every function.
- Set `$ErrorActionPreference = 'Stop'` and use `try`/`catch` with `-ErrorAction`.
- Test with Pester; lint with PSScriptAnalyzer.
- Sign scripts and use execution policies deliberately.
- Store secrets in Azure Key Vault, never in scripts.
- Prefer `[pscustomobject]` for structured output and `Export-Csv` for reports.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Shell | PowerShell 7+, Windows PowerShell 5.1 |
| Modules | PSGallery |
| Testing | Pester |
| Lint | PSScriptAnalyzer |
| Automation | Azure CLI, Az modules, DSC |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the PowerShell idiom: object pipelines, cmdlets and error preferences | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you administer Windows, Microsoft 365, Active Directory or Azure.
- **Avoid when:** Linux-first environments, performance-critical data processing, or cross-platform tooling where Bash and Python are simpler.
- **Compared with:** far more structured than Bash for Windows work; slower and more verbose for simple text tasks; the only serious choice for Microsoft administration.
