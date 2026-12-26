"""Supplemental LP basis diagnostics and bounded three-dimensional geometry."""

import numpy as np
from scipy.optimize import linprog
from scipy.spatial import ConvexHull
from itertools import combinations


class LPAdvanced:
    """Diagnostics without modifying the simplex algorithm."""

    # // Function Name : basis_sensitivity
    # // Description   : Return ranges for the selected full-rank optimal basis only.
    # // Input         : model, result
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    @staticmethod
    # // Function Name : basis_sensitivity
    # // Description   : Compute marginal values and one-at-a-time basis ranges.
    # // Input         : Original model and optimal simplex result.
    # // Output        : Resource and objective coefficient records.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def basis_sensitivity(model, result):
        """Return ranges for the selected full-rank optimal basis only."""
        if result["status"] != "optimal":
            raise ValueError("An optimal solution is required.")
        A, b, names, _ = model.standard()
        ids = [names.index(v) for v in result["basis"]]
        if len(ids) != len(b):
            raise ValueError("Sensitivity unavailable for a reduced or redundant basis.")
        inv = np.linalg.inv(A[:, ids])
        x = inv @ b
        sign = 1 if model.goal == "max" else -1
        c = np.zeros(len(names))
        c[: len(model.c)] = sign * model.c
        dual = c[ids] @ inv
        reduced = c - dual @ A
        non = [i for i in range(len(names)) if i not in ids]
        if min(x) < -1e-7 or any(reduced[i] > 1e-7 for i in non):
            raise ValueError("Basis failed feasibility or optimality check.")
        resources = []
        profits = []
        for i in range(len(b)):
            direction = inv[:, i] * (-1 if model.b[i] < 0 else 1)
            lo = max([-xj / d for xj, d in zip(x, direction) if d > 1e-10], default=-np.inf)
            hi = min([-xj / d for xj, d in zip(x, direction) if d < -1e-10], default=np.inf)
            resources.append(
                {
                    "Resource": i + 1,
                    "Marginal value": float(sign * dual[i] * (-1 if model.b[i] < 0 else 1)),
                    "Minimum RHS": model.b[i] + lo,
                    "Maximum RHS": model.b[i] + hi,
                }
            )
        for i in range(len(model.c)):
            dc = np.zeros(len(names))
            dc[i] = sign
            dr = dc - dc[ids] @ inv @ A
            lo = max([-reduced[j] / dr[j] for j in non if dr[j] < -1e-10], default=-np.inf)
            hi = min([-reduced[j] / dr[j] for j in non if dr[j] > 1e-10], default=np.inf)
            profits.append(
                {
                    "Variable": names[i],
                    "Minimum coefficient": model.c[i] + lo,
                    "Maximum coefficient": model.c[i] + hi,
                }
            )
        return resources, profits

    # // Function Name : solid
    # // Description   : Reject unbounded or lower-dimensional regions instead of filling them.
    # // Input         : model
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    @staticmethod
    # // Function Name : solid
    # // Description   : Enumerate vertices and triangulate a bounded feasible solid.
    # // Input         : Three-variable model.
    # // Output        : Vertices and triangular faces.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def solid(model):
        """Reject unbounded or lower-dimensional regions instead of filling them."""
        if len(model.c) != 3 or len(model.b) > 40:
            raise ValueError("Solid requires three variables and at most 40 constraints.")
        rows = []
        rhs = []
        for a, b, s in zip(model.A, model.b, model.senses):
            if s in ("<=", "="):
                rows.append(a)
                rhs.append(b)
            if s in (">=", "="):
                rows.append(-a)
                rhs.append(-b)
        rows.extend(-np.eye(3))
        rhs.extend([0] * 3)
        A = np.array(rows)
        b = np.array(rhs)
        for axis in np.eye(3):
            r = linprog(-axis, A_ub=A, b_ub=b, bounds=(None, None), method="highs")
            if not r.success:
                raise ValueError("No certified bounded feasible solid.")
        points = []
        for ids in combinations(range(len(b)), 3):
            try:
                p = np.linalg.solve(A[list(ids)], b[list(ids)])
            except np.linalg.LinAlgError:
                continue
            if np.all(A @ p <= b + 1e-8) and not any(
                np.allclose(p, q, atol=1e-8, rtol=0) for q in points
            ):
                points.append(p)
        p = np.array(points)
        if len(p) < 4 or np.linalg.matrix_rank(p - p[0]) < 3:
            raise ValueError("Feasible region is lower-dimensional.")
        return p, ConvexHull(p).simplices

    # // Function Name : constraint_planes
    # // Description   : Return display polygons, not a claim that the polygons are feasible.
    # // Input         : model, upper
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    @staticmethod
    # // Function Name : constraint_planes
    # // Description   : Clip each constraint boundary to a finite display box.
    # // Input         : Three-variable model and positive display extents.
    # // Output        : Indexed ordered polygons on constraint planes.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def constraint_planes(model, upper):
        """Return display polygons, not a claim that the polygons are feasible."""
        upper = np.asarray(upper, dtype=float)
        if upper.shape != (3,) or np.any(upper <= 0) or not np.all(np.isfinite(upper)):
            raise ValueError("Invalid display bounds.")
        polygons = []
        for i, (a, b) in enumerate(zip(model.A, model.b)):
            a = np.asarray(a, dtype=float)
            norm = np.linalg.norm(a)
            if norm == 0:
                continue
            a = a / norm
            b = b / norm
            points = []
            for axis in range(3):
                if abs(a[axis]) < 1e-12:
                    continue
                others = [j for j in range(3) if j != axis]
                for u in (0, upper[others[0]]):
                    for v in (0, upper[others[1]]):
                        q = np.zeros(3)
                        q[others] = [u, v]
                        q[axis] = (b - a @ q) / a[axis]
                        if -1e-9 <= q[axis] <= upper[axis] + 1e-9 and not any(
                            np.allclose(q, r, atol=1e-9, rtol=0) for r in points
                        ):
                            points.append(q)
            if len(points) < 3:
                continue
            q = np.array(points)
            center = q.mean(axis=0)
            u = q[0] - center
            u = u / np.linalg.norm(u)
            v = np.cross(a, u)
            order = np.argsort(np.arctan2((q - center) @ v, (q - center) @ u))
            polygons.append((i, q[order]))
        return polygons
