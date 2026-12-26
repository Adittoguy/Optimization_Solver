"""Chapter 3 curriculum map; explanations paraphrase the supplied textbook."""

SOURCE = "A. J. Kulkarni, Optimization Methods and Algorithms (2025), Chapter 3"
TOPICS = {
    "Introduction to Gradient-Based Methods": (
        "51–54",
        "Gradient-based search uses local derivative information to choose a direction and update a continuous solution. Starting points influence the stationary point reached on multimodal functions.",
        (
            r"f(x)=x^2-6x+7,\quad 0\le x\le6",
            r"f(x)=10+x^2-10\cos(2\pi x),\quad -5.12\le x\le5.12",
            r"\Delta x^{(k)}=\alpha^{(k)}d^{(k)}",
            r"x^{(k+1)}=x^{(k)}+\alpha^{(k)}d^{(k)}",
        ),
        (
            "Choose an initial point.",
            "Evaluate the direction using derivative information.",
            "Check convergence; stop if satisfied.",
            "Determine the step size.",
            "Update the point and iteration counter; return to step 2.",
        ),
    ),
    "3.1 Desirable Direction, Descent Direction and Descent Condition": (
        "54–57",
        "A desirable direction reduces the objective in minimization. A negative gradient-direction dot product guarantees a decrease for sufficiently small positive steps; the opposite sign gives an ascent direction.",
        (r"f(x^{(k+1)})<f(x^{(k)})", r"c^{(k)}=\nabla f(x^{(k)})", r"c^{(k)}\cdot d^{(k)}<0"),
        (
            "Differentiate the objective.",
            "Evaluate the gradient at the given point.",
            "Calculate the dot product with the given direction.",
            "Check its sign.",
        ),
    ),
    "3.2 Step Size Determination": (
        "56–61",
        "With the direction fixed, substitute the updated coordinates into the objective to obtain a single-variable function of the step size. Test its stationary candidates using the first and second derivatives.",
        (
            r"x_i^{(k+1)}=x_i^{(k)}+\alpha^{(k)}d_i^{(k)}",
            r"\phi(\alpha)=f(x^{(k)}+\alpha d^{(k)})",
            r"\phi'(\alpha)=0",
            r"\phi''(\alpha)>0",
        ),
        (
            "Write each updated coordinate.",
            "Substitute into the objective and simplify.",
            "Differentiate with respect to the step size and equate to zero.",
            "Check positive second derivative and admissibility.",
        ),
    ),
    "3.3 Steepest Descent Method": (
        "61–70",
        "The negative gradient gives the direction of greatest instantaneous decrease in Euclidean space. The method uses analytical step-size determination and checks the gradient length at each iteration.",
        (
            r"c^{(k)}=\nabla f(x^{(k)})",
            r"d^{(k)}=-c^{(k)}",
            r"c^{(k)}\cdot d^{(k)}=-\|c^{(k)}\|^2",
            r"\|c^{(k)}\|\le\varepsilon",
        ),
        (
            "Initialize the solution point.",
            "Evaluate the gradient vector.",
            "Compute its length and stop if within accuracy.",
            "Set the direction to the negative gradient.",
            "Determine the optimum step size analytically.",
            "Update the point and counter; return to step 2.",
        ),
    ),
    "3.4 Conjugate Gradient Method": (
        "68–78",
        "This method combines the current negative gradient with the preceding search direction. The squared gradient-length ratio is the Fletcher–Reeves coefficient used in the chapter.",
        (
            r"d^{(0)}=-c^{(0)}",
            r"\beta^{(k)}=\frac{\|c^{(k)}\|^2}{\|c^{(k-1)}\|^2}",
            r"d^{(k)}=-c^{(k)}+\beta^{(k)}d^{(k-1)}",
        ),
        (
            "Initialize the point and counter.",
            "Evaluate the initial gradient and negative-gradient direction.",
            "Check initial gradient length; if not converged go to step 7.",
            "Evaluate the current gradient.",
            "Check current gradient length; stop if within accuracy.",
            "Compute beta and the conjugate direction.",
            "Determine the optimum step size.",
            "Update the point and counter; return to step 4.",
        ),
    ),
    "Exercise 3": (
        "79",
        "Theory, direction tests and four-iteration comparisons using both methods.",
        (),
        (),
    ),
}
EXERCISES = (
    ("3.1", "Descent and ascent directions"),
    ("3.2", "Desirable search direction"),
    ("3.3", "Necessity and sufficiency conditions"),
    ("3.4", "Importance of step-size conditions"),
    (
        "3.5",
        "Five true/false items: unimodal, multimodal, contours, zig-zag search, previous gradients",
    ),
    ("3.6.1", "Direction (2,2), point (1,0.5), f=(x1-2)^2+x2^2"),
    ("3.6.2", "Direction (-2,-4,2), point (1,2,-1), sphere function"),
    ("3.7", "Rosenbrock, start (1,1), four iterations"),
    ("3.8", "Sphere, start (2,2), four iterations"),
    ("3.9", "Himmelblau, start (3.5,4), four iterations"),
    ("3.10", "Himmelblau, start (3,-3), compare with 3.9"),
)
TABLE_COLUMNS = (
    "Iteration",
    "Solution point",
    "Gradient vector",
    "Length of gradient vector",
    "Search direction",
    "Step size",
    "Necessity and sufficiency condition",
    "Updated solution point",
    "Objective function value",
)
DISCREPANCIES = (
    ("54", "General step 4 calls alpha a direction; it is the step size."),
    ("55", "Example 3.1: gradient at (1,1) is (-2,2), not (0,2); dot product is 8, not 4."),
    ("56", "Example 3.2: use direction (1,2); dot product is -11.2, not -2.8."),
    (
        "59–60",
        "Example 3.1: phi=-13.5-85 alpha+18.5 alpha^2; alpha=85/37, not 7. Both exceed the introductory [0,1] range.",
    ),
    (
        "64–67",
        "Steepest descent example 3.1: exact second step alpha=0.5, curvature=10; third alpha=0.25. Final exact minimum is -8, not 32.",
    ),
    ("68–70", "Example 3.2: first alpha=5/28, not 0.17; retain full precision."),
    (
        "71–78",
        "Conjugate direction requires both terms in the recurrence. Printed examples contain inconsistent signs, indices and arithmetic.",
    ),
    (
        "79",
        "Rosenbrock start (1,1) is stationary at the global minimum; sphere reaches zero in one exact step. Do not force extra updates.",
    ),
    (
        "51–55",
        "Zero gradient alone does not establish an optimum; descent condition is local for sufficiently small positive steps. Convergence is not unconditional.",
    ),
)

EXAMPLES = {
    "3.1": (
        "Example 3.1: f=(x1-2)^2+x2^2; x=(1,1); d=(-2,2).",
        "Example 3.2: f=0.1*x1^2-3*x2^2-10; x=(4,1); d=(1,2).",
    ),
    "3.2": (
        "Example 3.1: f=0.5*x1^2+x2^2-x1*x2-7*x1-7*x2; x=(1,1); d=(7,6).",
        "Example 3.2: f=x1^2+x2^2+x3^2; x=(1,2,-1); d=(-2,-4,2).",
    ),
    "3.3": (
        "Example 3.1: f=x1^2+2*x2^2-4*x1-2*x1*x2; x=(1,1); epsilon=0.09.",
        "Example 3.2: f=3*x1^2+x2^2; x=(4,4); epsilon=0.09.",
    ),
}
EXAMPLES["3.4"] = EXAMPLES["3.3"]
