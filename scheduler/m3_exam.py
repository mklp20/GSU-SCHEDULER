"""Module 3: Exam Scheduler (conflict graph and exact graph coloring)."""
from itertools import combinations
from .common import read_rows, split_list


def load(path):
    return {r[0]: split_list(",".join(r[1:])) for r in read_rows(path, 2)}


def conflict_graph(enrollments):
    graph, reasons = {}, {}
    for student, subjects in enrollments.items():
        for s in subjects:
            graph.setdefault(s, set())
        for a, b in combinations(sorted(set(subjects)), 2):
            graph[a].add(b)
            graph[b].add(a)
            reasons.setdefault((a, b), []).append(student)
    return graph, reasons


def largest_clique(graph):
    """Bron-Kerbosch search. A clique of size w needs at least w colors."""
    best = []

    def expand(clique, candidates, excluded):
        nonlocal best
        if not candidates and not excluded:
            if len(clique) > len(best):
                best = sorted(clique)
            return
        for v in sorted(candidates):
            expand(clique + [v], candidates & graph[v], excluded & graph[v])
            candidates = candidates - {v}
            excluded = excluded | {v}

    expand([], set(graph), set())
    return best


def try_coloring(graph, k):
    """Backtracking: return a proper coloring with at most k colors, or None."""
    color = {}

    def pick():
        # DSATUR rule: most distinct neighbor colors, then degree, then name
        return min((v for v in graph if v not in color),
                   key=lambda v: (-len({color[n] for n in graph[v] if n in color}),
                                  -len(graph[v]), v))

    def solve():
        if len(color) == len(graph):
            return True
        v = pick()
        used = {color[n] for n in graph[v] if n in color}
        # allowing only one new color avoids re-testing renamed colorings
        limit = min(k, max(color.values(), default=0) + 1)
        for c in range(1, limit + 1):
            if c not in used:
                color[v] = c
                if solve():
                    return True
                del color[v]
        return False

    return dict(color) if solve() else None


def schedule(graph):
    """Try k = clique size, clique size + 1, ... The first success is optimal."""
    clique = largest_clique(graph)
    attempts = []
    for k in range(max(1, len(clique)), len(graph) + 1):
        coloring = try_coloring(graph, k)
        attempts.append((k, coloring is not None))
        if coloring:
            return clique, attempts, coloring
    return clique, attempts, {}


def report(path):
    graph, reasons = conflict_graph(load(path))
    print(f"Conflict graph: {len(graph)} subjects, {len(reasons)} conflict edges")
    for (a, b), students in sorted(reasons.items()):
        print(f"  {a:8} -- {b:8} (shared by {', '.join(students)})")
    print("Degrees:", ", ".join(f"{v}={len(graph[v])}" for v in sorted(graph)))
    clique, attempts, coloring = schedule(graph)
    print(f"Largest clique (lower bound {len(clique)}): {', '.join(clique)}")
    for k, ok in attempts:
        print(f"  Backtracking with {k} slot(s): {'success' if ok else 'impossible'}")
    slots = max(coloring.values(), default=0)
    print(f"Minimum number of time slots = {slots}")
    for c in range(1, slots + 1):
        print(f"  Slot {c}: {', '.join(sorted(v for v in graph if coloring[v] == c))}")
    bad = [(a, b) for a, b in reasons if coloring[a] == coloring[b]]
    print("Verification: conflicting pairs in the same slot =", len(bad))
