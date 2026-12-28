"""Module 4: Route Finder (Dijkstra, Kruskal, BFS, DFS)."""
import heapq
from collections import deque
from .common import read_rows


def load(path):
    graph = {}
    for row in read_rows(path, 3):
        a, b, d = row[0], row[1], int(row[2])
        if d < 0:
            raise ValueError("distances must not be negative")
        graph.setdefault(a, {})[b] = d
        graph.setdefault(b, {})[a] = d
    return graph


def dijkstra(graph, start, goal):
    """Return (distance, path, steps). Distance is None if unreachable."""
    for name in (start, goal):
        if name not in graph:
            raise ValueError(f"unknown location: {name}")
    dist, previous, done, steps = {start: 0}, {}, set(), []
    queue = [(0, start)]
    while queue:
        d, u = heapq.heappop(queue)
        if u in done:
            continue
        done.add(u)
        updates = []
        for v in sorted(graph[u]):
            new = d + graph[u][v]
            if v not in done and new < dist.get(v, float("inf")):
                dist[v], previous[v] = new, u
                heapq.heappush(queue, (new, v))
                updates.append(f"{v}={new}")
        steps.append((u, d, updates))
        if u == goal:
            path = [goal]
            while path[-1] != start:
                path.append(previous[path[-1]])
            return d, path[::-1], steps
    return None, [], steps


def kruskal(graph):
    """Take edges from shortest to longest, skipping those that close a cycle."""
    parent = {v: v for v in graph}

    def find(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v

    edges = sorted((d, a, b) for a in graph for b, d in graph[a].items() if a < b)
    tree, steps = [], []
    for d, a, b in edges:
        ra, rb = find(a), find(b)
        accept = ra != rb
        if accept:
            parent[ra] = rb
            tree.append((a, b, d))
        steps.append((a, b, d, accept))
        if len(tree) == len(graph) - 1:
            break
    return tree, steps


def bfs(graph, start):
    seen, order, queue = {start}, [], deque([start])
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in sorted(graph[u], key=str.casefold):
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return order


def dfs(graph, start):
    order = []

    def visit(u):
        order.append(u)
        for v in sorted(graph[u], key=str.casefold):
            if v not in order:
                visit(v)

    visit(start)
    return order


def show_path(graph, start, goal):
    d, path, steps = dijkstra(graph, start, goal)
    print(f"\nDijkstra from {start} to {goal}:")
    for u, du, updates in steps:
        print(f"  settle {u} ({du} m); update: {', '.join(updates) or 'none'}")
    if d is None:
        print("No path exists.")
        return
    legs = " + ".join(str(graph[a][b]) for a, b in zip(path, path[1:])) or "0"
    print(f"Shortest path: {' -> '.join(path)}")
    print(f"Distance: {legs} = {d} m")


def report(path, pairs=(("Main Gate", "Computer Lab"), ("Main Gate", "Dormitory")),
           root="Main Gate"):
    graph = load(path)
    for start, goal in pairs:
        show_path(graph, start, goal)
    tree, steps = kruskal(graph)
    print("\nKruskal's minimum spanning tree:")
    for a, b, d, ok in steps:
        print(f"  {d:4} m  {a} - {b}: {'ACCEPT' if ok else 'reject (cycle)'}")
    if len(tree) != len(graph) - 1:
        print("Map is disconnected; result is a spanning forest.")
    print(f"Total = {' + '.join(str(d) for *_, d in tree)} = {sum(d for *_, d in tree)} m")
    if root in graph:
        print(f"\nBFS from {root}: {' -> '.join(bfs(graph, root))}")
        print(f"DFS from {root}: {' -> '.join(dfs(graph, root))}")
