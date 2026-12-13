# HCL (Terraform) — A to Z (complete reference)

**एक नज़र में (हिंदी):** HCL (Terraform) में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 22 |
| Operators and punctuation | 12 |
| Number / literal forms | 7 |
| Data types | 7 |
| Built-ins listed | 8 |
| Official reference | https://developer.hashicorp.com/terraform/language |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Literal / constant | #569CD6 blue / #D19A66 orange |

HCL is HashiCorp's declarative configuration language. Terraform compares your description with a state file, shows a plan, then applies it.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `backend` | Keyword | Where state is stored | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `count` | Control keyword | Create n instances | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `data` | Keyword | Read an existing object | #569CD6 blue / #C678DD purple |
| `depends_on` | Keyword | Explicit dependency | #569CD6 blue / #C678DD purple |
| `dynamic` | Control keyword | Generate nested blocks | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for_each` | Control keyword | Create one instance per item | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lifecycle` | Keyword | Control create and destroy behaviour | #569CD6 blue / #C678DD purple |
| `locals` | Keyword | Declare local values | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `module` | Keyword | Use a reusable module | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |
| `nullable` | Modifier / annotation | Whether a variable may be null | #569CD6 blue / #E06C75 red |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `output` | Keyword | Export a value | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `provider` | Keyword | Configure an API provider | #569CD6 blue / #C678DD purple |
| `provisioner` | Keyword | Run a script during creation | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `required_providers` | Keyword | Pin provider versions | #569CD6 blue / #C678DD purple |
| `resource` | Keyword | Declare an infrastructure object | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sensitive` | Modifier / annotation | Hide a value in output | #569CD6 blue / #E06C75 red |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `terraform` | Keyword | Terraform settings block | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `validation` | Keyword | Validate a variable | #569CD6 blue / #C678DD purple |
| `variable` | Keyword | Declare an input variable | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `=` | Operator | Assign a value | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality in a condition | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `? :` | Operator | Conditional expression | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Map key-value separator | #D4D4D4 grey / #56B6C2 cyan |
| `${ }` | Operator | Interpolation inside a string | #D4D4D4 grey / #56B6C2 cyan |
| `[]` | Operator | Tuple | #D4D4D4 grey / #56B6C2 cyan |
| `{}` | Operator | Object | #D4D4D4 grey / #56B6C2 cyan |
| `.*` | Operator | Legacy splat, use [*] | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Number, a double | #569CD6 blue / #D19A66 orange |
| `0.18` | Number | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `"text"` | String, interpolated | #569CD6 blue / #D19A66 orange |
| `<<EOT` | Heredoc string | #569CD6 blue / #D19A66 orange |
| `[]` | Empty list | #569CD6 blue / #D19A66 orange |
| `{}` | Empty map | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `string` | Text, with ${} interpolation | #4EC9B0 teal / #E5C07B yellow |
| `number` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `list / tuple` | Ordered values | #4EC9B0 teal / #E5C07B yellow |
| `map / object` | Named values | #4EC9B0 teal / #E5C07B yellow |
| `set` | Unique unordered values | #4EC9B0 teal / #E5C07B yellow |
| `null` | No value | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `file` | Built-in function | Read a file at plan time | #DCDCAA yellow / #61AFEF blue |
| `format` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `join` | Built-in function | Join a list into text | #DCDCAA yellow / #61AFEF blue |
| `jsonencode` | Built-in function | Value to JSON | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of items | #DCDCAA yellow / #61AFEF blue |
| `lookup` | Built-in function | Read a map key with a default | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `merge` | Built-in function | Merge maps | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `split` | Built-in function | Split text into a list | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.tf`, `.tfvars`, `.hcl` |
| Encoding | UTF-8 |
| Comment | `#`, `//`, `/* */` |
| Commands | terraform init, plan, apply, destroy |
| State | Remote, encrypted, locked backend |

## Part 7 — What the machine actually runs

HCL is evaluated by Terraform, not compiled: it builds a dependency graph of resources, compares it with the state file, and produces a plan. Numbers are IEEE-754 doubles, so money-like values in configuration should be strings or integers in the smallest unit; and because `apply` is destructive when it plans a replace, reading the plan is the safety step.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `meta-arguments` | count, for_each, depends_on, provider, lifecycle |
| `string functions` | format, join, split, replace, trim, lower |
| `collection functions` | concat, merge, flatten, distinct, length, lookup |
| `numeric functions` | max, min, abs, ceil, floor, pow |
| `encoding functions` | jsonencode, jsondecode, yamlencode, base64encode |
| `filesystem functions` | file, fileexists, templatefile, fileset |
| `date functions` | timestamp, formatdate, timeadd |
| `network functions` | cidrsubnet, cidrhost, cidrnetmask |
| `type functions` | tostring, tonumber, tobool, toset, tolist, tomap |
| `hash functions` | md5, sha1, sha256, bcrypt |
| `terraform block` | required_version, required_providers, backend, cloud |
| `state functions` | terraform_remote_state, state data source |
