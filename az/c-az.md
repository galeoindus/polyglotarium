# C — A to Z (complete reference)

**एक नज़र में (हिंदी):** C में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 48 |
| Operators and punctuation | 14 |
| Number / literal forms | 14 |
| Data types | 12 |
| Built-ins listed | 69 |
| Official reference | https://en.cppreference.com/w/c/keyword |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Keyword | #569CD6 blue / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

C23 has **44 keywords**. `_Bool`, `_Atomic` and friends are the underscored spellings; `<stdbool.h>` provides nicer names.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `_Alignas` | Modifier / annotation | Set alignment of an object | #569CD6 blue / #E06C75 red |
| `_Alignof` | Operator | Query alignment | #D4D4D4 grey / #56B6C2 cyan |
| `_Atomic` | Modifier / annotation | Atomic type or operation | #569CD6 blue / #E06C75 red |
| `auto` | Modifier / annotation | Storage class, inferred type in C23 | #569CD6 blue / #E06C75 red |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `_Bool` | Type / class | Boolean type | #4EC9B0 teal / #E5C07B yellow |
| `break` | Control keyword | Exit loop or switch | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `char` | Type / class | Smallest addressable integer | #4EC9B0 teal / #E5C07B yellow |
| `_Complex` | Type / class | Complex number type | #4EC9B0 teal / #E5C07B yellow |
| `const` | Modifier / annotation | Value cannot be modified | #569CD6 blue / #E06C75 red |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `default` | Control keyword | Switch fallback | #C586C0 mauve / #C678DD purple |
| `do` | Control keyword | Do-while loop | #C586C0 mauve / #C678DD purple |
| `double` | Type / class | Double-precision float | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Type / class | Named integer constants | #4EC9B0 teal / #E5C07B yellow |
| `EOF` | Literal / constant | End-of-file marker | #569CD6 blue / #D19A66 orange |
| `extern` | Modifier / annotation | Defined elsewhere | #569CD6 blue / #E06C75 red |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false from stdbool.h | #569CD6 blue / #D19A66 orange |
| `float` | Type / class | Single-precision float | #4EC9B0 teal / #E5C07B yellow |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `_Generic` | Operator | Type-generic selection | #D4D4D4 grey / #56B6C2 cyan |
| `goto` | Control keyword | Jump to a label | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `_Imaginary` | Type / class | Imaginary number type | #4EC9B0 teal / #E5C07B yellow |
| `inline` | Modifier / annotation | Hint to inline the function | #569CD6 blue / #E06C75 red |
| `int` | Type / class | Natural integer size | #4EC9B0 teal / #E5C07B yellow |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `long` | Type / class | Wider integer | #4EC9B0 teal / #E5C07B yellow |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `_Noreturn` | Modifier / annotation | Function never returns | #569CD6 blue / #E06C75 red |
| `NULL` | Literal / constant | Null pointer constant | #569CD6 blue / #D19A66 orange |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `register` | Modifier / annotation | Hint for a register, rarely used | #569CD6 blue / #E06C75 red |
| `restrict` | Modifier / annotation | No aliasing through this pointer | #569CD6 blue / #E06C75 red |
| `return` | Control keyword | Leave function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `short` | Type / class | Narrower integer | #4EC9B0 teal / #E5C07B yellow |
| `signed` | Type / class | Signed integer | #4EC9B0 teal / #E5C07B yellow |
| `sizeof` | Operator | Size of a type or object in bytes | #D4D4D4 grey / #56B6C2 cyan |
| `static` | Modifier / annotation | Internal linkage or persistent storage | #569CD6 blue / #E06C75 red |
| `_Static_assert` | Keyword | Compile-time assertion | #569CD6 blue / #C678DD purple |
| `struct` | Type / class | Aggregate of named fields | #4EC9B0 teal / #E5C07B yellow |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `_Thread_local` | Modifier / annotation | Per-thread storage | #569CD6 blue / #E06C75 red |
| `true` | Literal / constant | Boolean true from stdbool.h | #569CD6 blue / #D19A66 orange |
| `typedef` | Keyword | Create a type alias | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `union` | Type / class | Overlapping members in one block | #4EC9B0 teal / #E5C07B yellow |
| `unsigned` | Type / class | Unsigned integer | #4EC9B0 teal / #E5C07B yellow |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `void` | Type / class | No type | #4EC9B0 teal / #E5C07B yellow |
| `volatile` | Modifier / annotation | May change outside the program | #569CD6 blue / #E06C75 red |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic; integer division truncates | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise operators | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Bit shifts | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical operators, short-circuit | #D4D4D4 grey / #56B6C2 cyan |
| `== !=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `& *` | Operator | Address-of and dereference | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Member through a pointer | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Member of a struct | #D4D4D4 grey / #56B6C2 cyan |
| `?:` | Operator | Ternary | #D4D4D4 grey / #56B6C2 cyan |
| `++ --` | Operator | Increment and decrement | #D4D4D4 grey / #56B6C2 cyan |
| `,` | Operator | Sequence operator | #D4D4D4 grey / #56B6C2 cyan |
| `sizeof` | Operator | Size in bytes | #D4D4D4 grey / #56B6C2 cyan |
| `(type)` | Operator | Cast | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, usually 32-bit | #569CD6 blue / #D19A66 orange |
| `42U` | unsigned int | #569CD6 blue / #D19A66 orange |
| `42L` | long | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary, C23 and GCC | #569CD6 blue / #D19A66 orange |
| `0755` | Octal, leading zero | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | double | #569CD6 blue / #D19A66 orange |
| `3.14f` | float | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `'A'` | char constant, an int value | #569CD6 blue / #D19A66 orange |
| `\n \0 \\ \x41` | Escapes, `\0` ends a string | #569CD6 blue / #D19A66 orange |
| `"text"` | Null-terminated char array | #569CD6 blue / #D19A66 orange |
| `NULL` | Null pointer constant | #569CD6 blue / #D19A66 orange |
| `true/false` | From <stdbool.h> | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `char` | One byte, character or small integer | #4EC9B0 teal / #E5C07B yellow |
| `short` | Usually 16-bit | #4EC9B0 teal / #E5C07B yellow |
| `int` | Usually 32-bit | #4EC9B0 teal / #E5C07B yellow |
| `long` | At least 32-bit, often 64 | #4EC9B0 teal / #E5C07B yellow |
| `float` | 32-bit IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `double` | 64-bit IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `void` | No type | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Named aggregate | #4EC9B0 teal / #E5C07B yellow |
| `union` | Overlapping members | #4EC9B0 teal / #E5C07B yellow |
| `enum` | Named integer constants | #4EC9B0 teal / #E5C07B yellow |
| `pointer` | Address plus a type | #4EC9B0 teal / #E5C07B yellow |
| `size_t` | Unsigned size type | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abort` | Built-in function | Terminate abnormally | #DCDCAA yellow / #61AFEF blue |
| `atof` | Built-in function | Text to double | #DCDCAA yellow / #61AFEF blue |
| `atoi` | Built-in function | Text to int | #DCDCAA yellow / #61AFEF blue |
| `atol` | Built-in function | Text to long | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `bsearch` | Built-in function | Binary search a sorted array | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `calloc` | Built-in function | Allocate zeroed memory | #DCDCAA yellow / #61AFEF blue |
| `clock` | Built-in function | Processor time used | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `difftime` | Built-in function | Difference between two times | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `errno` | Built-in function | Last error number | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fabs` | Built-in function | Absolute value of a double | #DCDCAA yellow / #61AFEF blue |
| `fclose` | Built-in function | Close a file | #DCDCAA yellow / #61AFEF blue |
| `fflush` | Built-in function | Flush buffered output | #DCDCAA yellow / #61AFEF blue |
| `fgets` | Built-in function | Read a line from a stream | #DCDCAA yellow / #61AFEF blue |
| `floor / ceil` | Built-in function | Round down and up | #DCDCAA yellow / #61AFEF blue |
| `fmod` | Built-in function | Floating-point remainder | #DCDCAA yellow / #61AFEF blue |
| `fopen` | Built-in function | Open a file | #DCDCAA yellow / #61AFEF blue |
| `fprintf` | Built-in function | Formatted output to a stream | #DCDCAA yellow / #61AFEF blue |
| `fputs` | Built-in function | Write a string to a stream | #DCDCAA yellow / #61AFEF blue |
| `fread` | Built-in function | Read bytes | #DCDCAA yellow / #61AFEF blue |
| `free` | Built-in function | Release memory | #DCDCAA yellow / #61AFEF blue |
| `fseek` | Built-in function | Move the file position | #DCDCAA yellow / #61AFEF blue |
| `ftell` | Built-in function | Current file position | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `getenv` | Built-in function | Read an environment variable | #DCDCAA yellow / #61AFEF blue |
| `getline` | Built-in function | Read a line of any length | #DCDCAA yellow / #61AFEF blue |
| `gmtime` | Built-in function | UTC time from a time_t | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `isalpha` | Built-in function | Is the character alphabetic | #DCDCAA yellow / #61AFEF blue |
| `isdigit` | Built-in function | Is the character a digit | #DCDCAA yellow / #61AFEF blue |
| `isspace` | Built-in function | Is the character whitespace | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `labs` | Built-in function | Absolute value of a long | #DCDCAA yellow / #61AFEF blue |
| `localtime` | Built-in function | Local time from a time_t | #DCDCAA yellow / #61AFEF blue |
| `log / exp` | Built-in function | Natural logarithm and exponential | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `malloc` | Built-in function | Allocate heap memory | #DCDCAA yellow / #61AFEF blue |
| `memcmp` | Built-in function | Compare two byte ranges | #DCDCAA yellow / #61AFEF blue |
| `memcpy` | Built-in function | Copy bytes | #DCDCAA yellow / #61AFEF blue |
| `memmove` | Built-in function | Copy bytes that may overlap | #DCDCAA yellow / #61AFEF blue |
| `memset` | Built-in function | Fill bytes | #DCDCAA yellow / #61AFEF blue |
| `mktime` | Built-in function | Convert a struct tm to time_t | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `perror` | Built-in function | Print the last error | #DCDCAA yellow / #61AFEF blue |
| `pow` | Built-in function | Power | #DCDCAA yellow / #61AFEF blue |
| `printf` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `qsort` | Built-in function | Sort with a comparator | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `rand` | Built-in function | Pseudo-random number | #DCDCAA yellow / #61AFEF blue |
| `realloc` | Built-in function | Resize an allocation | #DCDCAA yellow / #61AFEF blue |
| `remove` | Built-in function | Delete a file | #DCDCAA yellow / #61AFEF blue |
| `rename` | Built-in function | Rename or move a file | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sin / cos / tan` | Built-in function | Trigonometric functions | #DCDCAA yellow / #61AFEF blue |
| `snprintf` | Built-in function | Bounded formatted output | #DCDCAA yellow / #61AFEF blue |
| `sprintf` | Built-in function | Formatted output to a buffer | #DCDCAA yellow / #61AFEF blue |
| `sqrt` | Built-in function | Square root | #DCDCAA yellow / #61AFEF blue |
| `srand` | Built-in function | Seed the random generator | #DCDCAA yellow / #61AFEF blue |
| `sscanf` | Built-in function | Parse formatted input | #DCDCAA yellow / #61AFEF blue |
| `strcat` | Built-in function | Append a string | #DCDCAA yellow / #61AFEF blue |
| `strchr` | Built-in function | First occurrence of a character | #DCDCAA yellow / #61AFEF blue |
| `strcmp` | Built-in function | Compare strings | #DCDCAA yellow / #61AFEF blue |
| `strcpy` | Built-in function | Copy a string, unsafe | #DCDCAA yellow / #61AFEF blue |
| `strdup` | Built-in function | Duplicate a string, POSIX | #DCDCAA yellow / #61AFEF blue |
| `strftime` | Built-in function | Format a time as text | #DCDCAA yellow / #61AFEF blue |
| `strlen` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |
| `strncat` | Built-in function | Append at most n characters | #DCDCAA yellow / #61AFEF blue |
| `strncmp` | Built-in function | Compare up to n characters | #DCDCAA yellow / #61AFEF blue |
| `strncpy` | Built-in function | Copy at most n characters | #DCDCAA yellow / #61AFEF blue |
| `strrchr` | Built-in function | Last occurrence of a character | #DCDCAA yellow / #61AFEF blue |
| `strstr` | Built-in function | Find a substring | #DCDCAA yellow / #61AFEF blue |
| `strtod` | Built-in function | Text to double with error reporting | #DCDCAA yellow / #61AFEF blue |
| `strtok` | Built-in function | Split a string into tokens | #DCDCAA yellow / #61AFEF blue |
| `strtol` | Built-in function | Text to long with base | #DCDCAA yellow / #61AFEF blue |
| `system` | Built-in function | Run a shell command | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tolower` | Built-in function | Lowercase a character | #DCDCAA yellow / #61AFEF blue |
| `toupper` | Built-in function | Uppercase a character | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.c` source, `.h` header |
| Source encoding | Bytes; UTF-8 in practice, no language requirement |
| Comment | `/* */`, and `//` since C99 |
| Compile | `gcc -Wall -Wextra -O2 file.c -o app` |
| Preprocessor | `#include`, `#define`, `#ifdef` run before compilation |
| Entry point | `int main(int argc, char **argv)` |

## Part 7 — What the machine actually runs

C compiles to **machine code** through an assembler and linker, producing an ELF (Linux), Mach-O (macOS) or PE (Windows) file. `int` is two's complement, so `INT_MAX + 1` is undefined behaviour, not a wrapped value. Floats are IEEE-754. Every byte is addressable, `char` is 1 byte, and the size of `int` is only guaranteed to be at least 16 bits — `sizeof` is how you find out.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `stdio.h` | printf, scanf, fopen, fread, fgets, perror |
| `stdlib.h` | malloc, free, atoi, strtol, qsort, exit, rand |
| `string.h` | strlen, strcmp, strcpy, memcpy, memset, strtok |
| `math.h` | sqrt, pow, sin, cos, log, floor, ceil, fmod |
| `time.h` | time, clock, localtime, strftime, difftime |
| `ctype.h` | isalpha, isdigit, isspace, toupper, tolower |
| `errno.h` | errno and error codes |
| `assert.h` | assert for debug-time checks |
| `stdint.h` | int8_t, int32_t, uint64_t and limits |
| `stdbool.h` | bool, true and false |
| `stddef.h` | size_t, ptrdiff_t, NULL, offsetof |
| `limits.h` | INT_MAX, CHAR_BIT, LONG_MIN |
| `float.h` | DBL_EPSILON, FLT_MAX, precision facts |
| `stdarg.h` | va_list for variadic functions |
| `signal.h` | Signal handling |
| `setjmp.h` | Non-local jumps, longjmp |
| `locale.h` | Locale and number formatting |
| `wchar.h` | Wide characters and wide strings |
| `inttypes.h` | Portable printf formats for fixed-width ints |
| `complex.h` | Complex arithmetic |
| `stdatomic.h` | Atomics for lock-free code |
| `threads.h` | Threads, mutexes, condition variables |
| `unistd.h (POSIX)` | read, write, fork, exec, getpid, sleep |
| `sys/socket.h (POSIX)` | Sockets and networking |
| `dirent.h (POSIX)` | Directory traversal |
| `pthread.h (POSIX)` | POSIX threads |

## Reading tip

Preprocessor directives (`#include`, `#define`, `#ifdef`) get the preprocessor colour. Operators such as `->`, `&` and `*` carry meaning — a theme that dims them makes pointer code harder to read.
