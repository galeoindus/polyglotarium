# LabVIEW

**एक नज़र में (हिंदी):** National Instruments का graphical भाषा — इंस्ट्रुमेंट और industrial test automation का मानक।

| | |
|---|---|
| पहला रिलीज़ | 1986 — National Instruments (Jeff Kodosky) |
| Paradigm | Dataflow, graphical (block diagram), parallel by default |
| Typing | Static, strong; typed wires |
| File extension | `.vi, .lvproj` |

## 1. What it is

LabVIEW programs are block diagrams: nodes connected by wires, where data flowing along a wire triggers execution. It is the standard for test, measurement and control hardware, and its parallel dataflow model suits instrument control naturally.

**Used for:** test and measurement automation, data acquisition, industrial control, hardware-in-the-loop testing, research instrumentation.

## 2. Syntax at a glance

```labview
Block diagram (text equivalent):
  Numeric Constant 0.18  -->  Multiply
  Numeric Constants 1000, 500 --> Add --> Multiply --> Indicator "Total"
```

There is no text syntax: wires carry typed data, loops are structures (For Loop, While Loop), and sub-VIs are functions. Execution order follows data dependencies, not line order.

## 3. Token colours

| Token | Example in LabVIEW | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `(structures) For Loop, While Loop` | #569CD6 blue / #C678DD purple |
| String | `String Constant` | #CE9178 orange / #98C379 green |
| Comment | `Free Label / comment` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `SubVI` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Control` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `wire` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Superb hardware integration; parallel by default; used across industry for decades.

**Weak at:** Expensive licences; hard to version-control; graphical code does not diff well.

## 5. Use it when

- **Use it when:** you automate instruments or industrial test rigs.
- **Avoid when:** general software, web or mobile work.

## 6. Ecosystem

Tools: LabVIEW, NI DAQ hardware, VeriStand, TestStand.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
