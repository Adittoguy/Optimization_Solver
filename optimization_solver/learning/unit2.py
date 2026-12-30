"""Chapter 2 learning workspaces backed by existing numerical engines."""

from optimization_solver.engine import OptimizationEngine
from optimization_solver.interactive_visualization import InteractiveVisualizer
from optimization_solver.ui_components import display_frame
import pandas as pd


class UnitTwoLab:
    """Present chapter methods, recorded search demonstrations and exercises."""

    TOPICS = {
        "Fixed Interval Bracketing": (
            "2.1.1, pp. 21–23",
            "Sample a uniform grid until a decrease is followed by an increase; return a promising bracket, not an optimum.",
            r"x_s=x_0+s\delta",
            (
                "Choose a positive interval δ.",
                "Evaluate consecutive grid points.",
                "When the middle sample is no larger than its neighbors after a strict decrease, retain the surrounding bracket.",
            ),
        ),
        "Variable Interval Bracketing": (
            "2.1.1, pp. 23–25",
            "Expand the sampling interval geometrically to locate a promising region.",
            r"x_{s+1}=x_s+a^s\delta,\quad a\approx1.61803",
            (
                "Choose δ and the expansion ratio.",
                "Evaluate successive points with expanding spacing.",
                "Retain the bracket when the valley condition holds.",
            ),
        ),
        "Golden Section Search": (
            "2.1.2.1, pp. 25–28",
            "Compare two interior samples and discard the less promising end of a unimodal interval.",
            r"x_1=u-0.61803(u-l),\quad x_2=l+0.61803(u-l)",
            (
                "Compute the two interior samples.",
                "Compare objective values and retain the promising interval.",
                "Repeat until the interval precision is satisfied.",
            ),
        ),
        "Interval Halving": (
            "2.1.2.2, pp. 28–33",
            "Compare the midpoint and quarter points to retain half the search interval.",
            r"x_m=(l+u)/2,\quad x_1=(l+x_m)/2,\quad x_2=(x_m+u)/2",
            (
                "Evaluate the midpoint and quarter points.",
                "Keep the left, right or middle half according to the values.",
                "Repeat until the interval precision is satisfied.",
            ),
        ),
        "Newton-Raphson": (
            "2.2.1, pp. 36–38",
            "Use the tangent of the first derivative to approach a stationary point.",
            r"x_{k+1}=x_k-f\prime(x_k)/f\prime\prime(x_k)",
            (
                "Choose the initial point.",
                "Evaluate first and second derivatives; check stopping and curvature.",
                "Update using the tangent formula if curvature is nonzero.",
            ),
        ),
        "Bisection": (
            "2.2.2, pp. 37–40",
            "Halve an interval bracketing a derivative zero.",
            r"x_m=(l+u)/2",
            (
                "Evaluate endpoint slopes.",
                "Evaluate midpoint slope and keep the sign-changing half.",
                "Repeat to the stopping tolerance and classify the stationary candidate.",
            ),
        ),
        "Secant": (
            "2.2.3, pp. 40–43",
            "Use the line through endpoint derivative values to estimate a stationary point.",
            r"x_s=u-\frac{f\prime(u)(u-l)}{f\prime(u)-f\prime(l)}",
            (
                "Evaluate endpoint derivatives.",
                "Compute the secant intercept when the denominator is nonzero.",
                "Update the search interval and repeat to tolerance.",
            ),
        ),
        "Univariate Search": (
            "2.3.1, pp. 43–46",
            "Explore one coordinate at a time without derivatives.",
            r"\alpha_{k+1}=\alpha_k-\delta",
            (
                "Choose the starting point, α and δ.",
                "Try a positive coordinate move, then a negative move if needed; accept non-increasing moves.",
                "After all coordinates, reduce α and repeat until α ≤ ε.",
            ),
        ),
        "Hooke-Jeeves": (
            "2.3.2, pp. 46–48",
            "Combine coordinate exploration with a pattern move between successful base points.",
            r"x_{temp}^{(k)}=x^{(k)}+(x^{(k)}-x^{(k-1)})",
            (
                "Explore coordinate moves from the base.",
                "Use successive improved base points to form a pattern trial.",
                "Explore from the trial, retain improvements or return to the base, and reduce step size as required.",
            ),
        ),
    }
    BOX = "x*(20-2*x)*(10-2*x)"
    EXERCISES = {
        "2.3 Box bracketing": (
            "Maximize " + BOX + " over [0,5] using fixed interval with delta 0.5",
            "Closed interval includes the zero-volume boundary for numerical search; textbook specifies 0 < x ≤ 5.",
        ),
        "2.4 Box interval halving": (
            "Maximize " + BOX + " over [0,5] using Interval Halving with tolerance 0.01",
            "Closed interval includes the zero-volume boundary for numerical search; textbook specifies 0 < x ≤ 5.",
        ),
        "2.5 Box derivative method": (
            "Maximize " + BOX + " using Newton-Raphson with initial guess 2 and tolerance 0.01",
            "Illustrative starting point and tolerance; the exercise asks for derivative information.",
        ),
        "2.6 Interval halving": (
            "Minimize 0.65-0.75/(1+x**2)-0.65*x*atan(1/x) over [0.000001,3] using Interval Halving with tolerance 0.05",
            "Textbook interval (0,3); use 0.000001 instead of the undefined endpoint 0 for this numerical approximation.",
        ),
        "2.7 Channel — golden section": (
            "Maximize 4*sin(x)*(1+cos(x)) over [0,1.5707963267948966] using Golden Section Search with tolerance 0.01",
            "x denotes θ in radians; upper endpoint approximates π/2.",
        ),
        "2.7 Channel — interval halving": (
            "Maximize 4*sin(x)*(1+cos(x)) over [0,1.5707963267948966] using Interval Halving with tolerance 0.01",
            "x denotes θ in radians.",
        ),
        "2.8 Secant": (
            "Minimize x**3/16-27*x/4 over [0,10] using Secant with tolerance 0.01",
            "As printed in Chapter 2.",
        ),
        "2.9 Secant": (
            "Minimize x/log(x) over [2,5] using Secant with tolerance 0.01",
            "Illustrative interval and tolerance supplied because the exercise omits them.",
        ),
        "2.10 Projectile — secant": (
            "Maximize 3+14*t-5*t**2 over [0,3] using Secant with tolerance 0.01",
            "t is time.",
        ),
        "2.11 Projectile — bisection": (
            "Maximize 3+14*t-5*t**2 over [0,3] using Bisection with tolerance 0.01",
            "Same objective as 2.10.",
        ),
        "2.12 Projectile — golden section": (
            "Maximize 3+14*t-5*t**2 over [0,3] using Golden Section Search with tolerance 0.01",
            "Same objective as 2.10.",
        ),
    }

    # // Function Name : load
    # // Description   : Queue a question before the next solver render.
    # // Input         : self, st, question
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def load(self, st, question):
        """Callback runs before widget creation on the next rerun."""
        st.session_state["u2_pending_question"] = question
        st.session_state["u2_workspace"] = "Numerical Solver"

    # // Function Name : render
    # // Description   : Render the selected learning workspace.
    # // Input         : self, st, workspace, examples
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def render(self, st, workspace, examples):
        """Dispatch theory or textbook exercises."""
        if workspace == "Learn the Methods":
            method = st.selectbox("Chapter method", tuple(self.TOPICS), key="u2_topic")
            pages, definition, formula, steps = self.TOPICS[method]
            st.subheader(method)
            st.caption("Section " + pages)
            st.write(definition)
            st.latex(formula)
            for i, step in enumerate(steps, 1):
                st.write(f"Step {i}: {step}")
            st.caption(
                "Learning formulas use consistent notation; numerical demonstrations use the existing solver. Golden section notation clarifies the printed self-referential formulas; Hooke–Jeeves uses Eq. 2.4 rather than the inconsistent printed Step 4."
            )
            self.demo(st, examples[method])
        else:
            self.exercises(st, examples)

    # // Function Name : demo
    # // Description   : Display actual recorded iterations for a selected example.
    # // Input         : self, st, question
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def demo(self, st, question):
        """Use existing engine history for the interactive demonstration."""
        st.code(question, language=None)
        st.button(
            "Load into Numerical Solver",
            key="u2_demo_load",
            on_click=self.load,
            args=(st, question),
        )
        try:
            run = OptimizationEngine().solve(question)
            visual = InteractiveVisualizer(run)
            rows = run.result.iterations
            if not rows:
                st.info(run.result.message)
                return
            step = (
                st.slider(
                    "Inspect recorded iteration",
                    1,
                    len(rows),
                    1,
                    key="u2_demo_step_" + run.analysis.method,
                )
                if len(rows) > 1
                else 1
            )
            st.caption(visual.primary_description())
            st.plotly_chart(visual.primary_figure(step), width="stretch", key="u2_demo_chart")
            if run.analysis.method in ("newton_raphson", "bisection", "secant"):
                st.caption("Additional derivative view: " + visual.description())
                st.plotly_chart(visual.figure(step), width="stretch", key="u2_demo_derivative")
            st.dataframe(
                display_frame(pd.DataFrame([rows[step - 1]]), 6),
                hide_index=True,
                width="stretch",
            )
            st.write(run.result.message)
        except (ValueError, TypeError, KeyError) as exc:
            st.warning(f"Demonstration unavailable: {exc}")

    # // Function Name : exercises
    # // Description   : Present chapter exercises and solver-ready questions.
    # // Input         : self, st, examples
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def exercises(self, st, examples):
        """Cover Exercise 2 and provide direct loading into the solver."""
        st.subheader("Exercise 2 — pp. 48–49")
        for i, (q, answer, reason) in enumerate(
            (
                (
                    "Initial bracketing locates a promising region.",
                    True,
                    "It is the first phase of the bracketing approach.",
                ),
                (
                    "The initial interval δ affects computational cost.",
                    True,
                    "Small spacing requires more evaluations; large spacing can leave a wider bracket.",
                ),
                (
                    "Bisection discards one quarter of the search space.",
                    False,
                    "It retains one half.",
                ),
            ),
            1,
        ):
            selected = st.radio(f"2.1.{i} {q}", ("Choose", "True", "False"), key=f"u2_quiz_{i}")
            if selected != "Choose":
                st.write(
                    ("Correct. " if (selected == "True") == answer else "Incorrect. ") + reason
                )
        st.write(
            "2.2: For a 20 × 10 sheet, cut squares of side x from each corner. The box volume is:"
        )
        st.latex(r"V=x(20-2x)(10-2x),\quad 0<x\le5")
        exercise_titles = tuple(self.EXERCISES)
        title = st.selectbox("Exercise", exercise_titles, key="u2_exercise_choice")
        index = exercise_titles.index(title)
        question, note = self.EXERCISES[title]
        st.code(question, language=None)
        st.caption(note)
        st.button(
            "Load exercise into Numerical Solver",
            key=f"u2_ex_load_{index}",
            on_click=self.load,
            args=(st, question),
        )
        st.subheader("Worked examples and practice")
        example_titles = tuple(examples)
        title = st.selectbox("Worked example", example_titles, key="u2_worked_choice")
        index = example_titles.index(title)
        question = examples[title]
        st.code(question, language=None)
        st.button(
            "Load example into Numerical Solver",
            key=f"u2_worked_load_{index}",
            on_click=self.load,
            args=(st, question),
        )
