"""Module 1: Prerequisite Checker (relations, partial orders, topological sort)."""
import heapq
from .common import read_rows, split_list


def load(path):
    """Return {course: [prerequisites]}."""
    data = {}
    for row in read_rows(path, 3):
        if row[0] in data:
            raise ValueError(f"duplicate course {row[0]}")
        # A CSV saved with unquoted commas spreads prerequisites over extra cells.
        data[row[0]] = split_list(",".join(row[2:]))
    return data


def transitive_closure(vertices, pairs):
    """Warshall's algorithm: (a,c) is added whenever (a,b) and (b,c) exist."""
    closure = set(pairs)
    for k in vertices:
        for i in vertices:
            if (i, k) in closure:
                closure.update((i, j) for j in vertices if (k, j) in closure)
    return closure


def find_cycle(vertices, succ):
    """Depth-first search; return one cycle as [a, b, ..., a], or None."""
    state, stack = {}, []

    def visit(u):
        state[u] = "active"
        stack.append(u)
        for v in sorted(succ[u]):
            if state.get(v) == "active":
                return stack[stack.index(v):] + [v]
            if v not in state:
                found = visit(v)
                if found:
                    return found
        stack.pop()
        state[u] = "done"
        return None

    for u in sorted(vertices):
        if u not in state:
            found = visit(u)
            if found:
                return found
    return None


def analyze(data):
    """Kahn's topological sort with alphabetical tie-breaking."""
    vertices = sorted(set(data) | {p for ps in data.values() for p in ps})
    pairs = sorted({(p, c) for c, ps in data.items() for p in ps})
    succ = {v: [] for v in vertices}
    indegree = {v: 0 for v in vertices}
    for p, c in pairs:
        succ[p].append(c)
        indegree[c] += 1
    start_degrees = dict(indegree)
    ready = [v for v in vertices if indegree[v] == 0]
    heapq.heapify(ready)
    order, steps = [], []
    while ready:
        u = heapq.heappop(ready)
        order.append(u)
        for v in succ[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                heapq.heappush(ready, v)
        steps.append((u, sorted(ready)))
    closure = transitive_closure(vertices, pairs)
    return {
        "vertices": vertices, "pairs": pairs, "indegree": start_degrees,
        "order": order, "steps": steps, "closure_size": len(closure),
        "external": [v for v in vertices if v not in data],
        "cycle": find_cycle(vertices, succ),
        "blocked": [v for v in vertices if v not in order],
        "irreflexive": all(a != b for a, b in pairs),
        "antisymmetric": all((b, a) not in pairs for a, b in pairs if a != b),
        "transitive": closure == set(pairs),
    }


def report(path):
    r = analyze(load(path))
    print(f"Set of courses ({len(r['vertices'])}): {', '.join(r['vertices'])}")
    print("Relation R = {(p, c) : p is a prerequisite of c}:")
    print("  " + ", ".join(f"({p},{c})" for p, c in r["pairs"]))
    if r["external"]:
        print("Referenced but not listed in this table:", ", ".join(r["external"]))
    print(f"Irreflexive: {r['irreflexive']}  Antisymmetric: {r['antisymmetric']}  "
          f"Transitive: {r['transitive']}")
    print(f"|R| = {len(r['pairs'])}, |transitive closure R+| = {r['closure_size']}")
    print("In-degrees:", ", ".join(f"{v}={d}" for v, d in r["indegree"].items()))
    print("Kahn's algorithm (take the alphabetically first course with in-degree 0):")
    for i, (u, ready) in enumerate(r["steps"], 1):
        print(f"  Step {i:2}: take {u:6} available next: {ready}")
    if r["cycle"]:
        print("INVALID: circular prerequisite detected:", " -> ".join(r["cycle"]))
        print("Courses that can never be ordered:", ", ".join(r["blocked"]))
        print("Courses that can still be ordered:", ", ".join(r["order"]) or "none")
    else:
        print("VALID: R+ is a strict partial order (no cycles).")
        print("Valid course order:", " -> ".join(r["order"]))
