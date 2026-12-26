"""Integration tests for the GUI's backend adapter."""

import unittest
from app import EXAMPLES, execute


class AppTests(unittest.TestCase):
    """Verify the examples and download adapter independently of Streamlit."""

    # // Function Name : test_examples
    # // Description   : Execute all example questions.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    def test_examples(self):
        """Check convergence and report bytes for each example."""
        for name, question in EXAMPLES.items():
            with self.subTest(name=name):
                run, files, warnings = execute(question, graphs=False)
                self.assertTrue(run.result.converged)
                self.assertTrue(files["report.xlsx"].startswith(b"PK"))
                self.assertIn("iterations.csv", files)

    # // Function Name : test_graph_download
    # // Description   : Verify PNG export bytes.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    def test_graph_download(self):
        """Check graph bytes survive temporary directory cleanup."""
        _, files, _ = execute(EXAMPLES["Bisection"])
        self.assertTrue(files["objective.png"].startswith(b"\x89PNG"))
