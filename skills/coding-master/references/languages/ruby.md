# Ruby

## Snapshot
Dynamic, everything is an object, blocks and mixins, GC'd, mutable strings by default (unlike Python), duck-typed. Rails dominates the ecosystem: conventions over configuration, which means a wrong file name is a runtime error, not a compile error.

## Layout and commands
```
Gemfile / Gemfile.lock
app/{models,controllers,views,jobs,services}   Rails
lib/                                            plain code
spec/ | test/                                   RSpec | Minitest
config/                                         environment, routes, database.yml
```
```bash
bundle install
bundle exec rspec
bundle exec rspec spec/models/user_spec.rb:42
bundle exec rubocop -a
bundle exec brakeman            # security scan (Rails)
bundle exec bundle-audit check --update
bin/rails console
bin/rails db:migrate
ruby -w script.rb               # warnings on
ruby -c file.rb                 # syntax check
gem install debug && rdbg script.rb
```

## Idioms that matter
- Everything returns a value; the last expression is the return. Prefer that over explicit `return`.
- Blocks: `each`, `map`, `select`, `reject`, `reduce`. `each_with_object` for building a structure.
- `!` methods mutate (`sort!`), non-`!` return a new object — respect the convention.
- Symbols for identifiers, strings for data.
- `nil` checks with `&.` (safe navigation) and `||=` for memoisation (careful with `false`).
- Bang methods (`save!`, `update!`) raise on failure; non-bang returns false — use the bang version unless you handle the false.
- Rails: fat models are also a smell — extract service objects/query objects when a method exceeds a screen.
- `frozen_string_literal: true` magic comment in every file.
- Keyword arguments for anything with more than two parameters.
- `Struct`/`Data` (3.2+) for value objects.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `NoMethodError` on `nil` | a chain where one link returned nil | `&.`, `dig`, or a real guard |
| Mass assignment / missing strong params | security hole, or `ForbiddenAttributesError` | `params.require(...).permit(...)` |
| N+1 queries | slow index pages | `includes`/`preload`/`eager_load`, `bullet` gem |
| Callback spaghetti | save triggers unexpected side effects | service objects, explicit calls |
| `find` vs `find_by` | `RecordNotFound` vs nil | choose deliberately, rescue at the boundary |
| String mutation of a frozen literal | `FrozenError` | `+` or `dup` |
| Timezone confusion | wrong times | `Time.zone.now`, store UTC, `config.time_zone` |
| Float money | rounding | integer paise or `BigDecimal` |
| Rescue `Exception` | swallows signals and exits | rescue `StandardError` |
| Empty `rescue` | silent failure | log and re-raise, or handle |
| Global/class variable state | test bleed | instance state, DI |
| `method_missing` without `respond_to_missing?` | confusing errors | implement both |
| Unscoped `update_all`/`delete_all` | mass data change | always scope, run in a transaction |
| Missing DB index on FK | slow joins | add the index in a migration |

## Debugging
`debug` gem (`binding.break` / `debugger`) for a real breakpoint; `rdbg -A` to attach to a running process. `binding.irb` for a quick console in context. `rails console` for data exploration. `ActiveRecord::Base.logger = Logger.new($stdout)` to see the SQL actually issued. Stack traces: read the first frame in `app/` — the frames above are usually gems. `raise x.inspect` is a legitimate debugging tool in Ruby.

## Error decoder
`NoMethodError: undefined method 'x' for nil` → nil receiver. `ActiveRecord::PendingMigrationError` → run migrations. `Bundler could not find compatible versions` → loosen a constraint. `FrozenError` → mutating a frozen string. `uninitialized constant X` → require/autoload path. Full table: `../core/error-message-decoder.md`.

## Performance
`rack-mini-profiler` + `bullet` in development; `stackprof` for CPU; `memory_profiler` for allocations. Wins: kill N+1s, add indexes, cache fragments (with a correct cache key), move work to a background job, paginate, `pluck` instead of loading full records, `find_each` for batches, avoid `count` on a big relation when an approximate count is acceptable.

## Review checklist
1. No `&.` chains hiding a design problem — the nil is handled where it is produced.
2. Strong params everywhere; no `params` reaching a model directly.
3. No N+1 in list endpoints (`includes` present and `bullet` clean).
4. `rescue` is specific, logged, and does not swallow.
5. Timezone-aware times; UTC in the database.
6. Migrations reversible, with indexes on foreign keys.
7. `rubocop` clean; `brakeman` and `bundle-audit` clean.
8. Tests cover validations, authorisation and the failure branch.
