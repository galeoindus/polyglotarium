# PHP

## Snapshot
Dynamic, request-scoped, GC'd, arrays are ordered hash maps (the universal data structure), mutable strings, weak typing by default with a modern type system available. PHP 8+ has strict types, named arguments, enums, readonly properties, union types and a real JIT. Frameworks: Laravel, Symfony.

## Layout and commands
```
composer.json / composer.lock
public/index.php            front controller
src/ app/                   code (PSR-4 autoload)
tests/                      PHPUnit / Pest
vendor/                     deps (never commit)
```
```bash
composer install --no-dev --optimize-autoloader
composer dump-autoload
./vendor/bin/phpunit --testdox
./vendor/bin/phpstan analyse --level=8 src
./vendor/bin/psalm
./vendor/bin/phpcs --standard=PSR12 src
./vendor/bin/php-cs-fixer fix
composer audit
php -d error_reporting=E_ALL -d display_errors=1 script.php
php -l file.php                 # syntax check
php -d xdebug.mode=debug script.php
```

## Idioms that matter
- `declare(strict_types=1);` at the top of every file. Without it, `"5"` silently becomes `5` and `null` becomes `0`.
- Type everything: parameters, returns, properties (PHP 8+ union/intersection types, `readonly`).
- `??` and `?->`; `isset` for existence, `array_key_exists` when `null` is a legal value.
- Arrays are both lists and maps — be explicit: `list<T>` vs `array<string,T>` in docblocks/phpstan.
- `match` instead of `switch` (strict comparison, exhaustive-ish, expression).
- Enums instead of class constants for a closed set.
- PDO with prepared statements, always; never `mysql_*` or string-built SQL.
- `filter_var`/a validator at the boundary; never trust `$_GET`/`$_POST`.
- Dependency injection via the container, not `new` inside a class.
- `declare(strict_types=1)` plus phpstan level 8 is the cheapest defect filter available.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Loose comparison | `"abc" == 0` is true (PHP 7) | `===`, strict types |
| `null` from a missing array key | notice, or silent wrong value | `??`, `isset`, explicit check |
| SQL injection | string-built query | PDO prepared statements |
| XSS | unescaped output | `htmlspecialchars`/Blade `{{ }}`, never `{!! !!}` on user data |
| Mass assignment | unexpected fields set | `$fillable`/`$guarded`, validated DTOs |
| Missing CSRF token | 419 in Laravel | include the token; never disable the middleware |
| `include` with a user path | LFI | allow-list, never user input in a path |
| Unserialize of user data | RCE | `json_decode` + validation |
| Float money | rounding | integer paise or a money library |
| N+1 Eloquent queries | slow pages | `with()`, `withCount()` |
| `@` error suppression | hidden failure | handle the error |
| `count()` on non-countable (8.0+) | TypeError | `is_countable`, cast |
| Timezone in `php.ini` | wrong times | `date_default_timezone_set('UTC')`, store UTC |
| Session fixation | security | `session_regenerate_id(true)` on login |

## Debugging
Xdebug + a real debugger (VS Code/Rider/PhpStorm) with `xdebug.mode=debug,develop`; `xdebug.start_with_request=yes` for CLI. `var_dump`/`dd()` for quick looks; `error_log` for production. `php -i | grep xdebug` to confirm it is loaded. In Laravel: `storage/logs/laravel.log`, `php artisan tinker`, `php artisan route:list`. Read the *first* "in /path/file.php on line N" — the trace above is framework internals.

## Error decoder
`Allowed memory size exhausted` → a loop or a huge query; raise the limit only after finding the cause. `Class "X" not found` → `composer dump-autoload` or a namespace mismatch. `Call to a member function on null` → null receiver. `419 Page Expired` → CSRF. `Maximum execution time exceeded` → a slow query or an external call with no timeout. Full table: `../core/error-message-decoder.md`.

## Performance
OPcache on in production (`opcache.enable=1`, `validate_timestamps=0` with a deploy hook). Wins: kill N+1s, add indexes, cache with a real key and TTL (Redis), queue slow work, `chunk()` large queries, avoid loading whole tables into arrays, use `select` with named columns, compress and cache HTTP responses. `php-fpm` pool sizing matters more than micro-optimisations.

## Review checklist
1. `declare(strict_types=1)` everywhere; full type declarations.
2. All SQL through prepared statements; all output escaped.
3. All input validated at the boundary, never trusted from `$_GET`/`$_POST`/headers.
4. No `@` suppression; no `eval`; no `unserialize` on untrusted data.
5. Money as integer minor units; timezone set explicitly and UTC in the DB.
6. `phpstan` level 8 (or psalm) clean; PSR-12 formatted.
7. `composer audit` clean; lockfile committed.
8. Tests cover authorisation and the failure branch, not just the happy path.
