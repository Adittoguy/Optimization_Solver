"""Regression tests for the reusable algebra and graphics workspace."""

import unittest
from optimization_solver.constrained import ConstrainedProblem, GraphicalSolver
from optimization_solver.learning.graph_workspace import GraphWorkspace
from optimization_solver.learning.unit4 import EXAMPLES


class WorkspaceTests(unittest.TestCase):
    """Validate geometry, visibility, and independent objective inspection."""

    # // Function Name : test_polygon
    # // Description   : Exact clipped polygon contains the four textbook vertices.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_polygon(self):
        """Exact clipped polygon contains the four textbook vertices."""
        p = ConstrainedProblem.parse(*EXAMPLES["Exercise 4.2"])
        self.assertEqual(
            set(GraphWorkspace().polygon(p, 20)), {(0, 0), (15, 0), (12, 9), (0, 15)}
        )

    # // Function Name : test_intersections
    # // Description   : Intersect selected lines and reject non-isolated intersections.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_intersections(self):
        """Intersect selected lines and reject non-isolated intersections."""
        p = ConstrainedProblem.parse(*EXAMPLES["Exercise 4.2"])
        w = GraphWorkspace()
        self.assertEqual(w.intersections(p, 0, 1)[0], [(12.0, 9.0)])
        self.assertEqual(w.intersections(p, 0, 0)[0], [])
        p = ConstrainedProblem.parse("max", "x1", "x1=2\n2*x1=4")
        self.assertEqual(w.intersections(p, 0, 1)[0], [])

    # // Function Name : test_visibility
    # // Description   : Hiding constraints changes display, never the feasible polygon.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_visibility(self):
        """Hiding constraints changes display, never the feasible polygon."""
        p = ConstrainedProblem.parse(*EXAMPLES["Exercise 4.2"])
        r = GraphicalSolver().solve(p)
        w = GraphWorkspace()
        f = w.figure(p, r, 20, visible=[], level=75, selected=[(12, 9)], theme="Light")
        names = [t.name for t in f.data]
        self.assertNotIn(p.constraints[0].source, names)
        self.assertIn("Feasible region (clipped)", names)
        self.assertIn("Objective level", names)
        self.assertIn("Inspected points", names)
        self.assertEqual(r.value, 75)
        self.assertEqual(f.layout.dragmode, "pan")
        self.assertTrue(f.to_json())

    # // Function Name : test_curved
    # // Description   : Curved boundaries use sampled shading and keep candidate status.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_curved(self):
        """Curved boundaries use sampled shading and keep candidate status."""
        p = ConstrainedProblem.parse("max", "x1", "x1**2+x2**2<=4")
        r = GraphicalSolver().solve(p)
        w = GraphWorkspace()
        self.assertIsNone(w.polygon(p, 10))
        self.assertIn("Sampled feasible region", [t.name for t in w.figure(p, r, 10).data])
        self.assertEqual(r.status, "candidate")

    # // Function Name : test_infeasible
    # // Description   : Do not shade an empty feasible region.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_infeasible(self):
        """Do not shade an empty feasible region."""
        p = ConstrainedProblem.parse("max", "x1", "x1<=0\nx1>=1")
        r = GraphicalSolver().solve(p)
        w = GraphWorkspace()
        self.assertEqual(w.polygon(p, 10), [])
        self.assertNotIn("Feasible region (clipped)", [t.name for t in w.figure(p, r, 10).data])
