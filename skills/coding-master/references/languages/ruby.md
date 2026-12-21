# Ruby

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | OO-first with blocks and lambdas; dynamic and duck-typed; optional static types via RBS + Steep, or Sorbet `sig` |
| Runtime or VM | CRuby 3.x: source compiles to YARV bytecode, YJIT JIT on by default since 3.3; JRuby and TruffleRuby as alternatives |
| Package and build tool | RubyGems + Bundler (`Gemfile`, `Gemfile.lock`, `*.gemspec`); `bundle install`, `gem build`, `gem push` |
| Test runner | Minitest (stdlib) or RSpec; `bin/rails test`, `bundle exec rspec` |
| Linter | RuboCop, with rubocop-rails and rubocop-performance |
| Formatter | `rubocop -a` (Layout cops), `standardrb --fix`, or `stree write` |
| Debugger | `debug` gem, a default gem since 3.1: `binding.break`, `rdbg`, attach with `rdbg -A` |
| Profiler | `stackprof` (CPU, flamegraphs), `Vernier`, `rack-mini-profiler` plus `bullet` in Rails |

## Snapshot

Ruby is dynamically typed and completely object-oriented: every value is an object, every class is open, and method lookup happens at call time, so a misspelled method is a `NoMethodError` in production rather than a compile error.
Static typing exists only as an add-on - RBS signatures checked by Steep, or Sorbet's `sig` blocks - and either is worth the setup past a few thousand lines, because it is the only way to check a call site without running it.
Memory is managed by a generational mark-and-sweep GC; the GVL means only one thread executes Ruby bytecode at a time, so CPU parallelism comes from processes (Puma workers, Sidekiq processes) or from C extensions that release the GVL, not from `Thread.new`.
Fibers give cooperative concurrency and, with a `Fiber.scheduler`, non-blocking I/O in a single thread; Ractors give real parallelism but are still experimental and restrict what can be shared.
Code is compiled to bytecode on load and interpreted; YJIT compiles hot bytecode to native code and has been on by default since 3.3, which narrowed the gap with the JVM enough that "Ruby is slow" is usually a database problem, not a VM problem.
Today Ruby means Rails for web applications, Sidekiq for background work, and a long tail of CLI and DevOps tooling; it is rarely chosen for new numerical or systems work.

## Project structure

```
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

Two misplacements cause most of the pain. Domain logic that is not a model, controller, job or view gets stuffed into `app/models` because `app/` is autoloaded and `lib/` is not - put it in `app/services`, or opt `lib` in with `config.autoload_lib(ignore: %w[assets tasks])` on Rails 7.1+.
Second, Zeitwerk maps path to constant exactly: `app/services/user_signup.rb` must define `UserSignup`, and `HTTPSClient` must live in `h_t_t_p_s_client.rb`. A wrongly cased filename is not an error until the constant is first touched, which is usually in a request.

## Toolchain

```bash
# create
gem install bundler
bundle init                                       # writes a Gemfile here
bundle gem mygem --test=rspec --linter=rubocop     # gem skeleton
rails new myapp --database=postgresql --skip-test  # Rails, Minitest off
bundle add rspec-rails --group=development,test
bin/rails generate rspec:install

# dependencies
bundle install
bundle update --conservative rails                # move one gem, not the graph
bundle outdated
bundle lock --add-platform x86_64-linux           # keeps CI and prod in sync
bundle exec <cmd>                                 # always, so the lockfile is honoured

# build and package
gem build mygem.gemspec
gem push mygem-0.1.0.gem
bundle exec rake build                            # from a `bundle gem` skeleton
bin/rails assets:precompile                       # before a container build

# run
bin/rails server -p 3000
bin/rails console -e production                   # read-only unless you ask for a session
bin/rails db:prepare                              # create, migrate, seed if empty
bin/rails runner 'puts User.count'
ruby -w script.rb                                 # warnings on, no Rails
ruby -c app/models/user.rb                        # syntax check only

# test
bundle exec rspec
bundle exec rspec spec/models/user_spec.rb:42
bundle exec rspec --only-failures
bundle exec rspec --seed 1234                     # reproduce an order-dependent failure
bin/rails test test/models/user_test.rb -n /valid/

# lint, format, types
bundle exec rubocop                               # report only
bundle exec rubocop -a                            # safe autocorrect
bundle exec rubocop -A --only Layout              # unsafe autocorrect, scoped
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
RUBYOPT="--yjit-stats" bin/rails runner 'nil'     # YJIT counters
```

```ruby
# in bin/rails console: profile a block, then read the dump
StackProf.run(mode: :cpu, out: "tmp/sp.dump", raw: true) { slow_method }
# then: stackprof --flamegraph tmp/sp.dump > tmp/flamegraph.html
```

## Idioms that matter

- The last expression is the return value; write `def name = user.name` style one-liners where they read better, and use explicit `return` only for early exits.
- `!` marks the mutating variant and the raising variant: `sort!` mutates, `sort` copies; `save` returns false, `save!` raises. Pick by what you intend to handle.
- Use the raising form (`save!`, `update!`, `create!`) unless a `false` return has a real branch - silently ignored failures are the most common Rails bug.
- Symbols for identifiers (hash keys, method names), strings for data. Never build symbols from user input (`to_sym` on a param is a slow memory leak, and pre-3.0 a DoS).
- `&.` is for nil that is legitimately expected, not for hiding a nil you should have prevented. If `a&.b&.c` appears, find where `a` should have been guaranteed.
- `||=` memoises, and is wrong for `false` and `nil` results - use `defined?(@x) ? @x : (@x = ...)` or a plain guard.
- Prefer `each_with_object`, `filter_map`, `sum`, `group_by`, `tally`, `each_slice` over hand-written accumulator loops; they allocate less and read faster.
- Keyword arguments for anything past two positional parameters; they are also the only way to add an option without breaking every caller.
- `Data.define` (3.2+) or `Struct` with `keyword_init: true` for value objects; a `Hash` with string keys as a record is a bug waiting for a typo.
- Put `# frozen_string_literal: true` at the top of every file: it stops accidental shared mutation and cuts string allocations. Ruby 3.4 warns when a literal is mutated ("chilled string"), so this is now a migration path, not just style.
- `Time.current`/`Time.zone.now`, never `Time.now`; store UTC, render in the zone.
- `rescue StandardError` and below, never `Exception` - `Exception` catches `SignalException`, `NoMemoryError` and `SystemExit`, so a `Ctrl-C` becomes a swallowed error.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `NoMethodError` on `nil` | A chain where one link returned nil: `find_by` miss, absent param key, unloaded association | Guard or `raise` where the nil is produced; `&.` only for genuinely optional values |
| N+1 queries | Index page is slow, log shows one query per row, fine in dev with 3 rows | `includes(:assoc)` on the scope, `pluck` for single columns, `find_each` for batches; `bullet` in dev, `strict_loading` to stop regressions |
| Mass assignment | `ForbiddenAttributesError`, or a field set from a crafted request body | `params.require(:user).permit(:name, :email)`; never `permit!`; prefer a form object |
| `find` where `find_by` was meant | `ActiveRecord::RecordNotFound` as a 500 instead of a 404, or nil where a crash was correct | `find_by` plus an explicit nil branch, `find_by!` when absence is a bug |
| Callback chains | `after_save` sends mail, syncs a CRM and busts a cache; saving from console has side effects | Move side effects into an explicit service or job call from the controller |
| Frozen or chilled string mutation | `FrozenError: can't modify frozen String`, or a 3.4 warning about a literal | `+str`, `dup`, `String.new`, or build with interpolation instead of `<<` |
| Timezone drift | Times off by the offset, "yesterday" reports that disagree | `Time.zone.now`, `config.time_zone`, `config.active_record.default_timezone = :utc`, `Time.zone.parse` at the boundary |
| Float money | Cents lost in rounding, totals that do not reconcile | Integer paise/cents or `BigDecimal`, round once at the boundary |
| Unscoped `update_all`/`delete_all` | A rake task changes every row; no callbacks, no audit trail | Always scope, wrap in a transaction, print `count` before writing |
| Broad or empty `rescue` | A bug becomes a silent nil; a 500 becomes a wrong 200 | Rescue named `StandardError` subclasses, log with context, re-raise |
| Missing foreign-key index | Slow joins and slow `dependent: :destroy` cascades | `add_reference :orders, :user, foreign_key: true, index: true` |
| Non-reversible migration | `db:rollback` fails on staging and blocks the release | `change` with reversible helpers, or explicit `up`/`down` with a real reverse |
| `method_missing` without `respond_to_missing?` | `respond_to?` lies; duck-typing checks and `&.` misbehave | Implement both, or prefer `define_method` |
| Class-level mutable state | Tests bleed into each other; values persist across requests in a forked server | Instance state, a `Concurrent::Map` with an explicit reset, or request-scoped objects |
| `return` inside a proc | `LocalJumpError: unexpected return` | `return` only in lambdas; `next` to exit a block early |
| `puts` debugging left in | Noisy logs, PII in production logs, log volume cost | `Rails.logger.debug` with `config.filter_parameters` covering the fields |

## Debugging

The `debug` gem is a default gem since 3.1, so there is no install step. Drop `binding.break` (or `debugger`) into the code and run the test - execution stops there with the frame's locals available. For a running server, start it with `RUBY_DEBUG_OPEN=true bin/rails server` and attach from another terminal with `bundle exec rdbg -A`; IDE integrations drive the same protocol. `binding.irb` gives a plain IRB console at that line, which is enough for data questions.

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

A Ruby stack trace is innermost-frame-first. Skip the frames under `gems/` and `ruby/3.x.0/`; the first frame under `app/` or `lib/` is your code and is where to read. Exception causes are chained - `e.cause` and `e.full_message` print the whole chain, which matters when a `rescue` wrapped the original error.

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

1. `NoMethodError ... for nil` with a long `&.`-free chain means something upstream returned nil - almost always `find_by`, a params key that was not there, or an association that was never eager-loaded.
2. A request is slow but every individual query is fast: count the queries for one request in the log. If the count grows with the number of rows, it is N+1, not the database, and no index will help.
3. `NameError: uninitialized constant X` at boot or first touch is a Zeitwerk mapping problem - filename and constant disagree, or the directory is not on an autoload path. It is never fixed by adding a `require`.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `NoMethodError: undefined method 'x' for nil` (3.4 prints `for an instance of Foo` for real objects) | The receiver is nil | Find where nil came from; `find_by` plus a guard, or `raise` at the boundary |
| `NameError: uninitialized constant Foo` | Not loaded, or filename and constant disagree | Check the path against the constant, then autoload paths; adding `require` is a symptom fix |
| `ActiveRecord::PendingMigrationError` | The schema is behind the code | `bin/rails db:migrate` locally; `db:prepare` on deploy |
| `ActiveRecord::RecordNotFound: Couldn't find User with 'id'=42` | `find` on a missing id | `find_by` plus a 404, or `rescue_from` in the controller |
| `ActionController::ParameterMissing: param is missing or the value is empty: user` | The body has no root key | Send `{"user": {...}}`, or `params.permit` directly for a flat payload |
| `FrozenError: can't modify frozen String` | Mutating a literal or a frozen constant | `+str`, `dup`, `String.new`, or non-mutating methods |
| `LoadError: cannot load such file -- foo` | Gem absent, or the require name differs from the gem name | `bundle add foo`, then check what the gem's README says to require |
| `Bundler could not find compatible versions for gem "x"` | Constraint conflict across the graph | `bundle update x` alone, or relax the tightest pin; read both sides of the conflict it prints |
| `ActiveRecord::ConnectionTimeoutError` | The pool is exhausted: threads exceed `pool:` | Raise `pool` in `database.yml` and stop leaking connections in threads |
| `SystemStackError: stack level too deep` | Unbounded recursion, often a callback or `method_missing` cycle | Find the cycle with `caller`; add a depth guard |
| `PG::ConnectionBad` or `Mysql2::Error: Too many connections` | Clients exceed the server's `max_connections` | Compute `pool x Puma workers x threads` against the server limit |
| `SyntaxError: unexpected end-of-input, expecting 'end'` | Unbalanced `do`/`if`/`def`, usually from a merge | `ruby -c file.rb` on the file the trace names |
| `warning: already initialized constant Foo` | The file loaded twice: a manual `require` of an autoloaded file | Delete the `require`; let Zeitwerk own the load |
| `JSON::ParserError: unexpected token at ...` | An HTML error page or an empty body where JSON was expected | Log the raw body and the upstream status before parsing |

## Performance

Cost concentrates in database round trips (N+1, missing indexes, unbounded selects), then in view and serializer allocation, then in GC pressure from short-lived objects, then in outbound HTTP without timeouts. Ruby-level instruction count is last; YJIT already handles most of that.

Measure first, in this order: query count and time per request (`ActiveSupport::Notifications.subscribe("sql.active_record")`, or `rack-mini-profiler`), then `bullet` for N+1, then `stackprof` for CPU, then `ObjectSpace`/`memory_profiler` for allocation. Never tune from intuition - `--yjit-stats` and `GC.stat` exist so you do not have to guess.

1. Kill N+1: `includes`/`preload`/`eager_load` on the scope, `strict_loading` on models that must not lazy-load, `bullet` in CI.
2. Add the indexes the queries actually use; read `EXPLAIN ANALYZE` first, and create them `algorithm: :concurrently` in production.
3. Select fewer columns: `select(:id, :name)` and `pluck` when no model behaviour is needed; `find_each`/`in_batches` for large writes.
4. Cache with a correct key: `Rails.cache.fetch`, fragment caching keyed by `cache_key_with_version`, HTTP `fresh_when`/ETag. A wrong key is worse than no cache.
5. Move work out of the request: mail, exports, third-party calls into ActiveJob/Sidekiq; add timeouts to every outbound call.
6. Bound everything: pagination on every list, `limit` on every "top N", a hard cap on bulk operations.
7. Reduce allocations in hot loops: interpolate once instead of chaining `<<` on a copy, `filter_map` instead of `map { }.compact`, avoid `sort` inside a loop.
8. For forking servers, call `GC.compact` before fork so Puma workers share more pages copy-on-write.

The waste: rewriting idiomatic Ruby into indexed `while` loops, or tuning `RUBY_GC_*` variables, before the query count is fixed. Without `GC.stat` numbers in front of you, GC tuning is guesswork, and the database is almost always an order of magnitude.

## Security

- **Mass assignment.** `User.new(params[:user])` or `permit!` lets a request set `admin`. Fix: explicit `permit` lists, or a form/DTO object that names every assignable field.
- **SQL injection through interpolation.** `where("name = '#{q}'")`, `order(params[:sort])`, `pluck(params[:col])`. Fix: bind parameters (`where(name: q)`, `where("name = ?", q)`), and allow-list anything that must be a column or direction.
- **XSS through `raw`, `html_safe` and `sanitize`.** Marking user content safe, or sanitising with the default permissive allow list. Fix: escape by default; `sanitize` with an explicit tag and attribute allow list; never `html_safe` on interpolated user data.
- **Unsafe deserialisation.** `Marshal.load` on cache or cookie data, `YAML.unsafe_load`, `JSON.parse(..., create_additions: true)`. Fix: `YAML.safe_load(permitted_classes: [])`, plain `JSON.parse`, never `Marshal` on anything a client can influence.
- **Dynamic dispatch on user input.** `params[:type].constantize`, `send(params[:action])`. Fix: a hash map from a fixed key to a class or symbol; never `constantize` or `send` with a request value.
- **Open redirect and path traversal.** `redirect_to params[:return_to]`, `send_file params[:file]`. Fix: `url_from` to validate the target, and `File.expand_path` checked against `Rails.root` before serving.
- **ReDoS.** A catastrophic regex, or a user-supplied pattern in a validator. Fix: cap input length, set `Regexp.timeout = 1.0` (3.2+), avoid nested quantifiers.
- **Session and cookie handling.** `secret_key_base` shared between environments, cookies without `secure`/`httponly`/`samesite`. Fix: per-environment secrets, `config.force_ssl = true`, `cookies.encrypted` for anything sensitive.

## Review checklist

1. Every new `find_by`/association chain has an explicit nil branch, or a `raise` where nil is impossible.
2. Strong params cover every writable field; no `permit!`, no `params` reaching a model.
3. List endpoints use `includes`/`preload`; the query count does not grow with rows.
4. Every `rescue` names a specific class, logs with context, and re-raises or returns a deliberate value.
5. New migrations are reversible and add an index for each foreign key and each column used in a `where`.
6. Times use `Time.current`/`Time.zone`; money is integer minor units or `BigDecimal`.
7. No `raw`/`html_safe` on data that came from a request; all SQL is parameterised.
8. `rubocop`, `brakeman` and `bundler-audit` are clean, and the lockfile change is intentional and reviewed.
9. Tests cover the authorisation boundary and one failure branch, not only the happy path.
10. No `binding.break`, `binding.irb`, `puts` or `byebug` left in the diff.
11. Any new gem is justified, pinned loosely enough to patch, and appears in the lockfile.
12. `# frozen_string_literal: true` present in new files; no literal is mutated.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://docs.ruby-lang.org/en/](https://docs.ruby-lang.org/en/)
