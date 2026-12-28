"""Module 2: Logic Rule Validator (parser, truth tables, classification)."""
from itertools import product
from .common import read_rows

VARIABLES = "PQRE"
# Alternative spellings are converted to one internal symbol each.
ALIASES = [("<->", "="), ("↔", "="), ("->", ">"), ("→", ">"), ("¬", "~"),
           ("!", "~"), ("∧", "&"), ("^", "&"), ("∨", "|")]
SYMBOL = {"=": "↔", ">": "→", "|": "∨", "&": "∧"}
LEVELS = ["=", ">", "|", "&"]  # lowest precedence first


def parse(text):
    """Recursive-descent parser. Returns a nested tuple (syntax tree)."""
    for old, new in ALIASES:
        text = text.replace(old, new)
    tokens = [ch for ch in text if not ch.isspace()]
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take():
        nonlocal pos
        token = peek()
        pos += 1
        return token

    def binary(level):
        if level == len(LEVELS):
            return unary()
        left = binary(level + 1)
        while peek() == LEVELS[level]:
            op = take()
            # implication is right-associative
            right = binary(level if op == ">" else level + 1)
            left = (op, left, right)
        return left

    def unary():
        token = take()
        if token == "~":
            return ("~", unary())
        if token == "(":
            node = binary(0)
            if take() != ")":
                raise ValueError("missing ')'")
            return node
        if token is not None and token in VARIABLES:
            return token
        raise ValueError(f"unexpected symbol {token!r}")

    tree = binary(0)
    if pos != len(tokens):
        raise ValueError(f"unexpected symbol {peek()!r}")
    return tree


def show(node, top=True):
    """Turn a syntax tree back into readable notation."""
    if isinstance(node, str):
        return node
    if node[0] == "~":
        return "¬" + show(node[1], False)
    text = f"{show(node[1], False)} {SYMBOL[node[0]]} {show(node[2], False)}"
    return text if top else f"({text})"


def evaluate(node, values):
    if isinstance(node, str):
        return values[node]
    if node[0] == "~":
        return not evaluate(node[1], values)
    a, b = evaluate(node[1], values), evaluate(node[2], values)
    return {"&": a and b, "|": a or b, ">": (not a) or b, "=": a == b}[node[0]]


def subformulas(node, found=None):
    """All compound parts, inner ones first: these are the working columns."""
    found = [] if found is None else found
    if not isinstance(node, str):
        for child in node[1:]:
            subformulas(child, found)
        if node not in found:
            found.append(node)
    return found


def truth_table(statement):
    tree = parse(statement)
    columns = subformulas(tree) or [tree]
    rows = []
    for combo in product([True, False], repeat=len(VARIABLES)):
        values = dict(zip(VARIABLES, combo))
        rows.append((combo, [evaluate(c, values) for c in columns]))
    return columns, rows


def classify(rows):
    final = [results[-1] for _, results in rows]
    if all(final):
        return "Tautology"
    if not any(final):
        return "Contradiction"
    return "Contingency"


def report(path):
    tf = lambda b: "T" if b else "F"
    for row in read_rows(path, 2):
        name, statement = row[0], row[1]
        columns, rows = truth_table(statement)
        headers = list(VARIABLES) + [show(c) for c in columns]
        widths = [max(len(h), 1) for h in headers]
        print(f"\n{name}: {show(columns[-1])}")
        print(" | ".join(h.center(w) for h, w in zip(headers, widths)))
        for combo, results in rows:
            print(" | ".join(tf(v).center(w) for v, w in zip(list(combo) + results, widths)))
        true_count = sum(res[-1] for _, res in rows)
        print(f"True in {true_count} of {len(rows)} rows => {classify(rows)}")
