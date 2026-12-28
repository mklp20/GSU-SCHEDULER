"""Module 5: Counting Calculator. Each function returns (formula text, answer)."""
from collections import Counter
from math import comb, factorial, perm, prod
from .common import read_rows


def require(condition, message):
    if not condition:
        raise ValueError(message)


def permutation(n, r):
    require(0 <= r <= n, "need 0 <= r <= n")
    return f"P({n},{r}) = {n}!/({n}-{r})!", perm(n, r)


def combination(n, r):
    require(0 <= r <= n, "need 0 <= r <= n")
    return f"C({n},{r}) = {n}!/({r}! {n - r}!)", comb(n, r)


def committee_min(first, second, size, min_first):
    require(min(first, second, size, min_first) >= 0, "values must not be negative")
    ks = [k for k in range(min_first, min(first, size) + 1) if size - k <= second]
    terms = [comb(first, k) * comb(second, size - k) for k in ks]
    text = " + ".join(f"C({first},{k})C({second},{size - k})" for k in ks) or "no valid case"
    return f"{text} = {' + '.join(map(str, terms)) or 0}", sum(terms)


def row(n):
    require(n >= 0, "n must not be negative")
    return f"{n}!", factorial(n)


def circle(n):
    require(n >= 1, "n must be at least 1")
    return f"({n}-1)!", factorial(n - 1)


def adjacent(n):
    require(n >= 2, "n must be at least 2")
    return f"2! x ({n}-1)!", 2 * factorial(n - 1)


def codes_repeat(letters, digits):
    require(min(letters, digits) >= 0, "values must not be negative")
    return f"26^{letters} x 10^{digits}", 26 ** letters * 10 ** digits


def codes_norepeat(letters, digits):
    require(0 <= letters <= 26 and 0 <= digits <= 10, "too many symbols to avoid repeats")
    return f"P(26,{letters}) x P(10,{digits})", perm(26, letters) * perm(10, digits)


def word(word):
    letters = [c for c in word.upper() if c.isalpha()]
    require(letters, "word has no letters")
    repeats = {c: k for c, k in Counter(letters).items() if k > 1}
    below = " ".join(f"{k}!({c})" for c, k in repeats.items()) or "1"
    return (f"{len(letters)}! / {below}",
            factorial(len(letters)) // prod(factorial(k) for k in repeats.values()))


def inclusion_exclusion(total, a, b, c, ab, ac, bc, abc):
    # sizes of the 7 regions of the Venn diagram; none may be negative
    regions = [a - ab - ac + abc, b - ab - bc + abc, c - ac - bc + abc,
               ab - abc, ac - abc, bc - abc, abc]
    require(min(regions) >= 0 and sum(regions) <= total, "inconsistent set sizes")
    union = a + b + c - ab - ac - bc + abc
    return (f"|AuBuC| = {a}+{b}+{c}-{ab}-{ac}-{bc}+{abc} = {union}; "
            f"none = {total}-{union}"), {"at_least_one": union, "none": total - union}


def binomial(n, x, y):
    require(x >= 0 and y >= 0 and x + y == n, "exponents must add up to n")
    return f"C({n},{y}) = {n}!/({x}! {y}!)", comb(n, y)


def pascal(row):
    require(row >= 0, "row must not be negative")
    current = [1]
    for _ in range(row):
        current = [1] + [a + b for a, b in zip(current, current[1:])] + [1]
    return "C(n,k) = C(n-1,k-1) + C(n-1,k), starting at row 0", current


SOLVERS = {f.__name__: f for f in (
    permutation, combination, committee_min, row, circle, adjacent, codes_repeat,
    codes_norepeat, word, inclusion_exclusion, binomial, pascal)}


def parse_inputs(text):
    values = {}
    for part in text.split(";"):
        key, value = (s.strip() for s in part.split("=", 1))
        values[key] = value if key == "word" else int(value)
    return values


def solve(kind, values):
    require(kind in SOLVERS, f"unknown problem type: {kind}")
    return SOLVERS[kind](**values)


def report(path):
    for r in read_rows(path, 4):
        pid, topic, kind, inputs = r[:4]
        print(f"\n{pid} {topic}  [inputs: {inputs}]")
        try:
            formula, answer = solve(kind, parse_inputs(inputs))
            if isinstance(answer, dict):
                answer = f"at least one = {answer['at_least_one']}, none = {answer['none']}"
            print(f"  Formula: {formula}\n  Answer : {answer}")
        except (ValueError, TypeError) as e:
            print("  Input error:", e)


def interactive():
    """Ask the user for a problem type and its numbers."""
    names = list(SOLVERS)
    for i, name in enumerate(names, 1):
        print(f"{i:2}. {name}")
    try:
        number = int(input("Type number: "))
        require(1 <= number <= len(names), f"choose a number from 1 to {len(names)}")
        kind = names[number - 1]
        code = SOLVERS[kind].__code__
        values = {}
        for arg in code.co_varnames[:code.co_argcount]:
            text = input(f"  {arg} = ").strip()
            values[arg] = text if arg == "word" else int(text)
        formula, answer = solve(kind, values)
        print(f"Formula: {formula}\nAnswer : {answer}")
    except (ValueError, IndexError) as e:
        print("Input error:", e)
