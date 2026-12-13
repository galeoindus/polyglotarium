# PowerShell — A to Z (complete reference)

**एक नज़र में (हिंदी):** PowerShell में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 39 |
| Operators and punctuation | 13 |
| Number / literal forms | 13 |
| Data types | 10 |
| Built-ins listed | 16 |
| Official reference | https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_language_keywords |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

PowerShell has about **35 keywords**. Cmdlets follow the Verb-Noun convention and are functions, not keywords.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Keyword | Start of a function's pipeline block | #569CD6 blue / #C678DD purple |
| `break` | Control keyword | Exit a loop or switch | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `catch` | Control keyword | Handle a terminating error | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a PowerShell class | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `data` | Keyword | Restrict a script block to data | #569CD6 blue / #C678DD purple |
| `define` | Keyword | Start a class method body | #569CD6 blue / #C678DD purple |
| `do` | Control keyword | Do-while or do-until loop | #C586C0 mauve / #C678DD purple |
| `dynamicparam` | Keyword | Add parameters at run time | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elseif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `end` | Keyword | End of a function's pipeline block | #569CD6 blue / #C678DD purple |
| `enum` | Keyword | Declare an enumeration | #569CD6 blue / #C678DD purple |
| `exit` | Control keyword | End the script or session | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `filter` | Keyword | Function that processes pipeline input | #569CD6 blue / #C678DD purple |
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Counting loop | #C586C0 mauve / #C678DD purple |
| `foreach` | Control keyword | Iterate a collection | #C586C0 mauve / #C678DD purple |
| `from` | Keyword | Part of a foreach statement | #569CD6 blue / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `hidden` | Modifier / annotation | Hide from completion | #569CD6 blue / #E06C75 red |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Operator | Membership or foreach binding | #D4D4D4 grey / #56B6C2 cyan |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `param` | Keyword | Declare parameters | #569CD6 blue / #C678DD purple |
| `process` | Keyword | Per-item pipeline block | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `static` | Modifier / annotation | Class-level member | #569CD6 blue / #E06C75 red |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `throw` | Control keyword | Throw a terminating error | #C586C0 mauve / #C678DD purple |
| `trap` | Control keyword | Script-level error handler | #C586C0 mauve / #C678DD purple |
| `$true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `until` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |
| `using` | Keyword | Scope modifier for a variable | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Declare a class variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `workflow` | Keyword | Legacy workflow declaration | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `-eq -ne` | Operator | Equality and inequality | #D4D4D4 grey / #56B6C2 cyan |
| `-gt -ge -lt -le` | Operator | Ordering comparisons | #D4D4D4 grey / #56B6C2 cyan |
| `-like -match -contains` | Operator | Pattern and membership tests | #D4D4D4 grey / #56B6C2 cyan |
| `-and -or -not` | Operator | Logical operators | #D4D4D4 grey / #56B6C2 cyan |
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `-replace` | Operator | Regex replacement | #D4D4D4 grey / #56B6C2 cyan |
| `-join / -split` | Operator | Join and split collections | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Pipeline: pass objects onward | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `+= / ++` | Operator | Add and increment | #D4D4D4 grey / #56B6C2 cyan |
| `$()` | Operator | Subexpression | #D4D4D4 grey / #56B6C2 cyan |
| `@()` | Operator | Array subexpression | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Static member access | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int32 | #569CD6 blue / #D19A66 orange |
| `42L` | Int64 | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary, PowerShell 6+ | #569CD6 blue / #D19A66 orange |
| `3.14` | Double | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `1kb / 1mb` | Size multipliers | #569CD6 blue / #D19A66 orange |
| `'text'` | Literal string | #569CD6 blue / #D19A66 orange |
| `"text $var"` | Interpolated string | #569CD6 blue / #D19A66 orange |
| `@" ... "@` | Here-string, interpolated | #569CD6 blue / #D19A66 orange |
| ``n `t ``` | Escapes use a backtick | #569CD6 blue / #D19A66 orange |
| `$true / $false` | Booleans | #569CD6 blue / #D19A66 orange |
| `$null` | No value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `int / long` | 32 and 64-bit integers | #4EC9B0 teal / #E5C07B yellow |
| `double / decimal` | Floating point and exact decimal | #4EC9B0 teal / #E5C07B yellow |
| `bool` | Boolean | #4EC9B0 teal / #E5C07B yellow |
| `array` | Object collection | #4EC9B0 teal / #E5C07B yellow |
| `hashtable` | Key-value map, @{ } | #4EC9B0 teal / #E5C07B yellow |
| `pscustomobject` | Ad-hoc record | #4EC9B0 teal / #E5C07B yellow |
| `datetime` | Date and time | #4EC9B0 teal / #E5C07B yellow |
| `timespan` | Duration | #4EC9B0 teal / #E5C07B yellow |
| `psobject` | Wrapped .NET object | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ConvertFrom-Json` | Built-in function | JSON to object | #DCDCAA yellow / #61AFEF blue |
| `ConvertTo-Json` | Built-in function | Object to JSON | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ForEach-Object` | Built-in function | Run a block per object | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Get-ChildItem` | Built-in function | List files and children | #DCDCAA yellow / #61AFEF blue |
| `Get-Content` | Built-in function | Read a file | #DCDCAA yellow / #61AFEF blue |
| `Get-Help` | Built-in function | Show help for a command | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Join-Path` | Built-in function | Combine path segments | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Measure-Object` | Built-in function | Count, sum, average | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Select-Object` | Built-in function | Pick properties or rows | #DCDCAA yellow / #61AFEF blue |
| `Set-Content` | Built-in function | Write a file | #DCDCAA yellow / #61AFEF blue |
| `Sort-Object` | Built-in function | Sort objects | #DCDCAA yellow / #61AFEF blue |
| `Start-Process` | Built-in function | Launch a program | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Test-Path` | Built-in function | Check a path exists | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Where-Object` | Built-in function | Filter objects | #DCDCAA yellow / #61AFEF blue |
| `Write-Host` | Built-in function | Print directly to the console | #DCDCAA yellow / #61AFEF blue |
| `Write-Output` | Built-in function | Send objects down the pipeline | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.ps1`, `.psm1` modules, `.psd1` manifests |
| Encoding | UTF-8; use `-Encoding utf8` explicitly on Windows PowerShell 5.1 |
| Comment | `#`, `<# #>` blocks |
| Execution policy | Controls whether scripts may run |
| Entry point | Top-level statements in the script |

## Part 7 — What the machine actually runs

PowerShell compiles scripts to an **expression tree** and interprets it; it runs on .NET, so numbers are Int32, Int64, Double or Decimal objects, not machine words. The pipeline passes objects, not text, which is why filtering by property is faster and safer than parsing strings. `decimal` is the exact type for money.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Microsoft.PowerShell.Core` | Get-Command, Get-Help, Import-Module, Invoke-Command |
| `Microsoft.PowerShell.Management` | Get-ChildItem, Get-Content, Set-Location, Remove-Item |
| `Microsoft.PowerShell.Utility` | Write-Output, Select-Object, Sort-Object, ConvertTo-Json |
| `Microsoft.PowerShell.Security` | Get-Credential, ConvertTo-SecureString |
| `PSReadLine` | Line editing and history |
| `Pester` | Test framework |
| `PSReadLine / PSFramework` | Console experience and framework helpers |
| `Az / AzureRM` | Azure resource management |
| `Microsoft.Graph` | Microsoft 365 and Entra management |
| `ActiveDirectory` | On-premises directory management |
| `SqlServer` | SQL Server administration |
| `ThreadJob / PSThreadJob` | Background jobs |

## Reading tip

Variables start with `$`; cmdlet names use Verb-Noun and colour as functions. Comparison operators are words (`-eq`, `-ne`, `-gt`), not symbols — that is the biggest adjustment for Unix users.
