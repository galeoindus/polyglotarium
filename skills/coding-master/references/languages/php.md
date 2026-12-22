# PHP

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm: procedural, class-based OO, closures. Gradual typing — declarations optional, coercive by default, `declare(strict_types=1)` is per file. Union, intersection and DNF types, enums, `readonly`, property hooks (8.4) |
| Runtime or VM | Zend Engine 8.x — source compiled to opcodes per request, OPcache caches them, tracing JIT since 8.0. Hosted by php-fpm, mod_php, the CLI, or a long-running server (FrankenPHP, RoadRunner, Swoole) |
| Package and build tool | Composer 2.x (`composer.json`, `composer.lock`, PSR-4 autoload, Packagist). No compile step: "build" means `composer install --no-dev -o` plus asset compilation |
| Test runner | PHPUnit 10/11/12; Pest wraps PHPUnit with a terser syntax |
| Static analysis / linter | PHPStan or Psalm for types; PHP_CodeSniffer for style. The language ships neither |
| Formatter | PHP-CS-Fixer, Laravel Pint, or `phpcbf` (the auto-fix half of CodeSniffer) |
| Debugger and profiler | Xdebug 3 step debugger over DBGp (default port 9003), or the bundled `phpdbg`; profilers are Xdebug's own cachegrind output, Blackfire, SPX and Tideways |
| Release cadence | One feature release per year, November or December; bugfix releases roughly monthly within a branch |
| Support window | Two years of bugfixes plus two of security-only fixes per branch — check the supported-versions page before pinning a minor |
| Where it is used | WordPress and its plugin ecosystem, Laravel and Symfony applications, Magento and Drupal, Nextcloud, MediaWiki, and much of the long-lived web nobody rewrites |
| Entry point and interop | `public/index.php`, one front controller behind the web server; C extensions via the zend API, `FFI` for plain C libraries; reachable from other languages only over HTTP, CLI or a queue |

## Snapshot

PHP is shared-nothing and request-scoped: every request boots the framework, runs, and throws away all state. That is why memory leaks are rare and why every in-process cache needs an external store the moment you run more than one worker.

The type system is gradual. Without `declare(strict_types=1)` the engine coerces, and the directive is per file and governs calls *made from* that file, not functions defined in it — so one legacy file without it reintroduces silent coercion across everything it touches.

The only universal data structure is the array: an insertion-ordered hash table with copy-on-write semantics serving as list, map, set, stack, queue and tuple. Strings are binary-safe byte sequences with no intrinsic encoding — `strlen()` counts bytes, which is why `mb_*` exists.

Concurrency is process-based. php-fpm runs a pool of single-threaded workers, so parallelism comes from more workers or queued jobs, never threads; fibers (8.1) are cooperative primitives for libraries, not a threading model. Long-running runtimes change that model and reintroduce the state-leak problems PHP otherwise never has: a static property that accumulated per request now accumulates for the process lifetime.

There is no build step in the compiled sense. `opcache.validate_timestamps=0` plus a service restart on deploy is the production configuration, and forgetting the restart is the classic "my deploy did nothing" bug. The JIT helps CPU-bound code and does close to nothing for a request dominated by database and network waits, which is most requests.

## History and versions

The 7/8 split decides which half of the documentation applies to the code in front of you.

| Version | Released | What it changed |
|---|---|---|
| 7.0 | Dec 2015 | The `phpng` engine rewrite, roughly 2x throughput on the same code. Scalar type declarations, return types, `??`, spaceship, anonymous classes, `Throwable` |
| 8.0 | Nov 2020 | JIT, union types, named arguments, attributes, `match`, `?->`, constructor promotion, `throw` as expression, `str_contains` |
| 8.1 | Nov 2021 | Enums, `readonly` properties, fibers, `never`, pure intersection types, first-class callables, `new` in initializers |
| 8.2 | Dec 2022 | `readonly` classes, DNF types, standalone `null`/`false`/`true` types, dynamic properties deprecated |
| 8.3 | Nov 2023 | Typed class constants, `json_validate()`, dynamic class constant fetch, `#[\Override]`, `readonly` reinitialisation during `clone` |
| 8.4 | Nov 2024 | Property hooks, asymmetric visibility (`private(set)`), `new` without parentheses when chaining, `#[\Deprecated]`, lazy objects, `request_parse_body()` |
| 8.5 | Nov 2025 | The `\|>` pipe operator, `#[\NoDiscard]`, `array_first()`/`array_last()`, `clone with`, closures in constant expressions |
| 8.6 | Nov 2026 | Current feature branch (8.6.0 on 19 November 2026, 8.6.1 on 17 December 2026) — check php.net/releases for what it adds |

What the split means in practice:

- **5.x code will not run on 7+ unedited.** `mysql_*` and `ereg` were removed in 7.0 (use `mysqli`/PDO and `preg_*`), `preg_replace` with `/e` is gone, and the "uniform variable syntax" changed how `$$foo['bar']` and `$foo->$bar['baz']` parse.
- **7.x runs on 8.x more often than people expect, but the removals bite.** 8.0 dropped `each()`, `create_function()`, `money_format()`, `__autoload`, `$php_errormsg` and case-insensitive `define()`. `$s{0}` offsets are a parse error, not a warning.
- **8.0 through 8.6 are forward compatible** for ordinary application code, which is why most projects run "the latest 8.x" rather than pinning a minor. Libraries declare `"php": ">=8.2"` and Composer refuses to install when the platform does not satisfy it.

## Upgrading between majors

A PHP major is not a rewrite, but it is not a `composer update` either. The work is
mechanical enough to script and predictable enough to plan: run a compatibility
scanner, turn every deprecation into a visible log line, run the suite on both
runtimes, then flip.

The order matters, and doing it in this order is what keeps it to a day:

1. **Pin what production actually is.** `config.platform.php` in `composer.json` to the
   production minor, so the resolver does not hand you a package that needs the version
   you are upgrading *to* while you are still on the old one.
2. **Scan statically.** `phpcompatibility/php-compatibility` with
   `--runtime-set testVersion 8.2-8.5` finds removed functions and changed signatures
   without running anything:
   `vendor/bin/phpcs -p src --standard=PHPCompatibility --runtime-set testVersion 8.2-8.5`.
3. **Make deprecations loud in CI.** `error_reporting=E_ALL` with `log_errors=1` in dev,
   and PHPUnit's `failOnDeprecation="true"` (10.5+) or `displayDetailsOnTestsThatTriggerDeprecations`
   so a deprecation is a red build rather than a line nobody reads. This step alone
   surfaces most of the 8.x breakage, because almost everything in 8.x is a deprecation
   before it is a removal.
4. **Matrix both runtimes.** The same suite on 8.2 and 8.5 in CI. Anything that passes on
   one and fails on the other is the actual work, and it is usually `null` to a scalar
   parameter, an implicit nullable type, or a dynamic property.
5. **Apply Rector.** `rector/rector` with the level sets (`LevelSetList::UP_TO_PHP_85`)
   rewrites the mechanical 80%: `each()` loops, `create_function`, curly-brace offsets,
   `array_key_exists` on objects, `strpos` comparisons. Run `--dry-run` first and read the
   diff; a Rector run you did not read is a code review you skipped.
6. **Bump, re-resolve, review the lock.** Raise `config.platform.php`, `composer update`,
   and read `git diff composer.lock` for majors you did not intend.

What actually breaks, per major, with the message you will see:

| Move | Message or symptom | What to do |
|---|---|---|
| 5.x to 7.x | `Call to undefined function mysql_connect()` | `mysqli` or PDO; `ereg` to `preg_match` |
| 5.x to 7.x | `preg_replace(): The /e modifier is no longer supported` | `preg_replace_callback` |
| 5.x to 7.x | `Array and string offset access syntax with curly braces is no longer supported` | `$s[0]`, not `$s{0}` |
| 7.x to 8.0 | `Call to undefined function each()`, `create_function()`, `money_format()` | `foreach`, closures, `NumberFormatter` |
| 7.x to 8.0 | A string `assert()` is no longer evaluated | Real code, or `assert(true)` |
| 7.x to 8.1 | `Deprecated: strlen(): Passing null to parameter #1 ($string) of type string is deprecated` | Fix the caller; `null` is not `''` |
| 7.x to 8.2 | `Deprecated: Creation of dynamic property Foo::$bar is deprecated` | Declare the property; `#[\AllowDynamicProperties]` only on legacy classes |
| 7.x to 8.2 | `Deprecated: Using ${var} in strings is deprecated` | `{$var}` |
| 8.3 to 8.4 | `Deprecated: Implicitly marking parameter $x as nullable is deprecated` | `?Type $x = null` instead of `Type $x = null` |

Two traps in this list are worth naming because they are silent rather than loud.
`#[\ReturnTypeWillChange]` suppresses the 8.1 interface notice, and teams then keep it
for years; it is a marker for "not done yet", so grep for it before calling an upgrade
finished. And an implicit nullable parameter is not just a notice: it is an actual
signature change, so a subclass overriding `foo(string $x = null)` must match the new
parent signature or PHP fatals on the class declaration, not on the call.

## Language tour

**Scalars and coercion.** Seven scalar-adjacent types: `int`, `float`, `string`, `bool`, `null`, plus `array` and `object`. `int` is 64-bit on every platform PHP officially builds for; a 32-bit build still exists and overflows at 2^31, which is why `PHP_INT_SIZE` matters for hashing code. `float` is an IEEE-754 double — never money.

Weak mode coerces: `strlen(123)` is `3`, `strlen(null)` is `0` (deprecated from 8.1); strict mode turns both into `TypeError`. But `==` still juggles inside a strict file, so `"5" == 5`, `"1" == "01"` and `"10" == "1e1"` are all `true`, while `"abc" == 0` and `0 == ""` became `false` in 8.0. The lesson is not to memorise the table; it is `===` everywhere and `in_array($needle, $hay, true)`.

**Arrays.** One type, many roles. Sorting mutates in place and returns `bool`. `array_map` and `array_filter` preserve keys, so filtering a list leaves gaps — wrap in `array_values`. `array_merge` renumbers numeric keys, `+` keeps the left operand's. `array_is_list()` (8.1) answers "list or map" without a `range()` comparison.

**Callables.** Arrow functions capture by value implicitly and hold one expression; `function () use ($x)` is explicit; `use (&$x)` captures by reference and the mutation escapes. First-class callable syntax `strlen(...)` (8.1) replaces `'strlen'` and `Closure::fromCallable()`. Named arguments are stable since 8.0 and are a compatibility hazard: renaming a parameter breaks anyone using the name.

**`match` over `switch`.** `match` is an expression, compares with `===`, has no fallthrough, and throws `UnhandledMatchError` on no match. `switch` compares with `==`, falls through, and silently does nothing.

```php
<?php
declare(strict_types=1);

enum Channel: string
{
    case Email = 'email';
    case Sms   = 'sms';
    case Push  = 'push';
}

function costPerMessage(Channel $c, bool $international = false): int
{
    $base = match ($c) {
        Channel::Email => 0,
        Channel::Sms   => 12,
        Channel::Push  => 1,
    };

    return $international ? $base * 3 : $base;
}

echo costPerMessage(Channel::Sms, true), PHP_EOL;               // 36
echo Channel::tryFrom('REVIEWED')?->value ?? 'draft', PHP_EOL;  // draft: from() is case-sensitive
```

Backed enums (`: string` or `: int`) are the ones you persist; pure enums are singletons with no scalar identity. Both take methods and interfaces; neither can be instantiated or extended. `from()` throws `ValueError` on a bad value, `tryFrom()` returns `null`, `cases()` gives the list you feed to a form.

**`readonly` and value objects.** `readonly` on a property means exactly one initialisation from inside the declaring class scope; a `readonly` class (8.2) makes every declared property readonly at once. Readonly is not deep: a readonly property holding an object still lets you mutate that object. Promoted constructor properties plus a validation block in the body is the whole idiom — the constructor is the only place a value object can be invalid, so validate there and throw.

**Generators.** `yield` gives an iterator without building an array, which is the answer to "the report is too big for memory". `fgetcsv($fh, escape: '')` — the empty `escape` matters, because the deprecated backslash escape still applies otherwise and emits a deprecation notice from 8.4.

**Strings, interpolation and offsets.** Double quotes interpolate `$var`, `{$expr}` and
`${name}`; the last form is deprecated from 8.2, so use `{$obj->prop}` or concatenation.
A string is a byte array: `$s[0]` is a byte, `substr($s, 0, 3)` can split a UTF-8
sequence in half, and `mb_substr`/`mb_strlen` exist for exactly that reason. `sprintf`
with `%s` and an object calls `__toString()`; with an array it throws.

**References.** `foreach ($rows as &$row)` leaves `$row` bound to the last element after
the loop, so the next `foreach ($rows as $row)` overwrites the last row — the classic
"last element duplicated" bug. Either `unset($row)` immediately after the loop, or do not
use a reference. A function taking `array &$out` mutates the caller's array and returns
nothing useful; a function returning a modified copy is easier to reason about and the
copy-on-write engine makes it cheap until it is written.

**Traits.** `use A, B { A::run insteadof B; B::run as runB; }` resolves a collision.
Traits are copy-paste with a type system: they cannot be type-hinted, `parent::` inside
a trait resolves against the using class, and a trait property colliding with a class
property of a different default is a fatal error. Prefer an interface plus a small
collaborator; reach for a trait only for genuinely orthogonal behaviour such as
`Timestampable`.

**Cloning.** `clone $obj` is shallow. `__clone()` is where you deep-copy the members that
must not be shared. `clone with` (8.5) gives a copy with named property overrides without
a `__clone` method: `$cheaper = clone $product with (priceMinor: 999);`.
`readonly` properties cannot be reassigned after `__clone` unless you were granted the
8.3 exception, which allows reinitialisation *inside* `__clone` only.

**Exceptions.** `Throwable` is the root; `Error` and `Exception` are siblings, so
`catch (Exception $e)` does not catch a `TypeError`. Catch the narrowest thing you can
handle, always have a `catch (\Throwable)` at the top of a request, and put the
`finally` block to work for locks and transactions. Never swallow silently: a
`catch` with an empty body is a defect, not a style choice.

**`static`, `self`, `parent`.** `self::` is the class where the code is written,
`static::` is the class that was called (late static binding), `parent::` is the parent
of the class where the code is written. In a return type, `static` means "an instance of
the called class" and is the right annotation for a fluent builder.

**`match` with guards.** An arm can be any expression, so a guard is a `match (true)`:

```php
$label = match (true) {
    $n < 0      => 'negative',
    $n === 0    => 'zero',
    $n < 1000   => 'small',
    default     => 'large',
};
```

**Generators that take input.** `yield` returns a value into `send()`; `yield from`
delegates to another iterable and forwards `send()` into it. A generator is single-pass
and not rewindable — a second `foreach` over the same generator throws
`Exception: Cannot traverse an already closed generator`. If callers may iterate twice,
return an `IteratorAggregate` whose `getIterator()` builds a fresh generator.

## Project structure

```text
myapp/
├── composer.json              dependencies, PSR-4 map, scripts, platform config
├── composer.lock              exact resolved versions; commit it
├── public/
│   ├── index.php              the front controller — the only PHP file the server may expose
│   └── assets/                compiled CSS and JS
├── src/                       PSR-4 root "App\" (Laravel uses app/)
│   ├── Controller/
│   ├── Domain/                entities, value objects, enums — no framework imports
│   ├── Repository/            interfaces here
│   └── Infrastructure/        PDO/Doctrine, HTTP clients, queue adapters
├── config/                    routes, services, packages
├── templates/                 Twig views (Laravel: resources/views with Blade)
├── migrations/                Doctrine migrations (Laravel: database/migrations)
├── tests/Unit/                namespace App\Tests\Unit
├── var/                       cache, logs, uploads — writable, never inside public/
├── vendor/                    Composer output; never committed, never edited
└── .env                       secrets; never web-reachable
```

The single most damaging misplacement is pointing the virtual host at the project root instead of `public/`. That serves `.env`, `composer.json`, `vendor/`, `composer.lock` and any stray `index.php.bak` or `dump.sql` — the first thing to check on a PHP site found in the wild. Second, anything the application writes — caches, logs, uploads, sessions — belongs in `var/` or `storage/`, not `public/`, where it is both web-readable and impossible to clear safely.

Tests must sit under the `autoload-dev` PSR-4 root (`App\Tests\` to `tests/`). With a mismatched namespace PHPUnit reports `No tests executed!` and the natural conclusion is that the suite is broken.

Two `composer.json` keys carry real weight. `config.platform.php` pins what Composer *thinks* the runtime is, so a developer on 8.4 does not resolve a dependency needing 8.4 while production runs 8.2. `config.allow-plugins` has been mandatory since Composer 2.2.

## Composer and PSR standards

Composer resolves a graph against Packagist or your own repositories, writes exact versions to `composer.lock`, and generates an autoloader. Everything else is detail.

| Command | What it does | When |
|---|---|---|
| `composer install` | Installs exactly what the lock says | Everywhere, including production and CI |
| `composer update` | Re-resolves and rewrites the lock | Deliberately, in a branch, with the lock diff reviewed |
| `composer update vendor/pkg -W` | One package and its dependencies | Targeted upgrade; `-W` is `--with-all-dependencies` |
| `composer why-not vendor/pkg 2.1` | What blocks that version | Answers "why can't I upgrade" |
| `composer audit` | Known advisories in the lock (2.4+) | CI, on every run |
| `composer dump-autoload -o` | Regenerate the classmap | After adding a class outside PSR-4 |

Constraints, precisely: `^2.1` is `>=2.1.0 <3.0.0` and is the sensible default for libraries. `~2.1.3` is `>=2.1.3 <2.2.0` — the tilde lets the last digit increase. `dev-main#abc1234` pins a commit and must never appear in a lock you cannot explain. `*` in a `require` block is a bug, not a shortcut.

Production install: `composer install --no-dev --prefer-dist --optimize-autoloader --classmap-authoritative`. The last flag tells the autoloader "if it is not in the classmap it does not exist", removing a `stat()` per class lookup — but classes generated at runtime become invisible, so generate them ahead of time in the build. Private packages go in `"repositories"` as `composer` or `vcs` entries, credentials in `auth.json` (never committed) or `COMPOSER_AUTH`.

PHP-FIG publishes the interfaces the ecosystem implements, and knowing which one you are looking at explains most framework APIs. PSR-3 is logging (`Psr\Log\LoggerInterface`), PSR-4 is autoloading, PSR-6/PSR-16 are cache pools and a simpler cache, PSR-7/17/18 are HTTP messages, factories and a client, PSR-11 is the container, PSR-15 is server middleware, PSR-20 is a clock. PSR-12 is the extended coding style, superseding PSR-2, and is itself being succeeded by PHP-FIG's PER Coding Style — check which one your `phpcs` ruleset resolves to before arguing about brace placement.

The rules that survive every standard: four spaces, one class per file, `StudlyCaps` classes, `camelCase` methods, `SCREAMING_SNAKE` constants, `snake_case` only for array keys and database columns, opening brace on the next line for classes and methods, `declare(strict_types=1);` immediately after `<?php`.

## Toolchain

```bash
# create
composer init                                          # interactive composer.json
composer create-project laravel/laravel myapp
composer require --dev phpunit/phpunit phpstan/phpstan friendsofphp/php-cs-fixer

# dependencies
composer install --no-dev --prefer-dist --optimize-autoloader --classmap-authoritative
composer why-not vendor/pkg 2.1                        # why a constraint cannot move
composer outdated --direct && composer validate --strict && composer audit

# build and package
php artisan optimize                                   # Laravel: config+route+view cache

# run
php -S localhost:8000 -t public                        # built-in server, dev only
php artisan migrate --force                            # production: never interactive
php -d display_errors=1 -d error_reporting=E_ALL script.php

# test
vendor/bin/phpunit
vendor/bin/phpunit --filter testItRejectsEmptyEmail --stop-on-failure
php artisan test                                       # Laravel wrapper

# lint, format, types
vendor/bin/phpstan analyse src --level=8 --memory-limit=1G
vendor/bin/php-cs-fixer fix --dry-run --diff
vendor/bin/phpcs --standard=PSR12 src

# debug and profile
php -d xdebug.mode=debug -d xdebug.start_with_request=yes script.php
XDEBUG_MODE=coverage vendor/bin/phpunit --coverage-text
php -d xdebug.mode=profile -d xdebug.output_dir=/tmp script.php   # cachegrind for KCachegrind
php artisan tinker                                     # REPL with the app booted
```

PHPStan levels run 0 to 10 in the 2.x line (10 arrived with 2.0 and checks `mixed` strictly). Most real projects settle at 6–8 with a generated baseline: `--generate-baseline` freezes today's errors so new code is held to the level while legacy code is grandfathered. A baseline that only ever grows is a decision to stop improving, and should be said out loud in review.

For a container or a remote host, the client host is what breaks: `xdebug.client_host=host.docker.internal` (or the host IP), `xdebug.client_port=9003`, and `xdebug.log=/tmp/xdebug.log` to watch the connection attempts. A trigger-only setup — `xdebug.start_with_request=trigger` plus an `XDEBUG_SESSION=1` cookie or GET parameter — avoids the latency hit on every request.

## Idioms that matter

- `declare(strict_types=1);` as the first statement of every file. It is per-file, so one legacy file without it reintroduces silent coercion across the boundary it calls into.
- Type the boundaries and let inference handle the middle: parameter types, return types, typed properties, `readonly` for value objects, enums for closed sets.
- `??` for defaults and `?->` for chains. `isset()` answers "exists and is not null", `array_key_exists()` answers "exists" — `isset($a['k'])` is `false` for a key holding `null`.
- `===` and `!==` everywhere. `==` compares after juggling, and `"1" == "01"` and `"10" == "1e1"` are both `true` in every version.
- All SQL through prepared statements with bound values; never build a query by concatenation, not even for `ORDER BY` — allow-list the column instead.
- Escape at output, not at input. Store what the user typed; escape where it enters HTML, SQL, a shell or a header. Sanitising on the way in corrupts data you will need later.
- Validate at the boundary into a typed object, then pass that object around; never pass `$_POST` inward.
- Inject dependencies through the container. `new` inside a class makes it untestable and hides the dependency behind a constructor body.
- `finally` for cleanup, and an explicit timeout on every outbound HTTP call. The default is often infinite, and one hung dependency exhausts the pool faster than any traffic spike.
- Always pass the charset: `htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8')`, because `default_charset` can differ from what you assumed.

## Common tasks, with code

A runnable slice: a PDO repository behind an interface, and a front controller that routes to it and maps failures to status codes.

```php
<?php
declare(strict_types=1);

final readonly class Product
{
    public function __construct(
        public int $id,
        public string $sku,
        public string $name,
        public int $priceMinor,
    ) {
    }
}

interface ProductRepository
{
    public function bySku(string $sku): ?Product;
}

final class PdoProductRepository implements ProductRepository
{
    public function __construct(private \PDO $pdo)
    {
        $this->pdo->setAttribute(\PDO::ATTR_ERRMODE, \PDO::ERRMODE_EXCEPTION);
        $this->pdo->setAttribute(\PDO::ATTR_DEFAULT_FETCH_MODE, \PDO::FETCH_ASSOC);
        $this->pdo->setAttribute(\PDO::ATTR_EMULATE_PREPARES, false);
    }

    public function bySku(string $sku): ?Product
    {
        $stmt = $this->pdo->prepare(
            'SELECT id, sku, name, price_minor FROM products WHERE sku = :sku'
        );
        $stmt->execute([':sku' => $sku]);
        $row = $stmt->fetch();

        return $row === false ? null : new Product(
            (int) $row['id'], (string) $row['sku'], (string) $row['name'], (int) $row['price_minor'],
        );
    }
}

$repo   = new PdoProductRepository(new \PDO('sqlite:' . __DIR__ . '/app.db'));
$path   = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';
$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';

header('Content-Type: application/json; charset=utf-8');

try {
    if (!preg_match('#^/products/([A-Za-z0-9-]+)$#', $path, $m) || $method !== 'GET') {
        throw new \DomainException('Not found', 404);
    }

    $p = $repo->bySku($m[1]);
    if ($p === null) {
        throw new \DomainException("No product with SKU {$m[1]}", 404);
    }

    echo json_encode(
        ['data' => ['sku' => $p->sku, 'name' => $p->name, 'price_minor' => $p->priceMinor]],
        JSON_THROW_ON_ERROR | JSON_UNESCAPED_SLASHES,
    );
} catch (\DomainException $e) {
    http_response_code($e->getCode() ?: 400);
    echo json_encode(['error' => $e->getMessage()], JSON_THROW_ON_ERROR);
} catch (\Throwable $e) {
    error_log((string) $e);
    http_response_code(500);
    echo json_encode(['error' => 'Internal error'], JSON_THROW_ON_ERROR);
}
```

Three things the example teaches: the domain exception carries the HTTP status so the controller stays dumb, `catch (\Throwable)` comes last so nothing leaks a stack trace to the client, and `ATTR_EMULATE_PREPARES => false` makes MySQL enforce one statement per placeholder instead of allowing a stacked query.

**Reading a JSON body.** `php://input` is re-readable since 5.6 for `POST` but *not* for `multipart/form-data`, which PHP consumes before your code runs. Decode with `json_decode($raw, true, 32, JSON_THROW_ON_ERROR)`, catch `\JsonException`, and reject a non-array result — a bare `null` body and the string `"hello"` both decode successfully and both break the next line. PHP 8.4's `request_parse_body()` parses multipart bodies on `PUT`/`PATCH`/`DELETE`.

**Writing a file atomically.** `fopen` a temp file in the same directory, `fwrite`, `fflush`, `fclose`, then `rename()` onto the target. `rename` is atomic within one filesystem, so a concurrent reader never sees a half-written file.

## Testing and CI

PHPUnit 10 moved configuration and test metadata to attributes and a new XML schema; 11 deprecated the doc-comment annotations and 12 removed them. If a test still says `/** @test */`, check the project's PHPUnit major before copying a snippet from a blog post.

```php
<?php
declare(strict_types=1);

namespace App\Tests\Unit;

use PHPUnit\Framework\Attributes\CoversClass;
use PHPUnit\Framework\TestCase;

#[CoversClass(Product::class)]
final class ProductTest extends TestCase
{
    public function testFormatsMinorUnits(): void
    {
        $p = new Product(1, 'SKU-1', 'Widget', 129950);

        self::assertSame('1299.50', number_format($p->priceMinor / 100, 2, '.', ''));
    }

    public function testRejectsUnknownSku(): void
    {
        $this->expectException(\DomainException::class);
        $this->expectExceptionCode(404);

        $repo = new class implements ProductRepository {
            public function bySku(string $sku): ?Product
            {
                return null;
            }
        };

        self::assertNull($repo->bySku('nope'));
    }
}
```

That anonymous-class stub is the cheapest seam in PHP: an interface plus an inline implementation gives you a fake with no mocking library. Use `createMock()` or Mockery when you need to assert on interactions; use a stub when you only need a return value.

`phpunit.xml.dist` settings that matter: `bootstrap="vendor/autoload.php"`, `failOnWarning="true"`, `failOnRisky="true"` (a test with no assertions is not a passing test), `cacheDirectory` for the result cache, and a source block so coverage measures `src` only.

CI, in the order things fail: `composer install --prefer-dist --no-progress --no-interaction`, then `composer validate --strict`, `composer audit`, `php-cs-fixer fix --dry-run --diff`, `phpstan analyse --no-progress --memory-limit=1G`, `phpunit`. Matrix the PHP version across the oldest and newest you support — a matrix that only lists the latest discovers EOL problems in production.

What to test: the authorisation branch of every endpoint, the failure path of every external call (a fake that throws), the serialisation shape anything downstream depends on, and one test per bug fixed. What not to test: getters, framework wiring, the ORM's own behaviour.

A CI pipeline that mirrors the local sequence, and the reason for each line:

```yaml
# .github/workflows/ci.yml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        php: ['8.2', '8.3', '8.4', '8.5']
    steps:
      - uses: actions/checkout@v4
      - uses: shivammathur/setup-php@v2
        with:
          php-version: ${{ matrix.php }}
          extensions: mbstring, intl, pdo_mysql
          coverage: none
      - run: composer install --prefer-dist --no-progress --no-interaction
      - run: composer validate --strict
      - run: composer audit
      - run: vendor/bin/php-cs-fixer fix --dry-run --diff
      - run: vendor/bin/phpstan analyse --no-progress --memory-limit=1G
      - run: vendor/bin/phpunit --no-coverage
```

`fail-fast: false` matters on a matrix: with the default, the first failing PHP version
cancels the rest and you learn one incompatibility per push instead of all of them.
`--no-coverage` on the matrix run and coverage on a single dedicated job, because Xdebug
coverage roughly triples the suite runtime.

**Testing a queued job, which is the piece most suites miss.** The handler is a plain
class, so the test is a plain test:

```php
<?php
declare(strict_types=1);

namespace App\Tests\Unit;

use App\Job\SendInvoice;
use PHPUnit\Framework\Attributes\Test;
use PHPUnit\Framework\TestCase;

final class SendInvoiceTest extends TestCase
{
    #[Test]
    public function it_retries_on_a_transport_failure(): void
    {
        $mailer = new class implements Mailer {
            public int $attempts = 0;

            public function send(Invoice $invoice): void
            {
                $this->attempts++;
                if ($this->attempts < 2) {
                    throw new TransportException('smtp timeout');
                }
            }
        };

        (new SendInvoice($mailer))->handle(new Invoice(1, 5000));

        self::assertSame(2, $mailer->attempts);
    }
}
```

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `Call to a member function x() on null` | A controller dereferences the result of `find()`/`first()` that returned `null` | Check for null or throw a domain exception at the lookup; type the return nullable |
| Loose comparison | An authorisation check passes for `"0"`, `""`, `null` or an array; `in_array` without `true` | `===`, `in_array($x, $a, true)`, `array_key_exists`, `hash_equals` for secrets |
| SQL injection | A query built by concatenation, including in `ORDER BY` and `LIMIT` | Prepared statements with bound parameters; allow-list identifiers; bind `LIMIT` as an integer |
| N+1 queries | A list page issues one query per row; fine locally, slow in production | Eager load (`with()`), `withCount()`, a join, or batch by ids |
| XSS | Unescaped echo, Blade's raw-output braces, Twig's `raw` filter | `htmlspecialchars` at output, `{{ }}` by default, never a raw filter on user data |
| Missing `strict_types` | A function receives `"5"` where an `int` was declared, or `null` becomes `0` | Add `declare(strict_types=1)` and fix the callers it exposes |
| Float money | Rounding differences, totals that disagree by a cent | Integer minor units, or a decimal library; format only for display |
| Unbounded result set | `Allowed memory size exhausted` inside a `foreach` over `->get()` | `chunkById()`, `lazy()`, or a cursor |
| Dynamic property on a non-`stdClass` | `Creation of dynamic property Foo::$bar is deprecated` (8.2+) | Declare the property; `#[AllowDynamicProperties]` only on legacy classes |
| Static state in a long-running worker | Values from request A appear in request B under RoadRunner or FrankenPHP | Reset per request in a middleware; never cache the request in a static |
| `strlen`/`substr` on UTF-8 | A truncated multibyte character, invalid JSON later | `mb_strlen`, `mb_substr`, `ENT_SUBSTITUTE` at output |

## Debugging

Xdebug 3 in step-debug mode is the only practical way to inspect a live request. Configure `xdebug.mode=debug`, `xdebug.client_port=9003`, and either `start_with_request=yes` or trigger mode; the IDE listens and the request pauses on the first line. CLI scripts work the same way with `-d xdebug.mode=debug`. `phpdbg` is bundled with the binary and needs no extension, which matters on hosts where you cannot install one.

A fatal error names the file and line where the exception was *thrown*, not where the bad value was created, and that line is usually inside a library. Read the trace: `#0` is the innermost frame, the last frames are your entry point, and `$e->getPrevious()` holds the wrapped cause — a `PDOException` under a domain exception is the normal shape. For a true fatal there is no trace unless you register `set_exception_handler` and a `register_shutdown_function` that calls `error_get_last()`.

```bash
php -i | grep -E 'xdebug.mode|opcache.enable'          # confirm what is actually loaded
php artisan route:list --path=admin                    # which controller really handles it
```

```php
dump($order);                                  // symfony/var-dumper, keeps the request alive
error_log(print_r($payload, true));            // to the error log, no output
DB::listen(fn ($q) => logger($q->sql, $q->bindings));   // Laravel: every query
```

For slow requests, a better tool than `microtime`: set `request_slowlog_timeout=5s` and `slowlog=/var/log/php-fpm/slow.log` in the pool config, and php-fpm writes a PHP backtrace of any request that exceeds it, pointing at the blocking call without instrumenting anything.

Three tells that identify the usual culprit:

1. `Call to a member function ... on null` high in a controller: the value came from `find()`, `->first()`, or a request key that was never validated. Fix at the lookup, not with another `?->`.
2. A 500 with an empty body and an empty application log: `display_errors=0` plus a fatal in bootstrap — a syntax error in a file included later, or an autoload failure. Read the web server and php-fpm logs, not `storage/logs`.
3. `Allowed memory size ... exhausted` inside a loop: an unbounded `->get()` or `fetchAll()`. The fix is `chunkById`/`lazy`/unbuffered, not a larger `memory_limit`, which only moves the failure.

**A worked session, because the sequence matters more than the tools.** A list endpoint
takes 4.2 s in staging and 200 ms locally. It has not changed in a month.

1. `curl -w '%{time_total}\n' -o /dev/null -s https://staging.example.test/api/orders`
   confirms 4.2 s and rules out the browser.
2. `php-fpm` slowlog, if enabled, names the blocking function with no instrumentation:
   set `request_slowlog_timeout=5s`, `slowlog=/var/log/php-fpm/slow.log`, reload, repeat.
   Here it names `PDOStatement::execute`.
3. `DB::listen()` (Laravel) or a `debug` wrapper on the repository logs every query with
   its bindings and duration. The log shows 412 statements for a page of 50 rows: an N+1
   on `customer` and another on `line_items`.
4. `EXPLAIN` on the slowest one shows a full scan on `orders.customer_id` — no index. Two
   separate problems, both real, and the slowlog found them in ten minutes.
5. Fix the N+1 with `with(['customer', 'lineItems'])`, add the index in a migration, and
   re-measure with the same `curl`. The number to quote in the ticket is the before/after
   on the same endpoint, not a micro-benchmark.

**Reading a stack trace properly.** A PHP trace is innermost-first: `#0` is where the
throw happened, the last frame is your entry point, and the file/line in the header is
where the exception was *constructed*, not where the bad value came from. The cause is
usually one frame down in `$e->getPrevious()`, and frameworks wrap aggressively: a
`PDOException` under a `QueryException` under a domain exception is the normal shape, and
reading only the outermost message is how people conclude the ORM is broken.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Uncaught Error: Call to a member function x() on null` | Null receiver | Guard the lookup, or throw a domain exception; type the return nullable |
| `Class "App\Foo" not found` | The autoloader cannot map the name to a file | Check the namespace against the path (case-sensitive on Linux), then `composer dump-autoload` |
| `Allowed memory size of 134217728 bytes exhausted` | A result set or accumulating array is too large | Stream with `chunkById`/`lazy`; find the accumulation before touching `memory_limit` |
| `Maximum execution time of 30 seconds exceeded` | A slow query, a loop, or an outbound call with no timeout | Set `CURLOPT_TIMEOUT`, index the query, move the work to a queue |
| `TypeError: Argument #1 ($id) must be of type int, string given` | Strict types are on and the caller passed the wrong type | Cast at the boundary after validating, or fix the caller |
| `Undefined array key "email"` | Reading a key that is not there (a warning in 8.x) | `??`, `array_key_exists`, or validate the shape once |
| `Attempt to read property "name" on null` | Property access on null | `?->`, or a null check with a real branch |
| `SQLSTATE[HY000] [2002] Connection refused` | Wrong host/port, or the database is not up | Check `host`, the container network, the socket path |
| `Uncaught JsonException: Syntax error` | Malformed or empty JSON, often an HTML error page | Log the raw body and check the upstream status before decoding |
| `Your lock file does not contain a compatible set of packages` | `composer.json` changed without a lock update | `composer update vendor/pkg`, commit the lock; never edit it by hand |
| `Composer detected issues in your platform` | The runtime is older than a dependency requires | Upgrade the runtime, or set `config.platform.php` and re-resolve |
| `SQLSTATE[HY093]: Invalid parameter number` | A bound parameter is missing, or the same named parameter used twice | Bind once per placeholder; with emulated prepares off, a repeated `:name` is an error |
| `Warning: Cannot modify header information - headers already sent` | Output before `header()` — a BOM, or a blank line after `?>` | Remove the closing `?>` tag, check for whitespace, use output buffering |
| `Uncaught Error: Undefined constant "Foo"` | An unquoted bareword where a string was meant | Quote it; PHP 8 made this an `Error` instead of a notice with a guess |

## Performance

The cost is nearly always outside the PHP code: database round trips and missing indexes first, then autoloading and filesystem `stat` calls when OPcache or the classmap is misconfigured, then per-request framework boot, then uncached external calls, then rendering. Function-call overhead is last, and the JIT addresses only that part.

Measure with a profiler or not at all: Blackfire or SPX for a production-like profile, Xdebug's profiler in development (slow enough to distort the shape), `EXPLAIN` for every query on the slow page, the query count per request, and `opcache_get_status()` to confirm OPcache is actually serving the code.

1. Remove N+1s: eager load, `withCount` instead of a count per row, and check the query count does not scale with rows.
2. Add the indexes the `WHERE`/`ORDER BY` clauses need; read `EXPLAIN` and rows-examined before and after.
3. OPcache in production: `opcache.enable=1`, `opcache.validate_timestamps=0`, `opcache.memory_consumption` sized to the codebase (64 MB is too small for a large Symfony app; 128–256 MB is normal), and a php-fpm reload on deploy.
4. Composer autoloader: `--optimize-autoloader --classmap-authoritative` removes a `stat` per class; `realpath_cache_size=4096K` helps the same problem.
5. Cache with a real key and a TTL: Redis or APCu for data, HTTP cache headers and ETags for pages, fragment caching for expensive partials.
6. Move slow work off the request: queues for mail, PDFs, imports and third-party syncs, with timeouts so one slow dependency cannot occupy every worker.

The waste: turning on the JIT and expecting a web application to get faster, and micro-benchmarking `count()` in a loop condition or `isset` versus `array_key_exists`. For a request that spends 90% of its time waiting on a query, both are noise, and one profile run will say so.

## Security

- **SQL injection.** Concatenated queries, and the neglected positions: `ORDER BY`, column names, `LIMIT`, `IN (...)` lists. Fix: bound parameters everywhere, allow-list identifiers, and note that PDO's emulated prepares (`ATTR_EMULATE_PREPARES => true`, the MySQL default) accept stacked statements in one placeholder — set it to `false`.
- **XSS.** Unescaped output, `{!! !!}` on user data, an over-broad sanitiser allow list. Fix: `htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8')` at output, a Content-Security-Policy as the second layer, and never echo a request value unescaped.
- **PHP object injection.** `unserialize()` on a cookie, a cache value, or a signed-but-unverified payload lets an attacker pick the class and trigger a POP chain ending in file write or RCE. Fix: `json_decode` for data, and `['allowed_classes' => false]` plus an integrity check if you must unserialise.
- **Local and remote file inclusion.** `include $page . '.php'`, `require $_GET['lang']`. Fix: never build an include path from input; map a key to a fixed file. Keep `allow_url_include=0`.
- **Authentication and session mistakes.** MD5/SHA1 password hashes, `==` on a token, session ids not regenerated on login, cookies without `HttpOnly`/`Secure`/`SameSite`. Fix: `password_hash`/`password_verify` with `PASSWORD_DEFAULT` (bcrypt today — the constant is the point), `hash_equals` for every token comparison, `session_regenerate_id(true)`, hardened cookie ini settings.
- **Dependency and config exposure.** `composer audit` ignored, `vendor/` committed, `.env` inside the docroot, `display_errors=1` in production. Fix: audit in CI, docroot at `public/`, secrets out of version control, errors logged not displayed.

## Style and conventions

The point of a style guide is that nobody argues about it in review. This is the subset
that changes how code reads, not the brace-placement bikeshed.

| Thing | Convention | Why |
|---|---|---|
| Files | One class per file, filename equals class name, `declare(strict_types=1);` as the first statement | PSR-4 lookup, and no exceptions to the strictness rule |
| Namespace to path | `App\Billing\Invoice` lives at `src/Billing/Invoice.php` | Case-sensitive on Linux, so a mismatch works on macOS and 500s in production |
| Classes | `StudlyCaps`, `final` unless designed for extension | `final` is the default; removing it later is not a breaking change, adding it is |
| Methods and variables | `camelCase`, verbs for methods (`calculateTotal`) | Reads as an instruction |
| Constants and enum cases | `SCREAMING_SNAKE` for `const`, `StudlyCaps` for enum cases | Matches the ecosystem |
| Database columns | `snake_case`, table names plural | The ORM and every SQL tool assume it |
| Closing tag | Omitted in files that are pure PHP | One newline after `?>` is the classic headers-already-sent bug |
| Imports | `use` at the top, alphabetical, no leading backslash in the statement | Diff noise otherwise |

Structural conventions that pay for themselves:

- **Constructor injection, no service locator.** `new` inside a method hides a dependency
  and makes the class untestable without a container.
- **Value objects are `final readonly` with validation in the constructor.** No setters,
  no `withX()` returning a mutated copy of a mutable object.
- **Enums over class constants** for any closed set that crosses a boundary — they are
  backed, typed, `instanceof`-able, and `cases()` feeds a form directly.

PSR-12 versus PER Coding Style 2.0: PSR-12 is frozen and PER-CS 2.0 is its successor,
with real differences — a trailing comma in the parameter list, `fn` written with a space
before the return type, `match` arms formatted like `switch` cases, and a single blank
line between class members. `phpcs --standard=PER-CS2.0` is the rule set to adopt for new
code; check which one your ruleset resolves to before arguing about spacing in a review.

```php
<?php
declare(strict_types=1);

namespace App\Billing;

use App\Billing\Exception\InvalidAmount;

final readonly class Money
{
    private function __construct(public int $minor, public string $currency)
    {
    }

    public static function of(int $minor, string $currency): self
    {
        if ($minor < 0) {
            throw InvalidAmount::negative($minor);
        }

        return new self($minor, strtoupper($currency));
    }

    public function plus(self $other): self
    {
        if ($other->currency !== $this->currency) {
            throw InvalidAmount::currencyMismatch($this->currency, $other->currency);
        }

        return new self($this->minor + $other->minor, $this->currency);
    }

    public function format(): string
    {
        return number_format($this->minor / 100, 2, '.', ',') . ' ' . $this->currency;
    }
}
```

## Interop and FFI

**Extensions are dependencies.** `"ext-mbstring": "*"` and `"ext-pdo_mysql": "*"` in
`require` make Composer refuse to install where the extension is missing, with
`requires ext-mbstring * but it is missing from your system` — which is a far better
error than a `Call to undefined function mb_strlen()` in production. `composer
check-platform-reqs` verifies a deployed host against the lock without installing, and
`php -m` is the ground truth for what is actually loaded. `extension_loaded('intl')` is
the runtime check when you must degrade gracefully.

**FFI for a C library without writing an extension.** Enabled by `ffi.enable=preload` in
production (or `true`, which is not recommended) and shipped with PHP 7.4+:

```php
<?php
declare(strict_types=1);

$libc = FFI::cdef(
    'long time(long *tloc); int getpid(void);',
    'libc.so.6'
);

$t = $libc->new('long[1]');
$libc->time(FFI::addr($t[0]));
echo $t[0], PHP_EOL, $libc->getpid(), PHP_EOL;
```

Structs go by value through `FFI::new('struct foo')`; ownership is `owned` (freed when
the PHP object dies) or `persistent` (never freed); `FFI::cast` reinterprets a pointer
with no checking. The reason to think twice: a segfault in a C call takes down the whole
FPM worker with no PHP-level exception and no trace, so wrap anything remotely risky
behind a queue worker you can afford to lose, not inside a request.

**Process interop, done safely.** `proc_open` with an array command skips the shell
entirely (7.4+):

```php
$proc = proc_open(['/usr/bin/pdftotext', '-layout', $in, '-'], [1 => ['pipe', 'w']], $pipes);
$text = stream_get_contents($pipes[1]);
fclose($pipes[1]);
$exit = proc_close($proc);          // 0 expected
```

`escapeshellarg` is only for the string form; the array form has no quoting problem to
solve. `Symfony\Component\Process\Process` adds timeouts, which matters because a hung
child is a hung worker: `->setTimeout(30)` and `->setIdleTimeout(10)`.

## Where it hurts at scale

The failure modes are arithmetic, and doing the arithmetic before the incident is the
whole job.

**Workers are the unit of concurrency.** One php-fpm worker serves one request at a time.
`pm.max_children` × per-request peak memory is the box's RAM bill: 64 children at 90 MB
is 5.8 GB before the OS, and `pm = dynamic` with a `pm.max_spare_servers` too low means
every burst pays process-spawn latency. Set `pm.max_children` from measured peak memory,
not from the default 5, and watch `max_children_reached` in the fpm status page — a
non-zero value there is the 502s users are reporting.

**`pm.max_children` also has to fit the database.** 200 workers against MySQL's default
`max_connections = 151` produces `SQLSTATE[HY000] [1040] Too many connections` the moment
traffic doubles, and persistent PDO connections make it worse by holding them open. The
number of app workers must be less than the pool size minus the headroom the queue
workers and migrations need.

**Sessions are a shared-state trap.** Default file sessions work only while there is one
server. Behind a load balancer they produce random logouts, and worse: PHP holds an
exclusive lock on the session file for the whole request, so two concurrent requests from
one user serialise. `session_write_close()` as soon as you have read what you need is a
one-line fix for a page that mysteriously takes twice as long when a second tab is open.

**The queue is where the memory leak goes.** Long-lived workers accumulate whatever the
application leaks, so every worker must recycle: `--max-jobs=500 --max-time=3600` for
Laravel's queue worker, and a restart on deploy (`queue:restart` writes a cache key the
workers poll). Idempotency is not optional — a job that ran halfway and was killed will
run again, so `--tries=3` without an idempotency key means three charges.

**Deploys.** Symlink-swap releases with a `php-fpm` reload (`SIGUSR2`) rather than a
restart, so in-flight requests finish; without the reload, `opcache.validate_timestamps=0`
keeps serving the old code and the deploy "did nothing". Schema changes must be
expand-and-contract (add column, dual-write, backfill, switch reads, drop old) because two
versions of the code run against one database during a rolling deploy.

**Query cost at row counts.** OFFSET pagination degrades linearly — page 5000 of a
`LIMIT 20 OFFSET 100000` scans 100 020 rows. Keyset pagination
(`WHERE (created_at, id) < (:ts, :id) ORDER BY created_at DESC, id DESC LIMIT 20`) is
constant. `SELECT COUNT(*)` over a large InnoDB table is a full index scan; cache it or
approximate it. And one unindexed `ORDER BY` on a 10M-row table is a page that takes
40 seconds for exactly one customer, which is why it survives staging.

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
13. Every outbound HTTP call has a timeout and a defined behaviour on failure; no `curl_exec` without `CURLOPT_TIMEOUT`.
14. Any new `composer require` has a stated reason, a constraint that is not `*` or `dev-`, and no abandoned package.

## Primary sources and version checks

- [PHP manual](https://www.php.net/manual/en/)
- [PHP supported versions and end-of-life dates](https://www.php.net/supported-versions.php)
- [PHP release announcements and migration guides](https://www.php.net/releases/)
- [PHP RFC index — the authoritative record of accepted language changes](https://wiki.php.net/rfc)
- [Composer documentation](https://getcomposer.org/doc/)
- [PHP-FIG standards and PER Coding Style](https://www.php-fig.org/psr/)
- [PHPStan documentation](https://phpstan.org/user-guide/getting-started)
- [Xdebug documentation](https://xdebug.org/docs/)
