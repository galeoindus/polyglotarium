# C# — A to Z (complete reference)

**एक नज़र में (हिंदी):** C# में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 90 |
| Operators and punctuation | 13 |
| Number / literal forms | 12 |
| Data types | 15 |
| Built-ins listed | 50 |
| Official reference | https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/keywords/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

C# has around **77 reserved keywords** plus about 30 contextual ones. Contextual keywords are only keywords in specific positions.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abstract` | Modifier / annotation | Cannot be instantiated | #569CD6 blue / #E06C75 red |
| `as` | Operator | Safe cast, null on failure | #D4D4D4 grey / #56B6C2 cyan |
| `async` | Modifier / annotation | Contextual: asynchronous method | #569CD6 blue / #E06C75 red |
| `await` | Control keyword | Contextual: await a task | #C586C0 mauve / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `base` | Keyword | Access the parent class | #569CD6 blue / #C678DD purple |
| `bool` | Type / class | Boolean type | #4EC9B0 teal / #E5C07B yellow |
| `break` | Control keyword | Exit loop | #C586C0 mauve / #C678DD purple |
| `byte` | Type / class | 8-bit unsigned integer | #4EC9B0 teal / #E5C07B yellow |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle exception | #C586C0 mauve / #C678DD purple |
| `char` | Type / class | UTF-16 character | #4EC9B0 teal / #E5C07B yellow |
| `checked` | Operator | Throw on arithmetic overflow | #D4D4D4 grey / #56B6C2 cyan |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `const` | Modifier / annotation | Compile-time constant | #569CD6 blue / #E06C75 red |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `decimal` | Type / class | 128-bit decimal for money | #4EC9B0 teal / #E5C07B yellow |
| `default` | Control keyword | Switch fallback or default value | #C586C0 mauve / #C678DD purple |
| `delegate` | Type / class | Method reference type | #4EC9B0 teal / #E5C07B yellow |
| `do` | Control keyword | Do-while loop | #C586C0 mauve / #C678DD purple |
| `double` | Type / class | 64-bit float | #4EC9B0 teal / #E5C07B yellow |
| `dynamic` | Type / class | Contextual: run-time dispatch | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Type / class | Enumeration | #4EC9B0 teal / #E5C07B yellow |
| `event` | Modifier / annotation | Publisher-subscriber member | #569CD6 blue / #E06C75 red |
| `explicit` | Operator | Explicit conversion operator | #D4D4D4 grey / #56B6C2 cyan |
| `extern` | Modifier / annotation | Defined in another assembly | #569CD6 blue / #E06C75 red |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `file` | Modifier / annotation | Contextual: file-scoped type visibility | #569CD6 blue / #E06C75 red |
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `fixed` | Modifier / annotation | Pin memory for a pointer | #569CD6 blue / #E06C75 red |
| `float` | Type / class | 32-bit float | #4EC9B0 teal / #E5C07B yellow |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `foreach` | Control keyword | Iterate a collection | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `global` | Keyword | Contextual: global namespace alias | #569CD6 blue / #C678DD purple |
| `goto` | Control keyword | Jump to label | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `implicit` | Operator | Implicit conversion operator | #D4D4D4 grey / #56B6C2 cyan |
| `in` | Modifier / annotation | Read-only reference parameter | #569CD6 blue / #E06C75 red |
| `init` | Modifier / annotation | Contextual: setter usable only at construction | #569CD6 blue / #E06C75 red |
| `int` | Type / class | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `interface` | Keyword | Contract of members | #569CD6 blue / #C678DD purple |
| `internal` | Modifier / annotation | Visible within the assembly | #569CD6 blue / #E06C75 red |
| `is` | Operator | Type test with pattern binding | #D4D4D4 grey / #56B6C2 cyan |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lock` | Control keyword | Mutual exclusion on an object | #C586C0 mauve / #C678DD purple |
| `long` | Type / class | 64-bit integer | #4EC9B0 teal / #E5C07B yellow |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Named scope | #569CD6 blue / #C678DD purple |
| `new` | Operator | Create object or hide a member | #D4D4D4 grey / #56B6C2 cyan |
| `null` | Literal / constant | No reference | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `object` | Type / class | Base of all types | #4EC9B0 teal / #E5C07B yellow |
| `operator` | Keyword | Overload an operator | #569CD6 blue / #C678DD purple |
| `out` | Modifier / annotation | Output parameter | #569CD6 blue / #E06C75 red |
| `override` | Modifier / annotation | Replace a virtual member | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `params` | Modifier / annotation | Variable number of arguments | #569CD6 blue / #E06C75 red |
| `partial` | Modifier / annotation | Contextual: split type across files | #569CD6 blue / #E06C75 red |
| `private` | Modifier / annotation | Visible in the type | #569CD6 blue / #E06C75 red |
| `protected` | Modifier / annotation | Visible to subclasses | #569CD6 blue / #E06C75 red |
| `public` | Modifier / annotation | Visible everywhere | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `readonly` | Modifier / annotation | Assignable only in a constructor | #569CD6 blue / #E06C75 red |
| `record` | Keyword | Contextual: data class with value equality | #569CD6 blue / #C678DD purple |
| `ref` | Modifier / annotation | Reference parameter | #569CD6 blue / #E06C75 red |
| `required` | Modifier / annotation | Contextual: must be set on creation | #569CD6 blue / #E06C75 red |
| `return` | Control keyword | Leave method | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sbyte` | Type / class | 8-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `sealed` | Modifier / annotation | Cannot be inherited | #569CD6 blue / #E06C75 red |
| `short` | Type / class | 16-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `sizeof` | Operator | Size of a value type | #D4D4D4 grey / #56B6C2 cyan |
| `stackalloc` | Operator | Allocate on the stack | #D4D4D4 grey / #56B6C2 cyan |
| `static` | Modifier / annotation | Belongs to the type | #569CD6 blue / #E06C75 red |
| `string` | Type / class | Immutable text | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Type / class | Value type | #4EC9B0 teal / #E5C07B yellow |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `this` | Keyword | Current instance | #569CD6 blue / #C678DD purple |
| `throw` | Control keyword | Throw exception | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |
| `typeof` | Operator | Type object of a type | #D4D4D4 grey / #56B6C2 cyan |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `uint` | Type / class | 32-bit unsigned | #4EC9B0 teal / #E5C07B yellow |
| `ulong` | Type / class | 64-bit unsigned | #4EC9B0 teal / #E5C07B yellow |
| `unchecked` | Operator | Ignore overflow | #D4D4D4 grey / #56B6C2 cyan |
| `unsafe` | Modifier / annotation | Allow pointers | #569CD6 blue / #E06C75 red |
| `ushort` | Type / class | 16-bit unsigned | #4EC9B0 teal / #E5C07B yellow |
| `using` | Keyword | Dispose pattern or namespace import | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Contextual: inferred local type | #569CD6 blue / #C678DD purple |
| `virtual` | Modifier / annotation | Overridable member | #569CD6 blue / #E06C75 red |
| `void` | Type / class | No return value | #4EC9B0 teal / #E5C07B yellow |
| `volatile` | Modifier / annotation | May change across threads | #569CD6 blue / #E06C75 red |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Keyword | Contextual: guard in switch or catch | #569CD6 blue / #C678DD purple |
| `while` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `with` | Keyword | Contextual: non-destructive mutation | #569CD6 blue / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Contextual: produce from an iterator | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic; `%` is remainder | #D4D4D4 grey / #56B6C2 cyan |
| `== !=` | Operator | Equality, overloadable | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `?? ??=` | Operator | Null-coalescing and assignment | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Null-conditional access | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Lambda or expression body | #D4D4D4 grey / #56B6C2 cyan |
| `?.Invoke` | Operator | Null-safe delegate call | #D4D4D4 grey / #56B6C2 cyan |
| `is as` | Operator | Type test and safe cast | #D4D4D4 grey / #56B6C2 cyan |
| `nameof` | Operator | Name as a string | #D4D4D4 grey / #56B6C2 cyan |
| `$@""` | Operator | Interpolated verbatim string | #D4D4D4 grey / #56B6C2 cyan |
| `@""` | Operator | Verbatim string, no escapes | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int | #569CD6 blue / #D19A66 orange |
| `42u / 42L / 42UL` | unsigned, long, unsigned long | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Digit separator | #569CD6 blue / #D19A66 orange |
| `3.14` | double | #569CD6 blue / #D19A66 orange |
| `3.14f` | float | #569CD6 blue / #D19A66 orange |
| `3.14m` | decimal, for money | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `'A'` | char | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |
| `null` | No reference | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `byte / sbyte` | 8-bit unsigned and signed | #4EC9B0 teal / #E5C07B yellow |
| `short / ushort` | 16-bit | #4EC9B0 teal / #E5C07B yellow |
| `int / uint` | 32-bit | #4EC9B0 teal / #E5C07B yellow |
| `long / ulong` | 64-bit | #4EC9B0 teal / #E5C07B yellow |
| `float` | 32-bit IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `double` | 64-bit IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `decimal` | 128-bit decimal, exact for money | #4EC9B0 teal / #E5C07B yellow |
| `char` | UTF-16 unit | #4EC9B0 teal / #E5C07B yellow |
| `string` | Immutable text | #4EC9B0 teal / #E5C07B yellow |
| `object` | Root type | #4EC9B0 teal / #E5C07B yellow |
| `record` | Value-equality data type | #4EC9B0 teal / #E5C07B yellow |
| `List<T>` | Growable list | #4EC9B0 teal / #E5C07B yellow |
| `Dictionary<K,V>` | Hash map | #4EC9B0 teal / #E5C07B yellow |
| `Task<T>` | Async result | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ArgumentException` | Built-in function | Wrong argument passed | #DCDCAA yellow / #61AFEF blue |
| `Array` | Built-in function | Fixed-size array helpers | #DCDCAA yellow / #61AFEF blue |
| `Attribute` | Built-in function | Base of all attributes | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Console` | Built-in function | Standard input and output | #DCDCAA yellow / #61AFEF blue |
| `Console.WriteLine` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |
| `Convert` | Built-in function | Conversions between base types | #DCDCAA yellow / #61AFEF blue |
| `Convert.ToInt32` | Built-in function | Convert to int | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DateTime` | Built-in function | Date and time | #DCDCAA yellow / #61AFEF blue |
| `DateTime.UtcNow` | Built-in function | Current UTC time | #DCDCAA yellow / #61AFEF blue |
| `Dictionary<TKey,TValue>` | Built-in function | Hash map | #DCDCAA yellow / #61AFEF blue |
| `Directory` | Built-in function | Create and enumerate directories | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Enumerable` | Built-in function | LINQ extension methods | #DCDCAA yellow / #61AFEF blue |
| `Enumerable.Select` | Built-in function | Project with LINQ | #DCDCAA yellow / #61AFEF blue |
| `Enumerable.Sum` | Built-in function | Total with LINQ | #DCDCAA yellow / #61AFEF blue |
| `Enumerable.Where` | Built-in function | Filter with LINQ | #DCDCAA yellow / #61AFEF blue |
| `Environment` | Built-in function | Platform and environment facts | #DCDCAA yellow / #61AFEF blue |
| `Exception` | Built-in function | Base exception type | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `File` | Built-in function | Read, write and query files | #DCDCAA yellow / #61AFEF blue |
| `File.ReadAllText` | Built-in function | Read a file | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `GC` | Built-in function | Garbage collector control | #DCDCAA yellow / #61AFEF blue |
| `Guid` | Built-in function | Unique identifier | #DCDCAA yellow / #61AFEF blue |
| `Guid.NewGuid` | Built-in function | New unique id | #DCDCAA yellow / #61AFEF blue |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `HashSet<T>` | Built-in function | Unique values | #DCDCAA yellow / #61AFEF blue |
| `HttpClient` | Built-in function | HTTP requests | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IDisposable` | Built-in function | Deterministic cleanup | #DCDCAA yellow / #61AFEF blue |
| `IEnumerable<T>` | Built-in function | Lazily enumerated sequence | #DCDCAA yellow / #61AFEF blue |
| `int.TryParse` | Built-in function | Safe text to number | #DCDCAA yellow / #61AFEF blue |
| `InvalidOperationException` | Built-in function | Object in the wrong state | #DCDCAA yellow / #61AFEF blue |
| `IQueryable<T>` | Built-in function | Queryable sequence, translated by a provider | #DCDCAA yellow / #61AFEF blue |
| `IReadOnlyList<T>` | Built-in function | Read-only indexed sequence | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `JsonSerializer` | Built-in function | JSON serialisation | #DCDCAA yellow / #61AFEF blue |
| `JsonSerializer.Serialize` | Built-in function | Object to JSON | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `List<T>` | Built-in function | Growable list | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Math` | Built-in function | Static maths functions | #DCDCAA yellow / #61AFEF blue |
| `Math.Round` | Built-in function | Round a number | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Path` | Built-in function | Path manipulation | #DCDCAA yellow / #61AFEF blue |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Queue<T>` | Built-in function | First in, first out | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Random` | Built-in function | Pseudo-random numbers | #DCDCAA yellow / #61AFEF blue |
| `Regex` | Built-in function | Regular expressions | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Span<T>` | Built-in function | View over contiguous memory | #DCDCAA yellow / #61AFEF blue |
| `Stack<T>` | Built-in function | Last in, first out | #DCDCAA yellow / #61AFEF blue |
| `String` | Built-in function | Immutable text type | #DCDCAA yellow / #61AFEF blue |
| `string.Format` | Built-in function | Formatted text | #DCDCAA yellow / #61AFEF blue |
| `string.Join` | Built-in function | Join with a separator | #DCDCAA yellow / #61AFEF blue |
| `StringBuilder` | Built-in function | Mutable text builder | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Task` | Built-in function | Asynchronous operation | #DCDCAA yellow / #61AFEF blue |
| `Task.WhenAll` | Built-in function | Await several tasks | #DCDCAA yellow / #61AFEF blue |
| `TimeSpan` | Built-in function | A length of time | #DCDCAA yellow / #61AFEF blue |
| `Type` | Built-in function | Runtime type information | #DCDCAA yellow / #61AFEF blue |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ValueTuple` | Built-in function | Lightweight tuple | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.cs`, `.csx` scripts, `.razor` components |
| Source encoding | UTF-8 |
| Comment | `//`, `/* */`, `///` XML docs |
| Compile | `dotnet build`, `csc` |
| Entry point | `static void Main` or top-level statements |
| Runtime | .NET, Mono, Unity, AOT via NativeAOT |

## Part 7 — What the machine actually runs

C# compiles to **CIL** (Intermediate Language) in an assembly, then the CLR JITs it to machine code; NativeAOT compiles ahead of time. `int` is two's-complement 32-bit and overflow is unchecked by default — wrap arithmetic in `checked { }` to throw instead. `decimal` is a 128-bit base-10 type, which is why it is the right choice for currency while `double` is not.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `System` | Core types: String, Math, Console, DateTime, Guid |
| `System.Collections.Generic` | List, Dictionary, HashSet, Queue, Stack |
| `System.Linq` | Where, Select, GroupBy, OrderBy, Sum |
| `System.Text` | StringBuilder, Encoding |
| `System.Text.Json` | JsonSerializer, JsonDocument, options |
| `System.IO` | File, Directory, Path, Stream, StreamReader |
| `System.Net.Http` | HttpClient and HttpRequestMessage |
| `System.Threading` | Thread, Mutex, SemaphoreSlim |
| `System.Threading.Tasks` | Task, Parallel, CancellationToken |
| `System.Threading.Channels` | Producer and consumer channels |
| `System.Diagnostics` | Stopwatch, Process, Activity, tracing |
| `System.Security.Cryptography` | SHA256, AES, RandomNumberGenerator |
| `System.Globalization` | CultureInfo, NumberFormatInfo, formatting |
| `System.Reflection` | Runtime type and member inspection |
| `System.Runtime` | GC, memory and interop services |
| `System.Buffers` | ArrayPool, MemoryPool, Span helpers |
| `System.Memory` | Span<T>, Memory<T>, ReadOnlySpan |
| `System.Numerics` | BigInteger, Complex, Vector |
| `System.Data` | DataSet, DataTable, IDbConnection |
| `System.Xml` | XmlReader, XmlDocument, XDocument in Linq |
| `System.Net` | IPAddress, Dns, WebClient, sockets |
| `System.Collections.Concurrent` | ConcurrentDictionary, BlockingCollection |
| `System.Linq.Expressions` | Expression trees |
| `System.Timers` | Timer for periodic work |

## Reading tip

Attributes (`[Obsolete]`) get a decorator colour, and interpolated-string holes (`$"{x}"`) are parsed as code inside the string. LINQ query keywords (`from`, `where`, `select`) are contextual.
