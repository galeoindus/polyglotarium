# PHP

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm: procedural and class-based OO; gradual typing - optional declarations, coercive by default, `declare(strict_types=1)` per file; union, intersection, DNF types, enums, `readonly` |
| Runtime or VM | Zend Engine 8.x: source compiled to opcodes per request, OPcache caches them, tracing JIT available since 8.0; runs under php-fpm, mod_php, CLI, or Swoole/FrankenPHP |
| Package and build tool | Composer (`composer.json`, `composer.lock`, PSR-4 autoload, Packagist); "build" is `composer install --no-dev -o` plus asset compilation |
| Test runner | PHPUnit; Pest wraps it with a terser syntax |
| Linter | PHPStan (or Psalm) for types; PHP_CodeSniffer for style |
| Formatter | PHP-CS-Fixer, Laravel Pint, or `phpcbf` |
| Debugger | Xdebug 3 step debugger over DBGp (port 9003), or the bundled `phpdbg` |
| Profiler | Xdebug profiler, Blackfire, SPX, Tideways |

## Snapshot

PHP is a shared-nothing, request-scoped language: every request boots the framework, runs, and throws away all state, which is why memory leaks are rare and why in-process caches need an external store.
The type system is gradual: without `declare(strict_types=1)` the engine coerces - `"5"` becomes `5`, `null` becomes `0` for a scalar parameter - so the same code path behaves differently in two files unless every file opts in.
The only universal data structure is the array, an insertion-ordered hash table with copy-on-write semantics that serves as list, map, set, stack and queue; strings are binary-safe byte sequences with no intrinsic encoding.
Concurrency is process-based: php-fpm runs a pool of single-threaded workers, so parallelism comes from more workers or from queued jobs, not from threads; long-running runtimes (Swoole, FrankenPHP worker mode, RoadRunner) change that model and reintroduce the state-leak problems PHP otherwise never has.
There is no build step in the compiled sense; `opcache.validate_timestamps=0` plus a restart on deploy is the production configuration, and the JIT helps CPU-bound code while doing little for a request dominated by database and network waits.
Today PHP means WordPress and its plugin ecosystem, Laravel and Symfony applications, Magento and Drupal, and a large share of the long-lived web that nobody rewrites.

## Project structure

```
myapp/
├── composer.json              dependencies, PSR-4 map, scripts
├── composer.lock              exact resolved versions; commit it
├── public/
│   ├── index.php              the front controller - the only PHP file the server may expose
│   └── assets/                compiled CSS and JS
├── src/                       PSR-4 root "App\" (Symfony and plain projects; Laravel uses app/)
│   ├── Controller/
│   ├── Entity/                or Model/, depending on the framework
│   ├── Repository/
│   └── Kernel.php
├── config/                    routes, services, packages (yaml or php arrays)
├── templates/                 Twig views (Laravel: resources/views with Blade)
├── migrations/                Doctrine migrations (Laravel: database/migrations)
├── tests/                     PHPUnit tests, namespaces mirroring src/
├── var/                       cache, logs, uploads - writable, never inside public/
├── vendor/                    Composer output; never committed, never edited
└── .env                       secrets; read by the framework, never web-reachable
```

The single most damaging misplacement is pointing the virtual host at the project root instead of `public/`: that serves `.env`, `composer.json`, `vendor/` and any stray backup file, and it is the first thing to check on a PHP site found in the wild.
Second, anything the application writes - caches, logs, uploads, sessions - belongs in `var/` or `storage/`, not in `public/`, where it becomes both web-readable and impossible to clear safely.
Third, tests must sit under the `autoload-dev` PSR-4 root (`App\Tests\` mapped to `tests/`); with a mismatched namespace PHPUnit reports "No tests executed" and beginners conclude the suite is broken.

## Toolchain

```bash
# create
composer init                                          # interactive composer.json
composer create-project laravel/laravel myapp
composer create-project symfony/skeleton myapp
composer require --dev phpunit/phpunit phpstan/phpstan friendsofphp/php-cs-fixer

# dependencies
composer install --no-dev --optimize-autoloader --classmap-authoritative
composer dump-autoload -o                              # after adding a class, in dev
composer require vendor/pkg:^2.1
composer why-not vendor/pkg 2.1                        # why a constraint cannot move
composer outdated --direct
composer validate --strict
composer audit                                         # known advisories in the lock

# build and package
php artisan optimize                                   # Laravel: config+route+view cache
php artisan config:cache && php artisan route:cache
composer archive --format=zip --dir=dist               # a deployable archive
php -d opcache.enable_cli=1 -r 'print_r(opcache_get_status()["opcache_statistics"]);'

# run
php -S localhost:8000 -t public                        # built-in server, dev only
php artisan serve
php artisan migrate --force                            # production
php artisan queue:work --tries=3 --timeout=60
php -d display_errors=1 -d error_reporting=E_ALL script.php
php -l src/Controller/UserController.php               # syntax check
php -m && php --ini                                    # loaded extensions, ini files

# test
vendor/bin/phpunit
vendor/bin/phpunit --testdox
vendor/bin/phpunit --filter testItRejectsEmptyEmail --stop-on-failure
vendor/bin/phpunit --testsuite unit --coverage-text
php artisan test                                       # Laravel wrapper, nicer output
vendor/bin/pest

# lint, format, types
vendor/bin/phpstan analyse src --level=8 --memory-limit=1G
vendor/bin/psalm --show-info=false
vendor/bin/php-cs-fixer fix --dry-run --diff
vendor/bin/php-cs-fixer fix
vendor/bin/pint --test                                 # Laravel
vendor/bin/phpcs --standard=PSR12 src
vendor/bin/phpcbf --standard=PSR12 src                 # the same rules, applied

# debug and profile
php -d xdebug.mode=debug -d xdebug.start_with_request=yes script.php
XDEBUG_MODE=coverage vendor/bin/phpunit --coverage-text
php -d xdebug.mode=profile -d xdebug.output_dir=/tmp script.php   # cachegrind files for KCachegrind
phpdbg -qrr vendor/bin/phpunit --coverage-text
php artisan tinker                                     # REPL with the app booted
php artisan route:list && php artisan about
```

For a container or a remote host, the client host is the thing that breaks: `xdebug.client_host=host.docker.internal` (or the host IP), `xdebug.client_port=9003`, and `xdebug.log=/tmp/xdebug.log` to see the connection attempts. A trigger-only setup - `xdebug.start_with_request=trigger` plus an `XDEBUG_SESSION=1` cookie or GET parameter - avoids the latency hit on every request.

## Idioms that matter

- `declare(strict_types=1);` as the first statement of every file. It is per-file, so one legacy file without it reintroduces silent coercion across the boundary.
- Type the boundaries and let inference handle the middle: parameter types, return types, typed properties, `readonly` for immutable value objects, enums for closed sets.
- `??` for defaults and `?->` for chains; `isset()` answers "exists and is not null", `array_key_exists()` answers "exists" - choose the one you mean.
- Arrays are both list and map. Say which: `list<Foo>` versus `array<string, Foo>` in docblocks, because PHPStan can then catch the wrong `array_key_first` usage.
- `match` over `switch`: strict comparison, an expression, and no fallthrough. An unhandled value throws `UnhandledMatchError` instead of silently doing nothing.
- `===` and `!==` everywhere. `==` compares after juggling, and even in PHP 8 `"1" == "01"` and `"10" == "1e1"` are true.
- All SQL through prepared statements with bound values; never build a query by concatenation, not even for `ORDER BY` (allow-list the column instead).
- Escape at output, not at input. Store what the user typed; escape where it enters HTML, SQL, a shell or a header.
- Validate at the boundary into a typed object (a DTO or a form request), then pass that object around; do not pass `$_POST` inward.
- Inject dependencies through the container; `new` inside a class makes it untestable and hides a hidden dependency.
- `finally` for cleanup, and set explicit timeouts on every outbound HTTP call - the default is often infinite, and one hung dependency exhausts the pool.
- Errors are exceptions: `set_error_handler` turning warnings into `ErrorException` in dev finds null dereferences that production hides.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `Call to a member function x() on null` | A controller or service dereferences the result of `find()`/`first()` that returned null | Check for null or throw a domain exception at the lookup; type the return as nullable |
| Loose comparison | An authorisation check passes for `"0"`, `""`, `null` or an array; `in_array` without `true` | `===`, `in_array($x, $a, true)`, `array_key_exists`, `hash_equals` for secrets |
| SQL injection | A query built with concatenation or interpolation, including in `ORDER BY` and `LIMIT` | Prepared statements with bound parameters; allow-list identifiers; bind `LIMIT` as an integer |
| N+1 queries | A list page issues one query per row; fine locally, slow in production | Eager load (`with()`), `withCount()`, join, or batch by ids |
| XSS | Unescaped echo, Blade's raw-output braces, Twig's raw filter | `htmlspecialchars($s, ENT_QUOTES, 'UTF-8')` at output, `{{ }}` by default, never a raw filter on user data |
| Missing `strict_types` | A function receives `"5"` where an int was declared, or `null` becomes `0` | Add `declare(strict_types=1)` and fix the callers it exposes |
| Undefined array key | A warning in 8.x, and `null` flowing into a string context | `??`, `array_key_exists`, or validate the shape once at the boundary |
| Mass assignment | A request body sets a field the form never showed | `$fillable` allow-list, or explicit constructor arguments from a validated DTO |
| Float money | Rounding differences, totals that disagree by a cent | Integer minor units, or a decimal/money library; format only for display |
| Missing index on a filtered column | A page is fine at 10k rows and dies at 1M | `EXPLAIN` the query, add a composite index in migration order of the predicates |
| `@` error suppression | A failure nobody saw until the data was wrong | Remove it, handle the error, log it; never suppress in new code |
| Timezone in php.ini | Timestamps shifted, "today" wrong at the boundary of the day | `date_default_timezone_set('UTC')` in bootstrap, store UTC, convert at display |
| Unbounded result set | `Allowed memory size exhausted` inside a `foreach` over `->get()` | `chunkById()`, `lazy()`, or a cursor; never load a table into an array |
| Session fixation | A pre-login session id stays valid after login | `session_regenerate_id(true)` on privilege change, `session.use_strict_mode=1` |
| Autoloader mismatch | `Class not found` on Linux but not on macOS | Path case must match the namespace exactly; `composer dump-autoload` |
| `include` with a computed path | A traversal or a remote include | Fixed include paths, allow-list, `allow_url_include=0` |

## Debugging

Xdebug 3 in step-debug mode is the only practical way to inspect a live request. Configure `xdebug.mode=debug`, `xdebug.client_port=9003`, and either `start_with_request=yes` or the trigger mode; the IDE listens, the request pauses on the first line. CLI scripts work the same way with `-d xdebug.mode=debug`. `phpdbg` is bundled and needs no extension, which matters on hosts where you cannot install one.

A PHP fatal error names the file and line where the exception was *thrown*, not where the bad value was created. That line is usually inside a library. Read the exception's trace instead: `#0` is the innermost frame, the last frames are your entry point, and `$e->getPrevious()` holds the wrapped cause - a `PDOException` under a domain exception is the normal shape. For a true fatal (not an exception) there is no trace at all unless you register `set_exception_handler` and a `register_shutdown_function` that calls `error_get_last()`.

```bash
php -d display_errors=1 -d error_reporting=E_ALL -d log_errors=1 -d error_log=/dev/stderr script.php
php -i | grep -E 'xdebug.mode|opcache.enable'          # confirm what is actually loaded
php -d xdebug.mode=coverage vendor/bin/phpunit --coverage-text --filter testX
php artisan route:list --path=admin                    # which controller really handles it
php artisan pail                                       # live log tail (Laravel)
bin/console debug:router && bin/console debug:container --env=dev
```

```php
dump($order);                                  // symfony/var-dumper, keeps the request alive
dd($order->lines[0] ?? null);                  // dump and die
error_log(print_r($payload, true));            // to the error log, no output
$stmt->debugDumpParams();                      // the SQL and the bound values, post-interpolation
DB::listen(fn ($q) => logger($q->sql, $q->bindings));   // Laravel: every query
(new Exception())->getTraceAsString();         // who called this
```

For slow requests there is a better tool than `microtime`: set `request_slowlog_timeout=5s` and `slowlog=/var/log/php-fpm/slow.log` in the pool config, and php-fpm writes a PHP backtrace of any request that exceeds it. That points at the blocking call without instrumenting anything.

Three tells that identify the usual culprit:

1. `Call to a member function ... on null` high in a controller: the value came from `find()`, `->first()`, or a request key that was never validated. The fix is at the lookup, not with another `?->`.
2. A 500 with an empty body and an empty application log: `display_errors=0` plus a fatal in bootstrap - a syntax error in a file included later, or an autoload failure. Read the web server and php-fpm error logs, not `storage/logs`.
3. `Allowed memory size ... exhausted` inside a loop: an unbounded `->get()` or `fetchAll()`. The fix is `chunkById`/`lazy`/unbuffered, not a larger `memory_limit` - raising it only moves the failure.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Uncaught Error: Call to a member function x() on null` | Null receiver | Guard the lookup, or throw a domain exception; type the return nullable |
| `Class "App\Foo" not found` | Autoloader cannot map the name to a file | Check the namespace against the path (case-sensitive on Linux), then `composer dump-autoload` |
| `Allowed memory size of 134217728 bytes exhausted` | A result set or an accumulating array is too large | Stream with `chunkById`/`lazy`; find the accumulation before touching `memory_limit` |
| `Maximum execution time of 30 seconds exceeded` | A slow query, a loop, or an outbound call with no timeout | Set `CURLOPT_TIMEOUT`, index the query, move the work to a queue |
| `TypeError: Argument #1 ($id) must be of type int, string given` | Strict types are on and the caller passed the wrong type | Cast at the boundary after validating, or fix the caller's declared type |
| `Undefined array key "email"` | Reading a key that is not there (warning in 8.x) | `??`, `array_key_exists`, or validate the shape once |
| `Attempt to read property "name" on null` | Property access on null | `?->`, or a null check with a real branch |
| `SQLSTATE[HY000] [2002] Connection refused` | Wrong host/port, or the database is not up | Check `host`, the container network, and the socket path |
| `419 Page Expired` (Laravel) | Missing or stale CSRF token | Include `@csrf`; do not disable the middleware; check session driver |
| `Cannot use object of type stdClass as array` | A decoded JSON object indexed with `[]` | `json_decode($s, true)`, or use `->` access |
| `Uncaught JsonException: Syntax error` | Malformed or empty JSON, often an HTML error page | Log the raw body and check the upstream status before decoding |
| `Declaration of X::y() must be compatible with Z::y()` | A signature change broke an interface or parent | Match the signature exactly, or use a contravariant parameter |
| `Your lock file does not contain a compatible set of packages` | `composer.json` changed without a lock update | `composer update <pkg>`, commit the lock; never edit it by hand |
| `Maximum function nesting level of 512 reached` | Infinite recursion, surfaced by Xdebug's limit | Find the recursion; the limit is a symptom |

## Performance

The cost is nearly always outside the PHP code: database round trips and missing indexes first, then autoloading and filesystem stat calls when OPcache or the classmap is misconfigured, then per-request framework boot, then uncached external calls, then rendering. Function-call overhead is last, and the JIT addresses only that last part.

Measure with a profiler or not at all: Blackfire or SPX for a production-like profile, Xdebug's profiler for a development one (it is slow enough to distort), `EXPLAIN` for every query on the slow page, the query count per request (Laravel Debugbar or Telescope), and `opcache_get_status()` to confirm OPcache is actually serving the code.

1. Remove N+1s: eager load relations, `withCount` instead of a count per row, and check the query count does not scale with rows.
2. Add the indexes the `WHERE`/`ORDER BY` clauses need; read `EXPLAIN` and the rows-examined figure before and after.
3. OPcache in production: `opcache.enable=1`, `opcache.validate_timestamps=0`, `opcache.memory_consumption` sized to the codebase, and a php-fpm reload on deploy. `opcache.jit` stays off unless the profile says CPU-bound.
4. Composer autoloader: `--optimize-autoloader --classmap-authoritative` removes a `stat` per class; `realpath_cache_size=4096K` helps the same problem.
5. Cache with a real key and a TTL: Redis or APCu for data, HTTP cache headers and ETags for pages, fragment caching for expensive partials.
6. Move slow work off the request: queues for mail, PDFs, imports and third-party syncs; add timeouts so one slow dependency cannot occupy every worker.
7. Bound the data: `select` only the columns you use, `chunkById` for large scans, pagination on every list, and `LIMIT` on every "latest N".
8. Size the pool: `pm.max_children` from measured memory per process against available RAM, not from a tutorial. A too-large pool swaps and is slower than a small one.

The waste: turning on the JIT and expecting a web application to get faster, and micro-benchmarking `count()` in a loop condition or `isset` versus `array_key_exists`. For a request that spends 90% of its time waiting on a query, both are noise, and the profile will say so in one run.

## Security

- **SQL injection.** Concatenated queries, and the neglected positions: `ORDER BY`, column names, `LIMIT`, `IN (...)` lists. Fix: bound parameters everywhere; allow-list identifiers against a fixed array; note that PDO's emulated prepares (`ATTR_EMULATE_PREPARES => true`, the MySQL default) accept stacked statements in one placeholder, so set it to `false`.
- **XSS.** Unescaped output, `{!! !!}` on user data, an over-broad sanitiser allow list. Fix: escape at output with `htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8')`, a Content-Security-Policy as the second layer, and never echo a request value unescaped.
- **PHP object injection.** `unserialize()` on a cookie, a cache value, or a signed-but-not-verified payload lets an attacker pick the class and trigger a POP chain ending in file write or RCE. Fix: `json_decode` for data, and if you must unserialise, `['allowed_classes' => false]` plus an integrity check.
- **Local and remote file inclusion.** `include $page . '.php'`, `require $_GET['lang']`. Fix: never build an include path from input; map a key to a fixed file. Keep `allow_url_include=0` and `allow_url_fopen` off unless needed.
- **Unsafe file upload.** Trusting `$_FILES['type']`, keeping the client filename, storing under the docroot, or allowing `.php`. Fix: `finfo_file` against an allow list, generate the stored name, store outside `public/`, and disable execution in the upload directory.
- **Authentication and session mistakes.** MD5/SHA1 password hashes, `==` on a token, session ids not regenerated on login, cookies without `HttpOnly`/`Secure`/`SameSite`. Fix: `password_hash`/`password_verify`, `hash_equals` for any token comparison, `session_regenerate_id(true)`, and hardened cookie ini settings.
- **Path traversal.** `file_get_contents('docs/' . $_GET['f'])`, `readfile` with a user name. Fix: `basename`, then `realpath` and check the result is inside the intended root.
- **Dependency and config exposure.** `composer audit` ignored, `vendor/` committed, `.env` inside the docroot, `display_errors=1` in production. Fix: audit in CI, docroot at `public/`, secrets outside version control, errors logged not displayed.

## Review checklist

1. `declare(strict_types=1)` present, and every new function, method and property has a declared type.
2. Every query uses a prepared statement with bound values; no identifier interpolated from input.
3. Every output path escapes; grep the diff for `{!!`, `|raw`, `echo $`, and `htmlspecialchars` with a missing charset.
4. Input validated and converted into a typed object at the boundary; `$_GET`/`$_POST`/headers never reach a service directly.
5. No `@` suppression, no `eval`, no `unserialize` on untrusted data, no `extract()`.
6. Money in integer minor units; timezone set explicitly and stored as UTC.
7. New columns in a `WHERE`, `JOIN` or `ORDER BY` have an index in the same migration.
8. `phpstan` at level 8 (or the project's baseline) passes with no new ignores; `php-cs-fixer --dry-run` is clean.
9. `composer audit` is clean and `composer.lock` is committed with the `composer.json` change.
10. Tests cover authorisation and one failure branch, and a test exists for the bug being fixed.
11. No debug output (`dd`, `var_dump`, `dump`) and no `display_errors` change in the diff.
12. Errors are logged with context and without secrets; no `print_r` of a whole request in a log line.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.php.net/docs.php](https://www.php.net/docs.php)
