# Haxe

**एक नज़र में (हिंदी):** एक भाषा, कई प्लेटफ़ॉर्म — एक ही कोड से iOS, Android, वेब, डेस्कटॉप और गेम कंसोल।

| | |
|---|---|
| पहला रिलीज़ | 2005 — Nicolas Cannasse |
| Paradigm | Multi-paradigm: object-oriented, functional, with macros |
| Typing | Static, strong, with type inference |
| File extension | `.hx, .hxml` |

## 1. What it is

Haxe compiles one codebase to JavaScript, C++, C#, Java, Python, PHP, Lua, HashLink and more. Games (via HaxeFlixel, Heaps) and cross-platform tools are its main users.

**Used for:** cross-platform games, mobile and desktop apps, web apps, tooling that must run everywhere.

## 2. Syntax at a glance

```haxe
class Billing {
  static inline var GST = 0.18;

  static function total(amounts:Array<Float>):Float {
    var sum = 0.0;
    for (a in amounts) sum += a;
    return sum * (1 + GST);
  }
}
```

Types are inferred but can be declared. `inline` constants are compile-time. The same source targets many runtimes, chosen by a `.hxml` build file.

## 3. Token colours

| Token | Example in Haxe | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `class, static, function` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Billing` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Genuine write-once, run-anywhere with static types.

**Weak at:** Small community; debugging differs per target; ecosystem fragmented.

## 5. Use it when

- **Use it when:** you need one codebase on many platforms, especially games.
- **Avoid when:** single-platform work where the native language is better.

## 6. Ecosystem

Tools: Haxe compiler, Haxelib, HaxeFlixel, Heaps, OpenFL.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
