"""Regression tests for shared constraints and graphical cases."""

import unittest
from optimization_solver.constrained import ConstrainedProblem, GraphicalSolver
from optimization_solver.learning.unit4 import EXAMPLES, UnitFourLab


class GraphicalTests(unittest.TestCase):
    """Check textbook outcomes and explicit unsupported cases."""

    # // Function Name : test_examples
    # // Description   : Verify linear and nonlinear textbook candidate values.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_examples(self):
        """Verify linear and nonlinear textbook candidate values."""
        for name, status, value in [
            ("Example 4.1", "optimal", 38),
            ("Example 4.2", "optimal", -0.5),
            ("Section 4.2.1 (printed)", "candidate", 1600),
            ("Infeasible demonstration (corrected)", "infeasible", None),
            ("Section 4.2.2", "unbounded", None),
            ("Section 4.3", "multiple", 7),
            ("Exercise 4.2", "optimal", 75),
            ("Exercise 4.3", "candidate", 1),
            ("Exercise 4.5", "candidate", 400),
            ("Exercise 4.8", "multiple", 600),
            ("Exercise 4.10", "optimal", 150),
        ]:
            with self.subTest(name=name):
                p = ConstrainedProblem.parse(*EXAMPLES[name])
                r = GraphicalSolver().solve(p)
                self.assertEqual(r.status, status)
                if value is not None:
                    self.assertAlmostEqual(r.value, value)
                    self.assertTrue(p.feasible(r.point))

    # // Function Name : test_parser
    # // Description   : Check chained bounds, explicit variables and rejected syntax.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_parser(self):
        """Check chained bounds, explicit variables and rejected syntax."""
        p = ConstrainedProblem.from_question(
            "Maximize f(x1,x2)=2x1+x2\nSubject to\n0<=x1,x2<=3"
        )
        self.assertTrue(p.linear())
        self.assertTrue(p.feasible((3, 3)))
        self.assertFalse(p.feasible((-1, 2)))
        for bad in ["x3", "x1**3", '__import__("os")', "sin(x1)"]:
            with self.assertRaises(Exception):
                ConstrainedProblem.parse("max", bad, "x1>=0")
        with self.assertRaises(ValueError):
            ConstrainedProblem.parse("max", "x1", "x1<3")

    # // Function Name : test_free_variables
    # // Description   : Check equality and free-variable linear models without invented bounds.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_free_variables(self):
        """Check equality and free-variable linear models without invented bounds."""
        p = ConstrainedProblem.parse("min", "x1", "x1=-2")
        r = GraphicalSolver().solve(p)
        self.assertEqual(r.status, "multiple")
        self.assertAlmostEqual(r.value, -2)
        self.assertTrue(r.region_unbounded)

    # // Function Name : test_constant_conflict
    # // Description   : Reject a contradictory constant constraint.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_constant_conflict(self):
        """Reject a contradictory constant constraint."""
        r = GraphicalSolver().solve(ConstrainedProblem.parse("max", "x1", "1<=0"))
        self.assertEqual(r.status, "infeasible")

    # // Function Name : test_nonlinear_unknown
    # // Description   : Do not claim infeasibility from missing isolated candidates.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_nonlinear_unknown(self):
        """Do not claim infeasibility from missing isolated candidates."""
        r = GraphicalSolver().solve(ConstrainedProblem.parse("max", "x1", "x1**2+x2**2<=-1"))
        self.assertEqual(r.status, "unknown")

    # // Function Name : test_graph
    # // Description   : Serialize a graphical result with finite plot bounds.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_graph(self):
        """Serialize a graphical result with finite plot bounds."""
        p = ConstrainedProblem.parse(*EXAMPLES["Exercise 4.2"])
        r = GraphicalSolver().solve(p)
        self.assertIn("Best point", UnitFourLab().figure(p, r, 20).to_json())
