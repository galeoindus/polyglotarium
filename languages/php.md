# PHP

**एक नज़र में (हिंदी):** वेब की सबसे पुरानी जीवित भाषा — दुनिया के 70% से ज़्यादा साइट्स (WordPress सहित) इसी पर चलती हैं। 2026 में टॉप 10 में वापसी।

| | |
|---|---|
| पहला रिलीज़ | 1995 — Rasmus Lerdorf |
| Paradigm | Multi-paradigm: procedural, object-oriented, functional features |
| Typing | Dynamic, weak by default; type declarations and strict mode available |
| Memory | Reference counted with a cycle collector, per request |
| File extension | `.php, .phtml` |
| Current version | PHP 8.4–8.5 (2025–26) |
| TIOBE, Dec 2026 | 10 (1.65%) |

## 1. What it is and where it is used

PHP is a server-side scripting language built into the web request cycle: a file is parsed, executed and its output becomes HTML. Modern PHP (8.x) has typed properties, enums, named arguments, JIT and a mature framework ecosystem — very different from the PHP of 2005.

**Used for:** WordPress and CMS sites, Laravel/Symfony applications, e-commerce (Magento, WooCommerce), APIs, legacy enterprise systems.

## 2. Syntax foundations

```php
<?php
declare(strict_types=1);

final class Order {
    public function __construct(
        public readonly string $id,
        public readonly float $amount,
        public readonly string $status,
    ) {}
}

const GST = 0.18;

function total(array $orders): float {
    if ($orders === []) {
        throw new InvalidArgumentException('no orders');
    }
    $sum = 0.0;
    foreach ($orders as $o) {
        if ($o->status === 'cancelled') continue;
        $sum += $o->amount;
    }
    return round($sum * (1 + GST), 2);
}

$orders = [new Order('A1', 1000, 'paid'), new Order('A2', 500, 'cancelled')];
echo "Total: " . total($orders) . PHP_EOL;
```

Code lives between `<?php` and `?>`. `$` prefixes variables. PHP 8 added constructor property promotion, readonly properties, enums and match expressions. Every request starts with a clean process state — a big operational simplification.

## 3. Syntax highlighting — this language's tokens

How PHP source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in PHP | Colour |
|---|---|---|
| Keyword | `function, class, readonly, final` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, foreach, throw` | #C586C0 mauve / #C678DD purple |
| String | `'cancelled'` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `$sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `->` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Variables start with `$` and colour as variables; HTML outside the PHP tags is coloured as markup, which is why mixed template files look multi-coloured.

## 4. Strengths

- Cheapest, fastest path to a working dynamic website — shared hosting everywhere.
- Enormous installed base: WordPress, Drupal, Joomla, Magento, Laravel.
- Modern PHP is fast (JIT) and reasonably typed.
- Huge job market for Laravel and WordPress work.
- Stateless request model makes scaling simple.

## 5. Weaknesses and traps

- Reputation damage from a decade of insecure tutorials.
- Inconsistent standard library and function naming.
- Most of the world's PHP is old, unmaintained and vulnerable.
- Weaker for long-running, concurrent or CPU-heavy work.
- Less fashionable, so harder to hire modern-thinking developers.

## 6. Common mistakes

- Concatenating SQL instead of using prepared statements.
- Echoing user input without escaping (XSS).
- Loose comparison `==` producing type-juggling surprises.
- Storing secrets in files committed to git.
- Not enabling `declare(strict_types=1)`.

## 7. Best practices in 2026

- Use PDO or an ORM with prepared statements; never string-build SQL.
- Escape output with `htmlspecialchars` or a template engine's auto-escape.
- Adopt PSR-12 style, Composer, and a framework (Laravel or Symfony) instead of hand-rolled structure.
- Add PHPStan or Psalm at a high level in CI.
- Pin PHP version and extensions; keep dependencies updated (supply-chain attacks on packages are common).
- Use `password_hash`, CSRF tokens and secure cookie flags by default.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Package manager | Composer |
| Frameworks | Laravel, Symfony, Slim |
| CMS | WordPress, Drupal, Joomla |
| Testing | PHPUnit, Pest |
| Static analysis | PHPStan, Psalm |
| Format | PHP-CS-Fixer, Pint |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the PHP idiom: the request lifecycle, Composer and a framework's conventions | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you need a content site, an e-commerce store, cheap hosting, or to maintain the huge PHP codebase already out there.
- **Avoid when:** real-time systems, heavy concurrency, or greenfield projects where the team prefers typed languages.
- **Compared with:** easier to deploy than Java or Node; less safe than TypeScript by default; still the pragmatic king of shared hosting.
