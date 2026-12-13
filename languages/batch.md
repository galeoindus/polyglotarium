# Batch

**एक नज़र में (हिंदी):** Windows का पुराना कमांड स्क्रिप्ट — .bat फ़ाइलें आज भी इंस्टॉलर और startup scripts में चलती हैं।

| | |
|---|---|
| पहला रिलीज़ | 1981 (MS-DOS) — Microsoft (from CP/M and DOS lineage) |
| Paradigm | Imperative command interpreter script |
| Typing | None; everything is a string |
| File extension | `.bat, .cmd` |

## 1. What it is

Batch files run cmd.exe commands in sequence: copy files, set variables, loop over directories, call programs. The syntax is awkward and quoting is treacherous, but every Windows machine can run one without installing anything.

**Used for:** installers and setup scripts, scheduled tasks, simple file operations, legacy automation on Windows servers.

## 2. Syntax at a glance

```batch
@echo off
setlocal
set GST=0.18
set TOTAL=1500
echo Total: %TOTAL%
endlocal
```

`@echo off` hides command echo. `%VAR%` expands variables at parse time; `setlocal enabledelayedexpansion` plus `!VAR!` is needed inside loops.

## 3. Token colours

| Token | Example in Batch | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `if, for, goto` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `REM note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `call` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `setlocal` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `%TOTAL%` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Available on every Windows machine with no dependencies.

**Weak at:** Painful quoting, no data structures, poor error handling; PowerShell is strictly better.

## 5. Use it when

- **Use it when:** you need a zero-dependency Windows script or must support old systems.
- **Avoid when:** anything beyond a few lines; use PowerShell or Python.

## 6. Ecosystem

Tools: cmd.exe, PowerShell (replacement), NSSM for services.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
