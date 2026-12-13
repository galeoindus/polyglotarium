# NetLogo

**एक नज़र में (हिंदी):** agent-based modelling की भाषा — हज़ारों 'turtles' को rules दो, पूरा simulation चल जाता है।

| | |
|---|---|
| पहला रिलीज़ | 1999 — Uri Wilensky, Northwestern University (Center for Connected Learning) |
| Paradigm | Agent-based simulation, declarative rules per agent |
| Typing | Dynamic |
| File extension | `.nlogo, .nlogox` |

## 1. What it is

NetLogo models complex systems: you define agents (turtles, patches, links) and their local rules, then watch global behaviour emerge. It is a standard tool in epidemiology, ecology, economics and social science teaching.

**Used for:** epidemic and ecology simulation, social science modelling, complexity teaching, urban and traffic models, research prototyping.

## 2. Syntax at a glance

```netlogo
globals [gst]
to setup
  set gst 0.18
  create-turtles 100 [ setxy random-xcor random-ycor ]
end

to-report total-amount
  report sum [amount] of turtles * (1 + gst)
end
```

`to ... end` defines procedures. Agents run their own rules; `ask turtles [ ... ]` applies a block to every agent. Everything is visualised in the world view.

## 3. Token colours

| Token | Example in NetLogo | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `to, end, ask` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `; note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `sum` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `turtles` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `gst` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** The fastest way to build an agent-based model with visual output.

**Weak at:** Not for production systems; performance limits with very large populations.

## 5. Use it when

- **Use it when:** you model emergent behaviour in complex systems.
- **Avoid when:** application development.

## 6. Ecosystem

Tools: NetLogo desktop, NetLogo Web, HubNet, BehaviourSpace.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
