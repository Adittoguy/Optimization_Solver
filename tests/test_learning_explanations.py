"""Check chapter explanation coverage and formative feedback."""

import unittest
from unittest.mock import Mock
from optimization_solver.learning.unit1 import UnitOneLab


class LearningExplanationTests(unittest.TestCase):
    """Validate the concise educational content."""

    # // Function Name : test_topic_coverage
    # // Description   : Verify every registered topic has explanatory text.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_topic_coverage(self):
        """Require a concise explanation for every topic."""
        self.assertEqual(set(UnitOneLab.TOPICS), set(UnitOneLab.EXPLANATIONS))
        for explanation in UnitOneLab.EXPLANATIONS.values():
            self.assertGreater(len(explanation.split()), 15)

    # // Function Name : test_feedback
    # // Description   : Verify answered questions receive explanations.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_feedback(self):
        """Check feedback for correct and incorrect quiz responses."""
        st = Mock()
        st.radio.return_value = "True"
        st.selectbox.return_value = "1.6 Truck profit"
        UnitOneLab().practice(st, Mock())
        self.assertEqual(st.caption.call_count, 9)
        self.assertEqual(st.success.call_count + st.error.call_count, 9)
        self.assertGreater(st.success.call_count, 0)
        self.assertGreater(st.error.call_count, 0)
