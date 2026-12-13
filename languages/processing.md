# Processing

**एक नज़र में (हिंदी):** visual arts और creative coding का tool — कलाकारों और डिज़ाइनरों के लिए बना, Java पर आधारित।

| | |
|---|---|
| पहला रिलीज़ | 2001 — Casey Reas and Ben Fry |
| Paradigm | Imperative, sketch-based, Java-derived (also p5.js in JavaScript) |
| Typing | Static (Java) in Processing; dynamic in p5.js |
| File extension | `.pde` |

## 1. What it is

Processing wraps Java in a sketch model: `setup()` runs once, `draw()` runs every frame. It made generative art, data visualisation and interaction design accessible to people who are not professional programmers.

**Used for:** generative art, data visualisation, interactive installations, teaching creative coding, prototyping visuals.

## 2. Syntax at a glance

```processing
float gst = 0.18;

void setup() { size(400, 200); }

void draw() {
  background(20);
  float total = (1000 + 500) * (1 + gst);
  text("Total: " + total, 20, 100);
}
```

`setup()` runs once; `draw()` runs about 60 times a second. Drawing functions (`ellipse`, `text`, `line`) take coordinates directly.

## 3. Token colours

| Token | Example in Processing | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `void, float, int` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `setup` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `PApplet` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Fastest route from idea to moving visuals; huge art community.

**Weak at:** Not for production apps; performance limited; Java tooling quirks.

## 5. Use it when

- **Use it when:** you make art, visuals or interactive prototypes.
- **Avoid when:** business applications.

## 6. Ecosystem

Tools: Processing IDE, p5.js (web), Processing for Python (py5).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
