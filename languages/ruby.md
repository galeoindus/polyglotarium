# Ruby

**एक नज़र में (हिंदी):** प्रोग्रामर की खुशी के लिए बनी भाषा — Rails ने स्टार्टअप बनाना आसान कर दिया। पढ़ने में अंग्रेज़ी जैसी।

| | |
|---|---|
| पहला रिलीज़ | 1995 — Yukihiro 'Matz' Matsumoto |
| Paradigm | Object-oriented (everything is an object), functional features |
| Typing | Dynamic, strong, duck-typed |
| Memory | Garbage collected (mark-and-sweep, generational in Ruby 3.x) |
| File extension | `.rb, .erb, Gemfile, Rakefile` |
| Current version | Ruby 3.4–3.5 (2025–26), with YJIT |
| TIOBE, Dec 2026 | 33 (0.36%) |

## 1. What it is and where it is used

Ruby is designed for developer happiness: expressive syntax, blocks and closures everywhere, and a culture of convention over configuration. Ruby on Rails made it the default language of 2005–2015 startups and it remains one of the fastest ways to build a database-backed web app.

**Used for:** web apps (Rails), DevOps tooling (Chef, Vagrant), static site generators (Jekyll), prototypes, internal tools, scripting.

## 2. Syntax foundations

```ruby
GST = 0.18

Order = Struct.new(:id, :amount, :status)

def total(orders)
  raise ArgumentError, "no orders" if orders.empty?

  sum = orders.reject { |o| o.status == "cancelled" }.sum(&:amount)
  (sum * (1 + GST)).round(2)
end

orders = [Order.new("A1", 1000, "paid"), Order.new("A2", 500, "cancelled")]
puts "Total: #{total(orders)}"
```

No braces needed for blocks — `do...end` or `{ }`. Everything is an object, including numbers and nil. Convention: `snake_case` methods, `CamelCase` classes, `?` for predicates, `!` for dangerous versions.

## 3. Syntax highlighting — this language's tokens

How Ruby source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Ruby | Colour |
|---|---|---|
| Keyword | `def, class, module, Struct` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, raise, do` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `&.` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Symbols (`:status`) and string interpolation `#{}` are the tokens that mark idiomatic Ruby; most themes colour symbols distinctly from strings.

## 4. Strengths

- Very high developer happiness and short, readable code.
- Rails gives an enormous head start on CRUD web apps.
- Blocks and metaprogramming make internal DSLs natural.
- Mature testing culture: RSpec, Minitest, Capybara.
- YJIT has made modern Ruby substantially faster.

## 5. Weaknesses and traps

- Slower than Go, Java or Rust for compute-heavy work.
- Declining popularity and a smaller hiring pool than in 2012.
- Metaprogramming can make code impossible to trace.
- Memory use is high per process.
- Fewer new libraries compared with Python or JavaScript.

## 6. Common mistakes

- Using `==` semantics without implementing `eql?`/`hash` for value objects.
- Monkey-patching core classes in application code.
- N+1 queries in Rails from lazy loading.
- Ignoring `frozen_string_literal` and mutating shared strings.
- Overusing callbacks in models until the flow is invisible.

## 7. Best practices in 2026

- Add `# frozen_string_literal: true` to every file.
- Keep controllers thin, models focused, and use service objects for multi-step logic.
- Use RuboCop and `bundle audit` in CI.
- Prefer keyword arguments over boolean flags.
- Test with RSpec and keep request specs for critical paths.
- Pin gems in `Gemfile.lock`; update in small batches.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Package manager | Bundler, RubyGems |
| Framework | Rails, Sinatra, Hanami |
| Testing | RSpec, Minitest |
| Lint / format | RuboCop, StandardRB |
| Server | Puma, Falcon |
| Background jobs | Sidekiq, Solid Queue |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Ruby idiom: blocks, symbols, duck typing and Rails conventions | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you want a working web product fast, a small team with strong conventions, or a pleasant scripting language.
- **Avoid when:** CPU-bound services, high-concurrency backends, or teams needing a large hiring pool.
- **Compared with:** slower but more expressive than PHP; far slower than Go; more magical and less explicit than Python.
