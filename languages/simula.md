# Simula

**एक नज़र में (हिंदी):** 1960s की भाषा जिसने classes और objects ईजाद किए — OOP का असली जन्मस्थान।

| | |
|---|---|
| पहला रिलीज़ | 1962 (Simula 67 defined OOP) — Ole-Johan Dahl and Kristen Nygaard, Norwegian Computing Center |
| Paradigm | Object-oriented (classes, inheritance), simulation-oriented |
| Typing | Static |
| File extension | `.sim, .cls` |

## 1. What it is

Simula introduced classes, objects, inheritance and coroutines for discrete-event simulation. Every object-oriented language since — Smalltalk, C++, Java, C# — descends from its ideas.

**Used for:** historical study, discrete-event simulation concepts, teaching the origin of OOP.

## 2. Syntax at a glance

```simula
begin
  class Order(amount); real amount;;
  begin
    real gst; gst := 0.18;
    outreal(amount * (1 + gst))
  end;
  ref(Order) o; o :- new Order(1500)
end
```

`class ... begin ... end`; `:-` creates an object; `ref` is a reference. Nested blocks and `;;` separators look unusual today.

## 3. Token colours

| Token | Example in Simula | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `begin, class, end` | #569CD6 blue / #C678DD purple |
| String | `'text'` | #CE9178 orange / #98C379 green |
| Comment | `! note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `outreal` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `o` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** The origin of OOP and simulation modelling.

**Weak at:** Historical only; no practical ecosystem.

## 5. Use it when

- **Use it when:** you teach the history of object orientation.
- **Avoid when:** production work.

## 6. Ecosystem

Tools: GNU Simula, Portable Simula Revisited.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
