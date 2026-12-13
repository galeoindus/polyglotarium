# Hack

**एक नज़र में (हिंदी):** Facebook का typed PHP — PHP के साथ-साथ चलता है, पर types और तेज़ runtime देता है।

| | |
|---|---|
| पहला रिलीज़ | 2014 — Facebook (Meta) |
| Paradigm | Object-oriented, functional features, gradual typing over PHP |
| Typing | Static, gradual; checked by the Hack type checker (HHVM) |
| File extension | `.hack, .php, .hackpartial` |

## 1. What it is

Hack is a dialect of PHP with static types, generics, shapes and async support, running on HHVM. It interoperates with existing PHP code, which is how Meta migrated a very large codebase gradually.

**Used for:** large PHP-scale web backends, Meta-internal systems, codebases needing types without a rewrite.

## 2. Syntax at a glance

```hack
<?hh
const float GST = 0.18;

function total(vec<float> $amounts): float {
  return array_sum($amounts) * (1.0 + GST);
}
```

`<?hh` opens a Hack file. Type annotations are mandatory in strict mode. `vec`, `dict` and `keyset` are the modern collections.

## 3. Token colours

| Token | Example in Hack | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `function, const, vec` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `array_sum` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `float` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Real types on a PHP-shaped codebase; fast HHVM runtime; async support.

**Weak at:** Almost only used at Meta and a few large shops; small ecosystem.

## 5. Use it when

- **Use it when:** you maintain a large PHP codebase and need gradual typing.
- **Avoid when:** new small projects — plain PHP or TypeScript is easier.

## 6. Ecosystem

Tools: HHVM, hh_client type checker, Hack VS Code extension.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
