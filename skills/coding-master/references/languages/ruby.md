# Ruby

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | OO-first with blocks and lambdas; dynamic and duck-typed; optional static types via RBS + Steep, or Sorbet `sig` blocks |
| Runtime or VM | CRuby: source is parsed (Prism since 3.4) into YARV bytecode and interpreted; YJIT compiles hot bytecode to native code and is on by default since 3.3; JRuby and TruffleRuby are alternative runtimes |
| Current release | Ruby 3.5 is the current stable series (the feature release each December); patch releases (`3.5.1`, ...) follow through the year — check ruby-lang.org for the exact version |
| Package and build tool | RubyGems + Bundler (`Gemfile`, `Gemfile.lock`, `*.gemspec`); `bundle install`, `gem build`, `gem push` |
| Test runner | Minitest (stdlib) or RSpec; `bin/rails test`, `bundle exec rspec`; `simplecov` for coverage |
| Linter | RuboCop with `rubocop-rails` and `rubocop-performance`, or the `standard` gem (RuboCop with opinions baked in) |
| Formatter | `rubocop -a` for the Layout cops, `standardrb --fix`, or `stree write` |
| Debugger | the `debug` gem, a default gem since 3.1: `binding.break`, `rdbg`, attach with `rdbg -A` |
| Profiler | `stackprof` (CPU, flamegraphs), `Vernier` (sampling, thread-aware), `memory_profiler`, `rack-mini-profiler` plus `bullet` in Rails |
| Release cadence | One feature release each December; two stable branches get security fixes; Rails follows with its own minor releases roughly twice a year |
| Where it is used | Rails web applications, Sidekiq background processing, internal tooling, DevOps and provisioning scripts, static site generators (Jekyll), Chef/Homebrew-style CLIs |
| Interop | Fiddle and the C extension API for C, `ffi` for a friendlier binding, `rutie`/`magnus` for Rust, `jruby` for the JVM ecosystem |

## Snapshot

Ruby is dynamically typed and completely object-oriented: every value is an object, every class is open, and method lookup happens at call time. `nil` is an object, `1.upto(3)` is a method call, and `class Foo; end` reopens `Foo` rather than declaring it. A misspelled method is a `NoMethodError` in production, not a compile error — which is why the test suite carries the weight a compiler carries elsewhere.

Everything is late-bound: method resolution walks the singleton class, then the class, then included modules in reverse include order, then the superclass, and finally `method_missing`. `Module#prepend` inserts ahead of the class itself, which is how Rails and many gems wrap behaviour without aliasing method chains. Constant lookup is different again — lexical scope first, then ancestors — and the two rules are the source of most "why is this method not found" puzzles.

Static typing exists only as an add-on: RBS signatures checked by Steep, or Sorbet's `sig` blocks checked by `srb tc`. Either is worth the setup past a few thousand lines, because it is the only way to check a call site without running it. RBS ships with Ruby, so a library can publish signatures in `sig/` without adding a runtime dependency.

Memory is managed by a generational mark-and-sweep-compact GC. The GVL means only one thread executes Ruby bytecode at a time, so `Thread.new` helps with I/O wait and nothing else; CPU parallelism comes from processes (Puma workers, Sidekiq processes, `fork`) or from C extensions that release the GVL. Ractors give real parallelism but are still experimental and restrict what can be shared — treat them as research, not a design choice. Fibers give cooperative concurrency and, with a `Fiber.scheduler`, non-blocking I/O in a single thread; that is the mechanism behind `async` gems.

Code is compiled to bytecode on load and interpreted; YJIT compiles hot paths to native code and has been on by default since 3.3, which narrowed the gap with the JVM enough that "Ruby is slow" is usually a database problem, an N+1, or a missing index rather than a VM problem. Cold start (Bundler + `require` graph) is the real performance tax, and `bootsnap` exists for it.

## Language tour

One file, stdlib only: an immutable value object via `Data.define`, a module namespace with `module_function`, `fetch` instead of `[]` so a missing key raises instead of yielding `nil`, and a `rescue` that names the exception class it can actually handle.

```ruby
#!/usr/bin/env ruby
# frozen_string_literal: true

require "json"

module Inventory
  Error = Class.new(StandardError)

  Item = Data.define(:sku, :on_hand, :reorder_point, :unit_cost_paise) do
    def shortfall
      [reorder_point - on_hand, 0].max
    end

    def value_paise
      shortfall * unit_cost_paise
    end
  end

  module_function

  def load(path)
    JSON.parse(File.read(path, encoding: "UTF-8")).map do |row|
      Item.new(
        sku: row.fetch("sku"),
        on_hand: Integer(row.fetch("on_hand")),
        reorder_point: Integer(row.fetch("reorder_point")),
        unit_cost_paise: Integer(row.fetch("unit_cost_paise"))
      )
    end
  rescue KeyError, ArgumentError, TypeError => e
    raise Error, "bad inventory row: #{e.message}"
  end

  def report(items)
    items
      .select { |item| item.shortfall.positive? }
      .sort_by { |item| [-item.shortfall, item.sku] }
      .map { |item| [item.sku, item.shortfall, item.value_paise] }
  end
end

if $PROGRAM_NAME == __FILE__
  input = ARGV.fetch(0) { abort "usage: reorder.rb <inventory.json> [report.csv]" }
  output = ARGV.fetch(1, "reorder.csv")
  begin
    rows = Inventory.report(Inventory.load(input))
    File.write(output, (["sku,shortfall,value_paise"] + rows.map { |r| r.join(",") }).join("\n") + "\n")
    warn "wrote #{rows.size} rows to #{output}"
  rescue Inventory::Error => e
    warn "failed: #{e.message}"
    exit 2
  end
end
```

Why each line is there:

- `Data.define` (3.2+) gives an immutable value object with `==`, `hash`, `deconstruct` and keyword init, without the `Struct` footguns (`Struct#[]` by index, mutable members). `Struct` is still right when you want mutation.
- `fetch` raises `KeyError` on a missing key; `row["sku"]` would return `nil` and produce an `Item` with a `nil` SKU that fails three layers away.
- The `rescue` is attached to the method body and names three specific classes. `rescue => e` would also be `StandardError`, but naming them documents what can go wrong; `rescue Exception` would swallow `Interrupt` and `NoMemoryError`.
- `$PROGRAM_NAME == __FILE__` is the guard that makes the file testable: `require`-ing it defines the module and runs nothing.

Block semantics in five lines, because they are the language's whole idiom:

```ruby
[1, 2, 3].map { |n| n * 2 }              # => [2, 4, 6]
[1, 2, 3].each_slice(2).to_a             # => [[1, 2], [3]]
%w[a b a].tally                          # => {"a" => 2, "b" => 1}
[1, nil, 2].filter_map { |n| n&.succ }   # => [2, 3]
{ a: 1, b: 2 }.each_with_object([]) { |(k, v), acc| acc << "#{k}=#{v}" }  # => ["a=1", "b=2"]
```

## Project structure

```text
myapp/                          a Rails application (the common case)
├── Gemfile                     direct dependencies, with version constraints
├── Gemfile.lock                resolved graph; committed for applications
├── app/                        autoloaded by Zeitwerk: one constant per file, path mirrors name
│   ├── models/                 ActiveRecord classes, associations, validations
│   ├── controllers/            request parsing and response only
│   ├── views/                  ERB/Slim templates
│   ├── jobs/                   ActiveJob or Sidekiq workers
│   ├── services/               plain objects for multi-step operations (convention, not Rails)
│   └── queries/                query objects once a scope stops fitting on one line
├── config/
│   ├── routes.rb               the URL map
│   ├── database.yml            connection settings per environment
│   ├── application.rb          load order, autoload paths, framework config
│   └── environments/           development.rb, test.rb, production.rb
├── db/
│   ├── migrate/                one timestamped migration per schema change
│   ├── schema.rb               generated; never hand-edited
│   └── seeds.rb                development seed data
├── lib/tasks/*.rake            rake tasks (the .rake extension is what loads them)
├── spec/  (or test/)           models/, requests/, factories/, support/
├── bin/rails, bin/rake         binstubs; run these, not the globally installed gems
└── .rubocop.yml                lint configuration

mygem/                          a library or gem, no Rails
├── mygem.gemspec               metadata plus runtime dependencies
├── lib/mygem.rb                entry point, defines the namespace
├── lib/mygem/version.rb        VERSION constant, read by the gemspec
├── sig/                        RBS signatures checked by Steep
├── spec/ or test/              the suite
├── exe/                        CLI entry point, if any
└── Rakefile                    default task runs the tests
```

Two misplacements cause most of the pain. Domain logic that is not a model, controller, job or view gets stuffed into `app/models` because `app/` is autoloaded and `lib/` is not — put it in `app/services`, or opt `lib` in with `config.autoload_lib(ignore: %w[assets tasks])` on Rails 7.1+.

Second, Zeitwerk maps path to constant exactly: `app/services/user_signup.rb` must define `UserSignup`, and `HTTPSClient` must live in `h_t_t_p_s_client.rb`. A wrongly cased filename is not an error until the constant is first touched, which is usually in a request. `bin/rails zeitwerk:check` validates the whole tree in one command — run it in CI.

## Toolchain

```bash
# create
gem install bundler
bundle init                                       # writes a Gemfile here
bundle gem mygem --test=rspec --linter=rubocop     # gem skeleton
rails new myapp --database=postgresql --skip-test  # Rails, Minitest off
rails new api --api --database=postgresql          # API-only Rails
bundle add rspec-rails --group=development,test
bin/rails generate rspec:install

# dependencies
bundle install
bundle update --conservative rails                # move one gem, not the graph
bundle outdated
bundle lock --add-platform x86_64-linux           # keeps CI and prod in sync
bundle config set --local path vendor/bundle      # keep gems inside the project
bundle exec <cmd>                                 # always, so the lockfile is honoured
BUNDLE_FROZEN=true bundle install                 # CI: fail if Gemfile.lock would change

# build and package
gem build mygem.gemspec
gem push mygem-0.1.0.gem
bundle exec rake build                            # from a `bundle gem` skeleton
bin/rails assets:precompile                       # before a container build

# run
bin/rails server -p 3000
bin/rails console -e production                   # read-only unless you ask for a session
bin/rails runner 'puts User.count'
bin/rails zeitwerk:check                          # every file maps to its constant
ruby -w script.rb                                 # warnings on, no Rails

# test
bundle exec rspec
bundle exec rspec spec/models/user_spec.rb:42
bundle exec rspec --only-failures
bundle exec rspec --seed 1234                     # reproduce an order-dependent failure
bin/rails test test/models/user_test.rb -n /valid/

# lint, format, types
bundle exec rubocop                               # report only
bundle exec rubocop -a                            # safe autocorrect
bundle exec standardrb --fix
bundle exec rbs collection install
bundle exec steep check
bundle exec srb tc                                # Sorbet instead of Steep
bundle exec brakeman -q --no-pager                # Rails security scan
bundle exec bundler-audit check --update          # known CVEs in gems

# debug and profile
RUBY_DEBUG_OPEN=true bin/rails server             # process waits for a debugger
bundle exec rdbg -A                               # attach to the waiting process
bundle exec rdbg script.rb                        # debug a plain script
bundle exec rdbg -c -- bundle exec rspec spec/x_spec.rb   # command mode under a debugger
```

```ruby
# in bin/rails console: profile a block, then read the dump
StackProf.run(mode: :cpu, out: "tmp/sp.dump", raw: true) { slow_method }
# then: stackprof --flamegraph tmp/sp.dump > tmp/flamegraph.html
```

Bundler is the part of the toolchain that bites hardest. `bundle exec` sets `RUBYOPT` to load the exact locked versions, so a command run without it can pick up a different gem version from the system and behave differently. `Gemfile.lock` is committed for applications and not for libraries; a library ships only the `.gemspec` constraints, and CI should resolve fresh to catch a constraint that no longer holds. When the resolution fails with `Bundler could not find compatible versions for gem "x"`, read the two conflicting requirements it prints — the fix is almost always to relax the tighter pin, not to delete the lockfile.

## Idioms that matter

- The last expression is the return value; write `def name = user.name` one-liners where they read better, and use explicit `return` only for early exits.
- `!` marks the mutating variant and the raising variant: `sort!` mutates, `sort` copies; `save` returns false, `save!` raises. Pick by what you intend to handle.
- Use the raising form (`save!`, `update!`, `create!`, `fetch`) unless a `false` return has a real branch — silently ignored failures are the most common Rails bug.
- Symbols for identifiers (hash keys, method names), strings for data. Never build symbols from user input: `to_sym` on a param leaks memory in a long-lived process, and before 2.2 it was a denial-of-service.
- `&.` is for nil that is legitimately expected, not for hiding a nil you should have prevented. If `a&.b&.c` appears, find where `a` should have been guaranteed.
- `||=` memoises, and is wrong for `false` and `nil` results — use `defined?(@x) ? @x : (@x = ...)` or a plain guard.
- Prefer `each_with_object`, `filter_map`, `sum`, `group_by`, `tally`, `each_slice`, `each_cons`, `partition` over hand-written accumulator loops; they allocate less and read faster.
- Keyword arguments for anything past two positional parameters; they are also the only way to add an option without breaking every caller. Since 3.0 a hash is not implicitly converted, so `def f(a, b = {})` and `f(a, x: 1)` behave differently — be explicit.
- `Data.define` (3.2+) or `Struct` with `keyword_init: true` for value objects; a `Hash` with string keys as a record is a bug waiting for a typo. If you define `==`, define `eql?` and `hash` too, or the object breaks as a Hash key.
- Put `# frozen_string_literal: true` at the top of every file: it stops accidental shared mutation and cuts string allocations. Ruby 3.4 warns when a literal is mutated ("chilled string"), so this is now a migration path, not just style.
- `Time.current` / `Time.zone.now` in Rails, never `Time.now`; store UTC, render in the zone.
- `rescue StandardError` and below, never `Exception` — `Exception` catches `SignalException`, `NoMemoryError` and `SystemExit`, so a Ctrl-C becomes a swallowed error.
- `ensure` over a trailing statement for cleanup, and `$stdout.sync = true` in scripts that pipe their output.
- `dup` copies without the singleton class and without frozen state; `clone` keeps both. `freeze` your constants, and remember `freeze` is shallow.

## Blocks, procs and lambdas

The block is the reason Ruby reads the way it does, and the differences between its three callable forms are exam-question material that also causes real bugs.

A block is not an object: it is passed implicitly to a method and invoked with `yield`, or captured explicitly with `&block`. `block_given?` tests for it, and returning an `Enumerator` when it is missing is what makes `each` chainable.

```ruby
def each_row(rows)
  return enum_for(:each_row, rows) unless block_given?

  rows.each { |row| yield row }
end

each_row([[1, 2], [3, 4]]).map(&:sum)   # => [3, 7]
```

`Proc` and `lambda` are both `Proc` objects, and they differ in two ways that matter:

```ruby
l = lambda { |a, b| a + b }
p = proc   { |a, b| a + b }

l.call(1, 2)     # => 3
l.call(1)        # ArgumentError: wrong number of arguments
p.call(1)        # => TypeError at the body: nil can't be coerced into Integer
p.call(1, 2, 3)  # => 3, extra argument dropped

def returns_from_proc
  p = proc { return :from_proc }
  p.call
  :after        # never reached: the proc's return leaves the enclosing method
end

def returns_from_lambda
  l = lambda { return :from_lambda }
  l.call
  :after        # => :after: the lambda's return only leaves the lambda
end
```

Rules that follow: use `lambda` (or the `->(x) { }` literal) for anything stored, passed or called later, because arity checking and `return` both behave the way the reader expects. Use `proc`/`Proc.new` only when you deliberately want block semantics. `break` inside a block passed to a method returns from that method with the block's value; `break` inside a stored proc raises `LocalJumpError`.

`Symbol#to_proc` (`&:name`) and `Method#to_proc` (`method(:save).to_proc`) are the two shorthands worth knowing. `&:name` calls `name` on the element with no arguments; it cannot pass an argument, so `map(&:round)` works and `map { |x| x.round(2) }` needs the block.

## Where Rails fits

Rails is a framework, not the language, and the fastest way to learn Ruby badly is to learn only Rails. Still, most Ruby jobs are Rails jobs, so the mapping is worth stating plainly.

Rails is an MVC framework built on a fixed set of default decisions: convention over configuration for file layout, ActiveRecord for persistence, Action Pack for HTTP, ActiveJob for background work, Action Mailer, Action Cable, Active Storage. Zeitwerk autoloads `app/` by path-to-constant convention, `config/routes.rb` maps URLs to controller actions, and `db/migrate` holds timestamped schema changes applied by `bin/rails db:migrate`.

What the framework gives you and what it costs:

- **Conventions replace wiring.** `app/models/user.rb` defining `User` is loaded with no `require` anywhere. The cost is that a name/path mismatch fails at first touch, in a request, and nothing tells you until then.
- **ActiveRecord makes the easy query trivial and the N+1 invisible.** `User.all.each { |u| u.orders.count }` is one query plus N; the fix is `User.includes(:orders)`, and `strict_loading` turns a lazy load into an exception so the regression cannot come back.
- **Migrations are one-way doors in production.** `change` with reversible helpers is fine until you drop a column the old code still reads; a deploy that must be reversible needs explicit `up`/`down` and a two-phase column removal.
- **The upgrade cadence is real.** Rails 8.x ships minor releases roughly twice a year and security patches outside that; `bin/rails app:update` diffs the framework config into your app, and every diff is a decision you have to read.

Where Rails does not fit: a single-endpoint JSON service (Sinatra or Roda is a page of code), a CLI (a plain gem with `OptionParser` or Thor), a background-only worker with no HTTP surface, or anything that needs to start in 20 ms. Rails 8 also ships `--api`, Solid Queue, Solid Cache, Kamal and Propshaft, so the "we need a separate framework for that" list is shorter than it was — but a Rails app is still a monolith by default, and the exit cost is real.

## Common tasks, with code

Read a JSON file defensively, and write one atomically:

```ruby
require "json"
require "tempfile"

def load_json(path)
  JSON.parse(File.read(path, encoding: "UTF-8"))
rescue Errno::ENOENT => e
  raise ArgumentError, "missing config: #{path}" if e.message.include?(path)
  raise
end

def write_json(path, payload)
  dir = File.dirname(File.expand_path(path))
  tmp = Tempfile.new(["payload", ".json"], dir)
  begin
    tmp.write(JSON.pretty_generate(payload))
    tmp.flush
    tmp.fsync
    File.rename(tmp.path, path)     # atomic within one filesystem
  ensure
    tmp.close
    tmp.unlink                      # no-op after a successful rename on POSIX
  end
end
```

A class with a block-taking API and a working `Enumerator`, which is the shape most Ruby library code takes:

```ruby
class CsvReader
  include Enumerable

  def initialize(path)
    @path = path
  end

  def each
    return enum_for(:each) unless block_given?

    File.foreach(@path, chomp: true).with_index do |line, index|
      next if index.zero? || line.empty?

      yield line.split(",").map(&:strip)
    end
  end
end

CsvReader.new("report.csv").select { |row| row[1].to_i > 0 }.first(3)
```

A Minitest file, and the same test in RSpec, because both are in use:

```ruby
# test/inventory_test.rb
require "minitest/autorun"
require_relative "../lib/inventory"

class InventoryTest < Minitest::Test
  def test_shortfall_is_zero_when_stock_exceeds_point
    item = Inventory::Item.new(sku: "A-1", on_hand: 10, reorder_point: 4, unit_cost_paise: 250)
    assert_equal 0, item.shortfall
  end

  def test_report_omits_items_with_no_shortfall
    rows = Inventory.report([Inventory::Item.new(sku: "A-1", on_hand: 10, reorder_point: 4, unit_cost_paise: 250)])
    assert_empty rows
  end
end
```

```ruby
# spec/inventory_spec.rb
RSpec.describe Inventory do
  subject(:item) { Inventory::Item.new(sku: "A-1", on_hand: 2, reorder_point: 10, unit_cost_paise: 15_000) }

  it "computes the shortfall and its value" do
    expect(item.shortfall).to eq(8)
    expect(item.value_paise).to eq(120_000)
  end

  it "treats stock above the reorder point as no shortfall" do
    expect(described_class.report([item.with(on_hand: 99)])).to be_empty
  end
end
```

`item.with(on_hand: 99)` is `Data#with` (3.2+), the immutable copy — it is the reason `Data.define` beats a hand-written value object for test setup.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `NoMethodError` on `nil` | A chain where one link returned nil: `find_by` miss, absent param key, unloaded association | Guard or `raise` where the nil is produced; `&.` only for genuinely optional values |
| N+1 queries | Index page is slow, the log shows one query per row, fine in dev with 3 rows | `includes(:assoc)` on the scope, `pluck` for single columns, `find_each` for batches; `bullet` in dev, `strict_loading` to stop regressions |
| Mass assignment | `ForbiddenAttributesError`, or a field set from a crafted request body | `params.require(:user).permit(:name, :email)`; never `permit!`; prefer a form object |
| `find` where `find_by` was meant | `ActiveRecord::RecordNotFound` as a 500 instead of a 404, or nil where a crash was correct | `find_by` plus an explicit nil branch, `find_by!` when absence is a bug |
| Callback chains | `after_save` sends mail, syncs a CRM and busts a cache; saving from console has side effects | Move side effects into an explicit service or job call from the controller |
| Frozen or chilled string mutation | `FrozenError: can't modify frozen String`, or a 3.4 warning about a literal | `+str`, `dup`, `String.new`, or interpolation instead of `<<` |
| Timezone drift | Times off by the offset, "yesterday" reports that disagree | `Time.zone.now`, `config.time_zone`, `config.active_record.default_timezone = :utc`, `Time.zone.parse` at the boundary |
| Unscoped `update_all`/`delete_all` | A rake task changes every row; no callbacks, no audit trail | Always scope, wrap in a transaction, print `count` before writing |
| Broad or empty `rescue` | A bug becomes a silent nil; a 500 becomes a wrong 200 | Rescue named `StandardError` subclasses, log with context, re-raise |
| Class-level mutable state | Tests bleed into each other; values persist across requests in a forked server | Instance state, a `Concurrent::Map` with an explicit reset, or request-scoped objects |
| `return` inside a proc | `LocalJumpError: unexpected return` | `return` only in lambdas; `next` to exit a block early |

## Debugging

The `debug` gem is a default gem since 3.1, so there is no install step. Drop `binding.break` (or `debugger`) into the code and run the test — execution stops there with the frame's locals available. For a running server, start it with `RUBY_DEBUG_OPEN=true bin/rails server` and attach from another terminal with `bundle exec rdbg -A`; IDE integrations drive the same protocol. `binding.irb` gives a plain IRB console at that line, which is enough for data questions.

```text
n            next line, stepping over calls
s            step into
c            continue
b 42         break at line 42 of the current file
b User#save  break on a method
p expr       print with inspect;  pp for nested structures
bt           backtrace of the current frame
catch ActiveRecord::RecordNotFound   stop when it is raised
th           list threads;  finish to run out the current frame
```

A Ruby stack trace is innermost-frame-first. Skip the frames under `gems/` and `ruby/3.x.0/`; the first frame under `app/` or `lib/` is your code and is where to read. Exception causes are chained — `e.cause` and `e.full_message` print the whole chain, which matters when a `rescue` wrapped the original error.

Techniques, in the order they pay off:

```ruby
binding.irb                                     # console at that exact line
ActiveRecord::Base.logger = Logger.new($stdout) # every query, in console
ActiveRecord.verbose_query_logs = true          # adds the app file:line that issued it
value.tap { |v| puts v.inspect }                # inspect mid-chain without breaking it
obj.methods - Object.instance_methods           # what this object actually responds to
caller                                          # who called me
require "objspace"; ObjectSpace.each_object(String).count   # allocation count
GC.stat[:major_gc_count]                        # is GC the problem?
```

Three tells that identify the usual culprit:

1. `NoMethodError ... for nil` with a long `&.`-free chain means something upstream returned nil — almost always `find_by`, a params key that was not there, or an association that was never eager-loaded.
2. A request is slow but every individual query is fast: count the queries for one request in the log. If the count grows with the number of rows, it is N+1, not the database, and no index will help.
3. `NameError: uninitialized constant X` at boot or first touch is a Zeitwerk mapping problem — filename and constant disagree, or the directory is not on an autoload path. It is never fixed by adding a `require`.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `NoMethodError: undefined method 'x' for nil` (3.4 prints `for an instance of Foo` for real objects) | The receiver is nil | Find where nil came from; `find_by` plus a guard, or `raise` at the boundary |
| `NameError: uninitialized constant Foo` | Not loaded, or filename and constant disagree | Check the path against the constant, then autoload paths; `bin/rails zeitwerk:check` |
| `ActiveRecord::PendingMigrationError` | The schema is behind the code | `bin/rails db:migrate` locally; `db:prepare` on deploy |
| `ActiveRecord::RecordNotFound: Couldn't find User with 'id'=42` | `find` on a missing id | `find_by` plus a 404, or `rescue_from` in the controller |
| `ActionController::ParameterMissing: param is missing or the value is empty: user` | The body has no root key | Send `{"user": {...}}`, or `params.permit` directly for a flat payload |
| `FrozenError: can't modify frozen String` | Mutating a literal or a frozen constant | `+str`, `dup`, `String.new`, or non-mutating methods |
| `LoadError: cannot load such file -- foo` | Gem absent, or the require name differs from the gem name | `bundle add foo`, then check the gem's README for what to require |
| `Bundler could not find compatible versions for gem "x"` | Constraint conflict across the graph | `bundle update x` alone, or relax the tightest pin; read both sides of the conflict it prints |
| `ActiveRecord::ConnectionTimeoutError` | The pool is exhausted: threads exceed `pool:` | Raise `pool` in `database.yml` and stop leaking connections in threads |
| `PG::ConnectionBad` or `Mysql2::Error: Too many connections` | Clients exceed the server's `max_connections` | Compute `pool x Puma workers x threads` against the server limit |
| `SyntaxError: unexpected end-of-input, expecting 'end'` | Unbalanced `do`/`if`/`def`, usually from a merge | `ruby -c file.rb` on the file the trace names |
| `JSON::ParserError: unexpected token at ...` | An HTML error page or an empty body where JSON was expected | Log the raw body and the upstream status before parsing |

## Performance

Cost concentrates in database round trips (N+1, missing indexes, unbounded selects), then in view and serializer allocation, then in GC pressure from short-lived objects, then in outbound HTTP without timeouts. Ruby-level instruction count is last; YJIT already handles most of that.

Measure first, in this order: query count and time per request (`ActiveSupport::Notifications.subscribe("sql.active_record")`, or `rack-mini-profiler`), then `bullet` for N+1, then `stackprof` for CPU, then `ObjectSpace`/`memory_profiler` for allocation. Never tune from intuition — `--yjit-stats` and `GC.stat` exist so you do not have to guess.

Wins in order:

1. Kill N+1 and add the missing indexes. `includes`, `preload`, `eager_load`, `pluck`, `find_each` — this is almost always the whole answer.
2. Select fewer columns and rows: `select(:id, :name)` and pagination instead of `.all`, which loads the table into memory and then serialises it.
3. Cache the expensive stable thing (`Rails.cache.fetch` with an explicit key and expiry) rather than optimising the code that computes it.
4. Move work out of the request: `perform_later` for mail, exports, webhooks; the user does not need to wait for them.
5. Reduce allocations in hot paths: `# frozen_string_literal: true`, avoid building intermediate arrays in loops, prefer `each_with_object` over repeated `<<`.
6. Fix the process model before the code: Puma `workers` (processes, real parallelism) and `threads` (I/O concurrency), `MALLOC_ARENA_MAX=2` or jemalloc in containers, `preload_app!` in Puma.

The optimisation that is a waste of time: micro-benchmarking string concatenation or rewriting `map { }.compact` as `filter_map` in a method that runs once per request. Equally wasteful is adding a cache in front of a query that is already indexed and fast — it adds an invalidation bug and saves nothing.

## Security

- **SQL built by interpolation.** `where("name = '#{params[:name]}'")` is injectable; `where(name: params[:name])` and `where("name = ?", params[:name])` are parameterised. `order(params[:sort])` and `pluck(params[:col])` are injection too — allow-list the column names.
- **`send`, `public_send`, `constantize` and `eval` on user input.** `send(params[:action])` calls any public method; `params[:model].constantize` instantiates arbitrary classes. Fix: a whitelist, `public_send` with a validated name, and no `eval` outside a DSL you control.
- **Mass assignment.** `permit!` and `params.to_h` pass every submitted field into `create`. Fix: an explicit `permit` list, or a form object that names its inputs.
- **Unsafe deserialisation.** `Marshal.load` on untrusted bytes and `YAML.load` (before Psych 4; `YAML.unsafe_load` after) are remote code execution. Fix: `JSON.parse`, `YAML.safe_load(permitted_classes: [Date, Time])`.
- **XSS in views.** `<%= raw user.bio %>`, `html_safe` on interpolated data, and `sanitize` with an over-broad allow-list. ERB escapes by default; every call that opts out is a review item.
- **Command injection.** `system("convert #{path}")`, backticks, and `%x[]` all go through a shell. Fix: `system("convert", path)` or `Open3.capture3("convert", path)` — array form, never a string.
- **Path traversal and unsafe uploads.** `send_file(params[:path])`, `File.read(File.join(dir, name))` with `../`, and storing uploads under a user-controlled name. Fix: `basename`, expand and verify the prefix, generate your own filename, and serve through a controller that authorises.

## Testing and CI

RSpec or Minitest is a team decision; the rules that matter are the same. Test behaviour through public interfaces, keep one factory per model with the minimum attributes required, and never let a test depend on another test's side effects — `--seed` and `--order random` exist because order dependence is the default failure mode.

```bash
# local loop
bundle exec rspec --format progress
bundle exec rspec spec/models/user_spec.rb:42      # one example
bundle exec rspec --only-failures                  # after a full run
bundle exec rspec --seed 1234                      # reproduce an order-dependent failure
bin/rails test                                     # Minitest

# CI
bundle exec rubocop --format simple
bundle exec brakeman -q --no-pager
bundle exec bundler-audit check --update
bin/rails zeitwerk:check
bin/rails db:test:prepare test
```

Two habits that pay: a `spec/support` helper that fails the suite on an unexpected query count (`ActiveSupport::Notifications` around the block), and `strict_loading` enabled per-association in development so an N+1 fails loudly instead of being discovered in production. `bin/rails test` runs in the test environment with `RAILS_ENV=test`; a `rails runner` in CI without it will happily touch the development database.

## Review checklist

1. No `rescue` without a class, no `rescue Exception`, no empty `rescue` body; failures re-raise or are logged with context.
2. `params.require(...).permit(...)` with an explicit field list; no `permit!`, no `send`/`constantize` on a param.
3. No query built by string interpolation, and every column used in a `where` is indexed.
4. Associations used in a loop are eager-loaded (`includes`/`preload`), and the query count is asserted in a test.
5. Times use `Time.current`/`Time.zone`; money is integer minor units or `BigDecimal`.
6. No `raw`/`html_safe` on data that came from a request; all SQL is parameterised.
7. `rubocop`, `brakeman` and `bundler-audit` are clean, and the lockfile change is intentional and reviewed.
8. Tests cover the authorisation boundary and one failure branch, not only the happy path.
9. No `binding.break`, `binding.irb`, `puts` or `byebug` left in the diff.
10. Any new gem is justified, pinned loosely enough to patch, and appears in the lockfile.
11. `# frozen_string_literal: true` present in new files; no literal is mutated.
12. Custom value objects define `==`/`eql?`/`hash` together, or use `Data.define`.

## Primary sources and version checks

- [Ruby documentation (official API docs)](https://docs.ruby-lang.org/en/)
- [Ruby release announcements and NEWS](https://www.ruby-lang.org/en/news/)
- [Ruby downloads and current stable version](https://www.ruby-lang.org/en/downloads/)
- [RubyGems guides](https://guides.rubygems.org/)
- [Ruby documentation index (core, stdlib, syntax)](https://www.ruby-lang.org/en/documentation/)
- [Installing Ruby (official)](https://www.ruby-lang.org/en/documentation/installation/)
- [Bundler](https://bundler.io/)
