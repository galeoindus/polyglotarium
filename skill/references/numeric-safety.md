# Numeric safety

Every one of these bugs survives a normal test suite. They appear in production, in the reconciliation, three weeks later. Run this page against any code that touches money, time, identifiers, counters or measurements.

## 1. Money

**Rule: money is never a binary float.** Store integer minor units (paise, cents) or an exact decimal type. Convert once, at the boundary, and name the conversion.

| Language | Exact type to use | The trap |
|---|---|---|
| Python | `decimal.Decimal`, or `int` paise | `float` is IEEE-754; `round()` on it is banker's rounding |
| Java | `BigDecimal` | `double` loses paise; `BigDecimal.equals` compares scale |
| C# | `decimal` | `double` for currency is the classic bug |
| Go | `int64` paise | No decimal type in the language |
| Rust | `i64` paise, or a decimal crate | `f64` is IEEE-754 |
| JavaScript / TypeScript | `bigint` paise, or a decimal library | Every number is a double; `0.1 + 0.2 != 0.3` |
| PHP | `int` paise, `bcmath`, or `moneyphp` | `float` is a double |
| Ruby | `Integer` paise, `BigDecimal`, or `Rational` | `Float` is a double |
| SQL | `NUMERIC` / `DECIMAL` | `FLOAT` and `REAL` are approximate |
| Kotlin / Swift | `BigDecimal` on JVM; `Decimal` in Swift | `Double` is a double |
| Raku | `Rat`, the default for decimals | `Num` is floating point |
| C | `long long` paise, or fixed-point | `double` is IEEE-754 |
| Solidity | Integer in the smallest unit | No floating point exists at all |

Percentages: compute in the smallest unit and round once, at the end, with a stated rule. Two roundings in a pipeline are a reconciliation ticket.

## 2. Integers

| Behaviour | Languages | What to do |
|---|---|---|
| Wraps silently | C, C++, Go, Java, C#, D, Nim (release), Zig (fast mode), Verilog | Choose a width from the measured range; check before arithmetic on user input |
| Raises or panics | Rust (debug), Zig (safe modes), Swift, Ada with checks, Roc, Crystal | Let it raise in development, handle it in production |
| Never overflows | Python, Ruby, Raku, Elixir, Erlang, Common Lisp, Haskell `Integer`, Unison, Motoko | Watch memory instead of width |
| Fixed 32-bit by default | Java `int`, C# `int`, TypeScript `Int` | Use 64-bit for counters that can grow |

**Counter rule.** Any counter that accumulates — rows processed, retries, bytes — gets a width chosen from an estimate, not from the default. A 32-bit counter at 1,000 events per second overflows in 25 days.

## 3. Identifiers

IDs are strings, not numbers, whenever they can exceed 2^53−1 or carry leading zeros.

- JavaScript, PHP, Ruby, Python: a 19-digit ID through a JSON parser becomes a double and loses digits.
- SQL `BIGINT` is fine; the loss happens in the JSON layer between the database and the browser.
- Fix at the boundary: serialise IDs as strings, everywhere, once.

## 4. Time

- Store UTC. Convert at the edge, with the user's zone, never in the database.
- Store an instant, not a wall-clock string. `2026-12-13 10:00` without a zone is ambiguous twice a year.
- Durations are not dates. Keep them separate types.
- Month arithmetic is not day arithmetic: adding a month to 31 January is a decision, not a fact.
- Test the edges: leap day, DST change, end of month, year boundary, a phone in another timezone.

## 5. Text and encoding

| Language | `length` counts | Correct call for characters |
|---|---|---|
| Go | bytes | `utf8.RuneCountInString` |
| Rust | bytes for `String::len` | `s.chars().count()` for code points, `unicode-segmentation` for graphemes |
| C | bytes | No portable answer; use a library |
| Java | UTF-16 code units | `codePointCount` |
| JavaScript | UTF-16 code units | `[...s].length` or `Intl.Segmenter` |
| Python | code points | correct for most cases |
| Swift | grapheme clusters | correct by default |
| PHP | bytes | `mb_strlen` |
| Ruby | characters | correct by default |

For Devanagari, Tamil, Bengali and other Indic scripts: a single visible character can be several code points (a base plus a matra, a conjunct). If the code slices, truncates, pads or counts, use a grapheme-aware library and test with real strings — `"नमस्ते"`, `"தமிழ்"`, `"বাংলা"`.

## 6. The five-minute gate

Before shipping anything that handles numbers, answer in writing:

1. What is the largest value this can hold, and what happens one past it?
2. Where is the single point that converts money to a display string?
3. What is the time zone of this timestamp, and where is it converted?
4. What happens with zero, empty, negative and null?
5. Which of these did I actually run, with which input?
