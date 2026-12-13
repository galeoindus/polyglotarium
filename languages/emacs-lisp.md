# Emacs Lisp

**एक नज़र में (हिंदी):** Emacs एडिटर की भाषा — एडिटर को अपने हिसाब से बदलने का सबसे गहरा तरीका।

| | |
|---|---|
| पहला रिलीज़ | 1985 (GNU Emacs) — Richard Stallman and the GNU project |
| Paradigm | Functional with dynamic scoping options, editor-extension oriented |
| Typing | Dynamic; lexical binding opt-in per file |
| File extension | `.el, .elc` |

## 1. What it is

Emacs Lisp is the extension language of GNU Emacs: buffers, windows, modes and keymaps are all Lisp objects you can redefine while the editor runs. Most Emacs configuration is a Lisp program.

**Used for:** Emacs configuration and packages, text processing inside the editor, org-mode workflows, custom tooling.

## 2. Syntax at a glance

```emacs-lisp
(defvar my-gst 0.18)

(defun my-total (amounts)
  (* (apply #'+ amounts) (+ 1 my-gst)))

(message "Total: %.2f" (my-total '(1000 500)))
```

`defun` defines functions; `'` quotes a list so it is data; `message` prints to the echo area. Everything is a buffer operation away.

## 3. Token colours

| Token | Example in Emacs Lisp | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `defun, defvar, let` | #569CD6 blue / #C678DD purple |
| String | `"Total: %.2f"` | #CE9178 orange / #98C379 green |
| Comment | `; note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `my-total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `defcustom` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `my-gst` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Total control over the editor; huge package ecosystem (MELPA).

**Weak at:** Only useful inside Emacs; slow for heavy computation; idiosyncratic.

## 5. Use it when

- **Use it when:** you want to customise or extend Emacs seriously.
- **Avoid when:** any non-Emacs software.

## 6. Ecosystem

Tools: Emacs, MELPA/ELPA, use-package, straight.el.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
