# Elixir

**एक नज़र में (हिंदी):** Erlang के VM पर आधुनिक syntax — लाखों concurrent connections, कोई downtime नहीं। WhatsApp और Discord जैसी स्केलिंग।

| | |
|---|---|
| पहला रिलीज़ | 2011 (1.0 in 2014) — José Valim |
| Paradigm | Functional, concurrent (actor model), with the Phoenix framework |
| Typing | Dynamic, strong; gradual type system in progress |
| Memory | BEAM garbage collection per process (tiny, isolated heaps) |
| File extension | `.ex, .exs, .heex` |
| Current version | 1.18–1.19 (2025–26) |
| TIOBE, Dec 2026 | not in top 50 |

## 1. What it is and where it is used

Elixir brings Ruby-like syntax to the Erlang VM (BEAM), inheriting decades of telecom-grade fault tolerance: lightweight processes, supervision trees, hot code upgrades and 'let it crash' philosophy. Phoenix LiveView makes real-time web apps without much JavaScript.

**Used for:** real-time web apps (LiveView), chat and messaging, IoT backends, telephony, high-concurrency APIs, distributed systems.

## 2. Syntax foundations

```elixir
defmodule Billing do
  @gst 0.18

  def total([]), do: {:error, "no orders"}

  def total(orders) do
    sum =
      orders
      |> Enum.reject(&(&1.status == "cancelled"))
      |> Enum.map(& &1.amount)
      |> Enum.sum()

    {:ok, Float.round(sum * (1 + @gst), 2)}
  end
end

orders = [
  %{id: "A1", amount: 1000, status: "paid"},
  %{id: "A2", amount: 500, status: "cancelled"}
]

IO.inspect(Billing.total(orders))
```

`defmodule` groups functions; `def` defines them. Pattern matching in function heads replaces most conditionals. `|>` pipes a value into the next call. `@gst` is a module attribute, fixed at compile time.

## 3. Syntax highlighting — this language's tokens

How Elixir source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Elixir | Colour |
|---|---|---|
| Keyword | `defmodule, def, defp, @gst` | #569CD6 blue / #C678DD purple |
| Control keyword | `case, cond, do, end` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Billing` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `orders` | #9CDCFE light blue / #E06C75 red |
| Operator | `|>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: The pipe `|>` is Elixir's signature token; module attributes (`@gst`) and sigils (`~s`) have their own colours in most themes.

## 4. Strengths

- Massive concurrency with tiny, isolated processes.
- Fault tolerance built in: supervisors restart what fails.
- Phoenix LiveView gives real-time UIs with very little JavaScript.
- Hot code upgrades and long uptime are normal, not exotic.
- Very pleasant, consistent syntax and tooling (mix, hex, ExUnit).

## 5. Weaknesses and traps

- Small ecosystem and hiring pool compared with Python or Node.
- Not the right tool for CPU-heavy numeric work.
- Dynamic typing (typespecs help but are not enforced yet).
- Fewer ready-made libraries for enterprise integration.
- BEAM's model takes time to learn.

## 6. Common mistakes

- Using processes for everything instead of plain functions.
- Ignoring supervision strategies and letting a crash kill the app.
- Blocking a GenServer with long work.
- Mutating state in place of returning new data.
- Skipping `with`/`case` handling for `{:error, _}` tuples.

## 7. Best practices in 2026

- Model failures as `{:ok, value}` / `{:error, reason}` tuples.
- Use `with` for multi-step happy paths with early exits.
- Supervise everything that must survive; keep supervisors shallow.
- Format with `mix format`; lint with Credo; test with ExUnit and property tests.
- Use `Ecto` for database access with changesets as validation.
- Keep contexts (domain modules) separate from web layer.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Build | mix |
| Packages | Hex |
| Web | Phoenix, LiveView |
| Data | Ecto, Postgrex |
| Testing | ExUnit, StreamData |
| Ops | Oban, Telemetry, LiveDashboard |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Elixir idiom: pattern matching, pipes and supervised processes | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you need many simultaneous connections, real-time features, or an always-on service that must not go down.
- **Avoid when:** heavy numerical computing, desktop apps, or projects needing a large library ecosystem.
- **Compared with:** far more concurrent than Rails or Django; friendlier syntax than Erlang; less typed than Scala; uniquely reliable under failure.
