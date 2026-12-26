"""Independent cross-unit regression checks for reference models and graph geometry."""

import unittest
import numpy as np
from optimization_solver.constrained import ConstrainedProblem, GraphicalSolver
from optimization_solver.learning.graph_workspace import GraphWorkspace
from optimization_solver.learning.unit4 import EXAMPLES


class CrossUnitValidation(unittest.TestCase):
    """Verify reference outcomes and exact linear equality rendering."""

    # // Function Name : test_reference_graphs
    # // Description   : Verify Chapter 4 reference outcomes and plotted candidate values.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_reference_graphs(self):
        """Check independently derived objectives and graph data."""
        targets = {
            "Example 4.1": 38,
            "Example 4.2": -0.5,
            "Section 4.3": 7,
            "Exercise 4.2": 75,
            "Exercise 4.3": 1,
            "Exercise 4.4": 8,
            "Exercise 4.5": 400,
            "Exercise 4.8": 600,
            "Exercise 4.9": 2223000 / 7,
            "Exercise 4.10": 150,
        }
        for name, target in targets.items():
            with self.subTest(name=name):
                p = ConstrainedProblem.parse(*EXAMPLES[name])
                r = GraphicalSolver().solve(p)
                self.assertAlmostEqual(r.value, target)
                self.assertTrue(p.feasible(r.point))
                fig = GraphWorkspace().figure(p, r, max(10, 1.2 * max(abs(v) for v in r.point)))
                trace = next(t for t in fig.data if t.name == "Feasible candidates")
                for x, y, value in zip(trace.x, trace.y, trace.customdata):
                    self.assertTrue(p.feasible((x, y)))
                    self.assertAlmostEqual(
                        value, float(p.objective.subs(dict(zip(p.variables, (x, y)))))
                    )
                self.assertTrue(fig.to_json())

    # // Function Name : test_unbounded_ray
    # // Description   : Check a sufficient nonlinear recession certificate and bounded control.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_unbounded_ray(self):
        """Verify Exercise 4.4 minimization without a false finite answer."""
        p = ConstrainedProblem.parse("min", *EXAMPLES["Exercise 4.4"][1:])
        r = GraphicalSolver().solve(p)
        self.assertEqual(r.status, "unbounded")
        self.assertIsNone(r.value)
        for t in (10, 100, 10000):
            self.assertTrue(p.feasible((t, 0)))
        p = ConstrainedProblem.parse("max", "x1", "x1^2+x2^2<=4")
        self.assertEqual(GraphicalSolver().solve(p).status, "candidate")

    # // Function Name : test_equality_geometry
    # // Description   : Verify a feasible segment between plotting grid lines.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_equality_geometry(self):
        """Render a linear equality as a segment rather than an area."""
        p = ConstrainedProblem.parse("max", "x1", "x1+x2=1.3\nx1,x2>=0")
        r = GraphicalSolver().solve(p)
        fig = GraphWorkspace().figure(p, r, 10)
        trace = next(t for t in fig.data if t.name == "Feasible segment or point (clipped)")
        self.assertIsNone(trace.fill)
        for x, y in zip(trace.x, trace.y):
            self.assertTrue(p.feasible((x, y)))
        np.testing.assert_allclose(
            [min(trace.x), max(trace.x), min(trace.y), max(trace.y)],
            [0, 1.3, 0, 1.3],
            atol=1e-9,
        )
