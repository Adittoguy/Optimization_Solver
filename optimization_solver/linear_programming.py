"""Chapter 5 linear programming with explicit tableau operations."""

from itertools import combinations
from math import comb
import numpy as np


class LinearProgram:
    """Nonnegative continuous variables and linear constraints."""

    # // Function Name : __init__
    # // Description   : See function docstring.
    # // Input         : See signature.
    # // Output        : See return value.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def __init__(self, c, A, b, senses, goal="max"):
        """Validate and retain the original model."""
        self.c = np.asarray(c, dtype=float)
        self.A = np.asarray(A, dtype=float)
        self.b = np.asarray(b, dtype=float)
        self.senses = tuple(senses)
        self.goal = goal
        if (
            self.c.ndim != 1
            or self.b.ndim != 1
            or not len(self.c)
            or not len(self.b)
            or self.A.shape != (len(self.b), len(self.c))
            or len(self.senses) != len(self.b)
        ):
            raise ValueError("Inconsistent model dimensions")
        if (
            goal not in ("max", "min")
            or any(s not in ("<=", ">=", "=") for s in senses)
            or not all(np.isfinite(a).all() for a in (self.c, self.A, self.b))
        ):
            raise ValueError("Invalid linear model")

    # // Function Name : standard

    # // Description   : See function docstring.

    # // Input         : See signature.

    # // Output        : See return value.

    # // Author        : Aditya Bhaskar Sanap

    # // Date          : 05/12/2026

    def standard(self):
        """Normalize RHS and introduce slack/surplus columns."""
        A = self.A.copy()
        b = self.b.copy()
        senses = list(self.senses)
        for i in range(len(b)):
            if b[i] < 0:
                A[i] *= -1
                b[i] *= -1
                senses[i] = {"<=": ">=", ">=": "<=", "=": "="}[senses[i]]
        names = [f"x{i+1}" for i in range(len(self.c))]
        basis = []
        for i, s in enumerate(senses):
            if s == "=":
                basis.append(None)
                continue
            col = np.zeros(len(b))
            col[i] = 1 if s == "<=" else -1
            basis.append(len(names) if s == "<=" else None)
            A = np.column_stack((A, col))
            names.append(f"s{i+1}")
        return A, b, names, basis

    # // Function Name : basic_solutions

    # // Description   : See function docstring.

    # // Input         : See signature.

    # // Output        : See return value.

    # // Author        : Aditya Bhaskar Sanap

    # // Date          : 05/12/2026

    def basic_solutions(self, limit=5000):
        """Enumerate candidate bases, distinguishing singular and infeasible bases."""
        A, b, names, _ = self.standard()
        m, n = A.shape
        if comb(n, m) > limit:
            raise ValueError("Too many candidate bases to enumerate")
        rows = []
        for basis in combinations(range(n), m):
            x = np.zeros(n)
            try:
                x[list(basis)] = np.linalg.solve(A[:, basis], b)
            except np.linalg.LinAlgError:
                rows.append({"basis": ", ".join(names[i] for i in basis), "status": "singular"})
                continue
            rows.append(
                {
                    "basis": ", ".join(names[i] for i in basis),
                    "status": "feasible" if min(x) >= -1e-8 else "infeasible",
                    **dict(zip(names, x)),
                    "objective": float(self.c @ x[: len(self.c)]),
                }
            )
        return rows


class SimplexSolver:
    """Primal tableau simplex; two-phase initialization when needed."""

    # // Function Name : solve
    # // Description   : See function docstring.
    # // Input         : See signature.
    # // Output        : See return value.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def solve(self, model, max_iterations=500):
        """Return status, original objective and complete pivot history."""
        A, b, names, basis = model.standard()
        n = len(names)
        m = len(b)
        artificial = []
        history = []
        tol = 1e-9
        for i, v in enumerate(basis):
            if v is None:
                col = np.zeros(m)
                col[i] = 1
                basis[i] = len(names)
                artificial.append(len(names))
                names.append(f"a{i+1}")
                A = np.column_stack((A, col))
        T = np.vstack((np.column_stack((A, b)), np.zeros(A.shape[1] + 1)))

        # // Function Name : objective
        # // Description   : See function docstring.
        # // Input         : See signature.
        # // Output        : See return value.
        # // Author        : Aditya Bhaskar Sanap
        # // Date          : 05/12/2026
        def objective(c):
            """Canonicalize the objective row for the current basis."""
            T[-1] = np.r_[-c, 0.0]
            for i, j in enumerate(basis):
                T[-1] += c[j] * T[i]

        # // Function Name : pivot
        # // Description   : See function docstring.
        # // Input         : See signature.
        # // Output        : See return value.
        # // Author        : Aditya Bhaskar Sanap
        # // Date          : 05/12/2026
        def pivot(i, j):
            """Perform Gauss-Jordan pivot and update basis."""
            T[i] /= T[i, j]
            for k in range(len(T)):
                if k != i:
                    T[k] -= T[k, j] * T[i]
            basis[i] = j

        # // Function Name : run
        # // Description   : See function docstring.
        # // Input         : See signature.
        # // Output        : See return value.
        # // Author        : Aditya Bhaskar Sanap
        # // Date          : 05/12/2026
        def run(phase):
            """Choose most negative reduced cost, using Bland on repeated bases."""
            seen = set()
            bland = False
            while True:
                eligible = np.flatnonzero(T[-1, :-1] < -tol)
                row = {
                    "phase": phase,
                    "names": names.copy(),
                    "basis": [names[j] for j in basis],
                    "tableau": T.copy(),
                }
                if not len(eligible):
                    history.append(row)
                    return "optimal"
                if len(history) >= max_iterations:
                    return "iteration limit"
                key = tuple(basis)
                bland = bland or key in seen
                seen.add(key)
                j = int(eligible[0] if bland else eligible[np.argmin(T[-1, eligible])])
                valid = np.flatnonzero(T[:-1, j] > tol)
                if not len(valid):
                    history.append(row)
                    return "unbounded"
                ratios = T[valid, -1] / T[valid, j]
                tied = valid[np.abs(ratios - min(ratios)) <= tol]
                i = int(min(tied, key=lambda k: basis[k]))
                row.update(
                    entering=names[j],
                    leaving=names[basis[i]],
                    pivot=float(T[i, j]),
                    ratios={names[basis[k]]: float(r) for k, r in zip(valid, ratios)},
                )
                history.append(row)
                pivot(i, j)

        # // Function Name : result
        # // Description   : See function docstring.
        # // Input         : See signature.
        # // Output        : See return value.
        # // Author        : Aditya Bhaskar Sanap
        # // Date          : 05/12/2026
        def result(status):
            """Expose a solution only after successful optimization."""
            out = {"status": status, "history": history, "point": None, "objective": None}
            if status == "optimal":
                x = np.zeros(len(names))
                for i, j in enumerate(basis):
                    x[j] = T[i, -1]
                point = x[: len(model.c)]
                residual = model.A @ point - model.b
                if min(point) < -1e-7 or any(
                    (r > 1e-7 if s == "<=" else r < -1e-7 if s == ">=" else abs(r) > 1e-7)
                    for r, s in zip(residual, model.senses)
                ):
                    out["status"] = "numerical failure"
                    return out
                out.update(
                    point=point,
                    objective=float(model.c @ point),
                    basis=[names[j] for j in basis],
                )
            return out

        if artificial:
            c = np.zeros(len(names))
            c[artificial] = -1
            objective(c)
            status = run("I")
            if status != "optimal":
                return result("phase I " + status)
            if T[-1, -1] < -tol:
                return result("infeasible")
            for i in range(len(basis) - 1, -1, -1):
                if basis[i] in artificial:
                    eligible = [j for j in range(n) if j not in basis and abs(T[i, j]) > tol]
                    if eligible:
                        pivot(i, eligible[0])
                    else:
                        T = np.delete(T, i, axis=0)
                        basis.pop(i)
            T = T[:, list(range(n)) + [-1]]
            names = names[:n]
        c = np.zeros(n)
        c[: len(model.c)] = model.c * (1 if model.goal == "max" else -1)
        objective(c)
        return result(run("II"))

    # // Function Name : sensitivity

    # // Description   : See function docstring.

    # // Input         : See signature.

    # // Output        : See return value.

    # // Author        : Aditya Bhaskar Sanap

    # // Date          : 05/12/2026

    def sensitivity(self, model, c=None, b=None):
        """Re-solve changed resources or objective coefficients and report differences."""
        original = self.solve(model)
        changed = self.solve(
            LinearProgram(
                model.c if c is None else c,
                model.A,
                model.b if b is None else b,
                model.senses,
                model.goal,
            )
        )
        return original, changed
