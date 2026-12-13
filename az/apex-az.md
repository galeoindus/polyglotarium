# Apex — A to Z (complete reference)

**एक नज़र में (हिंदी):** Apex में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 30 |
| Operators and punctuation | 9 |
| Number / literal forms | 8 |
| Data types | 11 |
| Built-ins listed | 8 |
| Official reference | https://developer.salesforce.com/docs/atlas.en-us.apexref.meta/apexref/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Apex is Java-like but runs in a multitenant cloud with hard governor limits on CPU time, queries and heap. Bulkifying is not optional.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `catch` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `delete` | Keyword | DML: remove records | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `final` | Modifier / annotation | Cannot be reassigned | #569CD6 blue / #E06C75 red |
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `global` | Modifier / annotation | Visible across namespaces | #569CD6 blue / #E06C75 red |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `inherited sharing` | Modifier / annotation | Follow the caller's sharing mode | #569CD6 blue / #E06C75 red |
| `insert` | Keyword | DML: add records | #569CD6 blue / #C678DD purple |
| `interface` | Keyword | Declare an interface | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `new` | Operator | Create an instance | #D4D4D4 grey / #56B6C2 cyan |
| `null` | Literal / constant | No reference | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `private` | Modifier / annotation | Visible in the class | #569CD6 blue / #E06C75 red |
| `public` | Modifier / annotation | Visible to other classes | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the method | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SOQL` | Keyword | Inline query in square brackets | #569CD6 blue / #C678DD purple |
| `static` | Modifier / annotation | Class-level member | #569CD6 blue / #E06C75 red |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `throw` | Control keyword | Throw an exception | #C586C0 mauve / #C678DD purple |
| `trigger` | Keyword | Declare a database trigger | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `update` | Keyword | DML: change records | #569CD6 blue / #C678DD purple |
| `upsert` | Keyword | DML: insert or update | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `void` | Type / class | No return value | #4EC9B0 teal / #E5C07B yellow |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `with sharing` | Modifier / annotation | Enforce the running user's record access | #569CD6 blue / #E06C75 red |
| `without sharing` | Modifier / annotation | Ignore record-level security, careful | #569CD6 blue / #E06C75 red |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `===` | Operator | Exact equality, type and value | #D4D4D4 grey / #56B6C2 cyan |
| `!= !==` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Lambda arrow | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Safe navigation | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Ternary conditional | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 32-bit | #569CD6 blue / #D19A66 orange |
| `42L` | Long, 64-bit | #569CD6 blue / #D19A66 orange |
| `0.18` | Decimal, exact — use for money | #569CD6 blue / #D19A66 orange |
| `3.14` | Double | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `'text'` | String, single quotes | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |
| `null` | No value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Integer` | 32-bit whole number | #4EC9B0 teal / #E5C07B yellow |
| `Long` | 64-bit whole number | #4EC9B0 teal / #E5C07B yellow |
| `Decimal` | Exact decimal, use for money | #4EC9B0 teal / #E5C07B yellow |
| `Double` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `Id` | 18-character Salesforce record id | #4EC9B0 teal / #E5C07B yellow |
| `List<T>` | Ordered collection | #4EC9B0 teal / #E5C07B yellow |
| `Set<T>` | Unique collection | #4EC9B0 teal / #E5C07B yellow |
| `Map<K,V>` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `SObject` | Any Salesforce record | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Database.query` | Built-in function | Run a SOQL query | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `JSON.serialize` | Built-in function | Object to JSON | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Math.round` | Built-in function | Round a decimal | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `String.isBlank` | Built-in function | True if empty or whitespace | #DCDCAA yellow / #61AFEF blue |
| `String.join` | Built-in function | Join a list into text | #DCDCAA yellow / #61AFEF blue |
| `System.assert` | Built-in function | Fail if a condition is false | #DCDCAA yellow / #61AFEF blue |
| `System.debug` | Built-in function | Write to the debug log | #DCDCAA yellow / #61AFEF blue |
| `System.now` | Built-in function | Current date and time | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.cls`, `.trigger`, `.page` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Test coverage | 75% required to deploy to production |
| Entry point | Trigger events, `@AuraEnabled` methods, REST resources |

## Part 7 — What the machine actually runs

Apex compiles to bytecode and runs on Salesforce's multitenant application server; you never see machine code. Every transaction has governor limits — 100 SOQL queries, 150 DML statements, 10 seconds of CPU — so a loop containing a query fails at scale even though it works in a test with one record. `Decimal` is exact and is the only correct type for money.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `System` | debug, assert, now, today, currentUserId |
| `Database` | insert, update, delete, query, getQueryLocator |
| `Schema` | Describe records, fields and picklists at run time |
| `String` | format, join, split, valueOf, isBlank |
| `Math` | abs, round, mod, pow, min, max |
| `Limits` | Read governor limits at run time |
| `Test` | startTest, stopTest, isRunningTest |
| `Trigger` | new, old, isBefore, isAfter |
| `Messaging` | Send email and post to Chatter |
| `Http / HttpRequest` | Outbound REST and SOAP callouts |
| `JSON` | serialize and deserialize |
| `EncodingUtil` | Base64 and URL encoding |
| `Crypto` | Digests, signatures, encryption |
| `Date / Datetime` | Date arithmetic and formatting |
| `Decimal` | Exact decimal arithmetic |
| `Id` | 15 and 18 character record ids |
| `Type` | Reflection on Apex types |
| `SObject` | Any Salesforce record |
| `Queueable / Batchable` | Asynchronous processing interfaces |
| `Approval` | Submit and approve records |
