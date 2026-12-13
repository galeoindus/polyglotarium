# Bicep — A to Z (complete reference)

**एक नज़र में (हिंदी):** Bicep में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 15 |
| Operators and punctuation | 11 |
| Number / literal forms | 7 |
| Data types | 7 |
| Built-ins listed | 9 |
| Official reference | https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Bicep compiles to Azure Resource Manager JSON templates. It is declarative: you describe the end state, not the steps.

---

## Part 1 — Keywords, A to Z

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `existing` | Keyword | Reference a resource without creating it | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop to create many resources | #C586C0 mauve / #C678DD purple |
| `func` | Keyword | Define a user-defined function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional resource creation | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Import a shared declarations file | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `module` | Keyword | Reference another Bicep file | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `output` | Keyword | Return a value from the deployment | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `param` | Keyword | Declare a deployment parameter | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `resource` | Keyword | Declare an Azure resource | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `targetScope` | Keyword | Where the deployment applies | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `type` | Keyword | Define a user-defined type | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Declare a local variable | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `=` | Operator | Assignment or equality in a condition | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `??` | Operator | Coalesce, fallback value | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Safe access | #D4D4D4 grey / #56B6C2 cyan |
| `[]` | Operator | Index into an array or object | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Property access | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Object property separator in some contexts | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `0.18` | Number | #569CD6 blue / #D19A66 orange |
| `'text'` | String, single quotes | #569CD6 blue / #D19A66 orange |
| `'''text'''` | Multi-line string | #569CD6 blue / #D19A66 orange |
| `'${var}'` | String interpolation | #569CD6 blue / #D19A66 orange |
| `[]` | Empty array | #569CD6 blue / #D19A66 orange |
| `{}` | Empty object | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `string` | Text with interpolation | #4EC9B0 teal / #E5C07B yellow |
| `int` | Whole number | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `object` | Named properties | #4EC9B0 teal / #E5C07B yellow |
| `array` | Ordered values | #4EC9B0 teal / #E5C07B yellow |
| `null` | No value | #4EC9B0 teal / #E5C07B yellow |
| `resource` | A declared Azure resource | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `concat` | Built-in function | Join strings or arrays | #DCDCAA yellow / #61AFEF blue |
| `contains` | Built-in function | Membership test | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `format` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of items | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `resourceGroup` | Built-in function | Current resource group | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `substring` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `toLower / toUpper` | Built-in function | Change case | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `union` | Built-in function | Merge objects or arrays | #DCDCAA yellow / #61AFEF blue |
| `utcNow` | Built-in function | Current UTC time | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.bicep`, `.bicepparam` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Deploy | `az deployment group create` |
| Compiles to | ARM JSON template |

## Part 7 — What the machine actually runs

Bicep is not compiled to machine code: `bicep build` emits an ARM JSON template, which Azure's deployment engine evaluates as a dependency graph. Numbers are JSON numbers (IEEE-754 doubles), so currency values should stay integers in the smallest unit rather than decimals.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `bicep core` | param, var, resource, module, output, targetScope |
| `sys functions` | concat, format, length, union, contains |
| `string functions` | substring, replace, split, toLower, trim |
| `array functions` | map, filter, reduce, range, take, skip |
| `resource functions` | resourceGroup, subscription, reference, existing |
| `file functions` | loadJsonContent, loadTextContent, loadFileAsBase64 |
| `date functions` | utcNow, dateTimeAdd, dateTimeFromEpoch |
| `deployment functions` | deployment, environment, tenant |
| `Microsoft.Resources` | Deployments, resource groups, tags |
| `Microsoft.KeyVault` | Vaults, secrets, access policies |
| `Microsoft.Storage / Network / Compute / Web` | Common Azure resource types |
