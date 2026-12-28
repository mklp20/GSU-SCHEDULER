"""Run with: python -m unittest discover -s tests -v"""
import unittest
from itertools import combinations, permutations, product
from pathlib import Path
from scheduler import m1_prereq as m1, m2_logic as m2, m3_exam as m3
from scheduler import m4_route as m4, m5_counting as m5

DATA = Path(__file__).parent.parent / "data"


class TestModules(unittest.TestCase):
    def test_prerequisite_order(self):
        data = m1.load(DATA / "a1_prerequisites.csv")
        r = m1.analyze(data)
        self.assertIsNone(r["cycle"])
        self.assertEqual(len(r["order"]), 12)
        for course, needed in data.items():
            for p in needed:
                self.assertLess(r["order"].index(p), r["order"].index(course))

    def test_cycle_detected(self):
        r = m1.analyze(m1.load(DATA / "a2_cycle_test.csv"))
        self.assertEqual(set(r["cycle"]), {"CS201", "CS202", "CS203"})
        self.assertIn("CS204", r["order"])

    def test_self_prerequisite(self):
        self.assertEqual(m1.analyze({"X": ["X"]})["cycle"], ["X", "X"])

    def test_logic(self):
        names = [m2.classify(m2.truth_table(r[1])[1]) for r in
                 m2.read_rows(DATA / "a3_rules.csv", 2)]
        t, c, x = "Tautology", "Contradiction", "Contingency"
        self.assertEqual(names, [x, t, c, t, x, t, c, x])

    def test_bad_formula(self):
        for bad in ("P &", "(P", "P Q", "Z"):
            with self.assertRaises(ValueError):
                m2.parse(bad)

    def test_exam_slots_brute_force(self):
        graph, edges = m3.conflict_graph(m3.load(DATA / "a4_enrollments.csv"))
        names = sorted(graph)

        def possible(k):
            for colors in product(range(k), repeat=len(names)):
                c = dict(zip(names, colors))
                if all(c[a] != c[b] for a, b in edges):
                    return True
            return False

        _, _, coloring = m3.schedule(graph)
        self.assertFalse(possible(2))
        self.assertTrue(possible(3))
        self.assertEqual(max(coloring.values()), 3)
        self.assertTrue(all(coloring[a] != coloring[b] for a, b in edges))

    def test_routes_brute_force(self):
        g = m4.load(DATA / "a5_campus_map.csv")
        for goal, expected in (("Computer Lab", 450), ("Dormitory", 420)):
            others = [v for v in g if v not in ("Main Gate", goal)]
            lengths = []
            for k in range(len(others) + 1):
                for middle in permutations(others, k):
                    p = ["Main Gate", *middle, goal]
                    if all(b in g[a] for a, b in zip(p, p[1:])):
                        lengths.append(sum(g[a][b] for a, b in zip(p, p[1:])))
            self.assertEqual(min(lengths), expected)
            self.assertEqual(m4.dijkstra(g, "Main Gate", goal)[0], expected)

    def test_mst_brute_force(self):
        g = m4.load(DATA / "a5_campus_map.csv")
        edges = [(a, b, d) for a in g for b, d in g[a].items() if a < b]
        best = []
        for subset in combinations(edges, len(g) - 1):
            small = {v: {} for v in g}
            for a, b, d in subset:
                small[a][b] = small[b][a] = d
            if len(m4.bfs(small, "Main Gate")) == len(g):
                best.append(sum(e[2] for e in subset))
        self.assertEqual(min(best), 960)
        self.assertEqual(sum(e[2] for e in m4.kruskal(g)[0]), 960)

    def test_counting(self):
        got = {r[0]: m5.solve(r[2], m5.parse_inputs(r[3]))[1]
               for r in m5.read_rows(DATA / "a6_counting.csv", 4)}
        self.assertEqual(got, {
            "C1": 6720, "C2": 495, "C3": 420, "C4": 720, "C5": 120, "C6": 240,
            "C7": 1757600, "C8": 1404000, "C9": 20160,
            "C10": {"at_least_one": 59, "none": 1}, "C11": 35,
            "C12": [1, 10, 45, 120, 210, 252, 210, 120, 45, 10, 1]})
        self.assertEqual(len(set(permutations("SCHEDULE"))), got["C9"])

    def test_counting_bad_input(self):
        with self.assertRaises(ValueError):
            m5.permutation(3, 5)


if __name__ == "__main__":
    unittest.main()
