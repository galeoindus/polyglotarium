# ActionScript

**एक नज़र में (हिंदी):** Adobe Flash की भाषा — एक ज़माने में वेब के गेम्स और ऐनिमेशन इसी पर थे। 2020 में Flash खत्म, भाषा भी।

| | |
|---|---|
| पहला रिलीज़ | 1998 (ActionScript 1.0); 3.0 in 2006 — Gary Grossman, Adobe (Macromedia) |
| Paradigm | Object-oriented (AS3), ECMAScript-based |
| Typing | Optional static typing in AS3; dynamic at run time |
| File extension | `.as, .fla` |

## 1. What it is

ActionScript was the language of the Flash platform: vector animation, games and video in the browser before HTML5 existed. AS3 aligned with ECMAScript and added classes, packages and events. Flash Player reached end of life on 31 December 2020.

**Used for:** legacy Flash content, some Adobe AIR desktop and mobile apps, old e-learning courses, preservation projects (Ruffle emulator).

## 2. Syntax at a glance

```actionscript
package {
    public class Billing {
        public static const GST:Number = 0.18;
        public static function total(amounts:Array):Number {
            var sum:Number = 0;
            for each (var a:Number in amounts) sum += a;
            return sum * (1 + GST);
        }
    }
}
```

Packages and classes mirror Java; `var name:Type` declares typed variables; `trace()` prints. Event listeners (`addEventListener`) drive interaction.

## 3. Token colours

| Token | Example in ActionScript | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `package, class, public, static` | #569CD6 blue / #C678DD purple |
| String | `"click"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Billing` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Vector animation and rich media in the browser, for its time.

**Weak at:** Dead platform; security liabilities; no modern tooling.

## 5. Use it when

- **Use it when:** you must maintain or emulate legacy Flash content.
- **Avoid when:** any new project.

## 6. Ecosystem

Legacy: Flash Professional, Animate, Apache Royale, Ruffle (emulation).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
