"""Unit 3 textbook learning foundation."""

from ..workspace_ui import WorkspaceUI
from .gradient_labs import GradientLabs
from .gradient_dashboard import GradientDashboard
from .unit3_content import SOURCE, TOPICS, EXERCISES, TABLE_COLUMNS, DISCREPANCIES, EXAMPLES


class UnitThreeLab:
    """Render the chapter map and mathematical learning content."""

    # // Function Name : render
    # // Description   : Render the selected Chapter 3 topic.
    # // Input         : self, st
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def render(self, st):
        """Display textbook-aligned theory and explicitly mark pending solvers."""
        st.title("Gradient-Based Methods for Nonlinear Problems")
        st.caption(SOURCE)
        mode = st.radio(
            "Workspace", WorkspaceUI.WORKSPACES, key="u3_workspace", horizontal=True
        )
        if mode == "Numerical Solver":
            GradientDashboard().render(st)
            with st.expander("Mathematical clarifications"):
                for page, note in DISCREPANCIES:
                    st.write(f"Page {page}: {note}")
            return
        if mode == "Examples & Exercises":
            self.exercises(st)
            return
        self.learn(st)

    # // Function Name : learn
    # // Description   : Render Chapter 3 content.
    # // Input         : self, st
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def learn(self, st):
        """Render the existing textbook learning topics."""
        topic = st.selectbox("Chapter topic", tuple(TOPICS), key="u3_topic")
        pages, explanation, formulas, steps = TOPICS[topic]
        st.subheader(topic)
        st.caption(f"Reference pages {pages}")
        st.write(explanation)
        for formula in formulas:
            st.latex(formula)
        if steps:
            st.markdown("**Solving pattern**")
            for index, step in enumerate(steps, 1):
                st.write(f"Step {index}: {step}")
        section = topic.split()[0]
        if section in EXAMPLES:
            st.markdown("**Worked example inputs**")
            for example in EXAMPLES[section]:
                st.write(example)
        if topic == "Exercise 3":
            st.table([{"Exercise": number, "Topic": name} for number, name in EXERCISES])
        if topic.startswith(("3.3", "3.4")):
            st.markdown("**Iteration table structure (Tables 3.1–3.4)**")
            st.write(" | ".join(TABLE_COLUMNS))
        if section in ("Introduction", "3.1", "3.2", "3.3"):
            GradientLabs().render(st, section)
        else:
            st.info(
                "Use Numerical Solver to solve and compare the methods, or Examples & Exercises for practice."
            )
        with st.expander("Mathematical clarifications"):
            for page, note in DISCREPANCIES:
                st.write(f"Page {page}: {note}")

    # // Function Name : exercises
    # // Description   : Render Chapter 3 content.
    # // Input         : self, st
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def exercises(self, st):
        """Display all chapter exercises with feedback and solver-ready inputs."""
        from .gradient_solver import GradientSolver

        st.subheader("Exercise 3 — page 79")
        answers = (
            (
                "3.1 Descent and ascent directions",
                "For a sufficiently small positive step, c·d < 0 gives descent; c·d > 0 gives ascent.",
            ),
            (
                "3.2 Desirable search direction",
                "A direction producing improvement in the objective for the chosen goal.",
            ),
            (
                "3.3 Necessity and sufficiency",
                "For an interior differentiable stationary minimum, f′(α)=0 is necessary; f″(α)>0 is sufficient for a strict local minimum.",
            ),
            (
                "3.4 Importance of conditions",
                "They identify and classify stationary step sizes; compare admissible candidates to select an improving step.",
            ),
        )
        for title, answer in answers:
            with st.expander(title):
                st.write(answer)
        quiz = (
            ("A unimodal function has one local optimum, also global.", True),
            ("A multimodal function has several local optima.", True),
            ("Contours do not represent constant objective values.", False),
            ("Steepest descent follows a zig-zag search in the chapter examples.", True),
            ("Conjugate gradient uses current and previous gradient information.", True),
        )
        for i, (question, answer) in enumerate(quiz):
            selected = st.radio(
                f"3.5.{i+1} {question}", ("Choose", "True", "False"), key=f"u3_quiz_{i}"
            )
            if selected != "Choose":
                st.write(
                    "Correct" if (selected == "True") == answer else "Incorrect",
                    f"— Answer: {answer}",
                )
        st.write("3.6.1: c=(-2,1), d=(2,2), c·d=-2: descent.")
        st.write("3.6.2: c=(2,4,-2), d=(-2,-4,2), c·d=-24: descent.")
        st.caption(
            "Use the Numerical Solver example library to load the following exact exercise inputs and compare both methods. Four iterations are a maximum; stationary points stop early."
        )
        for title, question in GradientSolver.EXAMPLES.items():
            st.markdown("**" + title + "**")
            st.code(question, language=None)
