"""Typed model of encounters (.enc) — the trigger + statement DSL.

Grammar (docs/quickref/encounters-dsl.md):
  encounter <Name> ["<Display>"] on <Trigger>([args]) { <statement or label>* }
  statement := name [(args)] [block] | end; | goto [_label|end]; | _Label: { … }
Block statements carry { … } bodies (popup/group/movePieces/parallel/spawnPiece/
spawnInteractable and editor-normalized `if`), option/else sub-blocks inside popup.

Validation is structural: trigger/statement vocab, label + goto resolution, unique
encounter names, option arg names. Semantic behavior stays game-side.
Editor coordinate comments (`// @x,y`) are kept per node for round-trip info.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import engine_vocab as V
from .campaign import _Problems

_TOKEN = re.compile(r"""
    (?P<comment>\#[^\n]*|//[^\n]*)
  | (?P<string>"(?:\\.|[^"\\])*")
  | (?P<number>-?\d+(?:\.\d+)?)
  | (?P<name>[A-Za-z_][A-Za-z0-9_.]*)
  | (?P<punct>[{}\[\](),:;])
  | (?P<space>\s+)
""", re.X)


@dataclass
class Token:
    kind: str
    text: str
    line: int
    col: int
    comment: str | None = None


def lex(text: str, path: str, probs: _Problems) -> list[Token]:
    toks: list[Token] = []
    line, col = 1, 1
    pos = 0
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m:
            probs.error(path, f"lexing: unexpected character {text[pos]!r} at line {line}")
            pos += 1
            col += 1
            continue
        kind = m.lastgroup or ""
        s = m.group(0)
        if kind != "space":
            toks.append(Token(kind, s, line, col))
        line += s.count("\n")
        col = len(s) - s.rfind("\n") if "\n" in s else col + len(s)
        pos += len(s)
    return toks


@dataclass
class Node:
    """Generic statement node: name, args, children block, goto target, trailing comment."""
    name: str
    args: list[tuple[str, str]] = field(default_factory=list)   # (key, value-token-text)
    children: list["Node"] = field(default_factory=list)
    goto: str | None = None
    label: str | None = None
    coord: str | None = None
    line: int = 0
    else_children: list["Node"] | None = None


@dataclass
class Encounter:
    name: str
    display: str | None
    trigger: str
    trigger_args: list[tuple[str, str]]
    body: list[Node]
    labels: set[str] = field(default_factory=set)


class _Parser:
    def __init__(self, toks: list[Token], path: str, probs: _Problems) -> None:
        self.toks = toks
        self.i = 0
        self.path = path
        self.probs = probs

    def peek(self) -> Token | None:
        return self.toks[self.i] if self.i < len(self.toks) else None

    def next(self) -> Token | None:
        t = self.peek()
        self.i += 1
        return t

    def expect(self, kind: str, text: str | None = None) -> Token | None:
        t = self.next()
        if t is None or t.kind != kind or (text is not None and t.text != text):
            got = t.text if t else "EOF"
            self.probs.error(self.path, f"parse: expected {text or kind}, got {got!r} "
                                        f"(line {t.line if t else '?'})")
            return None
        return t

    def trailing_coord(self, node: Node) -> None:
        # attach the trailing `// @x,y` comment (if any) of the *previous* token
        if self.i > 0 and self.toks[self.i - 1].comment:
            node.coord = self.toks[self.i - 1].comment

    def parse_encounters(self) -> list[Encounter]:
        out: list[Encounter] = []
        while self.peek() is not None:
            t = self.expect("name", "encounter")
            if t is None:
                break
            name = (self.expect("name") or t)
            enc_name = name.text
            display = None
            if self.peek() and self.peek().kind == "string":
                display = self.next() and self.toks[self.i - 1].text
            on = self.expect("name", "on")
            trig = self.peek()
            trip = self.next()
            trig_name = trip.text if trip else ""
            trig_args: list[tuple[str, str]] = []
            if self.peek() and self.peek().text == "(":
                self.next()
                trig_args = self._args()
            self.expect("punct", "{")
            body = self._block_stmts(enc_name)
            if display is None:
                # E5a [probe Problems panel]: "This Event has no name. Give it a name."
                self.probs.error(f"{self.path} encounter {enc_name}",
                                "event has no display name "
                                "(editor: 'This Event has no name. Give it a name.')")
            if all(n.name == "end" and not getattr(n, "children", None)
                   for n in body) or not body:
                # E6 [probe Problems panel]: "Nothing happens when this runs."
                self.probs.error(f"{self.path} encounter {enc_name}",
                                "encounter body does nothing (only end;) — editor: "
                                "'Nothing happens when this runs. Connect a Node to the start.'")
            out.append(Encounter(enc_name, display, trig_name, trig_args, body))
        return out

    def _args(self) -> list[tuple[str, str]]:
        """Parse `key: value, key: value` until ')'. Values are raw token texts."""
        args: list[tuple[str, str]] = []
        while True:
            t = self.next()
            if t is None:
                self.probs.error(self.path, "parse: args hit EOF")
                return args
            if t.text == ")":
                return args
            if t.kind != "name":
                self.probs.error(self.path, f"parse: arg name expected, got {t.text!r}")
                if t.text == ",":
                    continue
                continue
            key = t.text
            self.expect("punct", ":")
            val_tok = self.next()
            val = val_tok.text if val_tok else ""
            if val == "[":
                depth = 1
                while depth:
                    v2 = self.next()
                    if v2 is None:
                        break
                    if v2.text == "[":
                        depth += 1
                    elif v2.text == "]":
                        depth -= 1
                    if v2.kind != "space":
                        val += v2.text
            args.append((key, val))
            t2 = self.peek()
            if t2 and t2.text == ",":
                self.next()

    def _block_stmts(self, enc_name: str) -> list[Node]:
        nodes: list[Node] = []
        while True:
            t = self.next()
            if t is None:
                self.probs.error(self.path, f"encounter {enc_name}: unterminated block (EOF)")
                return nodes
            if t.text == "}":
                return nodes
            if t.kind == "space" or (t.kind == "comment"):
                continue
            if t.kind == "name" and self.peek() and self.peek().text == ":":
                self.next()  # ':'
                node = Node(name="", label=t.text)
                nodes.append(node)
                self.expect("punct", "{")
                node.children = self._block_stmts(enc_name)
                self.trailing_coord(node)
                continue
            if t.kind != "name":
                self.probs.error(self.path,
                                 f"encounter {enc_name}: parse: unexpected {t.text!r} (line {t.line})")
                continue
            node = Node(name=t.text, line=t.line)
            self.trailing_coord(node)

            # `if <cond>(args) { … } [else { … }]` or `if <cond>(args) goto <target>;`
            if node.name == "if":
                cond = self.next()
                cond_name = cond.text if cond else ""
                if cond_name not in V.CONDITION_STATEMENTS:
                    self.probs.error(self.path,
                                     f"encounter {enc_name}: if-condition {cond_name!r} "
                                     f"unobserved (line {t.line})")
                if self.peek() and self.peek().text == "(":
                    self.next()
                    node.args = self._args()
                nxt = self.peek()
                if nxt and nxt.text == "{":
                    self.next()
                    node.children = self._block_stmts(enc_name)
                    self.trailing_coord(node)
                elif nxt and nxt.kind == "name" and nxt.text == "goto":
                    self.next()
                    tgt = self.next()
                    node.goto = tgt.text if tgt else ""
                    if self.peek() and self.peek().text == ";":
                        self.next()
                elif nxt and nxt.kind == "name":
                    # old-form condition without a goto keyword — treat the name as target
                    tgt = self.next()
                    node.goto = tgt.text if tgt else ""
                    if self.peek() and self.peek().text == ";":
                        self.next()
                else:
                    self.probs.error(self.path, f"encounter {enc_name}: if without goto/block "
                                                f"(line {t.line})")
                nodes.append(node)
                self._post(node, enc_name)
                continue

            # bare `goto <target>;`
            if node.name == "goto":
                tgt = self.next()
                node.goto = tgt.text if tgt else ""
                if self.peek() and self.peek().text == ";":
                    self.next()
                nodes.append(node)
                continue

            nxt = self.peek()
            if nxt and nxt.text == "(":
                self.next()
                node.args = self._args()
            nxt = self.peek()
            if nxt and nxt.text == "{":
                self.next()
                node.children = self._block_stmts(enc_name)
                self.trailing_coord(node)
                # editor-normalized else: pattern is sibling "} else {"? no — else appears
                # inside the block: after an option block's '}' the token 'else' follows.
            elif nxt and nxt.text == ";":
                self.next()
            elif node.name == "end" and not node.args:
                pass
            else:
                self.probs.error(self.path,
                                 f"encounter {enc_name}: statement {node.name!r} is neither "
                                 f"semicolon- nor block-terminated (line {t.line})")
            nodes.append(node)
            self._post(node, enc_name)

    def _post(self, node: Node, enc_name: str) -> None:
        """Post-statement checks: else-clause attachment and goto/label/known-name checks."""
        if node.children and node.name in ("if", "popup"):
            nxt = self.peek()
            if nxt and (nxt.kind == "name" and nxt.text == "else"):
                pass  # else handled above as sibling token inside parent block
        if node.name == "goto":
            if not node.args:
                target = self.peek()
                if target and target.kind == "name":
                    tgt = self.next()
                    node.goto = tgt.text if tgt else ""
                    self.trailing_coord(node)
                    if self.peek() and self.peek().text == ";":
                        self.next()
                else:
                    self.probs.error(self.path, f"{enc_name}: goto without a target")
            else:
                # goto captured as args? normal forms have bare target
                node.goto = node.args[0][1]
        # attach else: if next raw token is 'else' (name) followed by '{' and the *previous*
        # sibling ended with a block — merge into node.else_children
        nxt = self.peek()
        if nxt and nxt.kind == "name" and nxt.text == "else" and node.name in ("if", "popup", "option"):
            self.next()  # swallow 'else'
            self.trailing_coord(node)
            self.expect("punct", "{")
            node.else_children = self._block_stmts(enc_name)
        if node.name == "option" and not any(k == "text" for k, _ in node.args):
            self.probs.error(self.path, f"{enc_name}: popup option without text:")
        if (node.name not in V.STATEMENTS and node.name not in V.BLOCK_STATEMENTS
                and node.name not in ("option",)):
            self.probs.error(self.path,
                             f"{enc_name}: unproven statement {node.name!r} (line {node.line})")


def _walk_all(nodes: list):
    """Yield every node in the tree, including label blocks and else bodies."""
    for n in nodes:
        yield n
        if n.children:
            yield from _walk_all(n.children)
        if n.else_children:
            yield from _walk_all(n.else_children)


def _check_popup_rules(nodes: list, path: str, enc_name: str, probs: _Problems) -> None:
    """Engine structural rules (learned from loader failures; each = a Player.log rule):

    E1 "popup has no end entries": inside a popup, a statement that is not
        `option` may not follow an option chain — the popup body must close
        immediately after (i.e. its tail after the last option is empty).
    E2 every option body AND else body ends with `end` or `goto` as its last
        statement (sample corpus invariant).
    """
    def check_block(block, in_popup):
        seen_option = False
        for n in block:
            if in_popup and n.name == "option":
                seen_option = True
            elif in_popup and seen_option:
                probs.error(path, f"[{enc_name}] 'popup has no end entries' rule: "
                                  f"statement {n.name!r} inside popup after its "
                                  "option chain (line {0}); popup must close after "
                                  "options".replace("{0}", str(n.line)))
            if in_popup and n.name == "page" and seen_option:
                probs.error(path, f"[{enc_name}] page inside popup after options "
                                  f"(line {n.line})")
            if n.name == "option":
                if n.children:
                    _last_terminator(n.children, n, f"{enc_name} option", path, probs)
                if n.else_children:
                    _last_terminator(n.else_children, n, f"{enc_name} option-else", path, probs)
            if n.children:
                check_block(n.children, in_popup or n.name == "popup")
            if n.else_children:
                check_block(n.else_children, in_popup)

    def _last_terminator(children, owner, what, path, probs):
        body = [c for c in children if not c.label and c.name != "comment"]
        if not body or body[-1].name not in ("end", "goto"):
            probs.error(path, f"[{enc_name}] {what} (line {owner.line}) must end "
                              "with an `end;` or `goto` statement")

    # walk encounter bodies (labels, if-blocks, popup blocks)
    stack = [n for n in nodes]
    while stack:
        n = stack.pop(0)
        if n.label or n.name in ("group", "comment"):
            if n.children:
                stack.extend(n.children)
            continue
        if n.children:
            check_block(n.children, n.name == "popup")
            stack.extend(n.children)
        if n.else_children:
            check_block(n.else_children, False)
            stack.extend(n.else_children)


def _check_consecutive_commas(toks, path, probs):
    prev = None
    for t in toks:
        if t.kind == "punct" and t.text == "," and prev is not None \
                and prev.kind == "punct" and prev.text == ",":
            probs.error(path, f"consecutive ',' in arg list (line {t.line}) "
                              "(engine: Line N needs a value).")
        prev = t


def parse_encounter_file(text: str, path: str, probs: _Problems) -> list[Encounter]:
    # E11 [Galath Problems panel Dec 27, promoted to ERROR per user]:
    # "Page 1 is 420 characters long, but the popup has room for 350.
    # Shorten it." A page over 350 characters overflows the popup UI.
    for i, ln in enumerate(text.splitlines(), 1):
        m = re.search(r"page\(text: \"(.*)\"\)", ln)
        if m and len(m.group(1)) > 350:
            probs.error(path, f"line {i}: page text is {len(m.group(1))} chars "
                             "(popup room: 350) — shorten it")
    # E10 [ShapeProbe Dec 27]: `faceEachOther()` plus a goto-loop inside an
    # option body orphans every such option (3 editor warnings each).
    # Proven matrix: ShapeH 2 gotos→6, ShapeK 1 goto→3, ShapeL no
    # faceEachOther→clean, ShapeM no option-goto (inline end)→clean.
    # Fix: drop faceEachOther from loop counters, or end options inline.
    lines = text.splitlines()
    has_face = any("faceEachOther" in ln for ln in lines)
    if has_face:
        import re as _re
        depth_opt = 0
        for i, ln in enumerate(lines, 1):
            body = ln.split("//")[0].rstrip()
            if _re.match(r"\s*option\(", body):
                depth_opt += 1
            if _re.match(r"\s*goto\s+_", body) and depth_opt > 0:
                probs.error(path, f"line {i}: option body goto + faceEachOther() "
                                 "orphans this node (editor x3) — drop "
                                 "faceEachOther or end the option inline")
    
    # E3 [editor Problems panel Dec 27]: the editor has no `else` node type
    # ("uses a Node type the Editor doesn't know: else"); the loader tolerates
    # it after option blocks but the wire graph flags every else body as an
    # orphan ("This Node never runs"). Proven alternative: locked options
    # (requires:/check:) carry failure semantics; forward labels carry flow.
    for i, line in enumerate(text.splitlines(), 1):
        if re.search(r"\belse\s*\{", line):
            probs.error(path, f"line {i}: else block — the editor has no else "
                              "node; use locked options or a forward label")

    toks = lex(text, path, probs)
    _check_consecutive_commas(toks, path, probs)
    p = _Parser(toks, path, probs)
    encs = p.parse_encounters()
    for enc in encs:
        for n in enc.body:
            if n.label:
                enc.labels.add(n.label)
        _walk_labels(enc, enc.body)
        _check_popup_rules(enc.body, path, enc.name, probs)
    return encs


def _walk_labels(enc: Encounter, nodes: list[Node]) -> None:
    for n in nodes:
        if n.label:
            enc.labels.add(n.label)
        if n.children:
            _walk_labels(enc, n.children)
        if n.else_children:
            _walk_labels(enc, n.else_children)


def validate_encounters(encs: list[Encounter], path: str, probs: _Problems) -> None:
    names: set[str] = set()
    for enc in encs:
        if enc.name in names:
            probs.error(path, f"duplicate encounter {enc.name!r}")
        names.add(enc.name)
    def walk(nodes: list[Node]) -> None:
        for n in nodes:
            if n.name == "goto" and n.goto and n.goto != "end" and n.goto not in enc.labels:
                probs.error(path, f"encounter {enc.name}: goto _{n.goto} names no label")
            walk(n.children)
            walk(n.else_children or [])
    for enc in encs:
        walk(enc.body)
